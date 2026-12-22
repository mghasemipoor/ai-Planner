
from datetime import date, time

from models.task import Task
from models.availability import (
    Availability,
    TimeSlot,
    WeekDay
)

from scheduler.planner import generate_schedule
from scheduler.validator import validate_schedule


# تاریخ شروع برنامه‌ریزی
start_date = date(2026, 12, 17)

#kmfjkrngjtrht6u76
# تعریف فعالیت‌ها
tasks = [
    Task(
        title="تحویل پروژه",
        deadline=date(2026, 12, 20),
        estimated_minutes=300,
        indivisible=True
    ),

    Task(
        title="مطالعه هوش مصنوعی",
        deadline=date(2026, 12, 25),
        estimated_minutes=180
    ),

    Task(
        title="تمرین برنامه‌نویسی",
        deadline=date(2026, 12, 22),
        estimated_minutes=120
    )
]


# تعریف زمان‌های آزاد
availability = Availability(
    weekly_schedule={
        WeekDay.SATURDAY: [
            TimeSlot(time(8, 0), time(14, 0))
        ],

        WeekDay.SUNDAY: [
            TimeSlot(time(9, 0), time(13, 0))
        ],

        WeekDay.MONDAY: [
            TimeSlot(time(8, 0), time(12, 0))
        ]
    },
    date_exceptions={}
)


# اجرای برنامه‌ریز
result = generate_schedule(
    tasks=tasks,
    availability=availability,
    start_date=start_date
)


# نمایش برنامه زمانی
print("\nSCHEDULE")

for session in result.sessions:

    task = next(
        task for task in tasks
        if task.id == session.task_id
    )

    print(
        f"{task.title}: "
        f"{session.start_time} -> "
        f"{session.end_time} "
        f"({session.duration_minutes} minutes)"
    )


# نمایش فعالیت‌های برنامه‌ریزی‌نشده
print("\nUNSCHEDULED TASKS")

for task_id, minutes in result.unscheduled_minutes.items():

    task = next(
        task for task in tasks
        if task.id == task_id
    )

    print(f"{task.title}: {minutes} minutes")


# اعتبارسنجی برنامه
validation = validate_schedule(
    tasks=tasks,
    sessions=result.sessions,
    availability=availability,
    start_date=start_date
)


# نمایش نتیجه اعتبارسنجی
print("\nVALIDATION")

if validation.is_valid:
    print("Schedule is valid.")
else:
    print("Schedule has errors:")

    for error in validation.errors:
        print("-", error)

for warning in validation.warnings:
    print("WARNING:", warning)
