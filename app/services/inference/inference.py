import pika
import os
import jsonschema
import json
from schemas import INFERENCE_JSON_SCHEMA
from logger import setup_logger
from message_batcher import MessageBatcher
from inference_handler import InferenceHandler
import requests
from task_progression import update_progression

BATCH_SIZE = int(os.environ['INFERENCE_BATCH_SIZE'])
WRITE_API_URL = f'http://{os.environ["WRITE_API_URL"]}'
READ_API_URL = f'http://{os.environ["READ_API_URL"]}/get_data'
MODEL_NAME = 'bert_v1'

LOGGER = setup_logger(name=__name__)

LOGGER.info('Inference Service Starting')

connection = pika.BlockingConnection(
    pika.ConnectionParameters(
        host=os.environ['RABBITMQ_HOST'],
        port=os.environ['RABBITMQ_PORT'],
        credentials=pika.PlainCredentials(
            username=os.environ['RABBITMQ_USER'],
            password=os.environ['RABBITMQ_PWD'],
        ),
    )
)

channel = connection.channel()

channel.queue_declare(queue=os.environ['INFERENCE_QUEUE'], durable=True)

LOGGER.info('Waiting for messages.')

def parse_json(body: str):
    """
    Parses a JSON string into a Python dictionary.

    Args:
        body (str): The JSON string to be parsed.

    Returns:
        dict: The parsed JSON as a Python dictionary, or None if the string is not valid JSON.
    """
    try:
        return json.loads(body)
    except ValueError:
        LOGGER.error('Inference msg not JSON')
        return None

def is_req_valid(req: dict):
    """
    Validates an inference request against a JSON schema.

    Args:
        req (dict): The inference request to be validated.

    Returns:
        bool: True if the request is valid, False otherwise.
    """
    try:
        jsonschema.validate(req, schema=INFERENCE_JSON_SCHEMA)
        return True
    except jsonschema.ValidationError as e:
        LOGGER.error(f'Inference Object Schema Validation Error {e.message}')
        return False

def reject_message(ch, method):
    """
    Rejects a message from the RabbitMQ queue.

    Args:
        ch: The RabbitMQ channel.
        method: The RabbitMQ method containing delivery tag information.
    """
    LOGGER.info(f'Rejected message #{method.delivery_tag}')
    ch.basic_reject(
        delivery_tag=method.delivery_tag,
        requeue=False,
    )

def process_batch(batch: list[dict], inference_handler: InferenceHandler):
    """
    Processes a batch of inference requests.

    Args:
        batch (list[dict]): The batch of inference requests to be processed.
        inference_handler (InferenceHandler): The inference handler object.

    """
    LOGGER.info('Batch Ready to be processed')
    LOGGER.info(f'Batch length {len(batch)}')
    unpacked = [item['id'] for item in batch]
    for id in unpacked:
        update_progression(id, "inference/fetching saved text")
    data = [get_text(data_id) for data_id in unpacked]
    results = inference_handler.process(data, unpacked)

    LOGGER.debug(f'Predictions: {results}')

    for id in unpacked: update_progression(id, "inference/saving inference results")
    save_predictions(text_batch=data, batch_results=results, batch_ids=unpacked)
    
    for file_id in unpacked:
        _update_file_status(file_id, "Success")

    LOGGER.info('Batch done!')

def save_predictions(text_batch: list[str], batch_results: list[dict], batch_ids: list[str]):
    """
    Saves the predictions to the write API.

    Args:
        text_batch (list[str]): The list of text inputs.
        batch_results (list[dict]): The list of prediction results.
    """
    def send_prediction(body: dict):
        requests.put(
            f'{WRITE_API_URL}/save_report',
            json=body,
        )

    bodies = [
        {
            'id': file_id,
            'model': MODEL_NAME,
            'results': results,
            'text': text,
        } for results, text, file_id in zip(batch_results, text_batch, batch_ids)
    ]

    for body in bodies:
        send_prediction(body)

def get_text(data_id: str):
    """
    Fetches data from the read API.

    Args:
        filename (str): The name of the file to be fetched.
    Returns:
        str: The fetched data.
    """
    try:
        response = requests.get(READ_API_URL, params={'id': data_id})
        if response.status_code == 200:
            return json.loads(response.content.decode())[0]['text']
        return None
    except requests.exceptions.RequestException as e:
        LOGGER.error(f'Error getting data from Minio: {e}')
        return None
    
def _update_file_status(file_id: str, status: str):
    try:
        return requests.post(f'{WRITE_API_URL}/save_metadata', json={"status": status, "id":file_id})
    except requests.exceptions.RequestException as e:
        LOGGER.error(f'Error updating file status: {e}')
        return None
    
def handle_message(ch, method, properties, body, batcher: MessageBatcher):
    """
    Handles a message received from the RabbitMQ queue.

    Args:
        ch: The RabbitMQ channel.
        method: The RabbitMQ method containing delivery tag information.
        properties: The RabbitMQ message properties.
        body: The message body.
        batcher (MessageBatcher): The message batcher object.
    """
    decoded = body.decode()
    LOGGER.info(f"Received message #{method.delivery_tag} {decoded}")
    
    inference_req = parse_json(decoded)
    
    if inference_req is None:
        reject_message(ch, method)
        return
    
    if not is_req_valid(inference_req):
        reject_message(ch, method)
        return
    
    _update_file_status(inference_req["id"], "In Inference")

    batcher.add(inference_req, method.delivery_tag)

inference_handler = InferenceHandler()

batcher = MessageBatcher(
    connection=connection,
    channel=channel,
    on_batch_callback=lambda batch: process_batch(batch, inference_handler),
    batch_size=BATCH_SIZE,
)

channel.basic_qos(prefetch_count=BATCH_SIZE)
channel.basic_consume(
    queue=os.environ['INFERENCE_QUEUE'],
    on_message_callback=lambda ch, method, properties, body: handle_message(ch, method, properties, body, batcher),
)

channel.start_consuming()
