
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from models.task import Task
from models.session import Session
from models.availability import Availability
from scheduler.priority import sort_tasks_by_priority


@dataclass
class PlanningResult:
    sessions: list[Session]
    unscheduled_minutes: dict[str, int]


def merge_intervals(
    intervals: list[tuple[int, int]]
) -> list[tuple[int, int]]:
    """Merge overlapping or adjacent intervals."""

    if not intervals:
        return []

    intervals = sorted(intervals)
    merged = [intervals[0]]

    for start, end in intervals[1:]:
        last_start, last_end = merged[-1]

        if start <= last_end:
            merged[-1] = (
                last_start,
                max(last_end, end)
            )
        else:
            merged.append((start, end))

    return merged


def get_minutes(hour: int, minute: int) -> int:
    return hour * 60 + minute


def get_datetime(target_date: date, minutes: int) -> datetime:
    return datetime.combine(
        target_date,
        datetime.min.time()
    ) + timedelta(minutes=minutes)


def create_daily_intervals(
    availability: Availability,
    target_date: date
) -> list[tuple[int, int]]:

    slots = availability.get_slots(target_date)

    intervals = [
        (
            get_minutes(
                slot.start_time.hour,
                slot.start_time.minute
            ),
            get_minutes(
                slot.end_time.hour,
                slot.end_time.minute
            )
        )
        for slot in slots
    ]

    return merge_intervals(intervals)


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

    daily_intervals = {}
    daily_capacity = {}
    daily_used = {}

    current_date = start_date

    while current_date <= last_date:

        intervals = create_daily_intervals(
            availability,
            current_date
        )

        daily_intervals[current_date] = intervals

        capacity = sum(
            end - start for start, end in intervals
        )

        daily_capacity[current_date] = capacity
        daily_used[current_date] = 0

        current_date += timedelta(days=1)

    ordered_tasks = sort_tasks_by_priority(
        active_tasks,
        start_date
    )

    all_sessions = []
    unscheduled = {}

    for task in ordered_tasks:

        remaining = task.remaining_minutes

        task_last_date = max(
            start_date,
            task.deadline
        )

        eligible_dates = [
            day
            for day in daily_intervals
            if day <= task_last_date
        ]

        if task.indivisible:

            candidates = []

            for day in eligible_dates:

                for start, end in daily_intervals[day]:

                    duration = end - start

                    if duration >= remaining:

                        capacity = daily_capacity[day]

                        load_ratio = (
                            daily_used[day] / capacity
                            if capacity > 0 else 1
                        )

                        candidates.append(
                            (load_ratio, day, start, end)
                        )

            if candidates:

                _, day, start, end = min(candidates)

                session = Session(
                    task_id=task.id,
                    start_time=get_datetime(day, start),
                    end_time=get_datetime(
                        day,
                        start + remaining
                    )
                )

                all_sessions.append(session)

                daily_intervals[day].remove((start, end))

                if start + remaining < end:
                    daily_intervals[day].append(
                        (start + remaining, end)
                    )

                daily_used[day] += remaining

            else:
                unscheduled[task.id] = remaining

            continue

        while remaining > 0:

            candidates = []

            for day in eligible_dates:

                capacity = daily_capacity[day]

                load_ratio = (
                    daily_used[day] / capacity
                    if capacity > 0 else 1
                )

                for start, end in daily_intervals[day]:

                    available = end - start

                    if available <= 0:
                        continue

                    if remaining >= task.min_session_minutes:
                        if available < task.min_session_minutes:
                            continue

                    amount = min(remaining, available)

                    leftover = remaining - amount

                    # The final segment must not be smaller
                    # than the minimum session duration.
                    if (
                        leftover > 0
                        and leftover < task.min_session_minutes
                    ):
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

                    if amount > available:
                        continue

                    candidates.append(
                        (
                            load_ratio,
                            day,
                            start,
                            end,
                            amount
                        )
                    )

            if not candidates:
                break

            _, day, start, end, amount = min(candidates)

            session = Session(
                task_id=task.id,
                start_time=get_datetime(day, start),
                end_time=get_datetime(
                    day,
                    start + amount
                )
            )

            all_sessions.append(session)

            daily_intervals[day].remove((start, end))

            if start + amount < end:
                daily_intervals[day].append(
                    (start + amount, end)
                )

            daily_used[day] += amount
            remaining -= amount

        if remaining > 0:
            unscheduled[task.id] = remaining

    all_sessions.sort(
        key=lambda session: session.start_time
    )

    return PlanningResult(
        sessions=all_sessions,
        unscheduled_minutes=unscheduled
    )
