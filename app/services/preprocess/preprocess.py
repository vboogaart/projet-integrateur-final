import pika
import os
import time
import jsonschema
import json
from services.schemas import PREPROCESSING_JSON_SCHEMA
import services.logger as logger

logger = logger.setup_logger(name=__name__)

logger.info('Preprocessing Service Starting')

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

logger.info('Waiting for messages.')

def parse_json(body: str):
    try:
        return json.loads(body)
    except ValueError:
        logger.error('Preproccessing msg not JSON')
        return None

def is_req_valid(req: dict):
    try:
        jsonschema.validate(req, schema=PREPROCESSING_JSON_SCHEMA)
        return True
    except jsonschema.ValidationError as e:
        logger.error(f'Preproccessing Object Schema Validation Error {e.message}')
        return False

def preprocess(data: str):
    logger.info("Preprocessing data...")
    time.sleep(1)
    logger.info("Preprocessing data done!")
    return data

def save_data(data):
    logger.info("Saving data...")
    pass

def reject_message(ch, method):
    logger.info(f'Rejected message #{method.delivery_tag}')
    ch.basic_reject(
        delivery_tag=method.delivery_tag,
        requeue=False,
    )

def callback(ch, method, properties, body):
    decoded = body.decode()
    logger.info(f"Received message #{method.delivery_tag} {decoded}")
    
    preprocess_req = parse_json(decoded)
    
    if preprocess_req is None:
        reject_message(ch, method)
        return

    if not is_req_valid(preprocess_req):
        reject_message(ch, method)
        return

    preprocessed = preprocess(preprocess_req['data'])
    save_data(preprocessed)
    
    logger.info(f'Preprocess done for msg #{method.delivery_tag}')
    
    ch.basic_ack(delivery_tag=method.delivery_tag)

channel.basic_qos(prefetch_count=1) # Used to process one message at time on worker
channel.basic_consume(
    queue=os.environ['PREPROCESS_QUEUE'],
    on_message_callback=callback,
)

channel.start_consuming()
