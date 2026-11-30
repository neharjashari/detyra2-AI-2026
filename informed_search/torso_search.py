"""Problem 4: local search for Torso Decompositions.

A solution is an elimination order; its evaluation is torso.score() (hypervolume
of its best 20 points, larger is better). Every method starts from the greedy
min-degree order and gets the same budget of evaluations.
Explained in docs/04-torso.md.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from . import torso
from .common import Timer

WINDOW = 10  # a move shifts one vertex by at most this many positions


@dataclass
class Run:
    method: str
    best_order: list[int]
    best_score: int
    start_score: int
    after_start: int = 0  # best score once the start solution(s) are built: for the GA, its first population
    evaluations: int = 0
    accepted: int = 0  # moves to a new current solution
    history: list[tuple[int, int]] = field(
        default_factory=list
    )  # (evaluations, best score) when best improves
    elapsed: float = 0.0


class Evaluator:
    """Counts the evaluations and remembers the best order seen."""

    def __init__(self, graph: torso.Graph, method: str, start: list[int]):
        self.graph = graph
        self.timer = Timer()
        score = torso.score(graph, start)
        self.run = Run(method, list(start), score, score, score, evaluations=1, history=[(1, score)])

    def __call__(self, order: list[int]) -> int:
        value = torso.score(self.graph, order)
        self.run.evaluations += 1
        if value > self.run.best_score:
            self.run.best_order, self.run.best_score = list(order), value
            self.run.history.append((self.run.evaluations, value))
        return value

    def finish(self) -> Run:
        self.run.elapsed = self.timer.elapsed()
        return self.run


def random_move(order: list[int], rng: random.Random) -> tuple[list[int], int]:
    """Neighbour: take the vertex at a random position i and put it back at a position j near i."""
    n = len(order)
    i = rng.randrange(n)
    j = min(n - 1, max(0, i + rng.choice([d for d in range(-WINDOW, WINDOW + 1) if d])))
    neighbour = list(order)
    vertex = neighbour.pop(i)
    neighbour.insert(j, vertex)
    return neighbour, vertex


def hill_climbing(graph: torso.Graph, start: list[int], budget: int, seed: int) -> Run:
    """Stochastic hill climbing: try a random neighbour, keep it when it is not worse."""
    rng = random.Random(seed)
    evaluate = Evaluator(graph, "hill climbing", start)
    current, current_score = list(start), evaluate.run.start_score
    while evaluate.run.evaluations < budget:
        neighbour, _ = random_move(current, rng)
        value = evaluate(neighbour)
        if value >= current_score:  # equal is accepted too, so the search can cross flat regions
            current, current_score = neighbour, value
            evaluate.run.accepted += 1
    return evaluate.finish()


def simulated_annealing(graph: torso.Graph, start: list[int], budget: int, seed: int) -> Run:
    """Simulated annealing: a worse neighbour is accepted with probability exp(delta / T).

    T starts so that an average worsening move is accepted with probability 0.5 and
    is multiplied by alpha after every evaluation until it is 1000 times smaller.
    """
    rng = random.Random(seed)
    evaluate = Evaluator(graph, "simulated annealing", start)
    current, current_score = list(start), evaluate.run.start_score
    samples = [current_score - evaluate(random_move(current, rng)[0]) for _ in range(20)]
    worse = [d for d in samples if d > 0] or [1]
    temperature = (sum(worse) / len(worse)) / math.log(2)
    alpha = (1 / 1000) ** (1 / max(1, budget))
    while evaluate.run.evaluations < budget:
        neighbour, _ = random_move(current, rng)
        value = evaluate(neighbour)
        delta = value - current_score
        if delta >= 0 or rng.random() < math.exp(delta / temperature):
            current, current_score = neighbour, value
            evaluate.run.accepted += 1
        temperature *= alpha
    return evaluate.finish()


def tabu_search(
    graph: torso.Graph, start: list[int], budget: int, seed: int, candidates: int = 10, tenure: int = 7
) -> Run:
    """Tabu search: look at a sample of neighbours and move to the best one that is not tabu, even if worse.

    The tabu list holds the vertices moved in the last `tenure` iterations. A tabu
    move is still allowed when it gives a new best solution (aspiration).
    """
    rng = random.Random(seed)
    evaluate = Evaluator(graph, "tabu search", start)
    current = list(start)
    tabu: list[int] = []
    while evaluate.run.evaluations + candidates <= budget:
        best_neighbour, best_value, best_vertex = None, None, None
        for _ in range(candidates):
            best_before = evaluate.run.best_score
            neighbour, vertex = random_move(current, rng)
            value = evaluate(neighbour)
            allowed = vertex not in tabu or value > best_before
            if allowed and (best_value is None or value > best_value):
                best_neighbour, best_value, best_vertex = neighbour, value, vertex
        if best_neighbour is None:
            continue
        current = best_neighbour
        evaluate.run.accepted += 1
        tabu.append(best_vertex)
        if len(tabu) > tenure:
            tabu.pop(0)
    return evaluate.finish()


def order_crossover(mother: list[int], father: list[int], rng: random.Random) -> list[int]:
    """OX: copy a random slice of the mother, fill the other positions with the father's order."""
    n = len(mother)
    i, j = sorted(rng.sample(range(n + 1), 2))
    child: list[int | None] = [None] * n
    child[i:j] = mother[i:j]
    taken = set(mother[i:j])
    rest = iter(v for v in father if v not in taken)
    return [v if v is not None else next(rest) for v in child]


