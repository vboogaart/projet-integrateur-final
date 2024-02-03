from threading import Timer, Lock
from logger import setup_logger

LOGGER = setup_logger(name=__name__)

class MessageBatcher:
    batch = []
    timeout: Timer = None
    batch_lock = Lock()

    def __init__(self, channel, connection, on_batch_callback, batch_size, batch_timeout=1000) -> None:
        self.channel = channel
        self.connection = connection
        self.on_batch_callback = on_batch_callback
        self.batch_size = batch_size
        self.batch_timeout = batch_timeout

    def add(self, message: dict, delivery_tag):
        self.batch_lock.acquire()
        
        if self.timeout is not None:
            self.timeout.cancel()

        if len(self.batch) == self.batch_size - 1:
            self._add_to_batch(message, delivery_tag)

            self.batch_lock.release()

            self.finish_batch(self.batch, delivery_tag)
            return

        if len(self.batch) == self.batch_size:
            raise RuntimeError("Can't add message to batch: batch already full")

        self._add_to_batch(message, delivery_tag)
        
        self.batch_lock.release()
        
        self.timeout = Timer(self.batch_timeout/1000, lambda: self.finish_batch(self.batch, delivery_tag))
        self.timeout.start()
    
    def _add_to_batch(self, message: dict, delivery_tag):
        LOGGER.debug(f'Add message #{delivery_tag} to batch')
        self.batch.append(message)
    
    def _reset_batch(self):
        self.batch = []
        self.timeout = None

    def finish_batch(self, batch, last_message):
        self.batch_lock.acquire()
        
        if len(self.batch) == 0:
            return
        
        LOGGER.info(f'Starting batch with last tag: {last_message}')
        
        self.on_batch_callback(batch)
        
        LOGGER.info(f'Finished batch with last tag: {last_message}')
        
        self.connection.add_callback_threadsafe(
            lambda: self.channel.basic_ack(last_message, multiple=True)
        )

        self._reset_batch()
        
        self.batch_lock.release()
