import os
from flask import Flask, request
from flask_login import LoginManager, login_user
from auth_service import login_user_from_request, get_user_from_request
from rbac import check_access, Role
from logger import setup_logger

LOGGER = setup_logger(name=__name__)
SECRET_KEY = os.environ['SECRET_KEY']
app = Flask(__name__)
app.secret_key = SECRET_KEY
login_manager = LoginManager()
login_manager.init_app(app)

@app.route('/insert_notes', methods=['POST'])
@check_access(Role.HEALTHAGENT)
def insert_notes():
    return 'Insert notes'

@app.route('/comment', methods=['POST'])
@check_access(Role.HEALTHAGENT)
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
    
@app.route('/login', methods=['POST'])
def login():
    LOGGER.info(f'Login New User')
    return login_user_from_request(request)

@login_manager.request_loader # Executed when @check_access is called
def load_user(request):
    user = get_user_from_request(request)
    if not user:
        return None
    login_user(user)
    return user

if __name__ == '__main__':
    port = int(os.environ.get('GATEWAY_SERVER_PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=True)
