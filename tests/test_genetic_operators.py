import pytest

from scheduler.chromosome import Chromosome
from scheduler.population import create_population
from scheduler.selection import tournament_selection
from scheduler.crossover import order_crossover
from scheduler.mutation import swap_mutation


@pytest.fixture
def genes():
    return ["1", "2", "3", "4", "5"]


# 1. تولید کروموزوم تصادفی
def test_random_chromosome(genes):

    chromosome = Chromosome.random(genes)

    assert len(chromosome.genes) == len(genes)
    assert set(chromosome.genes) == set(genes)


# 2. مستقل بودن کپی کروموزوم
def test_chromosome_copy(genes):

    original = Chromosome(genes=genes.copy())
    copied = original.copy()

    copied.genes[0] = "changed"

    assert original.genes == genes
    assert copied.genes != original.genes


# 3. تولید جمعیت اولیه
def test_create_population(genes):

    population = create_population(
        task_ids=genes,
        population_size=10
    )

    assert len(population) == 10

    for chromosome in population:
        assert len(chromosome.genes) == len(genes)
        assert set(chromosome.genes) == set(genes)


# 4. جلوگیری از جمعیت نامعتبر
def test_invalid_population_size():

    with pytest.raises(ValueError):
        create_population(
            task_ids=["1", "2"],
            population_size=0
        )


# 5. انتخاب بهترین والد در تورنمنت کامل
def test_tournament_selection():

    population = [
        (Chromosome(["1", "2", "3"]), 30.0),
        (Chromosome(["2", "1", "3"]), 10.0),
        (Chromosome(["3", "2", "1"]), 20.0)
    ]

    winner = tournament_selection(
        evaluated_population=population,
        tournament_size=3
    )

    assert winner.genes == ["2", "1", "3"]


# 6. جلوگیری از انتخاب تورنمنت نامعتبر
def test_invalid_tournament_size():

    population = [
        (Chromosome(["1", "2"]), 10.0)
    ]

    with pytest.raises(ValueError):
        tournament_selection(
            evaluated_population=population,
            tournament_size=2
        )


# 7. ترکیب والدین
def test_order_crossover(genes):

    parent1 = Chromosome(genes.copy())
    parent2 = Chromosome(genes[::-1])

    child = order_crossover(parent1, parent2)

    assert len(child.genes) == len(genes)
    assert set(child.genes) == set(genes)

    assert parent1.genes == genes
    assert parent2.genes == genes[::-1]


# 8. جلوگیری از ترکیب والدین نامعتبر
def test_invalid_crossover():

    parent1 = Chromosome(["1", "2", "3"])
    parent2 = Chromosome(["1", "2", "4"])

    with pytest.raises(ValueError):
        order_crossover(parent1, parent2)


# 9. جهش با احتمال صفر
def test_mutation_zero_rate(genes):

    original = Chromosome(genes.copy())

    mutant = swap_mutation(
        original,
        mutation_rate=0
    )

    assert mutant.genes == original.genes
    assert mutant is not original


# 10. جهش با احتمال صد درصد
def test_mutation_full_rate(genes):

    original = Chromosome(genes.copy())

    mutant = swap_mutation(
        original,
        mutation_rate=1
    )

    assert mutant.genes != original.genes
    assert set(mutant.genes) == set(genes)
    assert len(mutant.genes) == len(genes)

    # کروموزوم اصلی نباید تغییر کند
    assert original.genes == genes


# 11. جلوگیری از نرخ جهش نامعتبر
@pytest.mark.parametrize("rate", [-0.1, 1.1])
def test_invalid_mutation_rate(rate):

    chromosome = Chromosome(["1", "2", "3"])

    with pytest.raises(ValueError):
        swap_mutation(
            chromosome,
            mutation_rate=rate
        )