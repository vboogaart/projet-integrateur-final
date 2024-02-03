import uuid
from pymongo import MongoClient
from pymongo.database import Database
import jsonschema
from schemas import REPORT_JSON_SCHEMA
import os
from logger  import setup_logger

logger = setup_logger(__name__)

"""
Process a save report request.

Args:
    request_data (dict): The request data containing information for saving the report.
    db (pymongo.Database) default = None: the mongoDB database on which to execute the operation 

Returns:
    list: A list containing two elements:
        - An integer representing the HTTP status code.
        - A string providing additional information about the result.

Example:
    >>> result = api_wrapper({"prediction": 80.5, "prediction_factors": {"smoking": 55.3, "auto-immune-diseade": 45.3}})
    >>> print(result)
    [201, "Report has been saved"]
"""
def save_report_wrapper(request_data: dict, db: Database = None) -> dict:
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
    >>> result = process_request({"prediction": 80.5, "prediction_factors": {"smoking": 55.3, "auto-immune-diseade": 45.3}})
    >>> print(result)
    [201, "Report has been saved"]
"""
def process_request(request_data : dict, db:Database) -> list:
    if not validate_request(request_data): return [400, "Save report request is not well formatted"]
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
        jsonschema.validate(request_data, schema=REPORT_JSON_SCHEMA)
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
    if not request_data.get("id"): request_data["id"] = str(uuid.uuid4())
    if not request_data.get("has_feedback"):
        if request_data.get("feedback"): request_data["has_feedback"] = True  
        else: request_data["has_feedback"] = False
    if not request_data.get("feedback"): request_data["feedback"] = ""
    db["reports"].insert_one(request_data)