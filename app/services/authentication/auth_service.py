#!/usr/bin/env python
import os

from bson import ObjectId
from flask import Flask, request
from flask_api import status
from flask_login import LoginManager, login_user
from pymongo import MongoClient
from datetime import datetime, timedelta
import jwt
import jsonschema
from rbac import check_access, User, Role 
from logger import setup_logger
from schemas import USER_LOGIN_JSON_SCHEMA

USERS_COLLECTION = "users"
JWT_ALGORITHM = 'HS256'
TOKEN_EXPIRATION_MINUTES = 1
SECRET_KEY = os.environ['SECRET_KEY']

LOGGER = setup_logger(name=__name__)
app = Flask(__name__)
app.secret_key = SECRET_KEY
login_manager = LoginManager()
login_manager.init_app(app)

client = MongoClient(
    host=os.environ['MONGODB_HOSTNAME'], 
    port=int(os.environ['MONGO_SERVER_PORT']), 
    username=os.environ['MONGODB_AUTH_USERNAME'], 
    password=os.environ['MONGODB_AUTH_PASSWORD'], 
    authSource="admin"
)

db = client[os.environ['MONGODB_DATABASE']]
users_collection = db[USERS_COLLECTION]
    
@login_manager.request_loader # Executed when @check_access is called
def load_user_from_request(request):
    try:
        user_id = validate_auth_token(request)
        if not user_id:  
            return None          
        user_info = users_collection.find_one({"_id": ObjectId(user_id)})
        user = User(user_info["username"], Role(user_info["role"]))
        if not login_user(user):   
            return None
        return user
    except TypeError as e:
        LOGGER.error(f'Login Manager Error : {e}')
        return None
    
# @app.route('/login', methods=['POST'])
# def login():
#     if not is_req_valid(request.json):
#         return 'Please provide a valid request', status.HTTP_400_BAD_REQUEST
    
#     user = validate_user(request.json["username"], request.json["password"])
#     if not user:
#         return 'User not found', status.HTTP_404_NOT_FOUND
    
#     auth_token = encode_auth_token(str(user["_id"]))
#     if not auth_token:
#         return 'Error generating auth token', status.HTTP_500_INTERNAL_SERVER_ERROR
    
    # return auth_token, status.HTTP_200_OK

# Should go in API GATEWAY
@app.route('/preprocess', methods=['POST'], endpoint='preprocess_post')
@check_access(Role.HEALTHAGENT)
def preprocess_routing():
    return "Preprocess"

@app.route('/preprocess', methods=['GET'], endpoint='preprocess_get')
@check_access(Role.BRAININNOV)
def preprocess_routing():
    return "Preprocess"

@check_access(Role.BRAININNOV)
@app.route('/inference', methods=['POST'])
def inference_routing():
    return "Inference"

@check_access(Role.BRAININNOV)
@app.route('/report', methods=['GET'])
def report_routing():
    return "Report"


def is_req_valid(req: dict):
    try:
        jsonschema.validate(req, schema=USER_LOGIN_JSON_SCHEMA)
        return True
    except jsonschema.ValidationError as e:
        LOGGER.error(f'Preproccessing Object Schema Validation Error {e.message}')
        return False
    
def validate_user(username, password):
    try:
        user = users_collection.find_one({"username": username})
        return user if user["password"] == password else None
    except Exception as e:
        LOGGER.error(f'User db validation error: {e}')
        return None
    
def validate_auth_token(request):
    auth_header = request.headers.get('Authorization')
    if auth_header:
        auth_token = auth_header.split(" ")[1]
        return decode_auth_token(auth_token) if auth_token else None
    return None

def encode_auth_token(user_id: str):
    try: 
        payload = {
            'exp': datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRATION_MINUTES),
            'iat': datetime.utcnow(),
            'sub': user_id
        }
        return jwt.encode(
            payload,
            SECRET_KEY,
            algorithm=JWT_ALGORITHM
        )
    except Exception as e:
        LOGGER.error(f"Error encoding auth token for user {user_id}: {e}")
        return None
    
def decode_auth_token(auth_token: str):
    try:
        payload = jwt.decode(auth_token, SECRET_KEY, algorithms=JWT_ALGORITHM)
        return payload['sub']
    except jwt.ExpiredSignatureError as e:
        LOGGER.error(f"Signature expired for token {auth_token}: {e}") 
        return None
    except jwt.InvalidTokenError as e :
        LOGGER.error(f"Invalid token {auth_token}: {e}") 
        return None
    
if __name__ == "__main__":
    port = int(os.environ.get('AUTH_SERVER_PORT', 8080))
    app.run(host='0.0.0.0', port=5000, debug=True)

