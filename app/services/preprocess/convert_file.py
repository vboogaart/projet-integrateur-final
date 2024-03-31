import json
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
from file_error import raise_file_error, FileError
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
    if extension == "docx": 
        data = convert_docx(path, file_id)
    elif extension == "pdf": 
        data = convert_pdf(path, file_id)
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
    try:
        LOGGER.info("EXTRACTING_WORD...")
        update_status(file_id, FileProcessStatus.WORD_DOCUMENT)
        
        my_doc = docx.Document(path)
        json_file = simplify(my_doc)
        
        update_status(file_id, FileProcessStatus.EXTRACT_WORD)
        
        text = extract_docx_words(json_file)

        if not text: 
            return {"error": FileError.EMPTY_FILE}
        if sys.getsizeof(text) > TWO_HUNDRED_KB: 
            return {"error": FileError.BIG_FILE}

        update_status(file_id, FileProcessStatus.SAVING_TEXT)
        
        data_id : str = save_data(text, file_id)
        return format_data(data_id)
    except Exception as e:
        LOGGER.error(f'Error extracting word: {e}')
        return {"error": FileError.UNKNOWN}

def convert_pdf(path: str, file_id:str) -> dict:
    """
    Convert a PDF file to text.

    Parameters:
        path (str): The path to the PDF file.

    Returns:
        dict: Converted data.
    """
    try:
        LOGGER.info("EXTRACTING_PDF...")
        
        reader = PdfReader(path)
        
        update_status(file_id, FileProcessStatus.EXTRACTING_PDF)
        
        text = extract_pdf_words(reader, file_id)
        if not text:
            text = convert_image_pdf(path)

        if not text: 
            return {"error": FileError.EMPTY_FILE}
        if sys.getsizeof(text) > TWO_HUNDRED_KB: 
            return {"error": FileError.BIG_FILE}
        
        update_status(file_id, FileProcessStatus.SAVING_TEXT)
        
        data_id = save_data(text, file_id)
        return format_data(data_id)
    
    except Exception as e:
        LOGGER.error(f'Error extracting pdf: {e}')
        return {"error": FileError.UNKNOWN}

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

    for i, page in enumerate(reader.pages):
        update_status(file_id, FileProcessStatus.OCR, (i/len(reader.pages)) * 100)
        text += page.extract_text()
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
        text (str): The extracted text.
        file_id (str): The id of the file.

    Returns:
        str: The id of the saved data.
    """
    try:
        LOGGER.info("Saving data...")
        response = requests.put(f'http://{os.environ["WRITE_API_URL"]}/save_data', json={"text": text, "id":file_id})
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