import time
from tests.utils import upload_file, system_online, processing, login, get_metadata, submit_gateway_request, GATEWAY_URL


def test_rbac() -> None:
    token_brainInnov = login("brainInnov", "test")
    token_agent = login("Derek_Agent_Santé", "test")
    try:
        mauvais_token = login("bad_Credential", "bad_credential")
        assert f"Login avec mauvaise identite {mauvais_token} ne genere pas d'erreur" == "Success"
    except Exception as e:
        print(e)
        pass
    upload_file("./test_documents/login_test.pdf", token_brainInnov)
    upload_file("./test_documents/login_test2.pdf", token_agent)

    not_crashed = True
    is_processing = True
    time.sleep(10)
    while not_crashed and is_processing:
        not_crashed = system_online()[0]
        is_processing = processing()
        if not not_crashed:
            assert system_online()[1] == "Success"
        time.sleep(2)

    result = verify_result(token_agent, token_brainInnov)
    assert result == "Success"


def verify_result(token_agent, token_brainInnov) -> str:
    file_metadata = get_metadata()
    print(file_metadata)

    valid_files = [
        elem
        for elem in file_metadata
        if elem["filename"] in ["login_test.pdf", "login_test2.pdf"]
    ]
    if len(valid_files) != 2:
        return "Missing pdf document in uploaded files"

    for file in valid_files:
        request_data = submit_gateway_request(
            f"{GATEWAY_URL}/files", "get", token_agent
        )
        assert request_data.status_code == 200
        request_data = submit_gateway_request(
            f"{GATEWAY_URL}/files", "get", token_brainInnov
        )
        assert request_data.status_code == 200

        request_data = submit_gateway_request(
            f"{GATEWAY_URL}/files", "get", token_agent
        )
        assert request_data.status_code == 200
        request_data = submit_gateway_request(
            f"{GATEWAY_URL}/files", "get", token_brainInnov
        )
        assert request_data.status_code == 200

        request_data = submit_gateway_request(
            f"{GATEWAY_URL}/reports/{file['id']}", "get", token_agent
        )
        assert request_data.status_code == 200
        request_data = submit_gateway_request(
            f"{GATEWAY_URL}/reports/{file['id']}", "get", token_brainInnov
        )
        assert request_data.status_code == 200

        request_data = submit_gateway_request(
            f"{GATEWAY_URL}/reports/{file['id']}/comments",
            "post",
            token_agent,
            ["new_comment"],
        )
        assert request_data.status_code == 200
        request_data = submit_gateway_request(
            f"{GATEWAY_URL}/reports/{file['id']}/comments",
            "post",
            token_brainInnov,
            ["another_comment"],
        )
        assert request_data.status_code == 200

        request_data = submit_gateway_request(
            f"{GATEWAY_URL}/preprocess/{file['filename']}", "get", token_agent
        )
        assert request_data.status_code == 401
        request_data = submit_gateway_request(
            f"{GATEWAY_URL}/preprocess/{file['filename']}", "get", token_brainInnov
        )
        assert request_data.status_code == 200

    return "Success"
