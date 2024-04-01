from pymongo import MongoClient
from pymongo.database import Database
import jsonschema
from schemas import TRANSLATION_JSON_SCHEMA
import os
from logger import setup_logger

logger = setup_logger(__name__)

"""
Process a save report request.

Args:
    request_data (dict): The request data containing information for saving the report.
    db (pymongo.Database) default = None: The MongoDB database on which to execute the operation.

Returns:
    list: A list containing two elements:
        - An integer representing the HTTP status code.
        - A string providing additional information about the result.

Example:
    >>> result = api_wrapper({"prediction": 80.5, "prediction_factors": {"smoking": 55.3, "auto-immune-diseade": 45.3}})
    >>> print(result)
    [201, "Report has been saved"]
"""
def save_translation_wrapper(request_data: dict, db: Database = None) -> dict:
    if not db:
        client = MongoClient(os.environ["DATABASE_ENDPOINT"])
        db = client[os.environ["DATABASE_NAME"]]

    return process_request(request_data, db)


"""
Process a save report request.

Args:
    request_data (dict): The request data containing information for saving the report.

Returns:
    list: A list containing two elements:
        - An integer representing the HTTP status code.
        - A string providing additional information about the result.

Example:
    >>> result = process_request({  "prediction": 80.5,
                                    "prediction_factors": {
                                        "smoking":              55.3,
                                        "auto-immune-diseade":  45.3}})
    >>> print(result)
    [201, "Report has been saved"]
"""
def process_request(request_data: dict, db: Database) -> list:
    if not validate_request(request_data):
        return [400, "Save report request is not well formatted"]
    execute_request(request_data, db)
    return [201, "Report has been saved"]


"""
Validate an incoming report to save.

Args:
    request_data (dict): The request data containing information for saving the report.

Returns:
    bool: A boolean which corresponds to whether the report format is valid or not

Example:
    >>> result = validate_request({"prediction_factors": {"smoking": 55.3, "auto-immune-diseade": 45.3}})
    >>> print(result)
    False
"""
def validate_request(request_data: dict) -> bool:
    try:
        jsonschema.validate(request_data, schema=TRANSLATION_JSON_SCHEMA)
        return True
    except Exception as e:
        logger.error(e)
        return False


"""
Executes the report saving operation.

Args:
    request_data (dict): The request data containing information for saving the report.

"""
def execute_request(request_data: dict, db: Database) -> None:
    db["translations"].insert_one(request_data)
