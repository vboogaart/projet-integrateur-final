import os
from flask import Flask, request, jsonify
from flask_cors import CORS, cross_origin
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
cors = CORS(app)
app.config['CORS_HEADERS'] = 'Content-Type'

@app.route('/reports/<id>/comment', methods=['POST']) # Module de rapport
@cross_origin()
@check_access(Role.HEALTHAGENT)
def insert_comment(id):
    LOGGER.info(f'Insert comment to report {id}')
    return jsonify('Insert comment to report')

@app.route('/reports', methods=['GET']) # Module de rapport
@cross_origin()
@check_access(Role.HEALTHAGENT)
def download_final_report():
    LOGGER.info(f'Download all reports')
    return jsonify('Download all reports')

@app.route('/reports/<id>', methods=['GET']) # Module de rapport
@cross_origin()
@check_access(Role.HEALTHAGENT)
def download_reports(id):
    LOGGER.info(f'Download reports for user {id}')
    return jsonify('Download final report')

@app.route('/preprocess', methods=['GET']) # Module Minio
@cross_origin()
@check_access(Role.BRAININNOV)
def download_preprocessed_data():
    LOGGER.info(f'Download preprocessed data')
    return jsonify('Download preprocessed data')

@app.route('/preprocess', methods=['POST']) # Module de Preprocessing
@cross_origin()
@check_access(Role.BRAININNOV)
def load_data():
    LOGGER.info(f'Load data')
    return jsonify('Load data (preprocessed or raw)')

@app.route('/files', methods=['GET']) # Module: READ API
@cross_origin()
@check_access(Role.HEALTHAGENT)
def getFiles():
    LOGGER.info(f'Get files')
    return jsonify('Get files from db (Mongo) for user')

@app.route('/login', methods=['POST'])
@cross_origin()
def login():
    LOGGER.info(f'Login New User {request}')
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
