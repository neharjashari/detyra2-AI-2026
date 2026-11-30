import pytest

from informed_search import queens

EXAMPLE = "num(1). num(2). num(3). num(4). block(1,1). block(2,2). block(4,3)."


def test_parse_reads_the_competition_format():
    board = queens.parse("% comment\n" + EXAMPLE)

    assert board.n == 4
    assert board.blocked == {(0, 0), (1, 1), (3, 2)}
    assert board.free[0] == [1, 2, 3]


def test_text_format_round_trip():
    board = queens.parse(EXAMPLE)

    assert queens.parse(queens.to_text(board)) == board


@pytest.mark.parametrize(
    "text", ["block(1,1).", EXAMPLE + " block(5,1).", "num(1). num(2). block(1,1). block(1,2)."]
)
def test_parse_rejects_bad_instances(text):
    with pytest.raises(ValueError):
        queens.parse(text)


def test_bundled_instances_load():
    names = queens.bundled_instances()

    assert "example-4" in names
    assert all(queens.load(name).n >= 4 for name in names)


def test_heuristics_on_a_hand_made_state():
    # rows 1-4 have their queen in columns 1, 0, 0, 0: three queens share column 0
    state = (1, 0, 0, 0)

    # three pairs in column 0 and one anti-diagonal pair: (0, 1) and (1, 0) have r + c = 1
    assert queens.attacking_pairs(state) == 4
    assert queens.attacked_queens(state) == 4
    assert queens.line_excess(state) == 3  # column 0 has 2 extra queens, one anti-diagonal has 1
    assert queens.max_line_excess(state) == 2


def test_astar_solves_the_example_like_the_competition_page():
    board = queens.parse(EXAMPLE)
    result = queens.astar(board, queens.first_free_start(board), queens.max_line_excess)

    assert result.status == "solved"
    assert result.cost == 3
    assert queens.to_answer(result.path[-1]) == "queen(1,3). queen(2,1). queen(3,4). queen(4,2)."


def test_every_step_of_a_path_moves_one_queen_to_a_free_cell():
    board = queens.load("csplib-block-10-30-1")
    result = queens.astar(board, queens.random_start(board, 3), queens.line_excess)

    for before, after in zip(result.path, result.path[1:], strict=False):
        changed = [r for r in range(board.n) if before[r] != after[r]]
        assert len(changed) == 1
        assert (changed[0], after[changed[0]]) not in board.blocked
    assert queens.is_goal(result.path[-1])


@pytest.mark.parametrize("seed", [1, 2])
def test_h4_never_overestimates_and_astar_with_h4_is_optimal(seed):
    board = queens.random_board(6, 0.25, seed)
    exact = queens.exact_costs(board)

    assert all(queens.max_line_excess(state) <= cost for state, cost in exact.items())
    for start_seed in range(5):
        start = queens.random_start(board, start_seed)
        assert queens.astar(board, start, queens.max_line_excess).cost == exact[start]


def test_h4_is_consistent():
    # one move changes h4 by at most 1, the cost of the move
    board = queens.random_board(6, 0.25, seed=3)
    for state in queens.all_states(board):
        value = queens.max_line_excess(state)
        assert all(
            abs(value - queens.max_line_excess(child)) <= 1 for child in queens.successors(board, state)
        )


def test_h1_h2_h3_overestimate_somewhere():
    exact = queens.exact_costs(queens.parse(EXAMPLE))

    for h in (queens.attacking_pairs, queens.attacked_queens, queens.line_excess):
        assert any(h(state) > cost for state, cost in exact.items())


def test_greedy_finds_a_valid_board():
    board = queens.load("csplib-block-10-40-2")
    result = queens.greedy(board, queens.random_start(board, 1), queens.attacking_pairs)

    assert result.status == "solved"
    assert queens.is_goal(result.path[-1])


def test_random_board_is_solvable_and_has_the_asked_blocks():
    board = queens.random_board(7, 0.3, seed=4)

    assert len(board.blocked) == round(0.3 * 49)
    assert min(queens.exact_costs(board).values()) == 0


def test_effective_branching_factor():
    assert queens.effective_branching_factor(2 + 4 + 8, 3) == pytest.approx(2.0, abs=1e-6)
    assert queens.effective_branching_factor(100_000, 100) == pytest.approx(1.0, abs=0.1)  # no overflow
