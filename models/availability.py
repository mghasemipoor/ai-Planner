from dataclasses import dataclass
from datetime import date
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
class Availability:
    weekly_schedule: dict[WeekDay, int]
    date_exceptions: dict[date, int]

    def get_capacity(self, target_date: date) -> int:

        if target_date in self.date_exceptions:
            return self.date_exceptions[target_date]

        weekday = WeekDay(
            (target_date.weekday() + 2) % 7
        )

        return self.weekly_schedule.get(weekday, 0)