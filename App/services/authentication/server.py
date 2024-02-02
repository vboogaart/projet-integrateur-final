import os
from bson import ObjectId
from flask import Flask, request
from flask_login import LoginManager, login_user
from pymongo import MongoClient
from auth_service import LOGGER, USERS_COLLECTION, encode_auth_token, is_req_valid, validate_auth_token, validate_user
from rbac import User, check_access, Role
from flask_api import status

app = Flask(__name__)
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

@app.route('/insert_notes', methods=['POST'])
@check_access(Role.HEALTHAGENT)
def insert_notes():
    return 'Insert notes'

@app.route('/comment', methods=['POST'])
@check_access(Role.BRAININNOV)
def insert_comment():
    return 'Insert comment'

@app.route('/report', methods=['GET'])
@check_access(Role.HEALTHAGENT)
def download_final_report():
    return 'Download final report'

@app.route('/preprocess/download', methods=['GET'])
@check_access(Role.BRAININNOV)
def download_preprocessing_data():
    return 'Downlaod Preprocessing data'

@app.route('/preprocess/load', methods=['POST'])
@check_access(Role.BRAININNOV)
def load_data_for_training():
    return 'Load data for training'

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
    
@app.route('/login', methods=['POST'])
def login():
    if not is_req_valid(request.json):
        return 'Please provide a valid request', status.HTTP_400_BAD_REQUEST
    
    user = validate_user(request.json["username"], request.json["password"])
    if not user:
        return 'User not found', status.HTTP_404_NOT_FOUND
    
    auth_token = encode_auth_token(str(user["_id"]))
    if not auth_token:
        return 'Error generating auth token', status.HTTP_500_INTERNAL_SERVER_ERROR
    
    return auth_token, status.HTTP_200_OK

if __name__ == '__main__':
    port = int(os.environ.get('AUTH_SERVER_PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=True)
