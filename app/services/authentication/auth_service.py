#!/usr/bin/env python
import os

from bson import ObjectId
from flask import jsonify
from flask_api import status
from pymongo import MongoClient
from datetime import datetime, timedelta
import jwt
import jsonschema
from rbac import User, Role 
from logger import setup_logger
from schemas import USER_LOGIN_JSON_SCHEMA

USERS_COLLECTION = "users"
JWT_ALGORITHM = 'HS256'
TOKEN_EXPIRATION_MINUTES = 100
SECRET_KEY = os.environ['SECRET_KEY']

LOGGER = setup_logger(name=__name__)

client = MongoClient(
    host=os.environ['MONGODB_HOSTNAME'], 
    port=int(os.environ['MONGO_SERVER_PORT']), 
    username=os.environ['MONGODB_AUTH_USERNAME'], 
    password=os.environ['MONGODB_AUTH_PASSWORD'], 
    authSource="admin"
)

db = client[os.environ['MONGODB_DATABASE']]
users_collection = db[USERS_COLLECTION]
    
def get_user_from_request(request):
    try:
        user_id = _validate_auth_token(request)
        if not user_id:  
            return None         
        user_info = users_collection.find_one({"_id": ObjectId(user_id)})
        user = User(user_info["username"], Role(user_info["role"]))
        return user
    except TypeError as e:
        LOGGER.error(f'Login Manager Error : {e}')
        return None
    
def login_user_from_request(request):
    if not _is_req_valid(request.json):
        return 'Please provide a valid request', status.HTTP_400_BAD_REQUEST
    
    user = _validate_user(request.json["username"], request.json["password"])
    if not user:
        return 'User not found', status.HTTP_404_NOT_FOUND
    
    token = _encode_auth_token(str(user["_id"]))
    if not token:
        return 'Error generating auth token', status.HTTP_500_INTERNAL_SERVER_ERROR
    
    LOGGER.info(f'User {user["username"]} logged in')
    return jsonify({'token': token, "role": user["role"]}), status.HTTP_200_OK

def _is_req_valid(req: dict):
    try:
        jsonschema.validate(req, schema=USER_LOGIN_JSON_SCHEMA)
        return True
    except jsonschema.ValidationError as e:
        LOGGER.error(f'Preproccessing Object Schema Validation Error {e.message}')
        return False
    
def _validate_user(username, password):
    try:
        user = users_collection.find_one({"username": username})
        return user if user["password"] == password else None
    except Exception as e:
        LOGGER.error(f'User db validation error: {e}')
        return None
    
def _validate_auth_token(request):
    auth_header = request.headers.get('Authorization')
    if auth_header:
        auth_token = auth_header.split(" ")[1]
        return _decode_auth_token(auth_token) if auth_token else None
    return None

def _encode_auth_token(user_id: str):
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
    
def _decode_auth_token(auth_token: str):
    try:
        payload = jwt.decode(auth_token, SECRET_KEY, algorithms=JWT_ALGORITHM)
        return payload['sub']
    except jwt.ExpiredSignatureError as e:
        LOGGER.error(f"Signature expired for token {auth_token}: {e}") 
        return None
    except jwt.InvalidTokenError as e :
        LOGGER.error(f"Invalid token {auth_token}: {e}") 
        return None

