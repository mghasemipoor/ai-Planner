from datetime import date

from models.task import Task
from models.availability import Availability, WeekDay
from scheduler.selection import tournament_selection
from scheduler.chromosome import Chromosome
from scheduler.fitness import calculate_fitness
from scheduler.population import create_population
from scheduler.evaluation import evaluate_population
from scheduler.crossover import order_crossover
from scheduler.mutation import swap_mutation
from scheduler.elitism import select_elites
from scheduler.generation import create_next_generation
from scheduler.genetic import run_genetic_algorithm
from scheduler.validator import validate_schedule


start_date = date(2026, 12, 19)

tasks = [
    Task(
        id="1",
        title="تحویل پروژه",
        deadline=date(2026, 12, 20),
        estimated_minutes=300,
        indivisible=True
    ),

    Task(
        id="2",
        title="مطالعه هوش مصنوعی",
        deadline=date(2026, 12, 22),
        estimated_minutes=180
    ),

    Task(
        id="3",
        title="تمرین برنامه‌نویسی",
        deadline=date(2026, 12, 21),
        estimated_minutes=120
    )
]

availability = Availability(
    weekly_schedule={
        WeekDay.SATURDAY: 120,
        WeekDay.SUNDAY: 180,
        WeekDay.MONDAY: 120,
        WeekDay.TUESDAY: 180
    },
    date_exceptions={}
)
from scheduler.rescheduler import reschedule
from scheduler.decoder import decode

# Initial scheduling

best_chromosome, best_fitness = run_genetic_algorithm(
    tasks=tasks,
    availability=availability,
    start_date=start_date,
    population_size=50,
    generations=20,
    elite_count=2,
    tournament_size=3,
    mutation_rate=0.1,
)

result = decode(
    chromosome=best_chromosome,
    tasks=tasks,
    availability=availability,
    start_date=start_date,
)

previous_sessions = result.sessions

print("\nINITIAL SCHEDULE")

for session in previous_sessions:

    task = next(
        t for t in tasks
        if t.id == session.task_id
    )

    print(
        f"{session.session_date} | "
        f"{task.title} | "
        f"{session.duration_minutes} minutes"
    )

    new_task = Task(
    id="4",
    title="مطالعه ریاضی",
    deadline=date(2026, 12, 21),
    estimated_minutes=90,
)

tasks.append(new_task)
new_result, validation, fitness = reschedule(
    tasks=tasks,
    availability=availability,
    start_date=start_date,
    previous_sessions=previous_sessions,
)

# نمایش نتیجه
print("\nRESCHEDULED PLAN")

for session in new_result.sessions:

    task = next(
        t for t in tasks
        if t.id == session.task_id
    )

    print(
        f"{session.session_date} | "
        f"{task.title} | "
        f"{session.duration_minutes} minutes"
    )

print("\nFITNESS:", fitness)

print("\nVALIDATION:", validation.is_valid)

print("\nERRORS")

for error in validation.errors:
    print(error)

print("\nWARNINGS")

for warning in validation.warnings:
    print(warning)

print("\nUNSCHEDULED TASKS")

for task_id, minutes in new_result.unscheduled_minutes.items():

    task = next(
        t for t in tasks
        if t.id == task_id
    )

    print(f"{task.title}: {minutes} minutes")
# chromosomes = [
#     Chromosome(genes=["1", "2", "3"]),
#     Chromosome(genes=["3", "2", "1"]),
#     Chromosome(genes=["2", "1", "3"])
# ]

# for chromosome in chromosomes:

#     fitness = calculate_fitness(
#         chromosome=chromosome,
#         tasks=tasks,
#         availability=availability,
#         start_date=start_date
#     )

#     print("\n" + "=" * 40)
#     print("CHROMOSOME:", chromosome.genes)
#     print("FITNESS:", round(fitness, 4))

# task_ids = [
#     task.id
#     for task in tasks
#     if not task.is_completed
# ]

# population = create_population(
#     task_ids=task_ids,
#     population_size=10
# )

# print("\nINITIAL POPULATION")

# for i, chromosome in enumerate(population, start=1):

