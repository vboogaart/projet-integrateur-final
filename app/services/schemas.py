PREPROCESSING_JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'path': { 'type': 'string' },
    },
    'required': ['path'],
    "additionalProperties": False,
}

INFERENCE_JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'data': { 'type': 'string' },
    },
    'required': ['data'],
    "additionalProperties": False,
}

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

REPORT_JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'id': { 'type': 'string' },
        'results': {
            'type': 'object',
            'properties': {
                'prediction': {
                    'type': 'array',
                    'items': { 
                        'type': 'object',
                        'properties': {
                            'label': { 'type': 'string' },
                            'score': { 'type': 'number' },
                        },
                        'required': ['label', 'score'],
                        'additionalProperties': False,   
                    },
                },
                'attributions': {
                    'type': 'array',
                    'items': {
                        'type': 'object',
                        'properties': {
                            'token': { 'type': 'string' },
                            'attribution': { 'type': 'number' }
                        },
                        'required': ['token', 'attribution'],
                        'additionalProperties': False,  
                    }
                },
                'attributionsError': { 'type': 'number' },
                'attributionsAlgo': { 'type': 'string' },
            },
            "additionalProperties": False,
            'required': [
                'prediction',
                'attributions',
                'attributionsError',
                'attributionsAlgo'
            ],
        },
        'text': { 'type': 'string' }
    },
    'required': ['results', 'text'],   
    "additionalProperties": False,
}
