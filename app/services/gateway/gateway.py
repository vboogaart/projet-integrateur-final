import os
import requests
from flask import Flask, request, jsonify, Response, send_file
from flask_cors import CORS, cross_origin
from flask_login import LoginManager, login_user, current_user
from auth_service import login_user_from_request, get_user_from_request
from rbac import check_access, Role
from logger import setup_logger
from file_status import FileProcessStatus
from task_progression import update_status
from file_error import FileError
from flask_api import status
import pika
import json
import uuid
from datetime import date
import io

SECRET_KEY = os.environ['SECRET_KEY']
RAW_STORAGE_URL = os.environ['RAW_STORAGE_URL']
WRITE_API_URL = os.environ['WRITE_API_URL']
READ_API_URL = os.environ['READ_API_URL']
REPORT_API_URL = os.environ['REPORT_API_URL']

LOGGER = setup_logger(name=__name__)
app = Flask(__name__)
cors = CORS(app)
app.config['CORS_HEADERS'] = 'Content-Type'
app.config['MAX_CONTENT_LENGTH'] = 2 * 1000 * 1000 * 1000  # 2GB
app.secret_key = SECRET_KEY
login_manager = LoginManager()
login_manager.init_app(app)

connection = pika.BlockingConnection(
    pika.ConnectionParameters(
        host=os.environ['RABBITMQ_HOST'],
        port=os.environ['RABBITMQ_PORT'],
        credentials=pika.PlainCredentials(
            username=os.environ['RABBITMQ_USER'],
            password=os.environ['RABBITMQ_PWD'],
        ),
        heartbeat=0,
    )
)
channel = connection.channel()

def get_id(filename: str) -> tuple[int, str]:
    """
    Retrieves the ID for a given filename from the API.

    Args:
        filename (str): The name of the file.

    Returns:
        tuple[int, str]: A tuple containing the ID and the filename.
            The ID is an integer and the filename is a string.

    Raises:
        Exception: If there is an error retrieving the ID.

    """
    try:
        response = requests.get(f'http://{READ_API_URL}/get_metadata', params={"filename": filename})
        return response.json()[0]['id']
    except Exception as e:
        LOGGER.error(f'Error getting id for file {filename} - {e}')
        return 500, None

# ROUTES
@app.route('/reports/<id>/comments', methods=['POST'])  # Module de rapport
@cross_origin()
@check_access(Role.HEALTHAGENT)
def insert_comment(id):
    """
    Inserts a comment to a report.

    Args:
        id (int): The ID of the report.

    Returns:
        tuple: A tuple containing the JSON response and the status code of the request.
    """
    LOGGER.info(f'Insert comment to report {id}')
    comments = request.json
    req_add_comments = requests.post(f'http://{WRITE_API_URL}/add_comments', json={"id": id, "comments": comments})
    return req_add_comments.json(), req_add_comments.status_code

@app.route('/reports', methods=['GET'])  # Module de rapport
@cross_origin()
@check_access(Role.HEALTHAGENT)
def download_reports():
    """
    Downloads all reports from the REPORT_API_URL and returns a zip file containing the reports.

    Returns:
        If the download is successful, returns the zip file as an attachment.
        If the download fails, returns the error response and status code from the REPORT_API_URL.
    """
    LOGGER.info('Download all reports')
    response = requests.get(f'http://{REPORT_API_URL}/reports')
    if response.status_code == 200:
        zip_content = response.content
        return send_file(
            io.BytesIO(zip_content),
            mimetype='application/zip',
            as_attachment=True,
            download_name='reports.zip'
        )
    else:
        return response.json(), response.status_code

@app.route('/reports/info/<file_id>', methods=['GET'])  # Module de rapport
@cross_origin()
@check_access(Role.HEALTHAGENT)
def get_report_info(file_id):
    """
    Retrieves the report information for a given file ID.

    Args:
        file_id (str): The ID of the file to retrieve the report information for.

    Returns:
        tuple: A tuple containing the response content and status code. The response content
               will be the report information if the request is successful, otherwise it will
               be the error message. The status code will indicate the success or failure of
               the request.
    """
    LOGGER.info(f'Get report info for id {file_id}')
    response = requests.get(f'http://{REPORT_API_URL}/reports/info/{file_id}')
    LOGGER.info(f'Report info: {response.content}')
    if response.status_code == 200:
        return response.content, response.status_code
    else:
        return response.json(), response.status_code

