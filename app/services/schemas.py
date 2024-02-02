PREPROCESSING_JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'data': { 'type': 'string' } # TODO Change for file location
    },
    'required': ['data'],
    "additionalProperties": False,
}

INFERENCE_JSON_SCHEMA = PREPROCESSING_JSON_SCHEMA

USER_LOGIN_JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'username': { 'type': 'string' },
        'password': { 'type': 'string' },
    },
    'required': ['username', 'password'],   
    "additionalProperties": False,
}
