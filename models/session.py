from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from uuid import uuid4


class SessionStatus(Enum):
    COMPLETED = "completed"
    UNKNOWN = "unknown"
    NOT_DONE = "not_done"


@dataclass
class Session:
    task_id: str
    session_date: date
    duration_minutes: int

    id: str = field(default_factory=lambda: str(uuid4()))
    status: SessionStatus = SessionStatus.UNKNOWN

    def __post_init__(self):
        if self.duration_minutes <= 0:
            raise ValueError("Duration must be positive.")

    def mark_completed(self):
        self.status = SessionStatus.COMPLETED

    def mark_not_done(self):
        self.status = SessionStatus.NOT_DONE

    def mark_unknown(self):
        self.status = SessionStatus.UNKNOWN