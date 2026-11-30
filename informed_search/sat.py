"""CNF formulas, the DIMACS format and two local-search SAT solvers: GSAT and WalkSAT.

A literal is a non-zero int: v means "variable v is true", -v means "v is false".
A clause is a list of literals (an OR) and a formula is a list of clauses (an AND).
Explained in docs/02-seating-sat.md.
"""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass, field

from .common import TimeLimitReached, Timer


@dataclass
class CNF:
    num_vars: int = 0
    clauses: list[list[int]] = field(default_factory=list)
    kinds: Counter = field(default_factory=Counter)  # clauses per constraint kind, for the tables

    def new_var(self) -> int:
        self.num_vars += 1
        return self.num_vars

    def add(self, clause: list[int], kind: str) -> None:
        self.clauses.append(clause)
        self.kinds[kind] += 1

    def at_most(self, literals: list[int], k: int, kind: str) -> None:
        """At most k of the literals are true (sequential counter, Sinz 2005).

        s[i][j] means "at least j + 1 of literals[0..i] are true". The clauses only
        push the count forward (x_i true raises it by one), and literal i is
        forbidden when the first i literals already reach k.
        """
        n = len(literals)
        if k >= n:
            return
        if k == 0:
            for x in literals:
                self.add([-x], kind)
            return
        s = [[self.new_var() for _ in range(k)] for _ in range(n - 1)]
        self.add([-literals[0], s[0][0]], kind)
        for j in range(1, k):
            self.add([-s[0][j]], kind)
        for i in range(1, n - 1):
            x = literals[i]
            self.add([-x, s[i][0]], kind)
            self.add([-s[i - 1][0], s[i][0]], kind)
            for j in range(1, k):
                self.add([-x, -s[i - 1][j - 1], s[i][j]], kind)
                self.add([-s[i - 1][j], s[i][j]], kind)
            self.add([-x, -s[i - 1][k - 1]], kind)
        self.add([-literals[n - 1], -s[n - 2][k - 1]], kind)


def to_dimacs(cnf: CNF, comments: list[str] = ()) -> str:
    lines = [f"c {line}" for line in comments]
    lines.append(f"p cnf {cnf.num_vars} {len(cnf.clauses)}")
    lines += [" ".join(map(str, clause)) + " 0" for clause in cnf.clauses]
    return "\n".join(lines) + "\n"


def parse_dimacs(text: str) -> CNF:
    cnf = CNF()
    literals: list[int] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("c"):
            continue
        if line.startswith("p"):
            cnf.num_vars = int(line.split()[2])
            continue
        for token in line.split():
            value = int(token)
            if value == 0:
                cnf.add(literals, "dimacs")
                literals = []
            else:
                literals.append(value)
    return cnf


def is_true(literal: int, assignment: list[bool]) -> bool:
    return assignment[abs(literal)] == (literal > 0)


def unsatisfied(cnf: CNF, assignment: list[bool]) -> list[list[int]]:
    return [c for c in cnf.clauses if not any(is_true(lit, assignment) for lit in c)]


@dataclass
class SatResult:
    status: str  # solved / limit
    assignment: list[bool] | None  # assignment[v] for v = 1..num_vars (index 0 unused)
    flips: int = 0
    tries: int = 0
    best_unsat: int = 0  # fewest unsatisfied clauses seen
    sideways: int = 0  # GSAT steps whose best score was 0 (a move on a plateau)
    elapsed: float = 0.0


class _State:
    """Assignment plus, for every clause, how many of its literals are true.

    With these counts a flip only touches the clauses that contain the flipped
    variable, and "unsatisfied" means "count is 0".
    """

    def __init__(self, cnf: CNF, rng: random.Random):
        self.cnf = cnf
        self.value = [False] + [rng.random() < 0.5 for _ in range(cnf.num_vars)]
        self.occurs: dict[int, list[int]] = {}  # literal -> clauses that contain it
        for index, clause in enumerate(cnf.clauses):
            for lit in clause:
                self.occurs.setdefault(lit, []).append(index)
        self.true_count = [sum(is_true(lit, self.value) for lit in c) for c in cnf.clauses]
        self.unsat = [i for i, count in enumerate(self.true_count) if count == 0]
        self.position = {clause: i for i, clause in enumerate(self.unsat)}

    def true_literal(self, var: int) -> int:
        return var if self.value[var] else -var

    def break_count(self, var: int) -> int:
        # clauses that are satisfied only by var and would become unsatisfied
        return sum(1 for c in self.occurs.get(self.true_literal(var), ()) if self.true_count[c] == 1)

    def flip(self, var: int) -> None:
        old = self.true_literal(var)
        self.value[var] = not self.value[var]
        for c in self.occurs.get(old, ()):
            self.true_count[c] -= 1
            if self.true_count[c] == 0:
                self.position[c] = len(self.unsat)
                self.unsat.append(c)
        for c in self.occurs.get(-old, ()):
            self.true_count[c] += 1
            if self.true_count[c] == 1:
                index = self.position.pop(c)
                last = self.unsat.pop()
                if index < len(self.unsat):
                    self.unsat[index] = last
                    self.position[last] = index


