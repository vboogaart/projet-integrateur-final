QUEUE_ARGS = {
    'x-queue-type': 'quorum',
    'x-delivery-limit': 3,
    'x-dead-letter-exchange': 'dead-letter',
    'x-dead-letter-routing-key': 'dlx_key',
}

def declare_dlx(channel):
    """
    Declare a dead-letter exchange on the given channel.

    Args:
        channel: The channel to declare the dead-letter exchange on.

    Returns:
        None
    """
    channel.exchange_declare(QUEUE_ARGS['x-dead-letter-exchange'], 'direct')
