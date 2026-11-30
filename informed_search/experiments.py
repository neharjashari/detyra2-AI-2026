"""Runs all experiments and writes the tables in results/*.md (`bench` command)."""

from __future__ import annotations

import platform
import random
import time
from datetime import date
from pathlib import Path

from . import killer_sudoku as killer
from . import queens, sat, seating, torso, torso_search
from .common import sci

NODE_LIMIT = 2_000_000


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
        f"Kufiri: {NODE_LIMIT:,} nyje të zgjeruara për ekzekutim."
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
                sci(land["any_free_cells"]),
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
                "N qeliza të lira C(N²-b, N)",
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
                    (f"A* {key}", queens.astar(board, start, queens.HEURISTICS[key], node_limit=NODE_LIMIT))
                )
            runs.append(
                ("greedy h1", queens.greedy(board, start, queens.attacking_pairs, node_limit=NODE_LIMIT))
            )
            optimum = dict(runs)["A* h4"].cost  # h4 is admissible, so this is the fewest moves
            for label, res in runs:
                b_star = queens.effective_branching_factor(res.nodes_generated, res.cost or 0)
                rows.append(
                    [
                        name,
                        "-" if seed is None else seed,
                        label,
                        res.status,
                        "-" if res.cost is None else res.cost,
                        "-" if optimum is None else optimum,
                        f"{res.nodes_expanded:,}",
                        f"{res.nodes_generated:,}",
                        f"{res.max_frontier:,}",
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
                "frontier max",
                "b*",
                "koha (s)",
            ],
            rows,
        )
    )

    parts.append("\n## 4. Përmbledhje për 9 ekzekutimet në tabelat 10 x 10\n")
    optimum_of = [r.cost for r in totals["A* h4"]]
    if None in optimum_of:
        parts.append("A* me h4 nuk mbaroi në çdo ekzekutim, prandaj optimumi nuk dihet kudo.")
        return "\n".join(parts) + "\n"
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
                sum(c - best for c, best in zip(costs, optimum_of, strict=True) if c is not None),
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


# problem 2


