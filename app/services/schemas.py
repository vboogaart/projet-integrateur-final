PREPROCESSING_JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'data': { 'type': 'string' }, # TODO Change for file location
        'extension': {'type': 'string'},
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

TREATED_DATA_JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'id': { 'type': 'string' },
        'labels': {
            'type': 'object',
            'properties': {
                'factor1': { "type": "number" }, 
                'factor2': { "type": "number" },
            },
            'required': [],  
            "additionalProperties": True,  
        },
        'text': { 'type': 'string' }
    },
    'required': ['labels', 'text'],   
    "additionalProperties": False,
}

REPORT_JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'id': { 'type': 'string' },
        'prediction': { "type": "number" },
        'has_feedback': { 'type': 'object'},
        'feedback': { 'type': 'string' },
        'prediction_factors': {
            'type': 'object',
            'properties': {
                'factor1': { "type": "number" }, 
                'factor2': { "type": "number" },
            },
            "additionalProperties": True,  
        }
    },
    'required': ['prediction', 'prediction_factors'],   
    "additionalProperties": False,
}

FILE_CONVERSION_SCHEMA = {
    'type': 'object',
    'properties': {
        'extension': { 'type': 'string' },
        'path': { "type": "string" },
    },
    'required': ['extension', 'path'],   
    "additionalProperties": False
}