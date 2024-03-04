from pymongo import MongoClient
from pymongo.database import Database
import os
import jsonschema
from schemas import COMMENTS_JSON_SCHEMA
from logger  import setup_logger

LOGGER = setup_logger(__name__)

def insert_comments(request_data: dict, db: Database = None) -> dict:
    if not db:
        client = MongoClient(os.environ["DATABASE_ENDPOINT"])
        db = client[os.environ["DATABASE_NAME"]]
    
    return process_request(request_data, db)

def process_request(request_data : dict, db:Database) -> list:
    LOGGER.info('REQUEST DATA: ' + str(request_data))
    # if not validate_request(request_data): return [400, "Add comments request is not well formatted"]
    execute_request(request_data, db)
    return [201, "Comments have been added"]

def validate_request(request_data: dict) -> bool:
    try:
        jsonschema.validate(request_data, COMMENTS_JSON_SCHEMA)
        return True
    except Exception as e:
        LOGGER.error(f'Incoming request is not well formatted - {e}')
        return False
    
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
