"""Problem 1: Blocked N-Queens with A*.

Complete-state formulation: every row always holds one queen on a free cell and
an action moves one queen to another free cell of its row (cost 1). A* looks for
the fewest moves that turn the start board into a board without attacks.
The model and the heuristics are explained in docs/01-blocked-queens.md.
"""

from __future__ import annotations

import heapq
import itertools
import random
import re
from collections import Counter, deque
from dataclasses import dataclass, field
from pathlib import Path

from .common import TimeLimitReached, Timer

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "queens"

State = tuple[int, ...]  # state[row] = column of the queen in that row (0-based)


@dataclass
class Board:
    n: int
    blocked: frozenset[tuple[int, int]]  # 0-based (row, column)
    free: list[list[int]] = field(init=False)  # free[row] = columns a queen may use

    def __post_init__(self):
        self.free = [[c for c in range(self.n) if (r, c) not in self.blocked] for r in range(self.n)]
        if any(not columns for columns in self.free):
            raise ValueError("a row with every cell blocked can never hold a queen")


@dataclass
class SearchResult:
    status: str  # solved / failure / limit
    path: list[State]  # start ... goal, empty when not solved
    nodes_expanded: int = 0
    nodes_generated: int = 0
    max_frontier: int = 0
    elapsed: float = 0.0
    reason: str = ""

    @property
    def cost(self) -> int | None:
        return len(self.path) - 1 if self.path else None


# reading, writing and printing


def parse(text: str) -> Board:
    # the ASP competition format: num(1). ... num(N). block(i,j).  ('%' starts a comment)
    text = re.sub(r"%.*", "", text)
    numbers = [int(i) for i in re.findall(r"num\(\s*(\d+)\s*\)", text)]
    blocks = re.findall(r"block\(\s*(\d+)\s*,\s*(\d+)\s*\)", text)
    if not numbers:
        raise ValueError("no num(i) facts found")
    n = max(numbers)
    blocked = frozenset((int(i) - 1, int(j) - 1) for i, j in blocks)
    if any(not (0 <= r < n and 0 <= c < n) for r, c in blocked):
        raise ValueError("a blocked cell is outside the board")
    return Board(n, blocked)


def to_text(board: Board) -> str:
    nums = " ".join(f"num({i})." for i in range(1, board.n + 1))
    blocks = " ".join(f"block({r + 1},{c + 1})." for r, c in sorted(board.blocked))
    return f"{nums}\n{blocks}\n"


def load(name_or_path: str) -> Board:
    path = Path(name_or_path)
    if not path.exists():
        path = DATA_DIR / f"{name_or_path}.txt"
    return parse(path.read_text(encoding="utf-8"))


def bundled_instances() -> list[str]:
    return sorted(p.stem for p in DATA_DIR.glob("*.txt"))


def format_board(board: Board, state: State | None = None) -> str:
    # Q = queen, # = blocked cell, . = free cell
    lines = []
    for r in range(board.n):
        row = []
        for c in range(board.n):
            if state is not None and state[r] == c:
                row.append("Q")
            elif (r, c) in board.blocked:
                row.append("#")
            else:
                row.append(".")
        lines.append(" ".join(row))
    return "\n".join(lines)


def to_answer(state: State) -> str:
    # the answer in the competition format, 1-based
    return " ".join(f"queen({r + 1},{c + 1})." for r, c in enumerate(state))


# instances and start states


def random_board(n: int, blocked_share: float, seed: int) -> Board:
    """Random board that surely has a solution: hide a queen placement, then block other cells."""
    rng = random.Random(seed)
    solution = _random_solution(n, rng)
    cells = [(r, c) for r in range(n) for c in range(n) if solution[r] != c]
    count = round(blocked_share * n * n)
    return Board(n, frozenset(rng.sample(cells, count)))


def _random_solution(n: int, rng: random.Random) -> State:
    # plain backtracking over rows with a shuffled column order
    columns: list[int] = []

    def place(row: int) -> bool:
        if row == n:
            return True
        order = list(range(n))
        rng.shuffle(order)
        for c in order:
            if all(c != q and abs(c - q) != row - r for r, q in enumerate(columns)):
                columns.append(c)
                if place(row + 1):
                    return True
                columns.pop()
        return False

    if not place(0):
        raise ValueError(f"no {n}-queens solution exists")
    return tuple(columns)


def random_start(board: Board, seed: int) -> State:
    rng = random.Random(seed)
    return tuple(rng.choice(columns) for columns in board.free)


def first_free_start(board: Board) -> State:
    return tuple(columns[0] for columns in board.free)


# the constraints and the heuristics


def line_counts(state: State) -> tuple[Counter, Counter, Counter]:
    # queens per column, per diagonal (r - c is constant) and per anti-diagonal (r + c is constant)
    columns = Counter(state)
    diagonals = Counter(r - c for r, c in enumerate(state))
    anti_diagonals = Counter(r + c for r, c in enumerate(state))
    return columns, diagonals, anti_diagonals


