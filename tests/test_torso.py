import itertools
import random

import pytest

from informed_search import torso, torso_search

# the example graph of the challenge page and its example decision vector
EXAMPLE_VECTOR = [0, 1, 2, 4, 5, 3, 6, 8, 9, 7, 6]


def test_example_vector_has_torso_size_4_and_width_2():
    graph = torso.load("example")

    assert torso.fitness(graph, EXAMPLE_VECTOR) == (2, 6)


def test_out_degrees_count_fill_in_edges():
    # path 0 - 1 - 2: eliminating 1 first joins 0 and 2
    graph = torso.parse("0 1\n1 2\n")

    assert torso.out_degrees(graph, [1, 0, 2]) == [2, 1, 0]
    assert torso.out_degrees(graph, [0, 1, 2]) == [1, 1, 0]


def test_width_above_500_is_scored_as_501():
    star = torso.parse("\n".join(f"0 {v}" for v in range(1, 600)))
    order = list(range(600))  # the centre first: 599 later neighbours

    assert torso.fitness(star, order + [300]) == (501, 300)
    assert torso.front_of(torso.out_degrees(star, order)) == [(501, 0)]


@pytest.mark.parametrize("vector", [[0, 1, 2, 3], [0, 0, 1, 2], [0, 1, 2, 9]])
def test_fitness_rejects_bad_vectors(vector):
    graph = torso.parse("0 1\n1 2\n")

    with pytest.raises(ValueError):
        torso.fitness(graph, vector)


def test_front_gives_the_smallest_t_for_every_width():
    degrees = [2, 2, 2, 2, 3, 3, 2, 2, 3, 2, 1, 0]

    assert torso.front_of(degrees) == [(0, 11), (1, 10), (2, 9), (3, 0)]


def test_hypervolume_by_hand():
    # strips: (1-0)*(12-11) + (2-1)*(12-10) + (3-2)*(12-9) + (12-3)*(12-0) = 1 + 2 + 3 + 108
    points = [(0, 11), (1, 10), (2, 9), (3, 0)]

    assert torso.hypervolume(points, 12) == 114
    # a dominated point and a point outside the reference box add nothing
    assert torso.hypervolume(points + [(5, 5), (12, 0)], 12) == 114


def test_keep_best_drops_the_smallest_share():
    points = [(0, 11), (1, 10), (2, 9), (3, 0)]

    assert torso.keep_best(points, 12, k=3) == [(1, 10), (2, 9), (3, 0)]
    assert torso.keep_best(points, 12, k=10) == points


def test_best_points_is_the_best_choice_of_k_points():
    rng = random.Random(1)
    for _ in range(200):
        n, m, k = 30, rng.randint(1, 8), rng.randint(1, 4)
        widths, thresholds = sorted(rng.sample(range(n), m)), sorted(rng.sample(range(n), m), reverse=True)
        points = list(zip(widths, thresholds, strict=True))
        best = max(
            torso.hypervolume(list(subset), n)
            for size in range(1, min(k, m) + 1)
            for subset in itertools.combinations(points, size)
        )
        assert torso.hypervolume(torso.best_points(points, n, k), n) == best


def test_submission_is_at_least_as_good_as_the_search_score():
    graph = torso.load("medium")
    order = torso.min_degree_order(graph)
    vectors = torso.submission(graph, order)

    assert len(vectors) == torso.MAX_VECTORS
    assert torso.evaluate_submission(graph, vectors) >= torso.score(graph, order)
    with pytest.raises(ValueError):
        torso.evaluate_submission(graph, vectors * 2)


def test_min_degree_order_is_a_permutation_and_keeps_easy_under_the_cap():
    graph = torso.load("easy")
    order = torso.min_degree_order(graph, random.Random(3))

    assert sorted(order) == list(range(graph.n))
    assert max(torso.out_degrees(graph, order)) <= torso.MAX_WIDTH


def test_min_degree_is_optimal_on_the_example_tree():
    graph = torso.load("example")

    assert torso.front_of(torso.out_degrees(graph, torso.min_degree_order(graph))) == [(0, 9), (1, 0)]


def test_order_crossover_on_the_textbook_example():
    # parents (1 2 3 | 4 5 6 7 | 8 9) and (4 5 2 | 1 8 7 6 | 9 3) give (2 1 8 4 5 6 7 9 3)
    mother, father = [1, 2, 3, 4, 5, 6, 7, 8, 9], [4, 5, 2, 1, 8, 7, 6, 9, 3]

    child = torso_search.order_crossover(mother, father, random.Random(1), cuts=(3, 7))

    assert child == [2, 1, 8, 4, 5, 6, 7, 9, 3]


def test_order_crossover_gives_a_permutation():
    rng = random.Random(4)
    mother, father = list(range(20)), list(range(19, -1, -1))

    assert sorted(torso_search.order_crossover(mother, father, rng)) == mother


def test_a_move_always_changes_the_order_and_stays_in_the_window():
    rng = random.Random(2)
    order = list(range(12))
    for _ in range(500):
        neighbour, vertex = torso_search.random_move(order, rng)
        assert neighbour != order
        assert abs(neighbour.index(vertex) - order.index(vertex)) <= torso_search.WINDOW


@pytest.mark.parametrize("key", list(torso_search.METHODS))
def test_methods_never_end_worse_than_the_start_and_respect_the_budget(key):
    graph = torso.load("easy")
    start = torso.min_degree_order(graph)
    run = torso_search.METHODS[key](graph, start, budget=60, seed=1)

    assert run.best_score >= run.start_score
    assert run.evaluations == 60
    assert run.best_score == torso.score(graph, run.best_order)
