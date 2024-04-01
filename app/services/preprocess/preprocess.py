import pika
import os
import json
import jsonschema
from schemas import PREPROCESSING_JSON_SCHEMA, TREATED_DATA_JSON_SCHEMA
from logger import setup_logger
from convert_file import convert_file, save_data
from file_error import raise_file_error, FileError
import requests
from task_progression import update_status
from file_status import FileProcessStatus
from queue_utils import QUEUE_ARGS, declare_dlx

LOGGER = setup_logger(name=__name__)
WRITE_API_URL = f'http://{os.environ["WRITE_API_URL"]}'
RAW_API_URL = f'http://{os.environ["RAW_STORAGE_URL"]}/raw'

LOGGER.info('Preprocessing Service Starting')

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

declare_dlx(channel)
channel.queue_declare(queue=os.environ['PREPROCESS_QUEUE'], durable=True, arguments=QUEUE_ARGS)

LOGGER.info('Waiting for messages.')

def preprocess(data: dict) -> dict:
    """
    Preprocess data.

    Parameters:
        data (dict): The data to preprocess.

    Returns:
        dict: The preprocessed data.
    """
    LOGGER.info("Preprocessing data...")
    data = convert_file(data["file_content"], data['extension'], data["id"])
    LOGGER.info("Preprocessing data done!")
    return data

def get_data(filename: str) -> bytes | None:
    """
    Get data from a storage location.

    Parameters:
        file_id (str): The name of the file to retrieve.

    Returns:
        bytes | None: The content of the file if retrieval is successful, None otherwise.
    """
    try:
        response = requests.get(f'{RAW_API_URL}/{filename}')
        if response.status_code == 200:
            return response.content
        return None
    except requests.exceptions.RequestException as e:
        LOGGER.error(f'Error getting data from Minio: {e}')
        return None

def send_to_translation_queue(channel, message: dict, tag):
    """
    Send data to the translation queue.

    Parameters:
        channel: The channel to use for sending the data.
        data (str): The data to send.
        tag: The tag associated with the message.

    Returns:
        None
    """
    body = json.dumps(message)

    channel.basic_publish(
        exchange='',
        routing_key=os.environ['TRANSLATION_QUEUE'],
        body=body,
        properties=pika.BasicProperties(
            delivery_mode=2,  # make message persistent
        )
    )

    LOGGER.info(f'Message #{tag} sent to translation queue')


def reject_message(ch, method):
    """
    Reject a message.

    Parameters:
        ch: The channel.
        method: The method.

    Returns:
        None
    """
    LOGGER.info(f'Rejected message #{method.delivery_tag}')
    ch.basic_reject(
        delivery_tag=method.delivery_tag,
        requeue=False,
    )

def callback(ch, method, properties, body):
    """
    Callback function for message processing.

    Parameters:
        ch: The channel.
        method: The method.
        properties: The properties.
        body: The message body.

    Returns:
        None
    """

    decoded = body.decode()
    LOGGER.info(f"Received message #{method.delivery_tag} {decoded}")
    preprocess_req = parse_json(decoded)

    if preprocess_req is None:
        reject_message(ch, method)
        return

    if not is_req_valid(preprocess_req, PREPROCESSING_JSON_SCHEMA):
        reject_message(ch, method)
        return
    
    file_id = preprocess_req["id"]

    path = preprocess_req["path"]
    extension = preprocess_req["path"].split(".")[-1]
    
    file_content = get_data(path)
    LOGGER.info(f'File length: {len(file_content)}')
    
    if extension == 'json' and not is_req_valid(parse_json(file_content), TREATED_DATA_JSON_SCHEMA):
        raise_file_error(
            file_id=file_id,
            error=FileError.WRONG_PREPROCESS_JSON_FORMAT,
        )
        ch.basic_ack(delivery_tag=method.delivery_tag) # The error is user based
        return

    data = {"file_content": file_content, "extension": extension, "id": file_id}
    
    if extension != 'json':
        result = preprocess(data)
        LOGGER.warning(result)

        if result.get("error"):
            raise_file_error(
                file_id=file_id,
                error=result["error"],
            )
            if result["error"] == FileError.UNKNOWN:
                reject_message(ch, method) # The error is not user based
            else: 
                ch.basic_ack(delivery_tag=method.delivery_tag)
            return
    else:
        parsed = parse_json(file_content)
        save_data(parsed['text'], preprocess_req["id"])


    send_to_translation_queue(
        channel=channel,
        message= { 'id': preprocess_req["id"] },
        tag=method.delivery_tag
    )

    update_status(preprocess_req["id"], FileProcessStatus.WAITING_FOR_INFERENCE)

    LOGGER.info(f'Preprocess done for msg #{method.delivery_tag}')

    ch.basic_ack(delivery_tag=method.delivery_tag)

def parse_json(body: str | bytes) -> dict | None:
    """
    Parse JSON data from a string or bytes.

    Parameters:
        body (str | bytes): The JSON data to parse.

    Returns:
        dict | None: The parsed JSON data if successful, None if parsing fails.
    """
    try:
        return json.loads(body)
    except ValueError as e:
        LOGGER.error(f'Preprocessing msg not JSON: {e}')
        return None

def is_req_valid(req: dict, schema) -> bool:
    """
    Validate a request against a JSON schema.

    Parameters:
        req (dict): The request to validate.
        schema: The JSON schema to validate against.

    Returns:
        bool: True if the request is valid according to the schema, False otherwise.
    """
    try:
        jsonschema.validate(req, schema)
        return True
    except jsonschema.ValidationError as e:
        LOGGER.error(f'Preprocessing Object Schema Validation Error {e.message}')
        return False
    
channel.basic_qos(prefetch_count=1) # Used to process one message at time on worker
channel.basic_consume(
    queue=os.environ['PREPROCESS_QUEUE'],
    on_message_callback=callback,
)

channel.start_consuming()
