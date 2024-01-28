from flask import Flask, request, jsonify, abort
from database_write_api.save_report import save_report_wrapper
from database_write_api.save_treated_data import save_data_wrapper
import sys

import logger

app = Flask(__name__)

logger = logger.setup_logger(name=__name__)

logger.info('Preprocessing Service Starting')

"""
Athenticates the request before processing it.

Args:
    request_data (dict): The request data containing information for saving the report.
Returns:
    bool: A boolean which corresponds to whether the the authentication suceeded or not

Example:
    >>> result = validate_request({user_hash: "AWDWAFESDCDSEGEDSVEFDE"})
    >>> print(result)
    True
"""
def authenticate(incoming_request_data: dict) -> bool:
     return True


"""
Flask route to save treated_data.

Configuration:
    route: /save_data
    supported HTTP methods: PUT
Returns:
    HTTP: A HTTP Response with the HTTP code and a descriptive message

"""
@app.route("/save_data", methods=["PUT"])
def save_data_request() -> None:
    incoming_request_data = request.json
    if not authenticate(incoming_request_data): 
        abort(401, description={"error": "Authentication failed", "message": "Authentification failed"})
     
    logger.info('Processing request to save processed data')
    result = save_data_wrapper(incoming_request_data)

    if result[0] > 300: abort(result[0], description={"error": "operation failed", "message": result[1]})
    return jsonify({"message": result[1]})

"""
Flask route to save treated_data.

Configuration:
    route: /save_data
    supported HTTP methods: PUT
Returns:
    HTTP: A HTTP Response with the HTTP code and a descriptive message

"""
@app.route("/save_report", methods=["PUT"])
def save_report_request() -> None:
    incoming_request_data = request.json
    if not authenticate(incoming_request_data): 
        abort(401, description={"error": "Authentication failed", "message": "Authentification failed"})
    
    logger.info('Processing request to save report')
    result = save_report_wrapper(incoming_request_data)

    if result[0] > 300: abort(result[0], description={"error": "operation failed", "message": result[1]})
    return jsonify({"message": result[1]})


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python script.py <port>")
        sys.exit(1)

    port = int(sys.argv[1])
    app.run(host="0.0.0.0",port=port,debug=True)