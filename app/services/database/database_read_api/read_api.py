from flask import Flask, request, jsonify, abort
from database_write_api.save_report import save_report_wrapper
from database_read_api.get_data import get_data_wrapper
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
Flask route to fetch treated_data.

Configuration:
    route: /get_data
    supported HTTP methods: GET
Returns:
    HTTP: A HTTP Response with the HTTP code and a descriptive message

"""
@app.route("/get_data", methods=["GET"])
def save_data_request() -> None:
    incoming_request_data = request.args
    if not authenticate(incoming_request_data): 
        abort(401, description={"error": "Authentication failed", "message": "Authentification failed"})
     
    logger.info('Processing request to save processed data')
    result = get_data_wrapper(incoming_request_data)

    if result[0] > 300: abort(result[0], description={"error": "operation failed", "message": result[1]})
    return jsonify({"message": result[1]})

"""
Flask route to fetch treated_data.

Configuration:
    route: /get_report
    supported HTTP methods: GET
Returns:
    HTTP: A HTTP Response with the HTTP code and a descriptive message

"""
@app.route("/get_report", methods=["GET"])
def save_report_request() -> None:
    incoming_request_data = request.args
    if not authenticate(incoming_request_data): 
        abort(401, description={"error": "Authentication failed", "message": "Authentification failed"})
    
    logger.info('Processing request to save report')
    result = save_report_wrapper(incoming_request_data)

    if result[0] > 300: abort(result[0], description={"error": "operation failed", "message": result[1]})
    return jsonify({"message": result[1]})

"""
Flask route for authentification.

Configuration:
    route: /authenticate
    supported HTTP methods: GET
Returns:
    HTTP: A HTTP Response with the HTTP code and a descriptive message

"""
@app.route("/authenticate", methods=["GET"])
def authentification_request() -> None:
    incoming_request_data = request.args
    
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