@app.route('/reports/<file_id>', methods=['GET'])  # Module de rapport
@cross_origin()
@check_access(Role.HEALTHAGENT)
def download_report(file_id):
    """
    Downloads a report with the given file ID.

    Args:
        file_id (str): The ID of the report file to download.

    Returns:
        If the download is successful, returns the report file as a PDF attachment.
        If the download fails, returns the error response and status code.

    """
    LOGGER.info(f'Download report with id {file_id}')
    response = requests.get(f'http://{REPORT_API_URL}/reports/{file_id}')
    if response.status_code == 200:
        pdf_content = response.content
        return send_file(
            io.BytesIO(pdf_content),
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'report_{file_id}.pdf'
        )
    else:
        return response.json(), response.status_code

@app.route('/file/<filename>', methods=['GET'])  # Module Minio
@cross_origin()
@check_access(Role.HEALTHAGENT)
def download_file(filename: str):
    """
    Downloads a file from the raw storage.

    Args:
        filename (str): The name of the file to download.

    Returns:
        Response: The file content as a response object with appropriate headers.
    """
    LOGGER.info(f'Download Raw File {filename}')
    response = requests.get(f'http://{RAW_STORAGE_URL}/raw/{filename}')
    return Response(response.content,
                    mimetype='application/octet-stream',
                    headers={"Content-Disposition": f"attachment;filename={filename}"})

@app.route('/preprocess/<filename>', methods=['GET'])  # Module Read API
@cross_origin()
@check_access(Role.BRAININNOV)
def download_preprocessed_data(filename: str):
    """
    Download preprocessed data for a given filename.

    Args:
        filename (str): The name of the file to download.

    Returns:
        Response: The response object containing the downloaded data.
    """
    def get_data(url: str):
        try:
            response = requests.get(url)
            if response.status_code != 200:
                return None

            parsed = response.json()

            if not len(parsed):
                return None

            return parsed[0]
        except requests.exceptions.RequestException as e:
            LOGGER.error(f'An error occured when get {url}: {e}')
            return None

    file_id = get_id(filename)
    LOGGER.info(f'Download Preprocessing Data for file {filename} with id:{file_id}')

    preprocessed = get_data(f'http://{READ_API_URL}/get_data?id={file_id}')

    if not preprocessed:
        return jsonify("File not found"), status.HTTP_404_NOT_FOUND

    translation_data = get_data(f'http://{READ_API_URL}/get_translation?id={file_id}')
    translation = translation_data if translation_data else {}

    body = {
        **preprocessed,
        **translation,
    }

    return Response(json.dumps(body,
                               indent=4),
                    mimetype='application/octet-stream',
                    headers={"Content-Disposition": f"attachment;filename={filename}"})

@app.route('/preprocess', methods=['POST'])  # Module de Preprocessing
@cross_origin()
@check_access(Role.HEALTHAGENT)
def load_data():
    """
    Load data from a file and perform necessary operations.

    Returns:
        A tuple containing the response JSON and the status code.
    """
    def get_or_create_metadata(filename: str, file_size: int):
        req_metadata = requests.get(f'http://{READ_API_URL}/get_metadata', params={"filename": filename})
        if req_metadata.status_code != 200 or not len(req_metadata.json()):
            return _create_file_metadata(filename, file_size), None

        metadata = req_metadata.json()[0]
        if metadata['status'] not in FileError.__members__:
            return None, "Filename already exists"

        return _create_file_metadata(filename, file_size, metadata['id']), None

    file = request.files['data']
    filename = file.filename
    file_size = request.content_length

    file_metadata, error = get_or_create_metadata(filename, file_size)

    if error:
        return jsonify(error), status.HTTP_400_BAD_REQUEST

    file_id = file_metadata['id']

    LOGGER.info(f'Upload for file: {filename} with id: {file_id}')

    # Save File Metadata
    req_metadata = requests.post(f'http://{WRITE_API_URL}/save_metadata', json=file_metadata)

    if req_metadata.status_code != 200:
        return req_metadata.json(), req_metadata.status_code

    # Save Raw file to Object Storage
    req = requests.post(f'http://{RAW_STORAGE_URL}/raw/{filename}', file)

    if req.status_code != 200:
        return req.json(), req.status_code

    update_status(file_id, FileProcessStatus.WAITING_FOR_PREPROCESSING)

    # Publish to Preprocess Queue
    _publish_to_preprocess_queue(filename, file_id)

    return req.json(), req.status_code

