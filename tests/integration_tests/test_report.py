import time
from tests.schemas import FILE_METADATA_JSON_SCHEMA
from tests.utils import upload_file, system_online, processing, login, get_metadata, valid_format, download_report


def test_report() -> None:
    token = login("brainInnov", "test")
    upload_file("./test_documents/report_test.pdf", token)
    upload_file("./test_documents/report_test.docx", token)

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

    if not valid_format(file_metadata, FILE_METADATA_JSON_SCHEMA):
        return "Invalid saved format for metadata"

    valid_files = [
        elem
        for elem in file_metadata
        if elem["filename"] in ["report_test.pdf", "report_test.docx"]
    ]
    if len(valid_files) != 2:
        return "A report was not uploaded"

    for file in valid_files:
        report = download_report(file["id"])
        if not report:
            return f"Report for file: {file['filename']} could not be generated"
        time.sleep(3)
        assert report.headers["Content-Type"] == "application/pdf"
        assert report.status_code == 200

    return "Success"
