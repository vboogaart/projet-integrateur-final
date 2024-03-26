import requests
import json

GATEWAY_URL = "http://localhost:80"
READ_API_URL ="http://localhost:9093"
RABBIT_MQ_URL = "http://localhost:15672/api/queues/%2f/"

def upload_file(file_path, token):
    headers = {'Authorization': f'Bearer {token}'}
    try:
        with open(file_path, 'rb') as file:
            response = requests.post(f"{GATEWAY_URL}/preprocess", files={'data': file}, headers=headers)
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


def queue_not_crashed(queue_name : str) -> bool:
    response = requests.get(f"{RABBIT_MQ_URL}{queue_name}", auth=("admin", "rabbitmq")).json()
    if response["state"] == "running": return True
    return False


def queue_active(queue_name : str) -> bool:
    response = requests.get(f"{RABBIT_MQ_URL}{queue_name}?lengths_age=10&lengths_incr=1", auth=("admin", "rabbitmq")).json()
    if response["messages_details"]["avg"] > 0: return True
    return False

def login() -> str:
    response = requests.post(f"{GATEWAY_URL}/login", json={"username": "brainInnov", "password": "test"}).json()
    return response["token"]

def get_metadata() -> list:
    response = requests.get(f"{READ_API_URL}/get_metadata").json()
    return response

def get_report(id : str) -> dict:
    response = requests.get(f"{READ_API_URL}/get_report?id={id}").json()
    return response[0]

def get_data(id : str) -> dict:
    response = requests.get(f"{READ_API_URL}/get_data?id={id}").json()
    return response[0]