from datetime import date

from models.task import Task


def calculate_fuzzy_priority(
    task: Task,
    daily_capacities: dict[date, int],
    start_date: date,
) -> float:

    if task.is_completed:
        return 0.0

    days_left = (task.deadline - start_date).days

    available_minutes = sum(
        capacity
        for day, capacity in daily_capacities.items()
        if start_date <= day <= task.deadline
    )

    if available_minutes <= 0:
        return 100.0

    # عضویت در مجموعه فازی «مهلت نزدیک»
    near = max(0.0, min(1.0, (7 - days_left) / 7))

    # عضویت در مجموعه فازی «فشار زمانی زیاد»
    pressure = min(
        1.0,
        task.remaining_minutes / available_minutes,
    )

    # قواعد فازی
    priority = (
        40 * near
        + 40 * pressure
        + 20 * min(near, pressure)
    )

    return priority