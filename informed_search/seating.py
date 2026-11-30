"""Problem 2: seating the wedding guests, written as a SAT formula.

x(g, t) is true when guest g sits at table t. The formula and the counting
clauses are explained in docs/02-seating-sat.md.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from .sat import CNF


@dataclass
class Instance:
    tables: int
    seats: int
    max_difference: int  # |men - women| at one table
    gender: dict[str, str]  # guest -> "m" or "f"
    apart: list[tuple[str, str]] = field(default_factory=list)  # pairs that may not share a table
    together: list[list[str]] = field(default_factory=list)  # groups that must share a table

    @property
    def guests(self) -> list[str]:
        return list(self.gender)


# instances

# name -> (tables, seats, forbidden pairs, groups); "full" is the instance of the assignment
SIZES = {
    "tiny": (2, 3, 4, 1),
    "small": (3, 4, 10, 2),
    "medium": (4, 5, 20, 3),
    "full": (10, 10, 150, 15),
}


def generate_size(size: str, seed: int = 1) -> Instance:
    tables, seats, apart_pairs, groups = SIZES[size]
    return generate(tables, seats, apart_pairs, groups, seed=seed)


def generate(
    tables: int = 10,
    seats: int = 10,
    apart_pairs: int = 150,
    groups: int = 15,
    max_difference: int = 3,
    seed: int = 1,
) -> Instance:
    """A random instance that surely has a solution.

    First a hidden seating is made (every table half men, half women), then the
    groups are drawn from guests of one hidden table and the forbidden pairs from
    guests of two different hidden tables. The hidden seating is thrown away.
    """
    rng = random.Random(seed)
    count = tables * seats
    names = [f"M{i}" for i in range(1, count + 1)]
    rng.shuffle(names)
    men = seats // 2
    gender, hidden_table = {}, {}
    for t in range(tables):
        for i, name in enumerate(names[t * seats : (t + 1) * seats]):
            gender[name] = "m" if i < men else "f"
            hidden_table[name] = t
    gender = {f"M{i}": gender[f"M{i}"] for i in range(1, count + 1)}

    together, used = [], set()
    while len(together) < groups:
        t = rng.randrange(tables)
        free = [g for g in names if hidden_table[g] == t and g not in used]
        size = rng.randint(2, 4)
        if len(free) < size:
            continue
        group = sorted(rng.sample(free, size), key=_number)
        used.update(group)
        together.append(group)

    apart = set()
    while len(apart) < apart_pairs:
        a, b = sorted(rng.sample(names, 2), key=_number)
        if hidden_table[a] != hidden_table[b]:
            apart.add((a, b))
    apart_list = sorted(apart, key=lambda pair: (_number(pair[0]), _number(pair[1])))
    return Instance(
        tables, seats, max_difference, gender, apart_list, sorted(together, key=lambda g: _number(g[0]))
    )


def _number(name: str) -> int:
    return int(name[1:])


def to_text(inst: Instance) -> str:
    lines = [
        "# tables <count> <seats>, difference <max |men - women| per table>",
        f"tables {inst.tables} {inst.seats}",
        f"difference {inst.max_difference}",
        "# guest <name> <m|f>",
    ]
    lines += [f"guest {g} {sex}" for g, sex in inst.gender.items()]
    lines.append("# apart <a> <b>: may not sit at the same table")
    lines += [f"apart {a} {b}" for a, b in inst.apart]
    lines.append("# together <a> <b> ...: must sit at the same table")
    lines += ["together " + " ".join(group) for group in inst.together]
    return "\n".join(lines) + "\n"


def parse(text: str) -> Instance:
    inst = Instance(0, 0, 0, {})
    for line in text.splitlines():
        words = line.split("#")[0].split()
        if not words:
            continue
        key, values = words[0], words[1:]
        if key == "tables":
            inst.tables, inst.seats = int(values[0]), int(values[1])
        elif key == "difference":
            inst.max_difference = int(values[0])
        elif key == "guest":
            inst.gender[values[0]] = values[1]
        elif key == "apart":
            inst.apart.append((values[0], values[1]))
        elif key == "together":
            inst.together.append(values)
        else:
            raise ValueError(f"unknown line: {line}")
    check(inst)
    return inst


def check(inst: Instance) -> None:
    if len(inst.gender) != inst.tables * inst.seats:
        raise ValueError("the formula assumes as many guests as seats, so every table is full")
    if any(sex not in ("m", "f") for sex in inst.gender.values()):
        raise ValueError("gender must be m or f")
    named = [g for pair in inst.apart for g in pair] + [g for group in inst.together for g in group]
    if any(g not in inst.gender for g in named):
        raise ValueError("a constraint names an unknown guest")


def gender_limit(inst: Instance) -> int:
    """Most guests of one gender a full table may have.

    With s seats, m men and s - m women: |m - (s - m)| <= d  <=>  (s - d) / 2 <= m <= (s + d) / 2.
    For s = 10, d = 3 that is 4 <= m <= 6: at most 6 men and at most 6 women.
    """
    return (inst.seats + inst.max_difference) // 2


# the SAT formula


@dataclass
class Encoding:
    cnf: CNF
    var: dict[tuple[str, int], int]  # (guest, table) -> variable x(g, t)


def encode(inst: Instance) -> Encoding:
    check(inst)
    cnf = CNF()
    guests = inst.guests
    var = {(g, t): cnf.new_var() for g in guests for t in range(inst.tables)}
    tables = range(inst.tables)

    for g in guests:
        cnf.add([var[g, t] for t in tables], "1. every guest has a table")
        for t in tables:
            for u in range(t + 1, inst.tables):
                cnf.add([-var[g, t], -var[g, u]], "2. at most one table per guest")
    for a, b in inst.apart:
        for t in tables:
            cnf.add([-var[a, t], -var[b, t]], "3. forbidden pairs apart")
    for group in inst.together:
        for a, b in zip(group, group[1:], strict=False):
            for t in tables:
                cnf.add([-var[a, t], var[b, t]], "4. groups together")
                cnf.add([var[a, t], -var[b, t]], "4. groups together")
    limit = gender_limit(inst)
    for t in tables:
        cnf.at_most([var[g, t] for g in guests], inst.seats, "5. at most seats per table")
        for sex in ("m", "f"):
            same = [var[g, t] for g in guests if inst.gender[g] == sex]
            cnf.at_most(same, limit, "6. gender difference")
    return Encoding(cnf, var)


def dimacs_comments(inst: Instance, enc: Encoding) -> list[str]:
    lines = [
        f"Wedding seating: {len(inst.gender)} guests, {inst.tables} tables x {inst.seats} seats, "
        f"|men - women| <= {inst.max_difference} per table",
        "variable x(g, t) = guest g sits at table t (tables numbered from 1):",
    ]
    lines += [f"x {g} {t + 1} = {v}" for (g, t), v in enc.var.items()]
    lines.append(
        f"variables {len(enc.var) + 1}..{enc.cnf.num_vars} are counter variables (sequential counter)"
    )
    return lines


def decode(inst: Instance, enc: Encoding, assignment: list[bool]) -> dict[str, int]:
    return {g: t for (g, t), v in enc.var.items() if assignment[v]}


def violations(inst: Instance, seating: dict[str, int]) -> list[str]:
    """Checks a seating against the original rules, without the formula."""
    problems = []
    for g in inst.guests:
        if g not in seating:
            problems.append(f"{g} has no table")
    for t in range(inst.tables):
        here = [g for g, table in seating.items() if table == t]
        men = sum(1 for g in here if inst.gender[g] == "m")
        if len(here) > inst.seats:
            problems.append(f"table {t + 1} has {len(here)} guests")
        if abs(men - (len(here) - men)) > inst.max_difference:
            problems.append(f"table {t + 1} has {men} men and {len(here) - men} women")
    for a, b in inst.apart:
        if a in seating and seating.get(a) == seating.get(b):
            problems.append(f"{a} and {b} share table {seating[a] + 1}")
    for group in inst.together:
        if len({seating.get(g) for g in group}) > 1:
            problems.append(f"group {' '.join(group)} is split")
    return problems


def format_seating(inst: Instance, seating: dict[str, int]) -> str:
    lines = []
    for t in range(inst.tables):
        here = sorted((g for g, table in seating.items() if table == t), key=_number)
        men = sum(1 for g in here if inst.gender[g] == "m")
        guests = " ".join(f"{g}({inst.gender[g]})" for g in here)
        lines.append(f"Tavolina {t + 1:>2} [{men}m {len(here) - men}f]: {guests}")
    return "\n".join(lines)


def landscape(inst: Instance, enc: Encoding) -> dict:
    count = len(inst.gender)
    return {
        "guests": count,
        "any_table_for_every_guest": inst.tables**count,
        "x_variables": len(enc.var),
        "counter_variables": enc.cnf.num_vars - len(enc.var),
        "all_assignments": f"2^{enc.cnf.num_vars}",
        "clauses": len(enc.cnf.clauses),
    }
