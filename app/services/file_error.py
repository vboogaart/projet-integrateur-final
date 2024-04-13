from enum import Enum
import requests
import os
from logger import setup_logger

LOGGER = setup_logger(name=__name__)

WRITE_API_URL = f'http://{os.environ["WRITE_API_URL"]}'

class FileError(Enum):
    LANGUAGE_NOT_SUPPORTED = 'LANGUAGE_NOT_SUPPORTED'
    WRONG_PREPROCESS_JSON_FORMAT = 'WRONG_PREPROCESS_JSON_FORMAT'
    WRONG_PREPROCESS_FILE_TYPE = 'WRONG_PREPROCESS_FILE_TYPE'
    EMPTY_FILE = "EMPTY_FILE"
    BIG_FILE = "BIG_FILE"
    UNKNOWN = 'UNKNOWN'

def raise_file_error(file_id: str, error: FileError):
    """
    Raises a file error and saves the metadata to the write API.

    Args:
        file_id (str): The ID of the file.
        error (FileError): The type of file error.

    Returns:
        requests.Response or None: The response from the write API if successful, None otherwise.
    """
    try:
        return requests.post(f'{WRITE_API_URL}/save_metadata',
                             json={"status": error.value,
                                   "id": file_id,
                                   "completion": 0})
    except requests.exceptions.RequestException as e:
        LOGGER.error(f'Error writing file error: {e}')
        return None
