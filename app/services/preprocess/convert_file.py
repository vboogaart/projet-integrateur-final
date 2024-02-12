from simplify_docx import simplify
import base64
from pypdf import PdfReader
import uuid
import docx
import requests
import os
from logger import setup_logger
from convert_image import convert_image_pdf

LOGGER = setup_logger(name=__name__)

def convert_file(file_bytes : bytes, extension: str) -> dict:
    path : str = save_file(file_bytes, extension)
    if extension == "docx": return convert_docx(path)
    data = convert_pdf(path)
    delete_temp_file(path)
    return data
    

def convert_docx(path: str) -> dict:
    LOGGER.info("EXTRACTING_WORD...")
    my_doc = docx.Document(path)
    json_file = simplify(my_doc)
    text = extract_docx_words(json_file)
    data = format_data(text, {})
    save_data(data)
    return data

def convert_pdf(path: str) -> PdfReader:
    LOGGER.info("EXTRACTING_PDF...")
    reader = PdfReader(path)
    text = extract_pdf_words(reader)
    if not text: text = convert_image_pdf(path)
    data = format_data(text, {})
    save_data(data)
    return data



def save_file(file_bytes: bytes, extension: str) -> str:
    directory = './data/temp/'
    os.makedirs(directory, exist_ok=True)
    path = f"./data/temp/{str(uuid.uuid1())}.{extension}"
    with open(path, 'wb') as output_file:
        output_file.write(file_bytes)
    return path


def extract_docx_words(object: dict, text = '') -> str:
    if isinstance(object, dict):
        if object["TYPE"] == "text": return text + object["VALUE"]
        text = extract_docx_words(object["VALUE"], text)
    if isinstance(object, list):
        for elem in object:
            text = extract_docx_words(elem, text)
    return text

def extract_pdf_words(reader: PdfReader) -> str:
    text = ""
    for page in reader.pages: text = text + page.extract_text()
    return text


def format_data(text: str, labels: dict = {}) -> dict:
    return { "labels": labels, "text": text }

def save_data(data: dict) -> None:
    try:
        LOGGER.info("Saving data...")
        LOGGER.info(data)
        response = requests.put(f'http://{os.environ["WRITE_API_URL"]}/save_data', json=data)
        LOGGER.info(f'Save preprocessed data done!')
    except requests.exceptions.RequestException as e:
        LOGGER.error(f'Error savind data: {e}')

def delete_temp_file(path: str) -> None:
    os.remove(path)