def seating_report(out_dir: Path) -> str:
    note = (
        "Instancat gjenerohen me seed 1; çdo zgjidhës ekzekutohet me seed-et 1, 2, 3. Numri i përmbysjeve "
        "(flips) është deterministik; kohët varen nga kompjuteri."
    )
    parts = [header("Rezultatet - Problemi 2: Uljet në dasmë si SAT", note)]
    full = seating.generate_size("full")
    enc = seating.encode(full)
    (out_dir / "seating-instance.txt").write_text(seating.to_text(full), encoding="utf-8")
    dimacs = sat.to_dimacs(enc.cnf, seating.dimacs_comments(full, enc))
    (out_dir / "seating.cnf").write_text(dimacs, encoding="utf-8")
    parts.append(
        "Instanca e plotë është në [`seating-instance.txt`](seating-instance.txt) dhe formula në "
        "[`seating.cnf`](seating.cnf) (DIMACS).\n"
    )

    parts.append("## 1. Madhësia e formulës për instancën e plotë (100 mysafirë, 10 x 10)\n")
    rows = [[kind, f"{count:,}"] for kind, count in sorted(enc.cnf.kinds.items())]
    rows.append(["gjithsej", f"{len(enc.cnf.clauses):,}"])
    parts.append(table(["lloji i klauzolës", "klauzola"], rows))
    land = seating.landscape(full, enc)
    parts.append(
        f"\nVariabla: {land['x_variables']:,} x(g, t) + {land['counter_variables']:,} variabla numëruese = "
        f"{enc.cnf.num_vars:,}. Hapësira: 10^100 ulje të mundshme (çdo mysafir në çdo tavolinë), "
        f"{land['all_assignments']} vlerësime të variablave.\n"
    )

    parts.append("## 2. GSAT dhe WalkSAT në instanca me madhësi të ndryshme\n")
    parts.append(
        "GSAT: min(5 x variablat, 20 000) përmbysje për përpjekje, deri në 20 përpjekje (vetëm 1 përpjekje "
        "për instancën e plotë, ku një përmbysje e GSAT kushton rreth 0.8 ms). "
        "WalkSAT: një përpjekje, zhurma p = 0.2, deri në 5 000 000 përmbysje.\n"
    )
    rows = []
    for size, (tables, seats, *_rest) in seating.SIZES.items():
        inst = seating.generate_size(size)
        sized = seating.encode(inst)
        for solver in ("gsat", "walksat"):
            for seed in (1, 2, 3):
                if solver == "gsat":
                    flips = min(5 * sized.cnf.num_vars, 20_000)
                    tries = 1 if size == "full" else 20
                    res = sat.gsat(sized.cnf, max_flips=flips, max_tries=tries, seed=seed)
                else:
                    res = sat.walksat(sized.cnf, noise=0.2, max_flips=5_000_000, seed=seed)
                ok = "-"
                if res.assignment:
                    problems = seating.violations(inst, seating.decode(inst, sized, res.assignment))
                    ok = "jo" if problems else "po"
                rows.append(
                    [
                        f"{size} ({len(inst.gender)} mysafirë, {tables} x {seats})",
                        f"{sized.cnf.num_vars:,}",
                        f"{len(sized.cnf.clauses):,}",
                        solver.upper(),
                        seed,
                        res.status,
                        f"{res.flips:,}",
                        res.tries,
                        res.best_unsat,
                        f"{res.sideways:,}" if solver == "gsat" else "-",
                        ok,
                        fmt_time(res.elapsed),
                    ]
                )
    parts.append(
        table(
            [
                "instanca",
                "variabla",
                "klauzola",
                "zgjidhësi",
                "seed",
                "statusi",
                "përmbysje",
                "përpjekje",
                "min. të pakënaqura",
                "hapa anash (GSAT)",
                "ulje e vlefshme",
                "koha (s)",
            ],
            rows,
        )
    )

    parts.append("\n## 3. WalkSAT në instancën e plotë: zgjedhja e zhurmës p\n")
    rows = []
    for noise in (0.1, 0.2, 0.3, 0.5):
        for seed in (1, 2, 3):
            res = sat.walksat(enc.cnf, noise=noise, max_flips=3_000_000, seed=seed)
            rows.append([noise, seed, res.status, f"{res.flips:,}", res.best_unsat, fmt_time(res.elapsed)])
    parts.append(table(["p", "seed", "statusi", "përmbysje", "min. të pakënaqura", "koha (s)"], rows))

    parts.append("\n## 4. Uljet e gjetura nga WalkSAT (p = 0.2, seed 1)\n")
    res = sat.walksat(enc.cnf, noise=0.2, max_flips=5_000_000, seed=1)
    if res.assignment:
        places = seating.decode(full, enc, res.assignment)
        problems = seating.violations(full, places)
        parts.append(f"```text\n{seating.format_seating(full, places)}\n```\n")
        parts.append(
            "Kontrolli me rregullat origjinale: " + ("në rregull." if not problems else str(problems))
        )
    return "\n".join(parts) + "\n"


# problem 3

KILLER_NODE_LIMIT = 2_000_000


