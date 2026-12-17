
from datetime import date

from models.availability import Availability
from models.session import Session, SessionStatus


def _merge_intervals(
    intervals: list[tuple[int, int]]
) -> list[tuple[int, int]]:
    """Merge overlapping or adjacent time intervals."""

    if not intervals:
        return []

    intervals.sort()

    merged = [intervals[0]]

    for start, end in intervals[1:]:
        last_start, last_end = merged[-1]

        if start <= last_end:
            merged[-1] = (last_start, max(last_end, end))
        else:
            merged.append((start, end))

    return merged


def _to_minutes(hour: int, minute: int) -> int:
    return hour * 60 + minute


def get_daily_capacity(
    availability: Availability,
    target_date: date
) -> int:
    """Calculate total available minutes for a specific date."""

    slots = availability.get_slots(target_date)

    intervals = [
        (
            _to_minutes(slot.start_time.hour, slot.start_time.minute),
            _to_minutes(slot.end_time.hour, slot.end_time.minute)
        )
        for slot in slots
    ]

    merged = _merge_intervals(intervals)

    return sum(end - start for start, end in merged)


def get_remaining_capacity(
    availability: Availability,
    target_date: date,
    sessions: list[Session]
) -> int:
    """Calculate free minutes after accounting for existing sessions."""

    slots = availability.get_slots(target_date)

    available_intervals = _merge_intervals([
        (
            _to_minutes(slot.start_time.hour, slot.start_time.minute),
            _to_minutes(slot.end_time.hour, slot.end_time.minute)
        )
        for slot in slots
    ])

    occupied_intervals = []

    for session in sessions:
        if session.start_time.date() != target_date:
            continue

        if session.status == SessionStatus.NOT_DONE:
            continue

        session_start = _to_minutes(
            session.start_time.hour,
            session.start_time.minute
        )

        session_end = _to_minutes(
            session.end_time.hour,
            session.end_time.minute
        )

        for slot_start, slot_end in available_intervals:
            overlap_start = max(session_start, slot_start)
            overlap_end = min(session_end, slot_end)

            if overlap_start < overlap_end:
                occupied_intervals.append(
                    (overlap_start, overlap_end)
                )

    merged_occupied = _merge_intervals(occupied_intervals)

    total_capacity = sum(
        end - start for start, end in available_intervals
    )

    occupied_capacity = sum(
        end - start for start, end in merged_occupied
    )

    return total_capacity - occupied_capacity
