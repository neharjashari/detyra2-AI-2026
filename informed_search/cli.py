"""CLI: python -m informed_search <queens|seating|killer|torso|bench> [options]"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import queens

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
        if res.status == "solved" and (best is None or res.cost < best.cost):
            best = res
    if best is None:
        return 1
    print(f"\nZgjidhja me më pak lëvizje ({best.cost}):")
    print(queens.format_board(board, best.path[-1]))
    print("Përgjigjja:", queens.to_answer(best.path[-1]))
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
