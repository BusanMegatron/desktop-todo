"""Логика задач: даты, сортировка, id. Не открывает окон и не читает файлы."""
from datetime import date, datetime

import storage

DATE_FORMAT = "%d.%m.%Y"  # так дату вводит и видит человек


def parse_deadline(text):
    """'25.11.2026' -> '2026-11-25'. Пустая строка -> None. Ошибка -> ValueError."""
    text = text.strip()
    if not text:
        return None
    return datetime.strptime(text, DATE_FORMAT).date().isoformat()


def format_deadline(iso):
    """'2026-11-25' -> '25.11.2026'."""
    return datetime.strptime(iso, "%Y-%m-%d").strftime(DATE_FORMAT)


def sort_key(task):
    """Сначала невыполненные, потом по сроку; задачи без срока в конце."""
    deadline = task.get("deadline")
    return (task["done"], deadline is None, deadline or "")


def is_overdue(task, today=None):
    deadline = task.get("deadline")
    if not deadline or task["done"]:
        return False
    today = today or date.today()
    return deadline < today.isoformat()


def next_id(tasks):
    return max((t["id"] for t in tasks), default=0) + 1


def find_task(tasks, task_id):
    return next((t for t in tasks if t["id"] == task_id), None)


def new_task(tasks, title, deadline=None):
    """Создаёт задачу со всеми полями по умолчанию. В список её не добавляет."""
    task = storage.default_fields()
    task.update(id=next_id(tasks), title=title, deadline=deadline)
    return task