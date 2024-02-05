from simplify_docx import simplify
import base64
from pypdf import PdfReader
import uuid
import docx
import requests
import os
from convert_image import convert_image_pdf
def convert_file(base64_file_str : str, extension: str) -> dict:
    path : str = save_file(base64_file_str, extension)
    if extension == "docx": data = convert_docx(path)
    data = convert_pdf(path)
    delete_temp_file(path)
    return data
    

def convert_docx(path: str) -> dict:
    my_doc = docx.Document(path)
    json_file = simplify(my_doc)
    text = extract_docx_words(json_file)
    data = format_data(text, {})
    save_data(data)
    return data

def convert_pdf(path: str) -> PdfReader:
    reader = PdfReader(path)
    text = extract_pdf_words(reader)
    if not text: text = convert_image_pdf(path)
    data = format_data(text, {})
    save_data(data)
    return data



def save_file(base64_file_str: str, extension: str) -> str:
    decoded_data = base64.b64decode(base64_file_str)
    path = f"./data/temp/{str(uuid.uuid1())}.{extension}"
    with open(path, 'wb') as output_file:
        output_file.write(decoded_data)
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
    requests.put(os.environ["SAVE_DATA_ENDPOINT"], json=data)

def delete_temp_file(path: str) -> None:
    os.remove(path)