def killer_report() -> str:
    note = (
        "Numri i nyjeve (vlera të provuara) është deterministik; kohët varen nga kompjuteri. "
        f"Kufiri: {KILLER_NODE_LIMIT:,} nyje për ekzekutim."
    )
    parts = [header("Rezultatet - Problemi 3: Killer Sudoku si CSP", note)]
    methods = [
        ("backtracking", False, False),
        ("BT + forward checking", True, False),
        ("BT + forward checking + MRV", True, True),
    ]
    rows = []
    totals: dict[str, list] = {label: [] for label, _, _ in methods}
    for level in killer.LEVELS:
        for name, puzzle in killer.load_puzzles(level):
            land = killer.landscape(puzzle)
            for label, fc, mrv in methods:
                res = killer.solve(puzzle, forward_checking=fc, mrv=mrv, node_limit=KILLER_NODE_LIMIT)
                valid = "po" if res.solution and killer.is_solution(puzzle, res.solution) else "-"
                rows.append(
                    [
                        name,
                        land["cages"],
                        land["largest_cage"],
                        label,
                        res.status,
                        f"{res.nodes:,}",
                        f"{res.backtracks:,}",
                        valid,
                        fmt_time(res.elapsed),
                    ]
                )
                totals[label].append(res)
    parts.append("## 1. Të gjitha enigmat me tri variantet e backtracking\n")
    parts.append(
        table(
            [
                "enigma",
                "kafaze",
                "kafazi më i madh",
                "algoritmi",
                "statusi",
                "nyje",
                "kthime mbrapa",
                "zgjidhje e vlefshme",
                "koha (s)",
            ],
            rows,
        )
    )
    parts.append("\n## 2. Përmbledhje\n")
    rows = []
    for label, results in totals.items():
        solved = [r for r in results if r.status == "solved"]
        rows.append(
            [
                label,
                f"{len(solved)}/{len(results)}",
                f"{sum(r.nodes for r in solved):,}",
                f"{max((r.nodes for r in solved), default=0):,}",
                fmt_time(sum(r.elapsed for r in results)),
            ]
        )
    parts.append(
        table(["algoritmi", "të zgjidhura", "nyje (të zgjidhurat)", "nyje max", "koha gjithsej (s)"], rows)
    )

    parts.append("\n## 3. Shembull: enigma medium-1 dhe zgjidhja\n")
    puzzle = dict(killer.load_puzzles("medium"))["medium-1"]
    res = killer.solve(puzzle)
    sums = ", ".join(f"{cage.name} {cage.total}" for cage in sorted(puzzle.cages, key=lambda c: c.name))
    parts.append(f"```text\n{killer.format_grid(puzzle)}\n```\n\nShumat e kafazeve: {sums}.\n")
    parts.append(f"```text\n{killer.format_grid(puzzle, res.solution)}\n```")
    return "\n".join(parts) + "\n"


# problem 4

TORSO_RUNS = {"easy": (2_000, (1, 2, 3)), "medium": (400, (1, 2)), "hard": (100, (1,))}


