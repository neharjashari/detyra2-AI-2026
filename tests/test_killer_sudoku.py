import pytest

from informed_search import killer_sudoku as killer

PUZZLES = [(name, p) for level in killer.LEVELS for name, p in killer.load_puzzles(level)]
METHODS = [(False, False), (True, False), (True, True)]


def test_every_level_has_puzzles():
    assert all(killer.load_puzzles(level) for level in killer.LEVELS)


@pytest.mark.parametrize("name, puzzle", PUZZLES)
def test_forward_checking_with_mrv_solves_every_bundled_puzzle(name, puzzle):
    result = killer.solve(puzzle)

    assert result.status == "solved"
    assert killer.is_solution(puzzle, result.solution)
    assert killer.objective(puzzle, result.solution) == 0


@pytest.mark.parametrize("fc, mrv", METHODS)
def test_all_methods_find_the_same_unique_solution(fc, mrv):
    puzzle = killer.load_puzzles("easy")[0][1]
    reference = killer.solve(puzzle).solution

    assert killer.solve(puzzle, forward_checking=fc, mrv=mrv).solution == reference


def test_bundled_puzzles_have_a_unique_solution():
    for _, puzzle in killer.load_puzzles("easy") + killer.load_puzzles("medium"):
        assert killer.has_unique_solution(puzzle)


def cages(puzzle):
    return {(tuple(cage.cells), cage.total) for cage in puzzle.cages}


def test_generator_is_reproducible():
    bundled = killer.parse((killer.DATA_DIR / "easy-1.txt").read_text(encoding="utf-8"))

    assert cages(killer.generate("easy", seed=1)) == cages(bundled)


def test_more_than_52_cages_can_be_written_and_read():
    puzzle = killer.generate("easy", seed=9)

    assert len(puzzle.cages) > 52
    assert cages(killer.parse(killer.to_text(puzzle))) == cages(puzzle)


def test_text_format_round_trip():
    puzzle = killer.load_puzzles("hard")[0][1]

    assert cages(killer.parse(killer.to_text(puzzle))) == cages(puzzle)


@pytest.mark.parametrize(
    "text",
    [
        "abc",  # too short
        "\n".join(["a" * 9] * 9) + "\na 404\n",  # the sums must add up to 405
        "\n".join(["ab" * 4 + "a"] + ["b" * 9] * 8) + "\na 10\nb 395\n",  # cage a is in two pieces
    ],
)
def test_parse_rejects_bad_puzzles(text):
    with pytest.raises(ValueError):
        killer.parse(text)


@pytest.mark.parametrize(
    "total, cells, used, expected",
    [
        (3, 2, set(), True),  # 1 + 2
        (2, 2, set(), False),  # two different digits are at least 1 + 2
        (17, 2, set(), True),  # 8 + 9
        (18, 2, set(), False),  # 9 + 9 is not allowed
        (10, 2, {1, 9}, True),  # 2 + 8
        (5, 2, {1, 2}, False),  # smallest is 3 + 4
        (0, 0, {4}, True),
    ],
)
def test_cage_can_reach(total, cells, used, expected):
    assert killer.cage_can_reach(total, cells, used) == expected


def test_mrv_needs_forward_checking():
    with pytest.raises(ValueError):
        killer.solve(PUZZLES[0][1], forward_checking=False, mrv=True)


def test_node_limit_stops_plain_backtracking():
    puzzle = killer.load_puzzles("expert")[0][1]
    result = killer.solve(puzzle, forward_checking=False, mrv=False, node_limit=1_000)

    assert result.status == "limit"
    assert result.nodes == 1_001
