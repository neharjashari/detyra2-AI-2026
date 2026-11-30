"""Problem 3: Killer Sudoku as a CSP, solved with backtracking.

Cells are numbered 0..80 row by row. A puzzle is a list of cages; every cage has
its cells and the sum they must reach. There are no given digits.
The model is explained in docs/03-killer-sudoku.md.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from pathlib import Path

from .common import TimeLimitReached, Timer

DIGITS = range(1, 10)
LEVELS = ("easy", "medium", "hard", "expert")
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "killer"
CAGE_NAMES = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


@dataclass
class Cage:
    cells: list[int]
    total: int
    name: str = ""  # the letter used in the puzzle file


@dataclass
class Puzzle:
    cages: list[Cage]
    cage_of: list[int] = field(init=False)  # cage_of[cell] = index of its cage
    peers: list[set[int]] = field(init=False)  # cells that must hold a different digit

    def __post_init__(self):
        self.cage_of = [-1] * 81
        for index, cage in enumerate(self.cages):
            for cell in cage.cells:
                if self.cage_of[cell] != -1:
                    raise ValueError(f"cell {cell} is in two cages")
                self.cage_of[cell] = index
        if -1 in self.cage_of:
            raise ValueError("every cell must be in a cage")
        if sum(cage.total for cage in self.cages) != 405:
            raise ValueError("the cage sums must add up to 405 = 9 x 45")
        self.peers = [set() for _ in range(81)]
        for unit in UNITS + [cage.cells for cage in self.cages]:
            for cell in unit:
                self.peers[cell].update(c for c in unit if c != cell)


def _units() -> list[list[int]]:
    rows = [[r * 9 + c for c in range(9)] for r in range(9)]
    columns = [[r * 9 + c for r in range(9)] for c in range(9)]
    boxes = [
        [(br + r) * 9 + bc + c for r in range(3) for c in range(3)] for br in (0, 3, 6) for bc in (0, 3, 6)
    ]
    return rows + columns + boxes


UNITS = _units()  # the 27 rows, columns and boxes


@dataclass
class SolveResult:
    status: str  # solved / failure / limit
    solution: list[int] | None
    nodes: int = 0  # assignments tried
    backtracks: int = 0  # assignments undone
    elapsed: float = 0.0
    solutions_found: int = 0
    explored_all: bool = False  # True when the whole tree was searched, so no other solution exists
    reason: str = ""


# reading and printing


def parse(text: str) -> Puzzle:
    """9 lines of 9 cage names, then one line "<name> <sum>" per cage. '#' starts a comment."""
    lines = [line.split("#")[0].strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    grid = "".join(lines[:9]).replace(" ", "")
    if len(grid) != 81 or len(lines) < 10:
        raise ValueError("expected 9 lines of 9 cage names followed by the cage sums")
    totals = {}
    for line in lines[9:]:
        name, total = line.split()
        totals[name] = int(total)
    cells: dict[str, list[int]] = {}
    for cell, name in enumerate(grid):
        cells.setdefault(name, []).append(cell)
    if set(cells) != set(totals):
        raise ValueError("every cage in the grid needs exactly one sum line")
    for name, members in cells.items():
        if not _connected(members):
            raise ValueError(f"cage {name} is not connected")
    return Puzzle([Cage(members, totals[name], name) for name, members in cells.items()])


def _connected(cells: list[int]) -> bool:
    seen, todo = {cells[0]}, [cells[0]]
    while todo:
        cell = todo.pop()
        for other in _neighbours(cell):
            if other in cells and other not in seen:
                seen.add(other)
                todo.append(other)
    return len(seen) == len(cells)


def _neighbours(cell: int) -> list[int]:
    r, c = divmod(cell, 9)
    return [
        nr * 9 + nc
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1))
        if 0 <= nr < 9 and 0 <= nc < 9
    ]


def cage_name(puzzle: Puzzle, index: int) -> str:
    return puzzle.cages[index].name or CAGE_NAMES[index]


def to_text(puzzle: Puzzle, title: str = "") -> str:
    grid = [cage_name(puzzle, puzzle.cage_of[cell]) for cell in range(81)]
    lines = [f"# {title}"] if title else []
    lines += ["".join(grid[r * 9 : r * 9 + 9]) for r in range(9)]
    lines += [f"{cage_name(puzzle, i)} {cage.total}" for i, cage in enumerate(puzzle.cages)]
    return "\n".join(lines) + "\n"


def load_puzzles(level: str) -> list[tuple[str, Puzzle]]:
    return [
        (path.stem, parse(path.read_text(encoding="utf-8")))
        for path in sorted(DATA_DIR.glob(f"{level}-*.txt"))
    ]


def format_grid(puzzle: Puzzle, values: list[int] | None = None) -> str:
    """The cages as letters (no digits yet) or the digits, with box borders."""
    lines = []
    for r in range(9):
        if r in (3, 6):
            lines.append("------+-------+------")
        cells = []
        for c in range(9):
            cell = r * 9 + c
            cells.append(str(values[cell]) if values else cage_name(puzzle, puzzle.cage_of[cell]))
        lines.append(" | ".join(" ".join(cells[i : i + 3]) for i in (0, 3, 6)))
    return "\n".join(lines)


def is_solution(puzzle: Puzzle, values: list[int]) -> bool:
    if len(values) != 81 or any(v not in DIGITS for v in values):
        return False
    for unit in UNITS + [cage.cells for cage in puzzle.cages]:
        if len({values[c] for c in unit}) != len(unit):
            return False
    return all(sum(values[c] for c in cage.cells) == cage.total for cage in puzzle.cages)


def objective(puzzle: Puzzle, values: list[int]) -> int:
    """f = repeated digits in rows, columns, boxes and cages + distance of every cage sum from its target."""
    repeats = sum(
        len(unit) - len({values[c] for c in unit}) for unit in UNITS + [g.cells for g in puzzle.cages]
    )
    return repeats + sum(abs(sum(values[c] for c in g.cells) - g.total) for g in puzzle.cages)


# the sum constraint


def cage_can_reach(total_left: int, cells_left: int, used: set[int]) -> bool:
    """Can `cells_left` different digits, none of them in `used`, add up to `total_left`?

    Only a bound check: the smallest and the largest sum those digits can make.
    """
    if cells_left == 0:
        return total_left == 0
    free = [d for d in DIGITS if d not in used]
    if len(free) < cells_left:
        return False
    return sum(free[:cells_left]) <= total_left <= sum(free[-cells_left:])


# backtracking search


def solve(
    puzzle: Puzzle,
    forward_checking: bool = True,
    mrv: bool = True,
    max_solutions: int = 1,
    node_limit: int | None = None,
    time_limit: float | None = None,
) -> SolveResult:
    """Backtracking search (AIMA, ch. 6).

    Plain backtracking: cells in row order, digits 1..9, a digit is accepted when it
    breaks no constraint with the cells assigned so far (different from its peers,
    the cage sum not exceeded, exact when the cage is full).
    forward_checking: after each assignment remove from the domains of the empty
    peers the digits that became impossible; an empty domain means backtrack at once.
    mrv: choose next the empty cell with the fewest digits left in its domain.
    """
    if mrv and not forward_checking:
        raise ValueError("MRV needs the domains that forward checking keeps")
    timer = Timer(time_limit)
    result = SolveResult("failure", None)
    values = [0] * 81
    domains = [set(DIGITS) for _ in range(81)]
    if forward_checking:
        for index in range(len(puzzle.cages)):
            _prune_cage(puzzle, values, domains, index, removed=[])
    first_solution: list[int] | None = None

    def consistent(cell: int, digit: int) -> bool:
        if any(values[p] == digit for p in puzzle.peers[cell]):
            return False
        cage = puzzle.cages[puzzle.cage_of[cell]]
        assigned = [values[c] for c in cage.cells if values[c]]
        total = sum(assigned) + digit
        complete = len(assigned) + 1 == len(cage.cells)
        return total == cage.total if complete else total < cage.total

    def next_cell() -> int:
        empty = [c for c in range(81) if not values[c]]
        if mrv:
            return min(empty, key=lambda c: len(domains[c]))
        return empty[0]

    def search(assigned: int) -> bool:
        nonlocal first_solution
        if assigned == 81:
            result.solutions_found += 1
            if first_solution is None:
                first_solution = values.copy()
            return result.solutions_found >= max_solutions
        cell = next_cell()
        for digit in sorted(domains[cell]) if forward_checking else DIGITS:
            result.nodes += 1
            if node_limit is not None and result.nodes > node_limit:
                raise TimeLimitReached(f"node limit {node_limit} reached")
            timer.check(result.nodes, every=5_000)
            if not forward_checking and not consistent(cell, digit):
                continue
            values[cell] = digit
            removed: list[tuple[int, int]] = []
            if not forward_checking or _forward_check(puzzle, values, domains, cell, digit, removed):
                if search(assigned + 1):
                    return True
            for other, d in removed:
                domains[other].add(d)
            values[cell] = 0
            result.backtracks += 1
        return False

    try:
        stopped_early = search(0)
        result.explored_all = not stopped_early
        result.status = "solved" if first_solution is not None else "failure"
    except TimeLimitReached as exc:
        result.status = "solved" if first_solution is not None else "limit"
        result.reason = str(exc)
    result.solution = first_solution
    result.elapsed = timer.elapsed()
    return result


def _forward_check(puzzle: Puzzle, values, domains, cell: int, digit: int, removed: list) -> bool:
    # the digit leaves the domains of the empty peers (rows, columns, boxes, cage)
    for other in puzzle.peers[cell]:
        if not values[other] and digit in domains[other]:
            domains[other].discard(digit)
            removed.append((other, digit))
            if not domains[other]:
                return False
    return _prune_cage(puzzle, values, domains, puzzle.cage_of[cell], removed)


def _prune_cage(puzzle: Puzzle, values, domains, index: int, removed: list) -> bool:
    # keep only the digits that still let the cage reach its sum
    cage = puzzle.cages[index]
    used = {values[c] for c in cage.cells if values[c]}
    total_left = cage.total - sum(used)
    empty = [c for c in cage.cells if not values[c]]
    if not empty:
        return total_left == 0
    for other in empty:
        for d in list(domains[other]):
            if not cage_can_reach(total_left - d, len(empty) - 1, used | {d}):
                domains[other].discard(d)
                removed.append((other, d))
        if not domains[other]:
            return False
    return True


def has_unique_solution(puzzle: Puzzle, node_limit: int = 300_000) -> bool:
    # a node limit instead of a time limit, so the generator gives the same puzzles on every computer
    result = solve(puzzle, max_solutions=2, node_limit=node_limit)
    return result.solutions_found == 1 and result.explored_all


# puzzle generator

# cage sizes per level: bigger cages give fewer clues and a harder puzzle
CAGE_SIZES = {
    "easy": [1, 2, 2, 2, 3],
    "medium": [2, 2, 3, 3, 4],
    "hard": [2, 3, 3, 4, 4],
    "expert": [3, 3, 4, 4, 5],
}


def random_solution(rng: random.Random) -> list[int]:
    values = [0] * 81

    def fill(cell: int) -> bool:
        if cell == 81:
            return True
        r, c = divmod(cell, 9)
        used = {values[x] for unit in UNITS if cell in unit for x in unit}
        digits = [d for d in DIGITS if d not in used]
        rng.shuffle(digits)
        for d in digits:
            values[cell] = d
            if fill(cell + 1):
                return True
        values[cell] = 0
        return False

    fill(0)
    return values


def random_cages(solution: list[int], sizes: list[int], rng: random.Random) -> Puzzle:
    """Grow cages from random cells; a cage never repeats a digit of the solution."""
    cage_of = [-1] * 81
    cages = []
    order = list(range(81))
    rng.shuffle(order)
    for seed_cell in order:
        if cage_of[seed_cell] != -1:
            continue
        target = rng.choice(sizes)
        members = [seed_cell]
        cage_of[seed_cell] = len(cages)
        while len(members) < target:
            digits = {solution[c] for c in members}
            options = [
                n for c in members for n in _neighbours(c) if cage_of[n] == -1 and solution[n] not in digits
            ]
            if not options:
                break
            new = rng.choice(options)
            cage_of[new] = len(cages)
            members.append(new)
        cages.append(Cage(sorted(members), sum(solution[c] for c in members)))
    return Puzzle(cages)


def generate(level: str, seed: int, attempts: int = 200) -> Puzzle:
    """A puzzle with exactly one solution: try random cages until the solver finds only one."""
    rng = random.Random(seed)
    solution = random_solution(rng)
    for _ in range(attempts):
        puzzle = random_cages(solution, CAGE_SIZES[level], rng)
        if has_unique_solution(puzzle):
            return puzzle
    raise RuntimeError(f"no unique {level} puzzle after {attempts} attempts")


def landscape(puzzle: Puzzle) -> dict:
    sizes = [len(c.cells) for c in puzzle.cages]
    return {
        "cages": len(puzzle.cages),
        "largest_cage": max(sizes),
        "single_cell_cages": sizes.count(1),
        "any_digit_in_every_cell": 9**81,
        "valid_sudoku_grids": 6_670_903_752_021_072_936_960,
    }
