from pymongo import MongoClient
from pymongo.database import Database
import os
from logger import setup_logger

LOGGER = setup_logger(__name__)

def delete_file_metadata_wrapper(request_data: dict, db: Database = None) -> dict:
    """
    Wrapper function to delete file metadata from the database.

    Args:
        request_data (dict): A dictionary containing information about the file to be deleted.
        db (Database, optional):    A MongoDB database object.
                                    If not provided, a new connection will be established using environment variables.

    Returns:
        dict: A dictionary indicating the status of the operation.
    """
    if not db:
        client = MongoClient(os.environ["DATABASE_ENDPOINT"])
        db = client[os.environ["DATABASE_NAME"]]

    return process_request(request_data, db)

def process_request(request_data: dict, db: Database) -> list:
    """
    Process the request to delete file metadata.

    Args:
        request_data (dict): A dictionary containing information about the file to be deleted.
        db (Database): The MongoDB database instance.

    Returns:
        list: A list containing status code and message indicating the result of the operation.
    """
    LOGGER.info('Processing request to delete file')
    execute_request(request_data, db)
    return [200, "File Data has been deleted"]

def execute_request(request_data: dict, db: Database) -> None:
    """
    Execute the request to delete file metadata.

    Args:
        request_data (dict): A dictionary containing information about the file to be deleted.
        db (Database): The MongoDB database instance.

    Returns:
        None
    """
    db["file_metadata"].delete_one({"id": request_data["id"]})
    db["treated_data"].delete_one({"id": request_data["id"]})
    db["reports"].delete_one({"id": request_data["id"]})
    db["translations"].delete_one({"id": request_data["id"]})

    LOGGER.info(f'File Data with id {request_data["id"]} has been deleted')
