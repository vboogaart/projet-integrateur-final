import requests
import time
from tests.schemas import FILE_METADATA_JSON_SCHEMA, REPORT_JSON_SCHEMA, TRANSLATION_JSON_SCHEMA, \
    TREATED_DATA_JSON_SCHEMA
from tests.utils import READ_API_URL, login, upload_file, get_metadata, get_data, get_translation, get_report, \
    valid_format, add_comment, delete_file
from tests.file_status import FileProcessStatus

def tests_referential_integrity() -> None:
    username = "brainInnov"
    password = "test"
    token = login(username, password)
    filename = "word_francais.docx"
    upload_file(f"./test_documents/{filename}", token)
    status = FileProcessStatus.NONE
    while status != FileProcessStatus.SUCCESS.value:

        # Get snapshot of the metadata before preprocessing
        if status == FileProcessStatus.WAITING_FOR_PREPROCESSING.value:
            rawstorage_metadata = get_metadata()

        # Get snapshot of the metadata after preprocessing
        if status == FileProcessStatus.TRANSLATION.value:
            preprocess_metadata = get_metadata()

        # Get snapshot of the metadata after Translation
        if status == FileProcessStatus.WAITING_FOR_INFERENCE.value:
            translate_metadata = get_metadata()
        status = get_metadata()[0]['status']

    file_id = rawstorage_metadata[0]['id']

    assert status == FileProcessStatus.SUCCESS.value
    # Test Object Storage
    metadata_testing(rawstorage_metadata, file_id, filename, username)

    # Test preprocessing
    metadata_testing(preprocess_metadata, file_id, filename, username)
    preprocessed_data = get_data(file_id)

    # Test translation
    metadata_testing(translate_metadata, file_id, filename, username)
    translation_data = get_translation(file_id)

    # Test Inference
    inference_metadata = get_metadata()
    metadata_testing(inference_metadata, file_id, filename, username)
    inference_data = get_report(file_id)

    # Test data extraction integrity
    assert preprocessed_data['id'] == file_id
    assert translation_data['id'] == file_id
    assert inference_data['id'] == file_id

    delete_file(file_id, token)

def tests_data_format_integrity_and_dupplicates() -> None:
    username = "brainInnov"
    password = "test"
    token = login(username, password)
    filename = "word_francais.docx"
    upload_file(f"./test_documents/{filename}", token)
    status = FileProcessStatus.NONE

    while status != FileProcessStatus.SUCCESS.value:
        status = get_metadata()[0]['status']
        time.sleep(1)

    file_id = get_metadata()[0]['id']
    add_comment(file_id, "This is a test comment", token)
    time.sleep(3)
    # Check No dupplicated data in Metadata
    metadata = requests.get(f"{READ_API_URL}/get_metadata?id={file_id}").json()
    assert len(metadata) == 1
    assert valid_format([metadata[0]], schema=FILE_METADATA_JSON_SCHEMA)

    # Test Format Data Preprocessing
    preprocessed_data = requests.get(f"{READ_API_URL}/get_data?id={file_id}").json()
    assert len(preprocessed_data) == 1
    assert valid_format([preprocessed_data[0]], schema=TREATED_DATA_JSON_SCHEMA)

    # Test Format Data Translation
    translation_data = requests.get(f"{READ_API_URL}/get_translation?id={file_id}").json()
    assert len(translation_data) == 1
    assert valid_format([translation_data[0]], schema=TRANSLATION_JSON_SCHEMA)

    # Test Format Data Inference
    inference_data = requests.get(f"{READ_API_URL}/get_report?id={file_id}").json()
    assert len(inference_data) == 1
    assert valid_format([inference_data[0]], schema=REPORT_JSON_SCHEMA)
    print(inference_data[0])
    # Test Comments
    assert len(inference_data[0]['feedback']) == 1
    assert inference_data[0]['feedback'][0] == "This is a test comment"

def metadata_testing(metadata, expected_id, expected_filename, expected_author):
    assert metadata[0]['id'] == expected_id
    assert metadata[0]['filename'] == expected_filename
    assert metadata[0]['author'] == expected_author
