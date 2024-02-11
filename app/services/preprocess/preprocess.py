import pika
import os
import time
import jsonschema
import json
from schemas import PREPROCESSING_JSON_SCHEMA, TREATED_DATA_JSON_SCHEMA
from logger import setup_logger
import requests

LOGGER = setup_logger(name=__name__)
WRITE_API_URL = f'http://{os.environ["WRITE_API_HOST"]}/save_data'
RAW_API_URL = f'http://{os.environ["RAW_STORAGE_HOST"]}/raw'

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

channel.queue_declare(queue=os.environ['PREPROCESS_QUEUE'], durable=True)

LOGGER.info('Waiting for messages.')

def parse_json(body: str | bytes):
    try:
        return json.loads(body)
    except ValueError as e:
        LOGGER.error(f'Preproccessing msg not JSON: {e}')
        return None

def is_req_valid(req: dict, schema):
    try:
        jsonschema.validate(req, schema)
        return True
    except jsonschema.ValidationError as e:
        LOGGER.error(f'Preproccessing Object Schema Validation Error {e.message}')
        return False

def preprocess(data: bytes):
    LOGGER.info("Preprocessing data...")
    #TODO: Apply preprocessing to file
    time.sleep(0.6)
    LOGGER.info("Preprocessing data done!")
    return data

def get_data(filename: str):
    try:
        response = requests.get(f'{RAW_API_URL}/{filename}')
        if response.status_code == 200:
            return response.content
        return None
    except requests.exceptions.RequestException as e:
        LOGGER.error(f'Error getting data from Minio: {e}')
        return None

def save_data(data: dict):
    try:
        LOGGER.info("Saving data...")
        response = requests.put(WRITE_API_URL, json=data)
        LOGGER.info(f'Save preprocessed data done!')
    except requests.exceptions.RequestException as e:
        LOGGER.error(f'Error savind data: {e}')

def send_to_inference_queue(channel, data: str, tag):
    body = json.dumps({
        'data': data
    })

    channel.basic_publish(
        exchange='',
        routing_key=os.environ['INFERENCE_QUEUE'],
        body=body,
        properties=pika.BasicProperties(
            delivery_mode=2, # make message persistent
        )
    )

    LOGGER.info(f'Message #{tag} sent to inference queue')

def reject_message(ch, method):
    LOGGER.info(f'Rejected message #{method.delivery_tag}')
    ch.basic_reject(
        delivery_tag=method.delivery_tag,
        requeue=False,
    )

def get_preprocessed_content(file: json):
    preprocessed = parse_json(file)
    if preprocessed is None:
        return None
    return preprocessed if is_req_valid(file, TREATED_DATA_JSON_SCHEMA) else None

def callback(ch, method, properties, body):
    decoded = body.decode()
    LOGGER.info(f"Received message #{method.delivery_tag} {decoded}")
    preprocess_req = parse_json(decoded)
    
    if preprocess_req is None:
        reject_message(ch, method)
        return
    
    if not is_req_valid(preprocess_req, PREPROCESSING_JSON_SCHEMA):
        reject_message(ch, method)
        return
    
    filename = preprocess_req['data']
    file = get_data(filename)
    LOGGER.info(f'File length: {len(file)}')

    is_preprocessed = False
    if ".json" in filename:
        preprocessed = get_preprocessed_content(file)
        if preprocessed:
            is_preprocessed = True
        
    if not is_preprocessed:
        preprocessed = preprocess(file)
    
    if preprocessed is None:
        reject_message(ch, method)
        return
    
    save_data(preprocessed)

    send_to_inference_queue(
        channel=channel,
        data=filename, 
        tag=method.delivery_tag
    )
    
    LOGGER.info(f'Preprocess done for msg #{method.delivery_tag}')
    
    ch.basic_ack(delivery_tag=method.delivery_tag)

channel.basic_qos(prefetch_count=1) # Used to process one message at time on worker
channel.basic_consume(
    queue=os.environ['PREPROCESS_QUEUE'],
    on_message_callback=callback,
)

channel.start_consuming()
