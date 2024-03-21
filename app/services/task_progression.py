import requests
import os
import aiohttp
import json
WRITE_API_URL = f"http://{os.environ['WRITE_API_URL']}"



async def update_status(file_id: str, status: str) -> None:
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
        async with aiohttp.ClientSession(trust_env=True) as session:
            async with session.post(f'{WRITE_API_URL}/save_metadata', data=json.dumps({"status": status, "id":file_id})):
                pass
    except Exception as e:
        return None