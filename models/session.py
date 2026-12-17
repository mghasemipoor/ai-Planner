
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from uuid import uuid4


class SessionStatus(Enum):
    COMPLETED = "completed"
    UNKNOWN = "unknown"
    NOT_DONE = "not_done"


@dataclass
class Session:
    task_id: str
    start_time: datetime
    end_time: datetime

    id: str = field(default_factory=lambda: str(uuid4()))
    status: SessionStatus = SessionStatus.UNKNOWN

    def __post_init__(self):
        if self.end_time <= self.start_time:
            raise ValueError("End time must be after start time.")

    @property
    def duration_minutes(self) -> int:
        duration = self.end_time - self.start_time
        return int(duration.total_seconds() // 60)

    def mark_completed(self):
        self.status = SessionStatus.COMPLETED

    def mark_not_done(self):
        self.status = SessionStatus.NOT_DONE

    def mark_unknown(self):
        self.status = SessionStatus.UNKNOWN
