from datetime import date, timedelta

from models.task import Task
from models.session import Session, SessionStatus
from models.availability import Availability

from scheduler.chromosome import Chromosome
from scheduler.decoder import decode

from greedy.planner import PlanningResult
# 1. جریمه محدودیت‌های سخت

def calculate_hard_penalty(
    result: PlanningResult,
    tasks: list[Task],
    daily_capacities: dict[date, int],
) -> float:

    task_map = {task.id: task for task in tasks}

    daily_used = {}
    task_allocated = {}
    task_sessions = {}

    penalty = 0.0

    for session in result.sessions:

        task = task_map[session.task_id]
        day = session.session_date
        minutes = session.duration_minutes

        daily_used[day] = (
            daily_used.get(day, 0) + minutes
        )

        task_allocated[task.id] = (
            task_allocated.get(task.id, 0) + minutes
        )

        task_sessions[task.id] = (
            task_sessions.get(task.id, 0) + 1
        )

        # عدم زمان‌بندی بعد از Deadline
        if day > task.deadline:
            penalty += minutes

    # عدم تجاوز از ظرفیت روزانه
    for day, used in daily_used.items():

        capacity = daily_capacities.get(day, 0)

        if used > capacity:
            penalty += used - capacity

    # بررسی محدودیت‌های فعالیت
    for task_id, allocated in task_allocated.items():

        task = task_map[task_id]

        # عدم تخصیص بیشتر از زمان باقی‌مانده
        if allocated > task.remaining_minutes:
            penalty += allocated - task.remaining_minutes

        # فعالیت تقسیم‌ناپذیر
        if task.indivisible:

            count = task_sessions[task_id]

            if count > 1:
                penalty += (count - 1) * 60

            if allocated != task.remaining_minutes:
                penalty += abs(
                    task.remaining_minutes - allocated
                )

    return penalty


# 2. جریمه زمان تخصیص‌نیافته

def calculate_unallocated_penalty(
    result: PlanningResult,
) -> float:

    return sum(result.unscheduled_minutes.values())


# 3. تعادل بار روزانه

def calculate_balance_penalty(
    result: PlanningResult,
    daily_capacities: dict[date, int],
) -> float:

    daily_used = {}

    for session in result.sessions:

        day = session.session_date

        daily_used[day] = (
            daily_used.get(day, 0)
            + session.duration_minutes
        )

    loads = []

    for day, capacity in daily_capacities.items():

        if capacity <= 0:
            continue

        used = daily_used.get(day, 0)

        loads.append(used / capacity)

    if not loads:
        return 0.0

    average = sum(loads) / len(loads)

    variance = sum(
        (load - average) ** 2
        for load in loads
    ) / len(loads)

    return variance


# 4. ثبات نسبت به برنامه قبلی

def calculate_stability_penalty(
    result: PlanningResult,
    previous_sessions: list[Session] | None,
    tasks: list[Task],
    start_date: date,
) -> float:

    if previous_sessions is None:
        return 0.0

    active_ids = {
        task.id
        for task in tasks
        if not task.is_completed
    }

    previous_map = {}
    current_map = {}

    # فقط جلسات نامشخص امروز و آینده
    for session in previous_sessions:

        if session.task_id not in active_ids:
            continue

        if session.status != SessionStatus.UNKNOWN:
            continue

        if session.session_date < start_date:
            continue

        key = (
            session.task_id,
            session.session_date,
        )

        previous_map[key] = (
            previous_map.get(key, 0)
            + session.duration_minutes
        )

    previous_task_ids = {
        task_id
        for task_id, day in previous_map
    }

    # برنامه جدید
    for session in result.sessions:

        if session.task_id not in previous_task_ids:
            continue

        key = (
            session.task_id,
            session.session_date,
        )

        current_map[key] = (
            current_map.get(key, 0)
            + session.duration_minutes
        )

    keys = set(previous_map) | set(current_map)

    difference = sum(
        abs(
            current_map.get(key, 0)
            - previous_map.get(key, 0)
        )
        for key in keys
    )

    return difference / 2
# 5. محاسبه Fitness نهایی

# 5. محاسبه Fitness نهایی

def calculate_fitness(
    chromosome: Chromosome,
    tasks: list[Task],
    availability: Availability,
    start_date: date,
    previous_sessions: list[Session] | None = None,
) -> float:

    # تبدیل کروموزوم به برنامه زمانی
    result = decode(
        chromosome=chromosome,
        tasks=tasks,
        availability=availability,
        start_date=start_date,
        previous_sessions=previous_sessions,
    )

    active_tasks = [
        task for task in tasks
        if not task.is_completed
    ]

    daily_capacities = {}

    if active_tasks:

        last_date = max(
            task.deadline for task in active_tasks
        )

        current_date = start_date

        while current_date <= last_date:

            daily_capacities[current_date] = (
                availability.get_capacity(current_date)
            )

            current_date += timedelta(days=1)

    # کسر زمان جلسات انجام‌شده از ظرفیت روزانه
    for session in previous_sessions or []:

        if (
            session.status == SessionStatus.COMPLETED
            and session.session_date in daily_capacities
        ):

            day = session.session_date

            daily_capacities[day] = max(
                0,
                daily_capacities[day]
                - session.duration_minutes
            )

    hard = calculate_hard_penalty(
        result,
        tasks,
        daily_capacities
    )

    unallocated = calculate_unallocated_penalty(
        result
    )

    balance = calculate_balance_penalty(
        result,
        daily_capacities
    )

    stability = calculate_stability_penalty(
        result=result,
        previous_sessions=previous_sessions,
        tasks=tasks,
        start_date=start_date,
    )

    fitness = (
        1000000 * hard
        + 100 * unallocated
        + 10 * balance
        + stability
    )

    return fitness