def genetic_algorithm(
    graph: torso.Graph,
    start: list[int],
    budget: int,
    seed: int,
    population_size: int = 10,
    mutation_rate: float = 0.5,
) -> Run:
    """Genetic algorithm with elitism.

    Population: the min-degree order and min-degree orders with random tie-breaking.
    Each generation: tournament selection of two parents, order crossover, then
    with probability `mutation_rate` the neighbour move as mutation. The best
    individual always survives.
    """
    rng = random.Random(seed)
    evaluate = Evaluator(graph, "genetic algorithm", start)
    population = [(evaluate.run.start_score, list(start))]
    while len(population) < population_size:
        order = torso.min_degree_order(graph, rng)
        population.append((evaluate(order), order))
    evaluate.run.after_start = evaluate.run.best_score

    def tournament() -> list[int]:
        a, b = rng.sample(population, 2)
        return max(a, b, key=lambda item: item[0])[1]

    while evaluate.run.evaluations + population_size - 1 <= budget:
        elite = max(population, key=lambda item: item[0])
        children = [elite]
        while len(children) < population_size:
            child = order_crossover(tournament(), tournament(), rng)
            if rng.random() < mutation_rate:
                child, _ = random_move(child, rng)
            children.append((evaluate(child), child))
        population = children
        evaluate.run.accepted += 1
    return evaluate.finish()


def neighbour_statistics(graph: torso.Graph, order: list[int], samples: int, seed: int) -> dict:
    """An empirical look at the landscape: how many random neighbours are better, equal or worse."""
    rng = random.Random(seed)
    base = torso.score(graph, order)
    deltas = [torso.score(graph, random_move(order, rng)[0]) - base for _ in range(samples)]
    worse = [-d for d in deltas if d < 0]
    return {
        "better": sum(1 for d in deltas if d > 0),
        "equal": sum(1 for d in deltas if d == 0),
        "worse": len(worse),
        "mean_worsening": sum(worse) / len(worse) if worse else 0,
        "largest_worsening": max(worse, default=0),
    }


METHODS = {
    "hc": hill_climbing,
    "sa": simulated_annealing,
    "tabu": tabu_search,
    "ga": genetic_algorithm,
}
METHOD_NAMES = {
    "hc": "hill climbing",
    "sa": "simulated annealing",
    "tabu": "tabu search",
    "ga": "genetic algorithm",
}
