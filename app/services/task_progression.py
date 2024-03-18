import requests
import os
WRITE_API_URL = f"http://{os.environ['WRITE_API_URL']}"

def update_progression(id: str, task_name: str, completion_rate: float = None) -> None:
    """
    update_progression function which will update task completion status
    Parameters
    ----------
    id : str
        the id of the task
    task_name : str
        the current step of the task
    completion_rate (optional) : float
        percentage of completion of the task
    """
    if completion_rate: data = {"id": id, "task_name": task_name, "completion": completion_rate}
    else: data = {"id": id, "task_name": task_name}
    requests.post(f"{WRITE_API_URL}/update_task", data)

def delete_progression(id: str) -> None:
    """
    delete_progression of a finished task

    Parameters
    ----------
    id : str
        the id of the concerned task
    """
    requests.post(f"{WRITE_API_URL}/delete_task", {"id": id})