@app.route('/files', methods=['GET'])  # Module: READ API
@cross_origin()
@check_access(Role.HEALTHAGENT)
def get_files_metadata():
    """
    Retrieves the metadata of all files from the read API.

    Returns:
        A JSON response containing the metadata of all files.
    """
    req = requests.get(f'http://{READ_API_URL}/get_metadata')
    LOGGER.info(f'Get all files metadata {req.content}')
    return jsonify(req.json()), req.status_code

@app.route('/files/<file_id>', methods=['DELETE'])  # Module: WRITE API
@cross_origin()
@check_access(Role.HEALTHAGENT)
def delete_file(file_id: str):
    """
    Deletes a file with the given file ID.

    Args:
        file_id (str): The ID of the file to be deleted.

    Returns:
        tuple: A tuple containing the JSON response and the status code of the request.
    """
    LOGGER.info(f'Delete file with id {file_id}')
    req = requests.delete(f'http://{WRITE_API_URL}/delete_file_metadata', json={"id": file_id})
    return jsonify(req.json()), req.status_code

@app.route('/file_metadata/<filename>', methods=['GET'])  # Module: READ API
@cross_origin()
@check_access(Role.HEALTHAGENT)
def get_file_metadata(filename: str):
    """
    Retrieves the metadata of a file from the read API.

    Args:
        filename (str): The name of the file.

    Returns:
        tuple: A tuple containing the JSON response and the HTTP status code.
    """
    req = requests.get(f'http://{READ_API_URL}/get_metadata?filename={filename}')
    return jsonify(req.json()), req.status_code

@app.route('/login', methods=['POST'])
@cross_origin()
def login():
    """
    Logs in a new user.

    Returns:
        The logged-in user.

    """
    LOGGER.info(f'Login New User {request}')
    return login_user_from_request(request)

@login_manager.request_loader  # Executed when @check_access is called
def load_user(request):
    """
    Load the user from the request and log them in.

    Args:
        request: The request object containing user information.

    Returns:
        The loaded user object if found, None otherwise.
    """
    user = get_user_from_request(request)
    if not user:
        return None
    login_user(user)
    return user

def _create_file_metadata(filename: str, file_size: int, file_id=None) -> dict:
    """
    Create metadata for a file.

    Args:
        filename (str): The name of the file.
        file_size (int): The size of the file in bytes.
        file_id (str, optional): The ID of the file. If not provided, a new UUID will be generated.

    Returns:
        dict: The metadata for the file, including the date of upload, filename, ID, author, status, and file size.
    """
    file_id = str(uuid.uuid4()) if not file_id else file_id
    return {
        "date_upload": str(date.today()),
        "filename": filename,
        "id": file_id,
        "author": current_user.name,
        'status': "Waiting for preprocessing",
        'file_size': file_size}


def _publish_to_preprocess_queue(path: str, file_id: str):
    """
    Publishes a message to the preprocess queue.

    Args:
        path (str): The path of the file.
        file_id (str): The ID of the file.

    Returns:
        None
    """

    body = json.dumps({
        'path': path,
        'id': file_id
    })

    channel.basic_publish(
        exchange='',
        routing_key=os.environ['PREPROCESS_QUEUE'],
        body=body,
        properties=pika.BasicProperties(
            delivery_mode=2,  # make message persistent
        )
    )

    LOGGER.info('Message sent to preprocess queue')


if __name__ == '__main__':
    port = int(os.environ.get('GATEWAY_SERVER_PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=True)
