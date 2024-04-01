QUEUE_ARGS = {
    'x-queue-type': 'quorum',
    'x-delivery-limit': 3,
    'x-dead-letter-exchange': 'dead-letter',
    'x-dead-letter-routing-key': 'dlx_key',
}

def declare_dlx(channel):
    channel.exchange_declare(QUEUE_ARGS['x-dead-letter-exchange'], 'direct')
