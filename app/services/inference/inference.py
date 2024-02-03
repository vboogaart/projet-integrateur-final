import pika
import os
import time
import jsonschema
import json
from schemas import INFERENCE_JSON_SCHEMA
from logger import setup_logger
from message_batcher import MessageBatcher

BATCH_SIZE = 8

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
    try:
        return json.loads(body)
    except ValueError:
        LOGGER.error('Inference msg not JSON')
        return None

def is_req_valid(req: dict):
    try:
        jsonschema.validate(req, schema=INFERENCE_JSON_SCHEMA)
        return True
    except jsonschema.ValidationError as e:
        LOGGER.error(f'Inference Object Schema Validation Error {e.message}')
        return False

def reject_message(ch, method):
    LOGGER.info(f'Rejected message #{method.delivery_tag}')
    ch.basic_reject(
        delivery_tag=method.delivery_tag,
        requeue=False,
    )

def batch_callback(batch: list[dict]):
    LOGGER.info('Batch Ready to be processed')
    LOGGER.info(f'Batch length {len(batch)}')
    time.sleep(3)
    LOGGER.info('Batch done!')

def handle_message(ch, method, properties, body, batcher: MessageBatcher):
    decoded = body.decode()
    LOGGER.info(f"Received message #{method.delivery_tag} {decoded}")
    
    inference_req = parse_json(decoded)
    
    if inference_req is None:
        reject_message(ch, method)
        return

    if not is_req_valid(inference_req):
        reject_message(ch, method)
        return

    batcher.add(inference_req, method.delivery_tag)

batcher = MessageBatcher(
    connection=connection,
    channel=channel,
    on_batch_callback=batch_callback,
    batch_size=BATCH_SIZE,
)

channel.basic_qos(prefetch_count=BATCH_SIZE)
channel.basic_consume(
    queue=os.environ['INFERENCE_QUEUE'],
    on_message_callback=lambda ch, method, properties, body: handle_message(ch, method, properties, body, batcher),
)

channel.start_consuming()
