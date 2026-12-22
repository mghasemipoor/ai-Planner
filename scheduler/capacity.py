from datetime import date

from models.availability import Availability
from models.session import Session, SessionStatus


def get_daily_capacity(
    availability: Availability,
    target_date: date
) -> int:
    """Calculate total available minutes for a date."""

    return availability.get_capacity(target_date)


def get_remaining_capacity(
    availability: Availability,
    target_date: date,
    sessions: list[Session]
) -> int:
    """Calculate remaining daily capacity."""

    total_capacity = get_daily_capacity(
        availability,
        target_date
    )

    occupied_capacity = sum(
        session.duration_minutes
        for session in sessions
        if session.session_date == target_date
        and session.status != SessionStatus.NOT_DONE
    )

    return total_capacity - occupied_capacity