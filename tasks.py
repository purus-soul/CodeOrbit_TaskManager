"""Core task logic. Pure functions that work on a list of task dictionaries."""
from datetime import date

PRIORITIES = ("Low", "Medium", "High")


def next_id(tasks):
    """Return the next unique task ID (highest existing ID + 1)."""
    return max((t["id"] for t in tasks), default=0) + 1


def find_task(tasks, task_id):
    """Return the task with the given ID or raise LookupError."""
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise LookupError(f"No task with ID {task_id}.")


def add_task(tasks, title, priority):
    """Validate input, create a Pending task and append it to the list."""
    title = title.strip()
    if not title:
        raise ValueError("Title cannot be empty.")
    if priority not in PRIORITIES:
        raise ValueError("Priority must be Low, Medium or High.")
    task = {
        "id": next_id(tasks),
        "title": title,
        "priority": priority,
        "status": "Pending",
        "created": date.today().isoformat(),
    }
    tasks.append(task)
    return task

def mark_done(tasks, task_id):
    """Set a task's status to Done."""
    task = find_task(tasks, task_id)
    task["status"] = "Done"
    return task


def delete_task(tasks, task_id):
    """Remove a task from the list and return it."""
    task = find_task(tasks, task_id)
    tasks.remove(task)
    return task