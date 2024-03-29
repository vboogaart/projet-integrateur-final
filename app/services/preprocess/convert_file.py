import json
import jsonschema
from simplify_docx import simplify
from pypdf import PdfReader
import uuid
import docx
import requests
import sys
import os
from logger import setup_logger
from convert_image import convert_image_pdf
from schemas import TREATED_DATA_JSON_SCHEMA
from task_progression import update_status
from file_status import FileProcessStatus
LOGGER = setup_logger(name=__name__)
TWO_HUNDRED_KB = 200000

def convert_file(file_bytes: bytes, extension: str, file_id: str) -> dict:
    """
    Convert the file bytes to the specified format.

    Parameters:
        file_bytes (bytes): The bytes of the file to be converted.
        extension (str): The extension of the file.

    Returns:
        dict: Converted data.
    """
    update_status(file_id, FileProcessStatus.SAVING_FILE)
    path = save_file(file_bytes, extension)
    update_status(file_id, FileProcessStatus.CONVERTING_FILE)
    if extension == "docx": data = convert_docx(path, file_id)
    elif extension == "pdf": data = convert_pdf(path, file_id)
    delete_temp_file(path)
    return data

def convert_docx(path: str, file_id:str) -> dict:
    """
    Convert a DOCX file to text.

    Parameters:
        path (str): The path to the DOCX file.

    Returns:
        dict: Converted data.
    """
    LOGGER.info("EXTRACTING_WORD...")
    update_status(file_id, FileProcessStatus.WORD_DOCUMENT)
    my_doc = docx.Document(path)
    json_file = simplify(my_doc)
    update_status(file_id, FileProcessStatus.EXTRACT_WORD)
    text = extract_docx_words(json_file)

    if not text: return {"error": "NO_TEXT"}
    if sys.getsizeof(text) > TWO_HUNDRED_KB : return {"error": "TOO_MUCH_TEXT"}

    update_status(file_id, FileProcessStatus.SAVING_TEXT)
    data_id : str = save_data(text, file_id)
    return format_data(data_id)

def convert_pdf(path: str, file_id:str) -> dict:
    """
    Convert a PDF file to text.

    Parameters:
        path (str): The path to the PDF file.

    Returns:
        dict: Converted data.
    """
    LOGGER.info("EXTRACTING_PDF...")
    reader = PdfReader(path)
    update_status(file_id, FileProcessStatus.EXTRACTING_PDF)
    text = extract_pdf_words(reader, file_id)
    if not text:
        text = convert_image_pdf(path)

    if not text: return {"error": "NO_TEXT"}
    if sys.getsizeof(text) > TWO_HUNDRED_KB: return {"error": "TOO_MUCH_TEXT"}
    update_status(file_id, FileProcessStatus.SAVING_TEXT)
    data_id = save_data(text, file_id)
    return format_data(data_id)

def save_file(file_bytes: bytes, extension: str) -> str:
    """
    Save the file to a temporary directory.

    Parameters:
        file_bytes (bytes): The bytes of the file.
        extension (str): The extension of the file.

    Returns:
        str: The path to the saved file.
    """
    directory = './data/temp/'
    os.makedirs(directory, exist_ok=True)
    path = f"./data/temp/{str(uuid.uuid1())}.{extension}"
    with open(path, 'wb') as output_file:
        output_file.write(file_bytes)
    return path

def extract_docx_words(object: dict, text='') -> str:
    """
    Extract text from a DOCX file.

    Parameters:
        object (dict): The JSON representation of the DOCX file.
        text (str): Accumulated text.

    Returns:
        str: Extracted text.
    """
    if isinstance(object, dict):
        if object["TYPE"] == "text":
            return text + object["VALUE"]
        text = extract_docx_words(object["VALUE"], text)
    if isinstance(object, list):
        for elem in object:
            text = extract_docx_words(elem, text)
    return text

def extract_pdf_words(reader: PdfReader, file_id: str) -> str:
    """
    Extract text from a PDF file.

    Parameters:
        reader (PdfReader): The PdfReader object representing the PDF file.

    Returns:
        str: Extracted text.
    """
    text = ""
    i = 0
    for page in reader.pages:
        update_status(file_id, FileProcessStatus.OCR, (i/reader.pages.__len__()) * 100)
        text += page.extract_text()
        i = i +1
    return text

def format_data(data_id: str) -> dict:
    """
    Format the data.

    Parameters:
        text (str): The extracted text.

    Returns:
        dict: Formatted data.
    """
    return { "id": data_id }

def save_data(text: str, file_id:str) -> str:
    """
    Save the data.

    Parameters:
        data (dict): The data to be saved.
    """
    try:
        LOGGER.info("Saving data...")
        response = requests.put(f'http://{os.environ["WRITE_API_URL"]}/save_data', json={"text": text, "id":file_id})
        print('response', response.text)
        LOGGER.info(f'Save preprocessed data done!')
        return json.loads(response.text)['id']
    except requests.exceptions.RequestException as e:
        LOGGER.error(f'Error saving data: {e}')

def delete_temp_file(path: str) -> None:
    """
    Delete the temporary file.

    Parameters:
        path (str): The path to the file to be deleted.
    """
    os.remove(path)


def get_preprocessed_content(path : str):
    """
    Get preprocessed content.

    Parameters:
        file (json): The JSON file.

    Returns:
        dict | None: The preprocessed content if successful, None otherwise.
    """
    with open(path, 'r') as file:
        preprocessed = parse_json(file)
    if preprocessed is None:
        return None
    return preprocessed if is_req_valid(file, TREATED_DATA_JSON_SCHEMA) else None

def parse_json(body: str | bytes) -> dict | None:
    """
    Parse JSON data from a string or bytes.

    Parameters:
        body (str | bytes): The JSON data to parse.

    Returns:
        dict | None: The parsed JSON data if successful, None if parsing fails.
    """
    try:
        return json.loads(body)
    except ValueError as e:
        LOGGER.error(f'Preprocessing msg not JSON: {e}')
        return None

def is_req_valid(req: dict, schema) -> bool:
    """
    Validate a request against a JSON schema.

    Parameters:
        req (dict): The request to validate.
        schema: The JSON schema to validate against.

    Returns:
        bool: True if the request is valid according to the schema, False otherwise.
    """
    try:
        jsonschema.validate(req, schema)
        return True
    except jsonschema.ValidationError as e:
        LOGGER.error(f'Preprocessing Object Schema Validation Error {e.message}')
        return False
