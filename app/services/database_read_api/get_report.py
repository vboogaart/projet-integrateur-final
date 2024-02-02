from pymongo import MongoClient
from pymongo.database import Database
import os
import re


"""
Process a get data request

Args:
    request_data (dict): The request data containing information for fetching the processed data.
    db (pymongo.Database) default = None: the mongoDB database on which to execute the operation 

Returns:
    list: A list containing two elements:
        - An integer representing the HTTP status code.
        - A list of MongoDB document in JSON format.

Example:
    >>> result = process_request({id: 1, "labels": "lung_cancer:True,liver_cancer:False"})
    >>> print(result)
    [200, [list of MongoDB documents in JSON]]
"""
def get_report_wrapper(request_data: dict, db: Database = None) -> dict:
    if not db:
        client = MongoClient(os.environ["DATABASE_ENDPOINT"])
        db = client[os.environ["DATABASE_NAME"]]
    
    return process_request(request_data, db)

"""
Process a get data request.

Args:
    request_data (dict): The request data containing information for fetching the report.

Returns:
    list: A list containing two elements:
        - An integer representing the HTTP status code.
        - A list of MongoDB document in JSON format.

Example:
    >>> result = process_request({id: 1, "labels": "lung_cancer:True,liver_cancer:False"})
    >>> print(result)
    [200, [list of MongoDB documents in JSON]]
"""
def process_request(request_data : dict, db:Database) -> list:
    if not validate_request(request_data): return [400, "get data request params are not well formatted"]
    data = execute_request(request_data, db)
    return [200, data]

"""
Validate an fetch request.

Args:
    request_data (dict): The request data containing information for fetching the reports.
Returns:
    bool: A boolean which corresponds to whether the data format is valid or not

Example:
    >>> result = validate_request({id: 1, "labels": "lung_cancer:True,liver_cancer:False"})
    >>> print(result)
    True
"""
def validate_request(request_data: dict) -> bool:
    return True

"""
Executes the fetch data operation

Args:
    request_data (dict): The request data containing information for saving the report.
    db (Pymongo.Database): the database on which to execute the request
Returns:
    list: the list of documents corresponding to the search query

"""
def execute_request(request_data: dict, db: Database) -> list:
    query = build_query(request_data)
    return db["reports"].find(query, {"_id": 0})



"""
Builds a dynamic query based on search parameters.

Args:
    request_data (dict): The request arguments.
Returns:
    dict: A formatted query in form of a dictionary

Example:
    >>> result = build_query({id: 1, "prediction_factors": "lung_cancer:True,liver_cancer:False"})
    >>> print(result)
    {"$and": [{id: 1}, {prediction_factors.lung_cancer: true}, {prediction_factors.liver_cancer: false}]}
"""
def build_query(request_data : dict) -> dict:
    operator = "$and"
    if request_data.get("or"): operator = "$or"
    query = {operator: []}
    if request_data.get("id"): query[operator].append({"id": request_data.get("id") })
    if request_data.get("prediction_factors"):
        for factor in request_data.get("prediction_factors").split(","):
            key, value = factor.split(":")
            query[operator].append({f"prediction_factors.{key}": {"$gt": float(value)}})
    
    if request_data.get("has_factor"): query[operator].append({f"prediction_factors.{request_data.get('has_factor')}": {"$exists": True}})
    if request_data.get("probability"): query[operator].append({"prediction": {"$gt": float(request_data.get("probability"))}})
    if request_data.get("has_feedback"): query[operator].append({"has_feedback": request_data.get("has_feedback").lower() == 'true'})
    if not len(query[operator]): return {}
    return query