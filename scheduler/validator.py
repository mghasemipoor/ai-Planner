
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
    start_date: date
) -> ValidationResult:

    result = ValidationResult()

    task_map = {task.id: task for task in tasks}

    # بررسی وجود فعالیت مربوط به هر جلسه
    for session in sessions:
        if session.task_id not in task_map:
            result.errors.append(
                f"Session {session.id}: task does not exist."
            )

    # بررسی مدت و بازه زمانی جلسات
    for session in sessions:

        if session.end_time <= session.start_time:
            result.errors.append(
                f"Session {session.id}: invalid time interval."
            )

        if session.duration_minutes <= 0:
            result.errors.append(
                f"Session {session.id}: duration must be positive."
            )

        task = task_map.get(session.task_id)

        if task is None:
            continue

        if task.is_completed:
            result.errors.append(
                f"Task '{task.title}' is completed but has a session."
            )

        if session.start_time.date() > task.deadline:
            result.errors.append(
                f"Task '{task.title}' has a session after its deadline."
            )

        # بررسی قرار گرفتن جلسه در ساعات آزاد
        day_slots = availability.get_slots(session.start_time.date())

        fits_in_slot = any(
            session.start_time.time() >= slot.start_time
            and session.end_time.time() <= slot.end_time
            for slot in day_slots
        )

        if not fits_in_slot:
            result.errors.append(
                f"Task '{task.title}': session is outside availability."
            )

    # بررسی هم‌پوشانی جلسات
    sorted_sessions = sorted(
        sessions,
        key=lambda session: session.start_time
    )

    for i in range(len(sorted_sessions) - 1):

        current = sorted_sessions[i]
        following = sorted_sessions[i + 1]

        if current.end_time > following.start_time:
            result.errors.append(
                "Two sessions overlap: "
                f"{current.id} and {following.id}."
            )

    # بررسی تعداد و مدت جلسات هر فعالیت
    for task in tasks:

        task_sessions = [
            session for session in sessions
            if session.task_id == task.id
        ]

        if task.is_completed and task_sessions:
            continue

        if task.indivisible and len(task_sessions) > 1:
            result.errors.append(
                f"Indivisible task '{task.title}' "
                "has more than one session."
            )

        for session in task_sessions:

            if (
                not task.indivisible
                and session.duration_minutes < task.min_session_minutes
                and task.remaining_minutes >= task.min_session_minutes
            ):
                result.errors.append(
                    f"Task '{task.title}' has a session shorter "
                    f"than {task.min_session_minutes} minutes."
                )

    return result
