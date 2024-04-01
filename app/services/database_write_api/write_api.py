import os
from flask import Flask, request, jsonify, abort, Response
from save_report import save_report_wrapper
from save_treated_data import save_data_wrapper
from save_metadata import save_metadata
from save_translation import save_translation_wrapper
from add_comments import insert_comments
from delete_file_metadata import delete_file_metadata_wrapper
from logger import setup_logger
app = Flask(__name__)
logger = setup_logger(name=__name__)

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
def save_data_request() -> Response:
    incoming_request_data = request.json
    if not authenticate(incoming_request_data):
        abort(401, description={"error": "Authentication failed", "message": "Authentification failed"})

    logger.info('Processing request to save processed data')
    result = save_data_wrapper(incoming_request_data)

    if result[0] > 300:
        abort(result[0], description={"error": "operation failed", "message": result[1]})
    return jsonify(result[1])


"""
Flask route to save treated_data.

Configuration:
    route: /save_data
    supported HTTP methods: PUT
Returns:
    HTTP: A HTTP Response with the HTTP code and a descriptive message

"""
@app.route("/save_translation", methods=["PUT"])
def save_translation() -> Response:
    incoming_request_data = request.json
    if not authenticate(incoming_request_data):
        abort(401, description={"error": "Authentication failed", "message": "Authentification failed"})

    logger.info('Processing request to save translation')
    result = save_translation_wrapper(incoming_request_data)

    if result[0] > 300:
        abort(result[0], description={"error": "operation failed", "message": result[1]})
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
def save_report_request() -> Response:
    incoming_request_data = request.json
    if not authenticate(incoming_request_data):
        abort(401, description={"error": "Authentication failed", "message": "Authentification failed"})

    logger.info('Processing request to save report')
    result = save_report_wrapper(incoming_request_data)

    if result[0] > 300:
        abort(result[0], description={"error": "operation failed", "message": result[1]})
    return jsonify({"message": result[1]})


"""
Flask route to save metadata.
Configuration:
    route: /save_metadata
    supported HTTP methods: POST
Returns:
    HTTP: A HTTP Response with the HTTP code and a descriptive message
"""
@app.route("/save_metadata", methods=["POST"])
def save_file_metadata() -> Response:
    body = request.json
    logger.info('Processing request to save metadata')
    [status, result] = save_metadata(body)

    if status > 300:
        abort(status, description={"error": "operation failed", "message": result})
    return jsonify({"message": result})


"""
Flask route to add comments to a report.
Configuration:
    route: /add_comments
    supported HTTP methods: POST
Returns:
    HTTP: A HTTP Response with the HTTP code and a descriptive message
"""
@app.route("/add_comments", methods=["POST"])
def add_comments() -> Response:
    body = request.json
    logger.info('Processing request to add comments to report')
    [status, result] = insert_comments(body)

    if status > 300:
        abort(status, description={"error": "operation failed", "message": result})
    return jsonify({"message": result})


"""
Flask route to delete file metadata.
Configuration:
    route: /delete_file_metadata
    supported HTTP methods: DELETE
Returns:
    HTTP: A HTTP Response with the HTTP code and a descriptive message
"""
@app.route("/delete_file_metadata", methods=["DELETE"])
def delete_file_metadata() -> Response:
    body = request.json
    logger.info('Processing request to delete file')
    [status, result] = delete_file_metadata_wrapper(body)

    if status > 300:
        abort(status, description={"error": "operation failed", "message": result})
    return jsonify({"message": result})


if __name__ == "__main__":
    logger = setup_logger(name=__name__)
    app.run(host="0.0.0.0", port=os.environ["FLASK_PORT"], debug=1)
