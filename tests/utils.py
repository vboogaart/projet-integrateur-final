import jsonschema
import requests
import docker
import os

GATEWAY_URL = "http://localhost:80"
READ_API_URL = "http://localhost:9093"
RABBIT_MQ_URL = "http://localhost:15672/api/queues/%2f/"
REPORT_API_URL = "http://localhost:9094"
DOCKER_CLIENT = docker.DockerClient(base_url="unix://var/run/docker.sock")
RUNNING = "running"
CONTAINER_LIST = [
    "inference",
    "preprocess",
    "gateway",
    "translation",
    "rabbitmq",
    "minio",
    "mongodb_data",
    "database_read_api",
    "database_write_api",
    "report_api",
    "raw-storage",
]


def upload_file(file_path, token):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        with open(file_path, "rb") as file:
            response = requests.post(
                f"{GATEWAY_URL}/preprocess", files={"data": file}, headers=headers
            )
            if response.status_code == 200:
                return response.text
            else:
                print(f"Error uploading file. Status code: {response.status_code}")
                return None
    except FileNotFoundError:
        print(f"File not found: {file_path}")
        return None
    except Exception as e:
        print(f"An error occurred: {e}")
        return None


def submit_gateway_request(url, method, token, data=None):
    headers = {"Authorization": f"Bearer {token}"}

    if method == "get":
        return requests.get(url, headers=headers)
    elif method == "post":
        return requests.post(url, headers=headers, json=data)
    return None


def queue_not_crashed(queue_name: str) -> bool:
    response = requests.get(
        f"{RABBIT_MQ_URL}{queue_name}",
        auth=(os.environ["RABBITMQ_USERNAME"], os.environ["RABBITMQ_PASSWORD"]),
    ).json()
    if response["state"] == "running":
        return True
    return False


def system_online() -> tuple:
    for container_name in CONTAINER_LIST:
        if not is_docker_running(container_name):
            return (False, f"{container_name} has crashed")
    return (True, "System Normal")


def queue_active(queue_name: str) -> bool:
    response = requests.get(
        f"{RABBIT_MQ_URL}{queue_name}?lengths_age=10&lengths_incr=1",
        auth=(os.environ["RABBITMQ_USERNAME"], os.environ["RABBITMQ_PASSWORD"]),
    ).json()
    if response["messages_details"]["avg"] > 0:
        return True
    return False


def login(username="brainInnov", password="test") -> str:
    response = requests.post(
        f"{GATEWAY_URL}/login", json={"username": username, "password": password}
    ).json()
    return response["token"]


def get_metadata() -> list:
    try:
        response = requests.get(f"{READ_API_URL}/get_metadata").json()
        return response
    except Exception as e:
        print(e)
        return []


def get_report(id: str) -> dict:
    try:
        response = requests.get(f"{READ_API_URL}/get_report?id={id}").json()
        return response[0]
    except Exception as e:
        print(e)
        return []


def download_report(id: str) -> list:
    try:
        response = requests.get(f"{REPORT_API_URL}/reports/{id}")
        return response
    except Exception as e:
        print(e)
        return None


def get_data(id: str) -> dict:
    try:
        response = requests.get(f"{READ_API_URL}/get_data?id={id}").json()
        return response[0]
    except Exception as e:
        print(e)
        return []


def get_translation(id: str) -> dict:
    try:
        response = requests.get(f"{READ_API_URL}/get_translation?id={id}").json()
        return response[0]
    except Exception as e:
        print(e)
        return []


def is_docker_running(container_name):
    """
    verify the status of a sniffer container by it's name
    :param container_name: the name of the container
    :return: Boolean if the status is ok
    """
    container = DOCKER_CLIENT.containers.get(container_name)

    container_state = container.attrs["State"]

    container_is_running = container_state["Status"] == RUNNING

    return container_is_running


def processing() -> bool:
    return queue_active("inference_queue") or queue_active("preprocess_queue") or queue_active("translation_queue")


def has_not_crashed() -> bool:
    return queue_not_crashed("inference_queue") and queue_not_crashed("preprocess_queue") and queue_not_crashed("translation_queue")  # noqa: E501


def valid_format(object_list: list, schema: dict) -> bool:
    try:
        for elem in object_list:
            jsonschema.validate(elem, schema=schema)
        return True
    except Exception as error:
        print(error)
        return False

def add_comment(file_id: str, comment: str, token: str) -> list:
    try:
        response = submit_gateway_request(f'{GATEWAY_URL}/reports/{file_id}/comments', 'post', token, [comment])
        return response
    except Exception as e:
        print(e)
        return None

def delete_file(file_id: str, token: str) -> list:
    try:
        response = submit_gateway_request(f'{GATEWAY_URL}/files/{file_id}', 'delete', token)
        return response
    except Exception as e:
        print(e)
        return None
