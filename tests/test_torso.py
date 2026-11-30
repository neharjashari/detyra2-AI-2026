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
    assert (
        torso.hypervolume(points + [(5, 5), (12, 0)], 12) == 114
    )  # dominated and out-of-range points add nothing


def test_keep_best_drops_the_smallest_share():
    points = [(0, 11), (1, 10), (2, 9), (3, 0)]

    assert torso.keep_best(points, 12, k=3) == [(1, 10), (2, 9), (3, 0)]
    assert torso.keep_best(points, 12, k=10) == points


def test_submission_score_matches_the_search_score():
    graph = torso.load("easy")
    order = torso.min_degree_order(graph)
    vectors = torso.submission(graph, order)

    assert len(vectors) <= torso.MAX_VECTORS
    assert torso.evaluate_submission(graph, vectors) == torso.score(graph, order)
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


def test_order_crossover_gives_a_permutation_with_the_mothers_slice():
    rng = random.Random(4)
    mother, father = list(range(20)), list(range(19, -1, -1))
    child = torso_search.order_crossover(mother, father, rng)

    assert sorted(child) == mother
    kept = [i for i in range(20) if child[i] == mother[i]]
    assert kept == list(range(kept[0], kept[-1] + 1))  # one contiguous slice from the mother


@pytest.mark.parametrize("key", list(torso_search.METHODS))
def test_methods_never_end_worse_than_the_start_and_respect_the_budget(key):
    graph = torso.load("easy")
    start = torso.min_degree_order(graph)
    run = torso_search.METHODS[key](graph, start, budget=60, seed=1)

    assert run.best_score >= run.start_score
    assert run.evaluations <= 60
    assert run.best_score == torso.score(graph, run.best_order)
