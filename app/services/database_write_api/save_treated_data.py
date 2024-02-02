from pymongo import MongoClient
from pymongo.database import Database
import os
import uuid



"""
Process a save report request.

Args:
    request_data (dict): The request data containing information for saving the processed data.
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
def save_data_wrapper(request_data: dict, db: Database = None) -> dict:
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
def process_request(request_data : dict, db: Database) -> list:
    if not validate_request(request_data): return [400, "Save data request is not well formatted"]
    execute_request(request_data, db)
    return [201, "data has been saved"]

"""
Validate an incoming report to save.

Args:
    request_data (dict): The request data containing information for saving the report.
Returns:
    bool: A boolean which corresponds to whether the data format is valid or not

Example:
    >>> result = validate_request({text: 'text sample....' "labels": {"smoking": True, "auto-immune-diseade": True}})
    >>> print(result)
    True
"""
def validate_request(request_data: dict) -> bool:
    if not request_data.get("labels"): return False
    if not request_data.get("text"): return False
    if request_data.get("id") and not isinstance(request_data["id"], str): return False
    if not isinstance(request_data['labels'], dict): return False
    if not isinstance(request_data['text'], str): return False
    return True

"""
Executes the report saving operation.

Args:
    request_data (dict): The request data containing information for saving the report.

"""
def execute_request(request_data: dict, db: Database) -> None:
    if not request_data.get("id"): request_data["id"] = str(uuid.uuid4())
    db["treated_data"].insert_one(request_data)