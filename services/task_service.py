from services.api import API

RANKS = ["Cabin Boy", "Pirate", "Captain", "Commodore", "Vice Admiral", "Admiral"]
XP_PER_LEVEL = 100


def get_level_info(total_xp):
    """Return (level, progress, level_max, rank_name)."""
    level = total_xp // XP_PER_LEVEL + 1
    progress = total_xp % XP_PER_LEVEL
    rank = RANKS[min(level - 1, len(RANKS) - 1)]
    return level, progress, XP_PER_LEVEL, rank


class TaskService:
    @staticmethod
    def fetch_data():
        """Returns {"tasks": [...], "xp": N}."""
        return API.get_tasks()

    @staticmethod
    def fetch_tasks():
        return API.get_tasks().get("tasks", [])

    @staticmethod
    def add(title, xp=10):
        API.add_task(title, xp)

    @staticmethod
    def toggle(task_id, completed):
        API.toggle_task(task_id, completed)

    @staticmethod
    def delete(task_id):
        API.delete_task(task_id)