def walksat(
    cnf: CNF,
    noise: float = 0.2,
    max_flips: int = 1_000_000,
    max_tries: int = 1,
    seed: int = 1,
    time_limit: float | None = None,
) -> SatResult:
    """WalkSAT (Selman, Kautz, Cohen 1994).

    Take a random unsatisfied clause. If flipping one of its variables breaks no
    other clause, flip it; otherwise with probability `noise` flip a random variable
    of the clause, else the one that breaks the fewest clauses.
    """
    rng = random.Random(seed)
    timer = Timer(time_limit)
    result = SatResult("limit", None, best_unsat=len(cnf.clauses))
    try:
        for _ in range(max_tries):
            result.tries += 1
            state = _State(cnf, rng)
            for _ in range(max_flips):
                result.best_unsat = min(result.best_unsat, len(state.unsat))
                if not state.unsat:
                    result.status, result.assignment = "solved", state.value
                    return _finish(result, timer)
                clause = cnf.clauses[rng.choice(state.unsat)]
                breaks = [(state.break_count(abs(lit)), abs(lit)) for lit in clause]
                free = [var for b, var in breaks if b == 0]
                if free:
                    var = rng.choice(free)
                elif rng.random() < noise:
                    var = abs(rng.choice(clause))
                else:
                    fewest = min(b for b, _ in breaks)
                    var = rng.choice([v for b, v in breaks if b == fewest])
                state.flip(var)
                result.flips += 1
                timer.check(result.flips, every=10_000)
            result.best_unsat = min(result.best_unsat, len(state.unsat))
    except TimeLimitReached:
        pass
    return _finish(result, timer)


def gsat(
    cnf: CNF,
    max_flips: int = 10_000,
    max_tries: int = 1,
    seed: int = 1,
    time_limit: float | None = None,
) -> SatResult:
    """GSAT (Selman, Levesque, Mitchell 1992).

    Each step flips the variable with the best score = clauses it would satisfy
    (make) minus clauses it would break; ties are broken at random and sideways
    or worse moves are allowed. After max_flips it restarts from a new random
    assignment. Scores are kept up to date after each flip instead of recomputed.
    """
    rng = random.Random(seed)
    timer = Timer(time_limit)
    result = SatResult("limit", None, best_unsat=len(cnf.clauses))
    try:
        for _ in range(max_tries):
            result.tries += 1
            state = _State(cnf, rng)
            score = _initial_scores(cnf, state)
            for _ in range(max_flips):
                result.best_unsat = min(result.best_unsat, len(state.unsat))
                if not state.unsat:
                    result.status, result.assignment = "solved", state.value
                    return _finish(result, timer)
                best = max(score[1:])
                var = rng.choice([v for v, s in enumerate(score) if s == best and v > 0])
                result.sideways += best == 0
                _flip_and_rescore(cnf, state, score, var)
                result.flips += 1
                timer.check(result.flips, every=500)
            result.best_unsat = min(result.best_unsat, len(state.unsat))
    except TimeLimitReached:
        pass
    return _finish(result, timer)


def _initial_scores(cnf: CNF, state: _State) -> list[int]:
    score = [0] * (cnf.num_vars + 1)
    for index, clause in enumerate(cnf.clauses):
        if state.true_count[index] == 0:
            for lit in clause:
                score[abs(lit)] += 1  # flipping any of them would satisfy the clause (make)
        elif state.true_count[index] == 1:
            for lit in clause:
                if is_true(lit, state.value):
                    score[abs(lit)] -= 1  # the only true literal: flipping it would break the clause
    return score


def _flip_and_rescore(cnf: CNF, state: _State, score: list[int], var: int) -> None:
    old = state.true_literal(var)
    for c in state.occurs.get(old, ()):
        count = state.true_count[c]
        if count == 1:  # the clause becomes unsatisfied: var no longer breaks it, every variable now makes it
            score[var] += 1
            for lit in cnf.clauses[c]:
                score[abs(lit)] += 1
        elif count == 2:  # the other true literal becomes the only one
            for lit in cnf.clauses[c]:
                if abs(lit) != var and is_true(lit, state.value):
                    score[abs(lit)] -= 1
    for c in state.occurs.get(-old, ()):
        count = state.true_count[c]
        if count == 0:  # the clause becomes satisfied, only by var
            for lit in cnf.clauses[c]:
                score[abs(lit)] -= 1
            score[var] -= 1
        elif count == 1:  # the old only true literal is no longer alone
            for lit in cnf.clauses[c]:
                if is_true(lit, state.value):
                    score[abs(lit)] += 1
    state.flip(var)


def _finish(result: SatResult, timer: Timer) -> SatResult:
    result.elapsed = timer.elapsed()
    return result
