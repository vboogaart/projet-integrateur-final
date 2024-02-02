import logging
import logging.handlers

LOGGER_FORMAT = '%(asctime)s - %(levelname)s - %(message)s'

def setup_logger(name: str, level=logging.DEBUG):
    logger = logging.getLogger(name)
    logger.propagate = False
    logger.setLevel(level)

    stream_handler = logging.StreamHandler()
    formatter = logging.Formatter(LOGGER_FORMAT)
    stream_handler.setFormatter(formatter)

    logger.addHandler(stream_handler)

    return logger
