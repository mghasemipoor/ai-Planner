
from datetime import date

from models.task import Task


def calculate_priority(
    task: Task,
    current_date: date
) -> tuple:
    """
    Calculate task priority.

    Tasks with earlier deadlines come first.
    Among similar deadlines, indivisible tasks come first.
    Tasks requiring more time are considered earlier.
    """

    days_until_deadline = (
        task.deadline - current_date
    ).days

    return (
        days_until_deadline,
        not task.indivisible,
        -task.remaining_minutes
    )


def sort_tasks_by_priority(
    tasks: list[Task],
    current_date: date
) -> list[Task]:
    """
    Return tasks sorted by priority.
    """

    active_tasks = [
        task for task in tasks
        if not task.is_completed
    ]

    return sorted(
        active_tasks,
        key=lambda task: calculate_priority(
            task,
            current_date
        )
    )
