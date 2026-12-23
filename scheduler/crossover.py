import random

from scheduler.chromosome import Chromosome


def order_crossover(
    parent1: Chromosome,
    parent2: Chromosome,
) -> Chromosome:

    size = len(parent1.genes)

    if (
        size != len(parent2.genes)
        or len(set(parent1.genes)) != size
        or set(parent1.genes) != set(parent2.genes)
    ):
        raise ValueError("Parents must contain the same unique genes")

    if size < 2:
        return parent1.copy()

    start, end = sorted(
        random.sample(range(size), 2)
    )

    # حفظ بخشی از والد اول
    child = parent1.genes[start:end + 1]

    # خواندن والد دوم از بعد نقطه برش
    remaining = (
        parent2.genes[end + 1:]
        + parent2.genes[:end + 1]
    )

    remaining = [
        gene for gene in remaining
        if gene not in child
    ]

    # تکمیل جایگاه‌های خالی به‌صورت چرخشی
    child = (
        remaining[-start:] + child + remaining[:-start]
        if start > 0
        else child + remaining
    )

    return Chromosome(genes=child)