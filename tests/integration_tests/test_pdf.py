import time
from tests.schemas import TREATED_DATA_JSON_SCHEMA, FILE_METADATA_JSON_SCHEMA, REPORT_JSON_SCHEMA, TRANSLATION_JSON_SCHEMA
from tests.utils import upload_file, system_online, processing, login, get_metadata, valid_format, get_data, get_translation, get_report
from tests.file_status import FileError


def test_pdf() -> None:
    token = login()
    upload_file("./test_documents/book.pdf", token)
    upload_file("./test_documents/foreign_language.pdf", token)
    upload_file("./test_documents/pdf_english.pdf", token)
    upload_file("./test_documents/pdf_francais.pdf", token)
    upload_file("./test_documents/pdf_hybrid.pdf", token)
    upload_file("./test_documents/scan.pdf", token)
    upload_file("./test_documents/tabular.pdf", token)
    upload_file("./test_documents/empty.pdf", token)

    not_crashed = True
    is_processing = True
    time.sleep(10)
    while not_crashed and is_processing:
        not_crashed = system_online()[0]
        is_processing = processing()
        if not not_crashed:
            assert system_online()[1] == "Success"
        time.sleep(2)

    result = verify_result()
    assert result == "Success"


def verify_result() -> str:
    file_metadata = get_metadata()
    print(file_metadata)

    if not valid_format(file_metadata, FILE_METADATA_JSON_SCHEMA):
        return "Invalid saved format for metadata"

    valid_files = [
        elem
        for elem in file_metadata
        if elem["filename"]
        in [
            "pdf_english.pdf",
            "pdf_francais.pdf",
            "pdf_hybrid.pdf",
            "scan.pdf",
            "tabular.pdf",
        ]
    ]
    invalid_files = [
        elem
        for elem in file_metadata
        if elem["filename"] in ["book.pdf", "foreign_language.pdf", "empty.pdf"]
    ]
    if len(valid_files) != 5:
        return "Missing valid pdf document in uploaded files"
    if len(invalid_files) != 3:
        return "Missing invalid pdf document in uploaded files"

    for file in valid_files:
        data = get_data(file["id"])
        report = get_report(file["id"])
        translation = get_translation(file["id"])
        if not data:
            return f"Missing preprocessed pdf for uploaded word document: {file}"
        if not report:
            return f"Missing report for uploaded pdf documents: document: {file}"
        if not translation:
            return f"No translation saved for document: {file['filename']}"
        if not valid_format([data], schema=TREATED_DATA_JSON_SCHEMA):
            return f"Invalid preprocessing schema for: {data}"
        if not valid_format([report], schema=REPORT_JSON_SCHEMA):
            return f"Invalid report schema for: {report}"
        if not valid_format([translation], schema=TRANSLATION_JSON_SCHEMA):
            return f"Invalid translation schema for file: {file['filename']}: {translation}"
        if not file["status"] == "Success":
            f"file: {file['filename']} has invalid end state: {file['status']} should be Success"

    for file in invalid_files:
        data = get_data(file["id"])
        report = get_report(file["id"])
        translation = get_translation(file["id"])
        if not data:
            return f"Preprocess tracability for: {file['filename']} was not saved in preprocess"
        if not valid_format([data], schema=TREATED_DATA_JSON_SCHEMA):
            return f"Invalid preprocessing schema for: {data}"
        if translation:
            return f"Should not save translation for invalid file: {file['filename']}, saved translation: {translation}"
        if report:
            return f"Report was created for {file['filename']} however the file should not be supported"
        if not file["status"] in [value.value for value in FileError.__members__.values()]:
            return f"Proper error code was not given for the file: {file['filename']}, final status was {file['status']}"

        match file["filename"]: # noqa: E999
            case "foreign_language.pdf":
                return verify_foreign_language(file, data)
            case "empty.pdf":
                return verify_empty_file(file, data)
            case "book.pdf":
                return verify_file_too_big(file, data)
            case _:
                return "Success"

    return "Success"


def verify_file_too_big(metadata: dict, data: dict) -> str:
    if data["text"] != "TOO_MUCH_TEXT":
        return f"Wrong error message in saved preprocess data for {metadata['filename']}: {data['text']} should be TOO_MUCH_TEXT"
    if metadata["status"] != FileError.BIG_FILE.value:
        return f"Wrong error code for big file should be {FileError.BIG_FILE.value}, instead is: {metadata['status']}"
    return "Success"


def verify_foreign_language(metadata: dict) -> str:
    if metadata["status"] != FileError.LANGUAGE_NOT_SUPPORTED.value:
        return f"Wrong error code for big file should be {FileError.LANGUAGE_NOT_SUPPORTED.value}, instead is: {metadata['status']}"
    return "Success"


def verify_empty_file(metadata: dict) -> str:
    if metadata["status"] != FileError.EMPTY_FILE.value:
        return f"Wrong error code for big file should be {FileError.EMPTY_FILE.value}, instead is: {metadata['status']}"
    return "Success"
