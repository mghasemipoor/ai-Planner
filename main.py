
from datetime import date

from models.task import Task
from scheduler.priority import sort_tasks_by_priority


today = date(2026, 12, 17)

tasks = [
    Task(
        title="مطالعه هوش مصنوعی",
        deadline=date(2026, 12, 25),
        estimated_minutes=180
    ),

    Task(
        title="تحویل پروژه",
        deadline=date(2026, 12, 20),
        estimated_minutes=300,
        indivisible=True
    ),

    Task(
        title="تمرین برنامه‌نویسی",
        deadline=date(2026, 12, 22),
        estimated_minutes=120
    ),

    Task(
        title="مرور درس",
        deadline=date(2026, 12, 20),
        estimated_minutes=60
    )
]


sorted_tasks = sort_tasks_by_priority(tasks, today)

print("Tasks sorted by priority:\n")

for index, task in enumerate(sorted_tasks, start=1):
    print(
        f"{index}. {task.title} | "
        f"Deadline: {task.deadline} | "
        f"Remaining: {task.remaining_minutes} minutes"
    )