def attacking_pairs(state: State) -> int:
    """h1: pairs of queens that attack each other (k queens on one line give k(k-1)/2 pairs)."""
    return sum(k * (k - 1) // 2 for lines in line_counts(state) for k in lines.values())


def attacked_queens(state: State) -> int:
    """h2: queens that share a column or a diagonal with at least one other queen."""
    columns, diagonals, anti_diagonals = line_counts(state)
    return sum(
        1 for r, c in enumerate(state) if columns[c] > 1 or diagonals[r - c] > 1 or anti_diagonals[r + c] > 1
    )


def excess(lines: Counter) -> int:
    # queens that have to leave this family of lines: k queens on one line, k - 1 too many
    return sum(k - 1 for k in lines.values())


def line_excess(state: State) -> int:
    """h3: extra queens summed over columns, diagonals and anti-diagonals."""
    return sum(excess(lines) for lines in line_counts(state))


def max_line_excess(state: State) -> int:
    """h4 (admissible): the largest of the three excesses; one move lowers each of them by at most 1."""
    return max(excess(lines) for lines in line_counts(state))


def zero(state: State) -> int:
    return 0


HEURISTICS = {
    "h0": zero,
    "h1": attacking_pairs,
    "h2": attacked_queens,
    "h3": line_excess,
    "h4": max_line_excess,
}
HEURISTIC_NAMES = {
    "h0": "h0 = 0 (uniform-cost)",
    "h1": "h1 çifte që sulmohen",
    "h2": "h2 mbretëresha të sulmuara",
    "h3": "h3 teprica e linjave",
    "h4": "h4 teprica maksimale",
}


def is_goal(state: State) -> bool:
    return attacking_pairs(state) == 0


def successors(board: Board, state: State):
    # move the queen of one row to another free cell of the same row
    for r, columns in enumerate(board.free):
        for c in columns:
            if c != state[r]:
                yield state[:r] + (c,) + state[r + 1 :]


# A* and greedy best-first search


def best_first_search(
    board: Board,
    start: State,
    h,
    use_path_cost: bool = True,
    node_limit: int = 2_000_000,
    time_limit: float | None = None,
) -> SearchResult:
    """A* (f = g + h) or, with use_path_cost=False, greedy best-first search (f = h).

    Graph search as in AIMA: `reached` keeps the cheapest known path cost of every
    state and a state is put back in the frontier when a cheaper path to it is found.
    The goal test is done when a node is taken out of the frontier, which keeps A*
    optimal. Ties in f are broken by the smaller h, then by insertion order.
    """
    timer = Timer(time_limit)
    result = SearchResult("failure", [])
    counter = itertools.count()
    h_start = h(start)
    frontier = [(h_start, h_start, next(counter), 0, start)]
    reached = {start: 0}
    parent: dict[State, State | None] = {start: None}
    try:
        while frontier:
            _, _, _, g, state = heapq.heappop(frontier)
            if g > reached[state]:
                continue  # a cheaper path to this state was found after this entry was added
            if is_goal(state):
                result.status = "solved"
                result.path = _path_to(state, parent)
                break
            result.nodes_expanded += 1
            if result.nodes_expanded > node_limit:
                result.status, result.reason = "limit", f"node limit {node_limit} reached"
                break
            timer.check(result.nodes_expanded, every=200)
            for child in successors(board, state):
                result.nodes_generated += 1
                if child in reached and (not use_path_cost or reached[child] <= g + 1):
                    continue
                reached[child] = g + 1
                parent[child] = state
                h_child = h(child)
                f = g + 1 + h_child if use_path_cost else h_child
                heapq.heappush(frontier, (f, h_child, next(counter), g + 1, child))
            result.max_frontier = max(result.max_frontier, len(frontier))
        else:
            result.reason = "the whole state space was explored"
    except TimeLimitReached as exc:
        result.status, result.reason = "limit", str(exc)
    result.elapsed = timer.elapsed()
    return result


def _path_to(state: State, parent: dict[State, State | None]) -> list[State]:
    path = []
    node: State | None = state
    while node is not None:
        path.append(node)
        node = parent[node]
    return path[::-1]


def astar(board: Board, start: State, h, **limits) -> SearchResult:
    return best_first_search(board, start, h, use_path_cost=True, **limits)


def greedy(board: Board, start: State, h, **limits) -> SearchResult:
    return best_first_search(board, start, h, use_path_cost=False, **limits)


def effective_branching_factor(generated: int, depth: int) -> float:
    """b* from AIMA: generated = b* + b*^2 + ... + b*^depth, found by bisection."""
    if depth <= 0 or generated <= 0:
        return 0.0
    low, high = 0.0, float(max(generated, 2))
    for _ in range(100):
        b = (low + high) / 2
        total = sum(b**i for i in range(1, depth + 1))
        low, high = (b, high) if total < generated else (low, b)
    return (low + high) / 2


# exact costs h* for small boards, used to check the heuristics


def all_states(board: Board):
    return itertools.product(*board.free)


def exact_costs(board: Board) -> dict[State, int]:
    """h*(s) for every state: BFS that starts from all goal states at once.

    Every move can be undone with one move, so the distance from a goal to s is
    also the fewest moves from s to that goal. Only feasible for small boards.
    """
    distance = {state: 0 for state in all_states(board) if is_goal(state)}
    queue = deque(distance)
    while queue:
        state = queue.popleft()
        for child in successors(board, state):
            if child not in distance:
                distance[child] = distance[state] + 1
                queue.append(child)
    return distance


def landscape(board: Board) -> dict:
    states = 1
    for columns in board.free:
        states *= len(columns)
    return {
        "board": f"{board.n} x {board.n}",
        "blocked_cells": len(board.blocked),
        "any_cell_for_every_queen": (board.n * board.n - len(board.blocked)) ** board.n,
        "one_queen_per_row": states,
        "moves_per_state": sum(len(columns) - 1 for columns in board.free),
    }
