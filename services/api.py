import requests
from config import BASE_URL

_TIMEOUT = 6


class API:
    @staticmethod
    def get_tasks():
        try:
            r = requests.get(f"{BASE_URL}/tasks", timeout=_TIMEOUT)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return {"tasks": [], "xp": 0}

    @staticmethod
    def add_task(title, xp=10):
        try:
            requests.post(
                f"{BASE_URL}/tasks",
                json={"title": title, "xp": xp},
                timeout=_TIMEOUT,
            )
        except Exception:
            pass

    @staticmethod
    def toggle_task(task_id, completed):
        try:
            requests.put(
                f"{BASE_URL}/tasks/{task_id}",
                json={"completed": completed},
                timeout=_TIMEOUT,
            )
        except Exception:
            pass

    @staticmethod
    def delete_task(task_id):
        try:
            requests.delete(f"{BASE_URL}/tasks/{task_id}", timeout=_TIMEOUT)
        except Exception:
            pass
