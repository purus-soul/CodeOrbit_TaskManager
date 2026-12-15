"""Menu-driven command-line interface for the Task Manager.

Program flow:
    main() loads saved tasks -> shows the menu in a loop -> runs the chosen
    handler -> the handler saves after every change -> repeats until Exit.
"""
import storage
import tasks

MENU = """
===== TASK MANAGER =====
1. Add task
2. View all tasks
3. Mark task as done
4. Delete task
5. Edit task
6. Filter tasks by status
0. Exit"""


def parse_priority(value):
    """Turn 'low', 'M', 'High' etc. into a valid priority, or None if invalid."""
    value = value.strip().capitalize()
    for p in tasks.PRIORITIES:
        if value in (p, p[0]):
            return p
    return None


def ask_text(prompt):
    """Keep asking until the user types a non-empty value."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty. Try again.")


def ask_priority():
    """Keep asking until a valid priority is entered."""
    while True:
        priority = parse_priority(input("Priority (Low/Medium/High): "))
        if priority:
            return priority
        print("Please enter Low, Medium or High.")


def ask_id(prompt="Task ID: "):
    """Keep asking until the user types a whole number."""
    while True:
        value = input(prompt).strip()
        if value.isdigit():
            return int(value)
        print("Please enter a valid number.")


def show(task_list):
    """Print tasks as an aligned table."""
    if not task_list:
        print("No tasks to show.")
        return
    print(f"{'ID':<4}{'Title':<30}{'Priority':<10}{'Status':<9}Created")
    print("-" * 64)
    for t in task_list:
        print(f"{t['id']:<4}{t['title'][:28]:<30}{t['priority']:<10}{t['status']:<9}{t['created']}")


def handle_add(task_list):
    """Menu option 1: ask for a title and priority, then add and save."""
    title = ask_text("Title: ")
    priority = ask_priority()
    task = tasks.add_task(task_list, title, priority)
    storage.save_tasks(task_list)
    print(f"Added task #{task['id']}.")


def handle_list(task_list):
    """Menu option 2: show every task."""
    show(task_list)

def handle_done(task_list):
    """Menu option 3: mark a task as Done by ID."""
    try:
        task = tasks.mark_done(task_list, ask_id())
    except LookupError as err:
        print(err)
        return
    storage.save_tasks(task_list)
    print(f"Task #{task['id']} marked as done.")


def handle_delete(task_list):
    """Menu option 4: delete a task by ID after a y/n confirmation."""
    task_id = ask_id()
    if input("Delete this task? (y/n): ").strip().lower() != "y":
        print("Cancelled.")
        return
    try:
        tasks.delete_task(task_list, task_id)
    except LookupError as err:
        print(err)
        return
    storage.save_tasks(task_list)
    print(f"Task #{task_id} deleted.")

def handle_edit(task_list):
    """Menu option 5: change a task's title and/or priority (Enter keeps the old value)."""
    task_id = ask_id()
    new_title = input("New title (Enter to keep): ").strip() or None
    raw = input("New priority Low/Medium/High (Enter to keep): ").strip()
    new_priority = parse_priority(raw) if raw else None
    if raw and new_priority is None:
        print("Invalid priority. Nothing changed.")
        return
    try:
        task = tasks.edit_task(task_list, task_id, new_title, new_priority)
    except (LookupError, ValueError) as err:
        print(err)
        return
    storage.save_tasks(task_list)
    print(f"Task #{task['id']} updated.")


def handle_filter(task_list):
    """Menu option 6: show only Pending or only Done tasks."""
    while True:
        choice = input("Show which? 1) Pending  2) Done: ").strip()
        if choice in ("1", "2"):
            break
        print("Please enter 1 or 2.")
    status = "Pending" if choice == "1" else "Done"
    show(tasks.filter_tasks(task_list, status))


# Maps a menu choice to its handler function.
ACTIONS = {
    "1": handle_add,
    "2": handle_list,
    "3": handle_done,
    "4": handle_delete,
    "5": handle_edit,
    "6": handle_filter,
}


def main():
    """Load tasks, then loop: show menu -> read choice -> run handler."""
    task_list = storage.load_tasks()
    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        action = ACTIONS.get(choice)
        if action is None:
            print("Invalid option. Choose a number from the menu.")
            continue
        action(task_list)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")