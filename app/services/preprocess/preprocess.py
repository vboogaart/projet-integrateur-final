import pika
import os
import time
import jsonschema
import json
from schemas import PREPROCESSING_JSON_SCHEMA
from logger import setup_logger
from convert_file import convert_file

LOGGER = setup_logger(name=__name__)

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

def parse_json(body: str):
    try:
        return json.loads(body)
    except ValueError:
        LOGGER.error('Preproccessing msg not JSON')
        return None

def is_req_valid(req: dict):
    try:
        jsonschema.validate(req, schema=PREPROCESSING_JSON_SCHEMA)
        return True
    except jsonschema.ValidationError as e:
        LOGGER.error(f'Preproccessing Object Schema Validation Error {e.message}')
        return False

def preprocess(data: dict):
    LOGGER.info("Preprocessing data...")
    convert_file(data["file_content"], data['extension'])
    LOGGER.info("Preprocessing data done!")
    return data

def save_data(data):
    LOGGER.info("Saving data...")
    pass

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

def callback(ch, method, properties, body):
    decoded = body.decode()
    LOGGER.info(f"Received message #{method.delivery_tag} {decoded}")
    
    preprocess_req = parse_json(decoded)
    
    if preprocess_req is None:
        reject_message(ch, method)
        return

    if not is_req_valid(preprocess_req):
        reject_message(ch, method)
        return

    preprocessed = preprocess(preprocess_req['data'])

    save_data(preprocessed)

    send_to_inference_queue(
        channel=channel,
        data=preprocessed, 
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
