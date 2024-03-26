import jsonschema
import pytest
import time
from tests.schemas import *
from tests.utils import *
import os

def test_word() -> None:
    token = login()
    upload_file("./test_documents/word_francais.docx", token)
    upload_file("./test_documents/word_english.docx", token)
    upload_file("./test_documents/word_hybrid.docx", token)
    upload_file("./test_documents/word_empty.docx", token)
    upload_file("./test_documents/word_english_with_writing.docx", token)
    upload_file("./test_documents/word_english_just_writing.docx", token)

    not_crashed = True
    is_processing = True
    time.sleep(10)
    while not_crashed and is_processing:
        not_crashed = has_not_crashed()
        is_processing = processing()
        if not not_crashed: assert "Process has crashed" == "Success"
        time.sleep(2)

    result = verify_result()
    assert result == "Success"




def processing() -> bool:
    return queue_active("inference_queue") or queue_active("preprocess_queue") or queue_active("translation_queue")

def has_not_crashed() -> bool:
    return queue_not_crashed("inference_queue") and queue_not_crashed("preprocess_queue") and queue_not_crashed("translation_queue")


def valid_format(object_list: list, schema: dict ) -> bool:
    try:
        for elem in object_list: jsonschema.validate(elem, schema=schema)
        return True
    except:
        return False

def verify_result() -> str:
    file_metadata = get_metadata()

    if not valid_format(file_metadata, FILE_METADATA_JSON_SCHEMA): return "Invalid saved format for metadata"

    
    filtered_metadata = [elem for elem in file_metadata if elem["filename"] in ["word_francais", "word_english", "word_hybrid", "word_english_with_writing"]]
    if len(filtered_metadata) != 4: return "Missing word document in uploaded files"

    for file in filtered_metadata:
        data = get_data(file["id"])
        report = get_report(file["id"])
        if not data: return f"Missing preprocessed data for uploaded word document: {file}"
        if not report: return f"Missing report for uploaded word documents: document: {file}"
        if not valid_format([data], schema=PREPROCESSING_JSON_SCHEMA): return f"Invalid preprocessing schema for: {data}"
        if not valid_format([report], schema=REPORT_JSON_SCHEMA): return f"Invalid report schema for: {report}"
        
    
    return "Success"
