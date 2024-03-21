PREPROCESSING_JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'path': { 'type': 'string' },
        'id':{'type':'string'}
    },
    'required': ['path', 'id'],
    "additionalProperties": False,
}

INFERENCE_JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'id': {'type': 'string'}
    },
    'required': ['id'],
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
        'text': { 'type': 'string' },
    },
    'required': ['text'],   
    "additionalProperties": False,
}

REPORT_JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'id': { 'type': 'string' },
        'model': { 'type': 'string' },
        'results': {
            'type': 'array',
            'properties': {       
                'label': { 'type': 'string' },
                'score': { 'type': 'number' },
            },
            "additionalProperties": False,
            'required': [
                'label',
                'score'
            ],
        },
        'token_attributions': {
            'type': 'array',
            'properties': {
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
                'prediction': {
                    'type': 'array',
                    'items': {
                        'type': 'object',
                        'properties': {
                            'label': { 'type': 'string' },
                            'score': { 'type': 'number' }
                        },
                        'required': [ 'label', 'score']
                    }
                },
                'chunks': { 'type': 'array' }
            },
            'additionalProperties': False,
            'required': [
                'attributions',
                'attributionsError',
                'attributionsAlgo',
                'prediction',
                'chunks',
            ],
        },
        'text': { 'type': 'string' },
    },
    'required': ['results', 'text'],   
    "additionalProperties": False,
}

FILE_METADATA_JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'id': { 'type': 'string' },
        'filename': { 'type': 'string' },
        'status': { 'type': 'string' },
        'file_size': {'type': 'number'},
        'author': {'type': 'string'},
        'date_upload':{'type':'string'}
    },
    'required': ['id'],   
    "additionalProperties": False,
}

COMMENTS_JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'id': { 'type': 'string' },
        'comments': {'type': 'array', 'items': {'type': 'string'}, 'minItems': 1},
    },
    'required': ['id', 'comments'],   
    "additionalProperties": False,
}

UPDATE_TASK_PROGRESSION = {
    'type': 'object',
    'properties': {
        'id': { 'type': 'string' },
        'task_name': {'type': 'string'},
        'completion': {'type': 'number'},
    },
    'required': ['id', 'task'],   
    "additionalProperties": False,
}

DELETE_TASK_PROGRESSION = {
    'type': 'object',
    'properties': {
        'id': { 'type': 'string' },
    },
    'required': ['id'],   
    "additionalProperties": False,
}