#     print(
#         f"Chromosome {i}:",
#         chromosome.genes
#     )

# evaluated_population = evaluate_population(
#     population=population,
#     tasks=tasks,
#     availability=availability,
#     start_date=start_date,
# )

# print("\nEVALUATED POPULATION")

# for i, (chromosome, fitness) in enumerate(
#     evaluated_population,
#     start=1,
# ):

#     print(
#         f"{i}. {chromosome.genes}"
#         f" | Fitness: {fitness:.3f}"
#     )


# best_chromosome, best_fitness = evaluated_population[0]

# print("\nBEST CHROMOSOME")

# print("Genes:", best_chromosome.genes)
# print("Fitness:", best_fitness)

# parent1 = tournament_selection(
#     evaluated_population,
#     tournament_size=3
# )

# parent2 = tournament_selection(
#     evaluated_population,
#     tournament_size=3
# )

# print("\nSELECTED PARENTS")

# print("Parent 1:", parent1.genes)
# print("Parent 2:", parent2.genes)

# child = order_crossover(
#     parent1=parent1,
#     parent2=parent2,
# )

# print("\nCROSSOVER")
# print("Parent 1:", parent1.genes)
# print("Parent 2:", parent2.genes)
# print("Child:", child.genes)

# print(
#     "Child Fitness:",
#     calculate_fitness(
#         chromosome=child,
#         tasks=tasks,
#         availability=availability,
#         start_date=start_date,
#     )
# )

# mutant = swap_mutation(child, mutation_rate=1.0)

# print("\nMUTATION")
# print("Before:", child.genes)
# print("After:", mutant.genes)

# print(
#     "Mutant Fitness:",
#     calculate_fitness(
#         chromosome=mutant,
#         tasks=tasks,
#         availability=availability,
#         start_date=start_date,
#     )
# )

# elites = select_elites(
#     evaluated_population=evaluated_population,
#     elite_count=2,
# )

# print("\nELITE CHROMOSOMES")

# for i, elite in enumerate(elites, start=1):

#     print(
#         f"Elite {i}: {elite.genes}"
#         f" | Fitness: {evaluated_population[i - 1][1]:.3f}"
#     )

# next_generation = create_next_generation(
#     evaluated_population=evaluated_population,
#     elite_count=2,
#     tournament_size=3,
#     mutation_rate=0.1,
# )

# print("\nNEXT GENERATION")

# for i, chromosome in enumerate(next_generation, start=1):
#     print(f"Chromosome {i}: {chromosome.genes}")

# print("\nPopulation size:", len(next_generation))

# best_chromosome, best_fitness = run_genetic_algorithm(
#     tasks=tasks,
#     availability=availability,
#     start_date=start_date,
#     population_size=50,
#     generations=20,
#     elite_count=2,
#     tournament_size=3,
#     mutation_rate=0.1,
# )

# print("\nFINAL RESULT")
# print("Best Genes:", best_chromosome.genes)
# print("Best Fitness:", best_fitness)

# from scheduler.decoder import decode

# result = decode(
#     chromosome=best_chromosome,
#     tasks=tasks,
#     availability=availability,
#     start_date=start_date,
# )

# validation = validate_schedule(
#     tasks=tasks,
#     sessions=result.sessions,
#     availability=availability,
#     start_date=start_date,
#     unscheduled_minutes=result.unscheduled_minutes
# )

# print("\nVALIDATION")
# print("Is Valid:", validation.is_valid)

# print("\nERRORS")
# for error in validation.errors:
#     print(error)

# print("\nWARNINGS")
# for warning in validation.warnings:
#     print(warning)

# print("\nFINAL SCHEDULE")

# for session in result.sessions:
#     task = next(
#         t for t in tasks
#         if t.id == session.task_id
#     )

#     print(
#         f"{session.session_date} | "
#         f"{task.title} | "
#         f"{session.duration_minutes} minutes"
#     )

# print("\nUNSCHEDULED TASKS")

# for task_id, minutes in result.unscheduled_minutes.items():
#     task = next(t for t in tasks if t.id == task_id)

#     print(
#         f"{task.title}: "
#         f"{minutes} minutes"
#     )