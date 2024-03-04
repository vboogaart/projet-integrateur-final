from pymongo import MongoClient
from pymongo.database import Database
import os
import jsonschema
from schemas import COMMENTS_JSON_SCHEMA
from logger  import setup_logger

LOGGER = setup_logger(__name__)

"""
Inserts comments into a report.

Args:
    request_data (dict): The request data containing comments.
    db (pymongo.Database) default = None: the mongoDB database on which to execute the operation 

Returns:
    dict: A response indicating the status and result of the operation.
"""
def insert_comments(request_data: dict, db: Database = None) -> dict:
    if not db:
        client = MongoClient(os.environ["DATABASE_ENDPOINT"])
        db = client[os.environ["DATABASE_NAME"]]
    
    return process_request(request_data, db)

"""
Processes the request data and executes the comments insertion.

Args:
    request_data (dict): The request data containing comments.
    db (Database): The MongoDB database instance.

Returns:
    list: A response list containing status code and result message.
"""
def process_request(request_data : dict, db:Database) -> list:
    LOGGER.info('REQUEST DATA: ' + str(request_data))
    if not validate_request(request_data): return [400, "Add comments request is not well formatted"]
    execute_request(request_data, db)
    return [201, "Comments have been added"]

"""
Validates the format of the incoming request data.

Args:
    request_data (dict): The request data containing comments.

Returns:
    bool: True if the request data is well-formatted, False otherwise.
"""
def validate_request(request_data: dict) -> bool:
    try:
        jsonschema.validate(request_data, COMMENTS_JSON_SCHEMA)
        return True
    except Exception as e:
        LOGGER.error(f'Incoming request is not well formatted - {e}')
        return False

"""
Executes the MongoDB update operation to add comments to a report.

Args:
    request_data (dict): The request data containing comments.
    db (Database): The MongoDB database instance.
"""
def execute_request(request_data: dict, db: Database) -> None:
    collection = db['reports']
    collection.find_one_and_update(
        {"id": request_data["id"]},
        {
            "$set": {"has_feedback": True},
            "$push": {"feedback": {"$each": request_data["comments"]}}
        },
        upsert=True
    )
    LOGGER.info(f'Comments have been added to report {request_data["id"]}')
