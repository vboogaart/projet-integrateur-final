import json

import jsonschema

from logger import setup_logger

LOGGER = setup_logger(name=__name__)


def parse_json(body: str):
    """
    Parses a JSON string into a Python dictionary.

    Args:
        body (str): The JSON string to be parsed.

    Returns:
        dict: The parsed JSON as a Python dictionary, or None if the string is not valid JSON.
    """
    try:
        return json.loads(body)
    except ValueError:
        LOGGER.error("Inference msg not JSON")
        return None


def is_req_valid(req: dict, schema):
    """
    Validates an inference request against a JSON schema.

    Args:
        req (dict): The inference request to be validated.

    Returns:
        bool: True if the request is valid, False otherwise.
    """
    try:
        jsonschema.validate(req, schema=schema)
        return True
    except jsonschema.ValidationError as e:
        LOGGER.error(f"Inference Object Schema Validation Error {e.message}")
        return False
