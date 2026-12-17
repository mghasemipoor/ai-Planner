
from dataclasses import dataclass
from datetime import date, time
from enum import Enum


class WeekDay(Enum):
    SATURDAY = 0
    SUNDAY = 1
    MONDAY = 2
    TUESDAY = 3
    WEDNESDAY = 4
    THURSDAY = 5
    FRIDAY = 6


@dataclass
class TimeSlot:
    start_time: time
    end_time: time

    def __post_init__(self):
        if self.end_time <= self.start_time:
            raise ValueError("End time must be after start time.")

    @property
    def duration_minutes(self) -> int:
        start = self.start_time.hour * 60 + self.start_time.minute
        end = self.end_time.hour * 60 + self.end_time.minute
        return end - start


@dataclass
class Availability:
    weekly_schedule: dict[WeekDay, list[TimeSlot]]
    date_exceptions: dict[date, list[TimeSlot]]

    def get_slots(self, target_date: date) -> list[TimeSlot]:
        if target_date in self.date_exceptions:
            return self.date_exceptions[target_date]

        weekday = WeekDay((target_date.weekday() + 2) % 7)

        return self.weekly_schedule.get(weekday, [])
