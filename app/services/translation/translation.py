import pika
import os
import jsonschema
import json
from schemas import TRANSLATION_REQ_JSON_SCHEMA
from logger import setup_logger
from file_error import FileError, raise_file_error
from languages import UnsupportedLanguage
import requests
from translation_handler import TranslationHandler

WRITE_API_URL = f'http://{os.environ["WRITE_API_URL"]}'
READ_API_URL = f'http://{os.environ["READ_API_URL"]}/get_data'

TRANSLATION_BATCH_SIZE = int(os.environ['TRANSLATION_BATCH_SIZE'])

LOGGER = setup_logger(name=__name__)

LOGGER.info('Translation Service Starting')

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

channel.queue_declare(queue=os.environ['TRANSLATION_QUEUE'], durable=True)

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
        LOGGER.error('Translation msg not JSON')
        return None

def is_req_valid(req: dict):
    """
    Validates an translation request against a JSON schema.

    Args:
        req (dict): The translation request to be validated.

    Returns:
        bool: True if the request is valid, False otherwise.
    """
    try:
        jsonschema.validate(req, schema=TRANSLATION_REQ_JSON_SCHEMA)
        return True
    except jsonschema.ValidationError as e:
        LOGGER.error(f'Translation Object Schema Validation Error {e.message}')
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

def translate(item: dict, translation_handler: TranslationHandler):
    """
    Processes a translation request.

    Args:
        item (dict): The translation request to be processed.
        translation_handler (TranslationHandler): The translation handler object.
    """

    LOGGER.info('Item Ready to be translated')
    
    text = get_text(item['id'])

    try:
        translation, chunk_language_scores = translation_handler.translate(text)
    except UnsupportedLanguage:
        return FileError.LANGUAGE_NOT_SUPPORTED

    LOGGER.debug(f'Chunk Language Scores: {chunk_language_scores}')
    LOGGER.debug(f'Translation: {translation}')

    save_translation(item['id'], translation, chunk_language_scores)
    
    return None

def save_translation(doc_id: str, translation: str, chunk_language_scores: list[dict]):
    """
    Saves the predictions to the write API.

    Args:
        doc_id (str): The ID of the document.
        text (str): The original text.
        translation (str): The translated text.
        chunk_language_scores (list[dict]): The list of chunk language scores.
    """
    requests.put(
        f'{WRITE_API_URL}/save_translation',
        json={
            'id': doc_id,
            'translation': translation,
            'chunk_language_scores': chunk_language_scores,
        },
    )

def send_to_inference_queue(channel, message: dict, tag):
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
        routing_key=os.environ['INFERENCE_QUEUE'],
        body=body,
        properties=pika.BasicProperties(
            delivery_mode=2,  # make message persistent
        )
    )

    LOGGER.info(f'Message #{tag} sent to inference queue')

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
    
def handle_message(ch, method, properties, body, translation_handler: TranslationHandler):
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
    
    translation_req = parse_json(decoded)
    
    if translation_req is None:
        reject_message(ch, method)
        return
    
    if not is_req_valid(translation_req):
        reject_message(ch, method)
        return
    
    _update_file_status(translation_req["id"], "In Translation")

    error = translate(translation_req, translation_handler)
    if error:
        raise_file_error(
            file_id=translation_req['id'],
            error=error,
        )
        ch.basic_ack(delivery_tag=method.delivery_tag) # ack user error
        return

    LOGGER.info(f'Translation done for doc: {translation_req["id"]}')

    send_to_inference_queue(
        channel=channel,
        message={ 'id': translation_req['id'] },
        tag=method.delivery_tag
    )

    ch.basic_ack(delivery_tag=method.delivery_tag)

translation_handler = TranslationHandler(
    batch_size=TRANSLATION_BATCH_SIZE
)

channel.basic_qos(prefetch_count=1)
channel.basic_consume(
    queue=os.environ['TRANSLATION_QUEUE'],
    on_message_callback=lambda ch, method, properties, body: handle_message(ch, method, properties, body, translation_handler),
)

channel.start_consuming()
