import pika
import os
import jsonschema
import json
from schemas import INFERENCE_JSON_SCHEMA
from logger import setup_logger
from inference_handler import InferenceHandler
import requests
from task_progression import update_status
from langchain_text_splitters import RecursiveCharacterTextSplitter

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
        heartbeat=300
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
    
def process_file(file_id: int, inference_handler: InferenceHandler):
    """
    Processes a file into chunks for inference.

    Args:
        file_id (int): The ID of the file to be processed.
        inference_handler (InferenceHandler): The inference handler object.

    """
    LOGGER.info('File Ready to be processed')
    data = get_text(file_id)
    chunks = text_splitter.split_text(data)
    batch = [chunks[i:i + BATCH_SIZE] for i in range(0, len(chunks), BATCH_SIZE)] 
   
    results = []
    for i, items in enumerate(batch):
        update_status(id, f"Inference: calculating attributions - {i/len(batch) * 100}%")
        LOGGER.debug(f'Processing batch {i+1}/{len(batch)}.')
        res = inference_handler.process(items)
        results.append(res)

    attributions = [result for sublist in results for result in sublist]

    prediction_result = [result['prediction'] for result in attributions]
    labels_name = inference_handler.model.config.label2id.keys()
    file_length = len(data)
    update_status(id, f"Inference: computing labels")
    predictions = compute_average_label(prediction_result, chunks, file_length, labels_name, weighted=False)
    LOGGER.debug(f'Final Prediction: {predictions}')
    update_status(id, "Inference: saving inference results")
    save_predictions(file_id, predictions, data, attributions)
    
    _update_file_status(file_id, "Success")

    LOGGER.info('File inference done!')

def save_predictions(file_id: str, predictions: list[dict], text: str, token_attributions: list[dict]):
    """
    Saves the predictions to the write API.

    Args:
        text_batch (list[str]): The list of text inputs.
        batch_results (list[dict]): The list of prediction results.
    """
    try:
        requests.put(
            f'{WRITE_API_URL}/save_report',
            json={
            'id': file_id,
            'model': MODEL_NAME,
            'results': predictions,
            'token_attributions': token_attributions,
            'text': text,
            },
        )
    except requests.exceptions.RequestException as e:
        LOGGER.error(f'Error saving predictions: {e}')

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
    """
    Updates the status of a file in the write API.

    Args:
        file_id (str): The ID of the file to be updated.
        status (str): The new status of the file.
    Returns:
        requests.Response: The response from the write API.
    """
    try:
        return requests.post(f'{WRITE_API_URL}/save_metadata', json={"status": status, "id":file_id})
    except requests.exceptions.RequestException as e:
        LOGGER.error(f'Error updating file status: {e}')
        return None
    
def handle_message(ch, method, properties, body):
    """
    Handles a message received from the RabbitMQ queue.

    Args:
        ch: The RabbitMQ channel.
        method: The RabbitMQ method containing delivery tag information.
        properties: The RabbitMQ message properties.
        body: The message body.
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
    
    process_file(inference_req["id"], inference_handler)

    ch.basic_ack(delivery_tag=method.delivery_tag)

def compute_average_label(results, chunks, file_length, labels_name, weighted=False):
    """
    Computes the average label scores for a file.

    Args:
        results (list[dict]): The list of prediction results.
        chunks (list[str]): The list of text chunks.
        file_length (int): The length of the original file.
        labels_name (list[str]): The list of label names.
        weighted (bool): Whether to use weighted average or not.
    Results:
        list[dict]: The average score for all labels.
    """
    final_scores = []
    
    if weighted:
        weights = [len(chunk)/file_length for chunk in chunks]

    for label in labels_name:
        scores = [prediction['score'] for predictions in results for prediction in predictions if prediction['label'] == label]
        
        if weighted:
            average_score = sum(score * weight for score, weight in zip(scores, weights))
        else:
            score_sum = sum(scores)
            num_elements = len(scores)
            average_score = score_sum/num_elements if score_sum != 0 else 0
        
        final_scores.append({'label': label, 'score': average_score})

    return final_scores


inference_handler = InferenceHandler()

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=inference_handler.tokenizer.model_max_length,
    chunk_overlap=10,
    length_function=lambda x: len(inference_handler.tokenizer(x, add_special_tokens=False)['input_ids']),
    is_separator_regex=False,
)

channel.basic_qos(prefetch_count=BATCH_SIZE)
channel.basic_consume(
    queue=os.environ['INFERENCE_QUEUE'],
    on_message_callback=lambda ch, method, properties, body: handle_message(ch, method, properties, body),
)

channel.start_consuming()
