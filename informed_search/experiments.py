"""Runs all experiments and writes the tables in results/*.md (`bench` command)."""

from __future__ import annotations

import platform
import time
from datetime import date
from pathlib import Path

from . import queens
from .common import sci

TIME_LIMIT = 60.0


def table(headers: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def header(title: str, note: str) -> str:
    return (
        f"# {title}\n\n"
        f"Gjeneruar me `python -m informed_search bench` më {date.today().isoformat()} "
        f"(Python {platform.python_version()}, {platform.system()} {platform.machine()}).\n"
        f"{note}\n"
    )


def fmt_time(seconds: float) -> str:
    return f"{seconds:.3f}" if seconds < 10 else f"{seconds:.1f}"


# problem 1

QUEENS_EXACT = [
    ("example-4", None),
    ("random 6x6, 25%", (6, 0.25, 1)),
    ("random 7x7, 25%", (7, 0.25, 1)),
    ("random 8x8, 30%", (8, 0.3, 1)),
]
QUEENS_RUNS = [
    ("example-4", [None]),
    ("csplib-block-10-20-1", [1, 2, 3]),
    ("csplib-block-10-30-1", [1, 2, 3]),
    ("csplib-block-10-40-2", [1, 2, 3]),
]


def _queens_board(name: str, spec) -> queens.Board:
    return queens.load(name) if spec is None else queens.random_board(*spec)


def queens_report() -> str:
    note = (
        "Numri i nyjeve dhe kostot janë deterministike (seed-et janë fikse); kohët varen nga kompjuteri. "
        f"Kufiri: {TIME_LIMIT:.0f} s ose 2 000 000 nyje të zgjeruara për ekzekutim."
    )
    parts = [header("Rezultatet - Problemi 1: Blocked N-Queens me A*", note)]

    parts.append("## 1. Hapësira e kërkimit\n")
    rows = []
    for name, spec in QUEENS_EXACT + [(name, None) for name, _ in QUEENS_RUNS[1:]]:
        land = queens.landscape(_queens_board(name, spec))
        rows.append(
            [
                name,
                land["board"],
                land["blocked_cells"],
                sci(land["any_cell_for_every_queen"]),
                sci(land["one_queen_per_row"]),
                land["moves_per_state"],
            ]
        )
    parts.append(
        table(
            [
                "instanca",
                "tabela",
                "të bllokuara",
                "N mbretëresha kudo",
                "një për rresht",
                "veprime për gjendje",
            ],
            rows,
        )
    )

    parts.append("\n## 2. Heuristikat kundrejt kostos së saktë h* (të gjitha gjendjet e tabelave të vogla)\n")
    parts.append('h* llogaritet me BFS nga të gjitha gjendjet qëllim. "Mbivlerëson" = h(s) > h*(s).\n')
    rows = []
    for name, spec in QUEENS_EXACT:
        board = _queens_board(name, spec)
        exact = queens.exact_costs(board)
        for key in ["h1", "h2", "h3", "h4"]:
            h = queens.HEURISTICS[key]
            over = worst = 0
            ratio_sum = ratio_count = 0
            for state, cost in exact.items():
                value = h(state)
                if value > cost:
                    over += 1
                worst = max(worst, value - cost)
                if cost > 0:
                    ratio_sum += value / cost
                    ratio_count += 1
            rows.append(
                [
                    name,
                    len(exact),
                    max(exact.values()),
                    queens.HEURISTIC_NAMES[key],
                    f"{100 * over / len(exact):.1f}%",
                    worst,
                    f"{ratio_sum / ratio_count:.2f}",
                ]
            )
    parts.append(
        table(
            ["tabela", "gjendje", "h* max", "heuristika", "mbivlerëson", "max (h - h*)", "mesatarja h / h*"],
            rows,
        )
    )

    parts.append("\n## 3. A* me secilën heuristikë dhe greedy best-first me h1\n")
    parts.append(
        "Fillimi: `-` = qeliza e parë e lirë në çdo rresht, numër = seed i gjendjes së rastit. "
        "Kosto optimale = kosto e A* me h4 (e pranueshme).\n"
    )
    rows = []
    totals: dict[str, list] = {}
    for name, seeds in QUEENS_RUNS:
        board = queens.load(name)
        for seed in seeds:
            start = queens.first_free_start(board) if seed is None else queens.random_start(board, seed)
            runs = []
            keys = ["h0", "h1", "h2", "h3", "h4"] if board.n <= 6 else ["h1", "h2", "h3", "h4"]
            for key in keys:
                runs.append(
                    (f"A* {key}", queens.astar(board, start, queens.HEURISTICS[key], time_limit=TIME_LIMIT))
                )
            runs.append(
                ("greedy h1", queens.greedy(board, start, queens.attacking_pairs, time_limit=TIME_LIMIT))
            )
            optimum = dict(runs)["A* h4"].cost
            for label, res in runs:
                b_star = queens.effective_branching_factor(res.nodes_generated, res.cost or 0)
                rows.append(
                    [
                        name,
                        "-" if seed is None else seed,
                        label,
                        res.status,
                        "-" if res.cost is None else res.cost,
                        optimum,
                        f"{res.nodes_expanded:,}",
                        f"{res.nodes_generated:,}",
                        f"{b_star:.2f}",
                        fmt_time(res.elapsed),
                    ]
                )
                if board.n > 6:
                    totals.setdefault(label, []).append(res)
    parts.append(
        table(
            [
                "instanca",
                "fillimi",
                "algoritmi",
                "statusi",
                "lëvizje",
                "optimumi",
                "të zgjeruara",
                "të gjeneruara",
                "b*",
                "koha (s)",
            ],
            rows,
        )
    )

    parts.append("\n## 4. Përmbledhje për 9 ekzekutimet në tabelat 10 x 10\n")
    optimum_of = [r.cost for r in totals["A* h4"]]
    rows = []
    for label, results in totals.items():
        costs = [r.cost for r in results]
        solved = [c for c in costs if c is not None]
        optimal = sum(1 for c, best in zip(costs, optimum_of, strict=True) if c == best)
        rows.append(
            [
                label,
                f"{len(solved)}/{len(results)}",
                f"{optimal}/{len(results)}",
                sum(solved),
                sum(solved) - sum(optimum_of),
                f"{sum(r.nodes_expanded for r in results):,}",
                fmt_time(sum(r.elapsed for r in results)),
            ]
        )
    parts.append(
        table(
            [
                "algoritmi",
                "të zgjidhura",
                "me kosto optimale",
                "lëvizje gjithsej",
                "mbi optimumin",
                "të zgjeruara gjithsej",
                "koha gjithsej (s)",
            ],
            rows,
        )
    )
    return "\n".join(parts) + "\n"


JOBS = {
    "queens": ("01-blocked-queens.md", queens_report),
}


def run_all(out_dir: Path, only: str | None = None) -> None:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for key, (name, job) in JOBS.items():
        if only and key != only:
            continue
        start = time.perf_counter()
        (out_dir / name).write_text(job(), encoding="utf-8")
        print(f"{name}: {time.perf_counter() - start:.1f} s")
