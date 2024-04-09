import pika
import os
from json_utils import parse_json
from logger import setup_logger
from queue_utils import QUEUE_ARGS, declare_dlx
from file_error import FileError, raise_file_error

DEAD_LETTER_QUEUE = os.environ['DEAD_LETTER_QUEUE']
LOGGER = setup_logger(name=__name__)

LOGGER.info('Dead letter Service Starting')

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
channel.queue_declare(queue=DEAD_LETTER_QUEUE)
channel.queue_bind(
    DEAD_LETTER_QUEUE,
    QUEUE_ARGS['x-dead-letter-exchange'],
    QUEUE_ARGS['x-dead-letter-routing-key'],
)

LOGGER.info('Waiting for messages.')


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
    LOGGER.debug(f"Received message #{method.delivery_tag} {decoded}")

    req = parse_json(decoded)

    if req is not None and 'id' in req:
        raise_file_error(req["id"], FileError.UNKNOWN)

    ch.basic_ack(delivery_tag=method.delivery_tag)


channel.basic_consume(
    queue=DEAD_LETTER_QUEUE,
    on_message_callback=lambda ch, method, properties, body: handle_message(ch, method, properties, body),
)

channel.start_consuming()
