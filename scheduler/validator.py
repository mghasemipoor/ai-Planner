from dataclasses import dataclass, field
from datetime import date

from models.task import Task
from models.session import Session, SessionStatus
from models.availability import Availability


@dataclass
class ValidationResult:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0


def validate_schedule(
    tasks: list[Task],
    sessions: list[Session],
    availability: Availability,
    start_date: date,
    unscheduled_minutes: dict[str, int] | None = None,
    previous_sessions: list[Session] | None = None,
) -> ValidationResult:

    result = ValidationResult()

    task_map = {
        task.id: task for task in tasks
    }

    daily_used = {}
    # ظرفیت مصرف‌شده توسط جلسات انجام‌شده
    if previous_sessions is not None:

        for session in previous_sessions:

            if (
                session.status == SessionStatus.COMPLETED
                and session.session_date >= start_date
            ):

                day = session.session_date

                daily_used[day] = (
                    daily_used.get(day, 0)
                    + session.duration_minutes
                )
    # بررسی جلسات
    for session in sessions:

        task = task_map.get(session.task_id)

        if task is None:
            result.errors.append(
                f"Task not found: {session.task_id}"
            )
            continue

        if session.duration_minutes <= 0:
            result.errors.append(
                f"Invalid duration: {task.title}"
            )

        if session.session_date < start_date:
            result.errors.append(
                f"Session before start date: {task.title}"
            )

        if session.session_date > task.deadline:
            result.errors.append(
                f"Deadline exceeded: {task.title}"
            )

        if task.is_completed:
            result.errors.append(
                f"Completed task has a session: {task.title}"
            )

        day = session.session_date

        daily_used[day] = (
            daily_used.get(day, 0)
            + session.duration_minutes
        )

    # بررسی ظرفیت روزانه
    for day, used in daily_used.items():

        capacity = availability.get_capacity(day)

        if used > capacity:
            result.errors.append(
                f"{day}: allocated {used} minutes "
                f"but capacity is {capacity} minutes."
            )

    # بررسی فعالیت‌ها
    for task in tasks:

        task_sessions = [
            session for session in sessions
            if session.task_id == task.id
        ]

        total_scheduled = sum(
            session.duration_minutes
            for session in task_sessions
        )

        if total_scheduled > task.remaining_minutes:
            result.errors.append(
                f"Too much time allocated: {task.title}"
            )

        if task.indivisible:

            if len(task_sessions) > 1:
                result.errors.append(
                    f"Indivisible task split: {task.title}"
                )

            if (
                task_sessions
                and total_scheduled != task.remaining_minutes
            ):
                result.errors.append(
                    f"Incomplete indivisible task: {task.title}"
                )

        else:

            for session in task_sessions:

                if (
                    session.duration_minutes
                    < task.min_session_minutes
                    and task.remaining_minutes
                    >= task.min_session_minutes
                ):
                    result.errors.append(
                        f"Session too short: {task.title}"
                    )

        if total_scheduled < task.remaining_minutes:

            missing = (
                task.remaining_minutes - total_scheduled
            )

            result.warnings.append(
                f"{task.title}: {missing} minutes "
                f"remain unscheduled."
            )

    # بررسی زمان تخصیص‌نیافته گزارش‌شده
    if unscheduled_minutes is not None:

        for task_id in unscheduled_minutes:

            if task_id not in task_map:
                result.errors.append(
                    f"Unknown unscheduled task: {task_id}"
                )

        for task in tasks:

            total_scheduled = sum(
                session.duration_minutes
                for session in sessions
                if session.task_id == task.id
            )

            expected = task.remaining_minutes - total_scheduled

            reported = unscheduled_minutes.get(task.id, 0)

            if reported != expected:
                result.errors.append(
                    f"Unscheduled time mismatch: {task.title} | "
                    f"Expected: {expected} | Reported: {reported}"
                )

    
    return result