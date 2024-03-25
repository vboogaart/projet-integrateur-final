import os
import aiohttp
import json
from file_status import FileProcessStatus
import asyncio
WRITE_API_URL = f"http://{os.environ['WRITE_API_URL']}"

from logger  import setup_logger
logger = setup_logger(__name__)
def update_status(file_id: str, status: str, completion = 0) -> None:
    """
    update_progression function which will update task completion status

    To use this function, please pip install aiohttp in your container
    Parameters
    ----------
    id : str
        the id of the task
    status : str
        the current step of the task
    """
    asyncio.run(send_request(file_id, status, completion))

async def send_request(file_id: str, status: FileProcessStatus, completion = 0) -> None:
    """
    update_progression function which will update task completion status

    To use this function, please pip install aiohttp in your container
    Parameters
    ----------
    id : str
        the id of the task
    status : str
        the current step of the task
    """
    try:
        headers = {'Content-Type': 'application/json'}
        data=json.dumps({"status": f"{status.value}", "id":file_id, "completion": completion})
        async with aiohttp.ClientSession(trust_env=True) as session:
            async with session.post(f'{WRITE_API_URL}/save_metadata', data=data, headers=headers):
                pass
    except Exception as e:
        logger.error(e)