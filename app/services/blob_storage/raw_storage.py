import os
import io
from minio import Minio
import logger
from flask import Flask, request, jsonify, Response
from flask_api import status

BUCKET_NAME = os.environ['MINIO_BUCKET_NAME']

LOGGER = logger.setup_logger(name=__name__)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 2 * 1000 * 1000 * 1000 # 2GB 

client = Minio(os.environ['MINIO_SERVER_URL'],
                access_key=os.environ['MINIO_ACCESS_KEY_ID'],
                secret_key=os.environ['MINIO_SECRET_ACCESS_KEY'],
                secure=False)

def init():
    '''
    Initializes the minio server and creates a bucket if it does not exist.
    '''
    if client.bucket_exists(BUCKET_NAME):
        LOGGER.debug(f'Bucket {BUCKET_NAME} already exists')
        return
    client.make_bucket(BUCKET_NAME)

@app.route('/raw/<filename>', methods=['POST'])
def upload_file(filename:str):
    '''
    Uploads a file to the minio server.

    Args:
        filename (str): The name of the file to be uploaded.
        
    Returns:
        str: A message indicating the status of the upload.
    '''
    try:
        if _is_filename_exist(filename):
            return jsonify("Filename already exists"), status.HTTP_400_BAD_REQUEST
        if request.get_data() is None:
            return jsonify("Missing file in request"), status.HTTP_400_BAD_REQUEST

        client.put_object(bucket_name=BUCKET_NAME, object_name=filename, data=io.BytesIO(request.get_data()), length=len(request.get_data()))
        
        LOGGER.info(f'Uploading file {filename}')

        return jsonify("Upload successful!"), status.HTTP_200_OK
    
    except Exception as e:  
        LOGGER.error(f'Error uploading file: {e}')
        return jsonify("Error with upload."), status.HTTP_500_INTERNAL_SERVER_ERROR

@app.route('/raw/<filename>', methods=['GET'])
def download_file(filename:str):
    '''
    Downloads a file from the minio server.

    Args:
        filename (str): The name of the file to be downloaded.

    Returns:
        file: The file to be downloaded.
    '''
    if not _is_filename_exist(filename):
        return jsonify("Filename does not exist"), status.HTTP_400_BAD_REQUEST
    
    try:
        response = client.get_object(BUCKET_NAME, filename)
        
        LOGGER.info(f'Downloading file {filename}')
        
        return Response(response.data, mimetype='application/octet-stream', headers={"Content-Disposition": f"attachment;filename={filename}"}), status.HTTP_200_OK
    
    except Exception as e:
        LOGGER.error(f'Error downloading file: {e}')
        return jsonify("Server Error"), status.HTTP_500_INTERNAL_SERVER_ERROR
    
    finally:
        response.close() 
        response.release_conn()

@app.route('/raw/filenames', methods=['GET'])
def get_names():
    '''
    Lists all the files in the minio server.

    Returns:
        list: A list of file names.
    '''
    try:
        return jsonify({"names":_get_files_name()}), status.HTTP_200_OK
    except Exception as e:
        LOGGER.error(f'Error getting file names: {e}')
        return jsonify("Server Error"), status.HTTP_500_INTERNAL_SERVER_ERROR   

def _get_files_name():
    '''
    Lists all the files in the minio server.

    Returns:
        list: A list of file names.
    '''
    LOGGER.debug(f'Listing files in {BUCKET_NAME}')
    objects = client.list_objects(BUCKET_NAME, recursive=True)
    return [obj.object_name for obj in objects]

def _is_filename_exist(object_name: str):
    '''
    Checks if the file name already exists in the minio server.

    Args:
        object_name (str): The name of the file.
    Returns:
        bool: True if the file name already exists, False otherwise.
    '''
    filenames = _get_files_name()
    if object_name in filenames:
        return True
    return False

if __name__ == "__main__":
    init()
    app.run(host="0.0.0.0",port=os.environ["MINIO_PORT"], debug=1)