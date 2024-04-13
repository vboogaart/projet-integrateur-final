import os
from flask import Flask, request, jsonify, abort
from get_report import get_report_wrapper
from get_data import get_data_wrapper
from get_translation import get_translation_wrapper
from logger import setup_logger
from get_metadata import get_file_metadata_wrapper

app = Flask(__name__)

LOGGER = setup_logger(name=__name__)
LOGGER.info('Preprocessing Service Starting')

@app.route("/get_data", methods=["GET"])
def save_data_request() -> None:
    """
    Flask route to fetch treated_data.

    Configuration:
        route: /get_data
        supported HTTP methods: GET
    Returns:
        HTTP: A HTTP Response with the HTTP code and a descriptive message

    """
    incoming_request_data = request.args

    LOGGER.info('Processing request to save processed data')
    result = get_data_wrapper(incoming_request_data)

    if result[0] > 300:
        abort(result[0], description={"error": "operation failed", "message": result[1]})
    return jsonify(list(result[1]))

@app.route("/get_translation", methods=["GET"])
def save_translation_request() -> None:
    """
    Flask route for translations.

    Configuration:
        route: /get_translation
        supported HTTP methods: GET
    Returns:
        HTTP: A HTTP Response with the HTTP code and a descriptive message
    """
    incoming_request_data = request.args

    LOGGER.info('Processing request to save processed data')
    result = get_translation_wrapper(incoming_request_data)

    if result[0] > 300:
        abort(result[0], description={"error": "operation failed", "message": result[1]})
    return jsonify(list(result[1]))

@app.route("/get_metadata", methods=["GET"])
def get_metadata() -> None:
    """
    Flask route to fetch metadata for  file.

    Configuration:
        route: /get_metadata
        supported HTTP methods: GET
    Returns:
        HTTP: A HTTP Response with the HTTP code and a descriptive message
    """
    args = request.args
    [status, result] = get_file_metadata_wrapper(args)
    if status > 300:
        abort(status, description={"error": "operation failed", "message": result})

    return jsonify(list(result))

@app.route("/get_report", methods=["GET"])
def save_report_request() -> None:
    """
    Flask route to fetch treated_data.

    Configuration:
        route: /get_report
        supported HTTP methods: GET
    Returns:
        HTTP: A HTTP Response with the HTTP code and a descriptive message

    """
    incoming_request_data = request.args
    # TODO remove dead code
    # if not authenticate(incoming_request_data):
    #     abort(401, description={"error": "Authentication failed", "message": "Authentification failed"})

    LOGGER.info('Processing request to save report')
    result = get_report_wrapper(incoming_request_data)

    if result[0] > 300:
        abort(result[0], description={"error": "operation failed", "message": result[1]})
    return jsonify(list(result[1]))

@app.route("/authenticate", methods=["GET"])
def authentification_request() -> None:
    """
    Flask route for authentification.

    Configuration:
        route: /authenticate
        supported HTTP methods: GET
    Returns:
        HTTP: A HTTP Response with the HTTP code and a descriptive message

    """
    incoming_request_data = request.args

    LOGGER.info('Processing request to authenticate')
    result = get_report_wrapper(incoming_request_data)

    if result[0] > 300:
        abort(result[0], description={"error": "operation failed", "message": result[1]})
    return jsonify(list(result[1]))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=os.environ["FLASK_PORT"], debug=1)
