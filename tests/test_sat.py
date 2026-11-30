import itertools
import random

import pytest

from informed_search import sat


def satisfiable(cnf: sat.CNF, fixed: dict[int, bool]) -> bool:
    # brute force over the variables that are not fixed
    free = [v for v in range(1, cnf.num_vars + 1) if v not in fixed]
    for values in itertools.product([False, True], repeat=len(free)):
        assignment = [False] * (cnf.num_vars + 1)
        for v, value in {**fixed, **dict(zip(free, values, strict=True))}.items():
            assignment[v] = value
        if not sat.unsatisfied(cnf, assignment):
            return True
    return False


@pytest.mark.parametrize("n, k", [(3, 1), (4, 2), (5, 2), (5, 3), (4, 0), (3, 3)])
def test_sequential_counter_allows_exactly_the_assignments_with_at_most_k_true(n, k):
    cnf = sat.CNF()
    xs = [cnf.new_var() for _ in range(n)]
    cnf.at_most(xs, k, "test")

    for values in itertools.product([False, True], repeat=n):
        fixed = dict(zip(xs, values, strict=True))
        assert satisfiable(cnf, fixed) == (sum(values) <= k)


def test_dimacs_round_trip():
    cnf = sat.CNF(num_vars=3)
    cnf.add([1, -2], "a")
    cnf.add([2, 3, -1], "b")
    text = sat.to_dimacs(cnf, ["a comment"])

    assert text.splitlines()[:2] == ["c a comment", "p cnf 3 2"]
    assert sat.parse_dimacs(text).clauses == cnf.clauses


def random_3sat(num_vars: int, num_clauses: int, seed: int) -> sat.CNF:
    # satisfiable on purpose: every clause has a literal that agrees with a hidden assignment
    rng = random.Random(seed)
    hidden = [rng.random() < 0.5 for _ in range(num_vars + 1)]
    cnf = sat.CNF(num_vars=num_vars)
    while len(cnf.clauses) < num_clauses:
        clause = [v if rng.random() < 0.5 else -v for v in rng.sample(range(1, num_vars + 1), 3)]
        if any(sat.is_true(lit, hidden) for lit in clause):
            cnf.add(clause, "3-sat")
    return cnf


@pytest.mark.parametrize("solver", [sat.gsat, sat.walksat])
def test_solvers_find_a_model_of_a_satisfiable_formula(solver):
    cnf = random_3sat(40, 150, seed=3)
    result = solver(cnf, max_flips=20_000, max_tries=5, seed=1)

    assert result.status == "solved"
    assert sat.unsatisfied(cnf, result.assignment) == []
    assert result.best_unsat == 0


def test_solvers_report_the_limit_on_an_unsatisfiable_formula():
    cnf = sat.CNF(num_vars=1)
    cnf.add([1], "a")
    cnf.add([-1], "a")

    for solver in (sat.gsat, sat.walksat):
        result = solver(cnf, max_flips=100, max_tries=2, seed=1)
        assert result.status == "limit"
        assert result.best_unsat == 1
        assert result.flips == 200


def test_gsat_scores_stay_equal_to_scores_computed_from_scratch():
    cnf = random_3sat(30, 120, seed=5)
    rng = random.Random(2)
    state = sat._State(cnf, rng)
    score = sat._initial_scores(cnf, state)
    for _ in range(200):
        sat._flip_and_rescore(cnf, state, score, rng.randrange(1, cnf.num_vars + 1))
        assert score == sat._initial_scores(cnf, state)
        assert sorted(state.unsat) == [
            i for i, c in enumerate(cnf.clauses) if not any(sat.is_true(lit, state.value) for lit in c)
        ]