def torso_report() -> str:
    note = (
        "Buxheti i çdo metode është një numër i fiksuar vlerësimesh, me seed-e fikse, prandaj hipervëllimet "
        "janë deterministike; kohët varen nga kompjuteri. Rezultati zyrtar i ESA është -hipervëllimi."
    )
    parts = [header("Rezultatet - Problemi 4: Torso Decompositions me kërkim lokal", note)]
    graphs = {name: torso.load(name) for name in torso.INSTANCES}

    parts.append("## 1. Instancat\n")
    rows = []
    for name, graph in graphs.items():
        land = torso.landscape(graph)
        rows.append(
            [
                name,
                torso.ESA_PROBLEM_ID.get(name, "-"),
                graph.n,
                f"{land['edges']:,}",
                land["max_degree"],
                land["orders"],
                land["decision_vectors"],
            ]
        )
    parts.append(
        table(
            ["grafi", "emri te ESA", "kulme n", "brinjë", "shkalla max", "renditje n!", "vektorë vendimi"],
            rows,
        )
    )

    parts.append("\n## 2. Zgjidhja fillestare: renditje e rastit kundrejt min-degree\n")
    rows = []
    starts = {}
    for name, graph in graphs.items():
        random_order = list(range(graph.n))
        random.Random(1).shuffle(random_order)
        starts[name] = torso.min_degree_order(graph)
        for label, order in [("e rastit (seed 1)", random_order), ("min-degree", starts[name])]:
            degrees = torso.out_degrees(graph, order)
            points = torso.front_of(degrees)
            rows.append(
                [
                    name,
                    label,
                    max(degrees),
                    "po" if max(degrees) > torso.MAX_WIDTH else "jo",
                    len(points),
                    f"{torso.score(graph, order):,}",
                ]
            )
    parts.append(
        table(
            [
                "grafi",
                "renditja",
                "gjerësia e tërë renditjes",
                "mbi kufirin 500",
                "pika",
                "hipervëllimi (20 pika)",
            ],
            rows,
        )
    )

    parts.append("\n## 3. Fqinjët e zgjidhjes min-degree (200 lëvizje të rastit, seed 1)\n")
    rows = []
    for name in ("easy", "medium", "hard"):
        stats = torso_search.neighbour_statistics(graphs[name], starts[name], 200, seed=1)
        rows.append(
            [
                name,
                stats["better"],
                stats["equal"],
                stats["worse"],
                f"{stats['mean_worsening']:,.0f}",
                f"{stats['largest_worsening']:,}",
            ]
        )
    parts.append(
        table(
            ["grafi", "më të mirë", "të barabartë", "më të këqij", "përkeqësimi mesatar", "përkeqësimi max"],
            rows,
        )
    )

    parts.append("\n## 4. Metaheuristikat, të gjitha nga zgjidhja min-degree\n")
    rows = []
    best_runs = {}
    for name, (budget, seeds) in TORSO_RUNS.items():
        for key, method in torso_search.METHODS.items():
            for seed in seeds:
                run = method(graphs[name], starts[name], budget, seed)
                rows.append(
                    [
                        name,
                        torso_search.METHOD_NAMES[key],
                        seed,
                        f"{run.start_score:,}",
                        f"{run.after_start:,}",
                        f"{run.best_score:,}",
                        f"{run.best_score - run.start_score:+,}",
                        f"{run.evaluations:,}",
                        f"{run.accepted:,}",
                        fmt_time(run.elapsed),
                    ]
                )
                if name not in best_runs or run.best_score > best_runs[name].best_score:
                    best_runs[name] = run
    parts.append(
        table(
            [
                "grafi",
                "metoda",
                "seed",
                "fillimi (min-degree)",
                "pas popullatës fillestare",
                "më i miri",
                "fitimi",
                "vlerësime",
                "pranuar / gjenerata",
                "koha (s)",
            ],
            rows,
        )
    )

    parts.append("\n## 5. Dorëzimi më i mirë për çdo graf (rezultati zyrtar = -HV)\n")
    parts.append(
        "Gjatë kërkimit 20 pikat zgjidhen me metodën lakmuese; për dorëzimin final zgjidhen me "
        "programim dinamik (zgjedhja e saktë e 20 pikave nga e njëjta renditje).\n"
    )
    rows = []
    for name, run in best_runs.items():
        graph = graphs[name]
        vectors = torso.submission(graph, run.best_order)
        official = torso.evaluate_submission(graph, vectors)
        points = sorted(torso.fitness(graph, v) for v in vectors)
        method = (
            run.method if run.best_score > run.start_score else "min-degree (asnjë metodë s'e përmirësoi)"
        )
        rows.append(
            [
                name,
                method,
                f"-{run.best_score:,}",
                len(vectors),
                f"-{official:,}",
                " ".join(f"({w},{t})" for w, t in points[:4]) + (" ..." if len(points) > 4 else ""),
            ]
        )
    parts.append(
        table(
            [
                "grafi",
                "renditja nga",
                "20 pika lakmuese",
                "vektorë",
                "20 pika të sakta (dorëzimi)",
                "pikat e para (gjerësia, t)",
            ],
            rows,
        )
    )
    return "\n".join(parts) + "\n"


JOBS = {
    "queens": ("01-blocked-queens.md", queens_report),
    "seating": ("02-seating-sat.md", seating_report),
    "killer": ("03-killer-sudoku.md", killer_report),
    "torso": ("04-torso.md", torso_report),
}


NEEDS_DIR = {"seating"}


def run_all(out_dir: Path, only: str | None = None) -> None:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for key, (name, job) in JOBS.items():
        if only and key != only:
            continue
        start = time.perf_counter()
        text = job(out_dir) if key in NEEDS_DIR else job()
        (out_dir / name).write_text(text, encoding="utf-8")
        print(f"{name}: {time.perf_counter() - start:.1f} s")
