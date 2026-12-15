"""JSON file storage for tasks (load at startup, save after every change)."""
import json
import os
import tempfile

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")


def load_tasks(path=DATA_FILE):
    """Return the saved task list, or [] if the file is missing or corrupted."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        print("Warning: data file unreadable, starting with an empty list.")
        return []


def save_tasks(tasks, path=DATA_FILE):
    """Write tasks to disk atomically so an interruption never leaves a half-written file."""
    folder = os.path.dirname(path) or "."
    fd, tmp_path = tempfile.mkstemp(dir=folder, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)
    os.replace(tmp_path, path)  # atomic swap