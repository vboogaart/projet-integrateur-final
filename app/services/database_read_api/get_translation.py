from pymongo import MongoClient
from pymongo.database import Database
import os
import re

def get_translation_wrapper(request_data: dict, db: Database = None) -> dict:
    """
    Process a get data request

    Args:
        request_data (dict): The request data containing information for fetching the processed data.
        db (pymongo.Database) default = None: The MongoDB database on which to execute the operation.

    Returns:
        list: A list containing two elements:
            - An integer representing the HTTP status code.
            - A list of MongoDB document in JSON format.

    """
    if not db:
        client = MongoClient(os.environ["DATABASE_ENDPOINT"])
        db = client[os.environ["DATABASE_NAME"]]

    return process_request(request_data, db)

def process_request(request_data: dict, db: Database) -> list:
    """
    Process a get data request.

    Args:
        request_data (dict): The request data containing information for fetching the.

    Returns:
        list: A list containing two elements:
            - An integer representing the HTTP status code.
            - A list of MongoDB document in JSON format.

    """
    data = execute_request(request_data, db)
    if not data:
        return [404, data]
    return [200, data]

def execute_request(request_data: dict, db: Database) -> list:
    """
    Executes the fetch data operation

    Args:
        request_data (dict): The request data containing information for saving the report.
        db (Pymongo.Database): the database on which to execute the request
    Returns:
        list: the list of documents corresponding to the search query

    """
    query = build_query(request_data)
    return db["translations"].find(query, {"_id": 0})

def build_query(request_data: dict) -> dict:
    """
    Builds a dynamic query based on search parameters.

    Args:
        request_data (dict): The request arguments.
    Returns:
        dict: A formatted query in form of a dictionary

    """
    operator = "$and"
    if request_data.get("or"):
        operator = "$or"
    query = {operator: []}
    if request_data.get("id"):
        query[operator].append({"id": request_data.get("id")})
    if request_data.get("text"):
        query[operator].append({"text": {"$regex": re.compile(request_data.get("text"), re.IGNORECASE)}})
    if not len(query[operator]):
        return {}
    return query
