"""CLI: python -m informed_search <queens|seating|killer|torso|bench> [options]"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import killer_sudoku as killer
from . import queens, sat, seating, torso, torso_search

ROOT = Path(__file__).resolve().parent.parent


def _positive(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("duhet të jetë numër i plotë pozitiv")
    return number


def _queens_board(value: str) -> str:
    try:
        queens.load(value)
    except (OSError, ValueError) as exc:
        raise argparse.ArgumentTypeError(f"instanca nuk u lexua: {exc}") from None
    return value


# problem 1
def cmd_queens(args: argparse.Namespace) -> int:
    board = queens.load(args.instance)
    if args.seed is None:
        start, how = queens.first_free_start(board), "qeliza e parë e lirë në çdo rresht"
    else:
        start, how = queens.random_start(board, args.seed), f"qeliza të rastit, seed {args.seed}"
    land = queens.landscape(board)
    print(f"Blocked N-Queens: {args.instance}, tabela {land['board']}, të bllokuara: {land['blocked_cells']}")
    print(
        f"Gjendje (një mbretëreshë për rresht): {land['one_queen_per_row']:,}, veprime për gjendje: "
        f"{land['moves_per_state']}"
    )
    print(f"\nGjendja fillestare ({how}):")
    print(queens.format_board(board, start))

    names = list(queens.HEURISTICS) if args.heuristic == "all" else [args.heuristic]
    search = queens.greedy if args.greedy else queens.astar
    title = "Greedy best-first (f = h)" if args.greedy else "A* (f = g + h)"
    print(f"\n{title}:")
    print(
        f"  {'heuristika':<28} {'h(start)':>8} {'statusi':>8} {'lëvizje':>8} {'të zgjeruara':>12} "
        f"{'të gjeneruara':>13} {'b*':>6} {'koha (s)':>9}"
    )
    best = None
    for name in names:
        h = queens.HEURISTICS[name]
        res = search(board, start, h, time_limit=args.time_limit)
        b_star = queens.effective_branching_factor(res.nodes_generated, res.cost or 0)
        cost = "-" if res.cost is None else res.cost
        print(
            f"  {queens.HEURISTIC_NAMES[name]:<28} {h(start):>8} {res.status:>8} {cost:>8} "
            f"{res.nodes_expanded:>12,} {res.nodes_generated:>13,} {b_star:>6.2f} {res.elapsed:>9.3f}"
        )
        if res.status != "solved":
            print(f"  ({res.reason})")
        if res.status == "solved" and (best is None or res.cost < best.cost):
            best = res
    if best is None:
        return 1
    print(f"\nZgjidhja me më pak lëvizje ({best.cost}):")
    print(queens.format_board(board, best.path[-1]))
    print("Përgjigjja:", queens.to_answer(best.path[-1]))
    return 0


# problem 2
def cmd_seating(args: argparse.Namespace) -> int:
    if args.instance:
        inst = seating.parse(Path(args.instance).read_text(encoding="utf-8"))
        name = args.instance
    else:
        inst = seating.generate_size(args.size, seed=args.instance_seed)
        name = f"{args.size}, seed {args.instance_seed}"
    enc = seating.encode(inst)
    men = sum(1 for sex in inst.gender.values() if sex == "m")
    print(
        f"Uljet në dasmë ({name}): {len(inst.gender)} mysafirë ({men}m, {len(inst.gender) - men}f), "
        f"{inst.tables} tavolina me {inst.seats} karrige, |m - f| <= {inst.max_difference} për tavolinë"
    )
    print(f"Çifte që s'ulen bashkë: {len(inst.apart)}, grupe që ulen bashkë: {len(inst.together)}")
    print(f"\nFormula CNF: {enc.cnf.num_vars:,} variabla, {len(enc.cnf.clauses):,} klauzola")
    for kind, count in sorted(enc.cnf.kinds.items()):
        print(f"  {kind:<34} {count:>7,}")
    if args.dimacs:
        Path(args.dimacs).write_text(
            sat.to_dimacs(enc.cnf, seating.dimacs_comments(inst, enc)), encoding="utf-8"
        )
        print(f"DIMACS u ruajt në {args.dimacs}")

    solvers = ["gsat", "walksat"] if args.solver == "both" else [args.solver]
    found = None
    for solver in solvers:
        if solver == "gsat":
            res = sat.gsat(
                enc.cnf,
                max_flips=args.max_flips or 20_000,
                max_tries=20,
                seed=args.seed,
                time_limit=args.time_limit,
            )
        else:
            res = sat.walksat(
                enc.cnf,
                noise=args.noise,
                max_flips=args.max_flips or 5_000_000,
                seed=args.seed,
                time_limit=args.time_limit,
            )
        print(
            f"\n{solver.upper()}: {res.status}, përmbysje (flips) {res.flips:,}, përpjekje {res.tries}, "
            f"më së paku klauzola të pakënaqura {res.best_unsat}, koha {res.elapsed:.2f} s"
        )
        if res.assignment and found is None:
            found = res
    if found is None:
        return 1
    places = seating.decode(inst, enc, found.assignment)
    print("\nUljet:")
    print(seating.format_seating(inst, places))
    problems = seating.violations(inst, places)
    print("Kontrolli me rregullat origjinale:", "në rregull" if not problems else problems)
    return 0 if not problems else 1


# problem 3
KILLER_METHODS = {
    "bt": ("backtracking", False, False),
    "fc": ("backtracking + forward checking", True, False),
    "fc-mrv": ("backtracking + forward checking + MRV", True, True),
}


def _killer_puzzle(value: str) -> str:
    try:
        killer.parse(Path(value).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise argparse.ArgumentTypeError(f"enigma nuk u lexua: {exc}") from None
    return value


def cmd_killer(args: argparse.Namespace) -> int:
    if args.puzzle:
        puzzles = [(args.puzzle, killer.parse(Path(args.puzzle).read_text(encoding="utf-8")))]
    else:
        levels = killer.LEVELS if args.level == "all" else (args.level,)
        puzzles = [(name, p) for level in levels for name, p in killer.load_puzzles(level)]
    methods = list(KILLER_METHODS) if args.method == "all" else [args.method]
    exit_code = 0
    for name, puzzle in puzzles:
        land = killer.landscape(puzzle)
        print(f"\n=== {name}: {land['cages']} kafaze, më i madhi me {land['largest_cage']} qeliza ===")
        print(killer.format_grid(puzzle))
        solution = None
        for key in methods:
            label, fc, mrv = KILLER_METHODS[key]
            res = killer.solve(puzzle, forward_checking=fc, mrv=mrv, node_limit=args.node_limit)
            print(
                f"  {label:<40} {res.status:>7}  nyje {res.nodes:>10,}  kthime mbrapa {res.backtracks:>10,}  "
                f"koha {res.elapsed:.3f} s"
            )
            if res.status == "limit":
                print(f"    ({res.reason})")
            solution = solution or res.solution
        if solution:
            print(killer.format_grid(puzzle, solution))
            print("Zgjidhje e vlefshme:", killer.is_solution(puzzle, solution))
        else:
            exit_code = 1
    return exit_code


# problem 4
TORSO_BUDGET = {"example": 200, "easy": 2_000, "medium": 400, "hard": 100}


def cmd_torso(args: argparse.Namespace) -> int:
    graph = torso.load(args.instance)
    land = torso.landscape(graph)
    print(
        f"Torso Decompositions: {args.instance}, n = {graph.n} kulme, {land['edges']:,} brinjë, "
        f"shkalla max {land['max_degree']}; renditje të mundshme {land['orders']}"
    )
    budget = args.evaluations or TORSO_BUDGET.get(args.instance, 1_000)
    start = torso.min_degree_order(graph)
    degrees = torso.out_degrees(graph, start)
    points = torso.front_of(degrees)
    print(
        f"\nZgjidhja fillestare (min-degree): gjerësia e tërë renditjes {max(degrees)}, {len(points)} pika, "
        f"hipervëllimi i 20 më të mirave {torso.score(graph, start):,}"
    )
    methods = list(torso_search.METHODS) if args.method == "all" else [args.method]
    best = None
    for key in methods:
        run = torso_search.METHODS[key](graph, start, budget, args.seed)
        print(
            f"  {torso_search.METHOD_NAMES[key]:<20} hipervëllimi {run.best_score:>10,}  "
            f"fitimi {run.best_score - run.start_score:>+7,}  vlerësime {run.evaluations:>6,}  "
            f"pranuar {run.accepted:>6,}  koha {run.elapsed:.1f} s"
        )
        if best is None or run.best_score > best.best_score:
            best = run
    order = best.best_order if best else start
    vectors = torso.submission(graph, order)
    official = torso.evaluate_submission(graph, vectors)
    print(f"\nPikat (gjerësia, t) e dorëzimit më të mirë ({len(vectors)} vektorë):")
    print("  " + " ".join(str(torso.fitness(graph, v)) for v in vectors))
    print(f"Rezultati zyrtar (ESA, 20 pikat e zgjedhura saktë): -{official:,}")
    if args.submission:
        text = json.dumps(torso.submission_json(args.instance, vectors))
        Path(args.submission).write_text(text, encoding="utf-8")
        print(f"Dorëzimi u ruajt në {args.submission}")
    return 0


def cmd_bench(args: argparse.Namespace) -> int:
    from . import experiments

    experiments.run_all(Path(args.out), args.only)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m informed_search",
        description="Detyra 2 - Inteligjenca Artificiale: A*, SAT, CSP dhe kërkimi lokal",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    limit_help = "kufiri i kohës në sekonda (default: %(default)s)"

    p = sub.add_parser("queens", help="Problemi 1: Blocked N-Queens me A*")
    p.add_argument(
        "--instance",
        type=_queens_board,
        default="example-4",
        help=f"instanca në data/queens ({', '.join(queens.bundled_instances())}) ose rruga e skedarit",
    )
    p.add_argument(
        "--heuristic", choices=[*queens.HEURISTICS, "all"], default="all", help="heuristika (default: all)"
    )
    p.add_argument(
        "--seed", type=int, help="gjendja fillestare e rastit me këtë seed (default: qeliza e parë e lirë)"
    )
    p.add_argument("--greedy", action="store_true", help="greedy best-first (f = h) në vend të A*")
    p.add_argument("--time-limit", type=float, default=60.0, help=limit_help)
    p.set_defaults(func=cmd_queens)

    p = sub.add_parser("seating", help="Problemi 2: uljet në dasmë si SAT, me GSAT dhe WalkSAT")
    p.add_argument(
        "--size", choices=list(seating.SIZES), default="full", help="instanca e gjeneruar (default: full)"
    )
    p.add_argument(
        "--instance", help="instancë nga skedari (formati i results/seating-instance.txt), në vend të --size"
    )
    p.add_argument("--instance-seed", type=int, default=1, help="seed i instancës së gjeneruar (default: 1)")
    p.add_argument(
        "--solver", choices=["gsat", "walksat", "both"], default="walksat", help="(default: walksat)"
    )
    p.add_argument(
        "--noise", type=float, default=0.2, help="probabiliteti i hapit të rastit te WalkSAT (default: 0.2)"
    )
    p.add_argument(
        "--max-flips",
        type=_positive,
        help="përmbysje për përpjekje (default: 20 000 GSAT, 5 000 000 WalkSAT)",
    )
    p.add_argument("--seed", type=int, default=1, help="seed i zgjidhësit (default: 1)")
    p.add_argument("--dimacs", help="ruaj formulën në këtë skedar DIMACS")
    p.add_argument("--time-limit", type=float, default=60.0, help=limit_help)
    p.set_defaults(func=cmd_seating)

    p = sub.add_parser("killer", help="Problemi 3: Killer Sudoku si CSP")
    p.add_argument("--level", choices=[*killer.LEVELS, "all"], default="all", help="niveli (default: all)")
    p.add_argument("--puzzle", type=_killer_puzzle, help="enigmë nga skedari (formati i data/killer)")
    p.add_argument(
        "--method", choices=[*KILLER_METHODS, "all"], default="all", help="algoritmi (default: all)"
    )
    p.add_argument(
        "--node-limit", type=_positive, default=2_000_000, help="kufiri i nyjeve (default: %(default)s)"
    )
    p.set_defaults(func=cmd_killer)

    p = sub.add_parser("torso", help="Problemi 4: Torso Decompositions me kërkim lokal")
    p.add_argument(
        "--instance",
        default="example",
        help=f"grafi në data/torso ({', '.join(torso.INSTANCES)}) ose skedar .gr (default: example)",
    )
    p.add_argument(
        "--method",
        choices=[*torso_search.METHODS, "all"],
        default="all",
        help="metaheuristika (default: all)",
    )
    p.add_argument(
        "--evaluations", type=_positive, help="vlerësime për metodë (default: 200/2000/400/100 sipas grafit)"
    )
    p.add_argument("--seed", type=int, default=1, help="seed (default: 1)")
    p.add_argument("--submission", help="ruaj dorëzimin në formatin JSON të ESA në këtë skedar")
    p.set_defaults(func=cmd_torso)

    p = sub.add_parser("bench", help="ekzekuto eksperimentet -> results/")
    p.add_argument("--out", default=str(ROOT / "results"), help="dosja e tabelave (default: results)")
    p.add_argument("--only", choices=["queens", "seating", "killer", "torso"], help="vetëm një problem")
    p.set_defaults(func=cmd_bench)
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    return args.func(args)
