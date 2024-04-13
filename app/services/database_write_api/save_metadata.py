from pymongo import MongoClient
from pymongo.database import Database
import os
import uuid
import jsonschema
from schemas import FILE_METADATA_JSON_SCHEMA
from logger import setup_logger

LOGGER = setup_logger(__name__)

def save_metadata(request_data: dict, db: Database = None) -> dict:
    """
    Process a save report request.

    Args:
        request_data (dict): The request data containing information for saving the processed data.
        db (pymongo.Database) default = None: The MongoDB database on which to execute the operation.

    Returns:
        list: A list containing two elements:
            - An integer representing the HTTP status code.
            - A string providing additional information about the result.

    """
    if not db:
        client = MongoClient(os.environ["DATABASE_ENDPOINT"])
        db = client[os.environ["DATABASE_NAME"]]

    return process_request(request_data, db)

def process_request(request_data: dict, db: Database) -> list:
    """
    Process a save report request.

    Args:
        request_data (dict): The request data containing information for saving the report.

    Returns:
        list: A list containing two elements:
            - An integer representing the HTTP status code.
            - A string providing additional information about the result.

    """
    if not validate_request(request_data):
        return [400, "Save data request is not well formatted"]
    execute_request(request_data, db)
    return [201, "data has been saved"]

def validate_request(request_data: dict) -> bool:
    """
    Validate an incoming report to save.

    Args:
        request_data (dict): The request data containing information for saving the report.
    Returns:
        bool: A boolean which corresponds to whether the data format is valid or not

    """
    try:
        jsonschema.validate(request_data, schema=FILE_METADATA_JSON_SCHEMA)
        return True
    except Exception as e:
        LOGGER.error(e)
        return False

def execute_request(request_data: dict, db: Database) -> None:
    """
    Executes the report saving operation.

    Args:
        request_data (dict): The request data containing information for saving the report.

    """
    if not request_data.get("id"):
        request_data["id"] = str(uuid.uuid4())
    db["file_metadata"].update_one({"id": request_data.get("id")}, {"$set": request_data}, upsert=True)
