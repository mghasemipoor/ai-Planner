from models.task import Task
from models.session import Session, SessionStatus


def complete_session(
    session: Session,
    task: Task,
):

    if session.task_id != task.id:
        raise ValueError("Session does not belong to this task.")

    if session.status == SessionStatus.COMPLETED:
        return

    task.complete_minutes(session.duration_minutes)

    session.mark_completed()


def mark_session_not_done(
    session: Session,
):

    if session.status == SessionStatus.COMPLETED:
        raise ValueError("Completed session cannot be marked as not done.")

    session.mark_not_done()