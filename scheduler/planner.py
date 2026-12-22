from dataclasses import dataclass
from datetime import date, timedelta

from models.task import Task
from models.session import Session
from models.availability import Availability
from scheduler.priority import sort_tasks_by_priority


@dataclass
class PlanningResult:
    sessions: list[Session]
    unscheduled_minutes: dict[str, int]


def generate_schedule(
    tasks: list[Task],
    availability: Availability,
    start_date: date
) -> PlanningResult:

    active_tasks = [
        task for task in tasks
        if not task.is_completed
    ]

    if not active_tasks:
        return PlanningResult([], {})

    last_date = max(
        start_date,
        max(task.deadline for task in active_tasks)
    )

    daily_capacity = {}
    daily_used = {}

    current_date = start_date

    # محاسبه ظرفیت روزها
    while current_date <= last_date:

        daily_capacity[current_date] = (
            availability.get_capacity(current_date)
        )

        daily_used[current_date] = 0

        current_date += timedelta(days=1)

    # مرتب‌سازی فعالیت‌ها بر اساس اولویت
    ordered_tasks = sort_tasks_by_priority(
        active_tasks,
        start_date
    )

    all_sessions = []
    unscheduled = {}

    for task in ordered_tasks:

        remaining = task.remaining_minutes

        eligible_dates = [
            day for day in daily_capacity
            if day <= task.deadline
        ]

        # فعالیت تجزیه‌ناپذیر
        if task.indivisible:

            candidates = []

            for day in eligible_dates:

                free_minutes = (
                    daily_capacity[day] - daily_used[day]
                )

                if free_minutes >= remaining:

                    load_ratio = (
                        daily_used[day] / daily_capacity[day]
                        if daily_capacity[day] > 0
                        else 1
                    )

                    candidates.append((load_ratio, day))

            if candidates:

                _, day = min(candidates)

                session = Session(
                    task_id=task.id,
                    session_date=day,
                    duration_minutes=remaining
                )

                all_sessions.append(session)
                daily_used[day] += remaining

            else:
                unscheduled[task.id] = remaining

            continue

        # فعالیت تجزیه‌پذیر
        while remaining > 0:

            candidates = []

            for day in eligible_dates:

                free_minutes = (
                    daily_capacity[day] - daily_used[day]
                )

                if free_minutes <= 0:
                    continue

                amount = min(remaining, free_minutes)

                leftover = remaining - amount

                # جلوگیری از ایجاد بخش پایانی خیلی کوتاه
                if 0 < leftover < task.min_session_minutes:
                    amount = (
                        remaining - task.min_session_minutes
                    )

                if amount <= 0:
                    continue

                if (
                    amount < task.min_session_minutes
                    and remaining >= task.min_session_minutes
                ):
                    continue

                load_ratio = (
                    daily_used[day] / daily_capacity[day]
                    if daily_capacity[day] > 0
                    else 1
                )

                candidates.append(
                    (load_ratio, day, amount)
                )

            if not candidates:
                break

            _, day, amount = min(candidates)

            session = Session(
                task_id=task.id,
                session_date=day,
                duration_minutes=amount
            )

            all_sessions.append(session)

            daily_used[day] += amount
            remaining -= amount

        if remaining > 0:
            unscheduled[task.id] = remaining

    all_sessions.sort(
        key=lambda session: session.session_date
    )

    return PlanningResult(
        sessions=all_sessions,
        unscheduled_minutes=unscheduled
    )