
from dataclasses import dataclass, field
from datetime import date
from uuid import uuid4


@dataclass
class Task:
    title: str
    deadline: date
    estimated_minutes: int
    indivisible: bool = False
    min_session_minutes: int = 30
    id: str = field(default_factory=lambda: str(uuid4()))
    remaining_minutes: int = field(init=False)

    def __post_init__(self):
        if self.min_session_minutes <= 0:
            raise ValueError("Minimum session duration must be positive.")
        if not self.title.strip():
            raise ValueError("Task title cannot be empty.")

        if self.estimated_minutes <= 0:
            raise ValueError("Estimated time must be positive.")

        self.remaining_minutes = self.estimated_minutes

    def complete_minutes(self, minutes: int):
        if minutes <= 0:
            raise ValueError("Minutes must be positive.")

        if minutes > self.remaining_minutes:
            raise ValueError("Completed time exceeds remaining time.")

        self.remaining_minutes -= minutes

    @property
    def is_completed(self) -> bool:
        return self.remaining_minutes == 0
