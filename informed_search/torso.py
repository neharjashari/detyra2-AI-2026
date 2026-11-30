"""Problem 4: Torso Decompositions (ESA SpOC-3), the model and the official evaluation.

An answer is a decision vector x = [p_1, ..., p_n, t]: an elimination order of
the vertices and a threshold t. The last n - t vertices form the torso. Both
objectives are minimised: t and the torso width. A set of at most 20 vectors is
scored by its hypervolume against the reference point (n, n).
Explained in docs/04-torso.md.

Sets of vertices are stored as Python ints used as bitsets: bit v is 1 when v
is in the set, `a | b` is the union, `a & b` the intersection and
`x.bit_count()` the size. On the medium and hard graphs one evaluation is
about 14 times faster than with Python sets.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "torso"
INSTANCES = ("example", "easy", "medium", "hard")
ESA_PROBLEM_ID = {"easy": "small-graph", "medium": "medium-graph", "hard": "large-graph"}
MAX_WIDTH = 500  # ESA: a width above 500 at any step is scored as 501
MAX_VECTORS = 20  # ESA: at most 20 decision vectors per submission


class Graph:
    def __init__(self, n: int, edges: list[tuple[int, int]]):
        self.n = n
        self.edges = edges
        self.neighbours = [0] * n  # bitset of the neighbours of every vertex
        for u, v in edges:
            self.neighbours[u] |= 1 << v
            self.neighbours[v] |= 1 << u

    def degree(self, v: int) -> int:
        return self.neighbours[v].bit_count()


def parse(text: str) -> Graph:
    # the .gr format of the challenge: one edge "u v" per line, vertices 0..n-1
    edges = []
    for line in text.splitlines():
        if line.strip():
            u, v = map(int, line.split())
            edges.append((u, v))
    n = max(max(e) for e in edges) + 1
    return Graph(n, edges)


def load(name_or_path: str) -> Graph:
    path = Path(name_or_path)
    if not path.exists():
        path = DATA_DIR / f"{name_or_path}.gr"
    return parse(path.read_text(encoding="utf-8"))


def members(bitset: int):
    # the vertices of a bitset, lowest first
    while bitset:
        lowest = bitset & -bitset
        yield lowest.bit_length() - 1
        bitset ^= lowest


# the elimination game


def out_degrees(graph: Graph, order: list[int]) -> list[int]:
    """deg[i] = neighbours of order[i] that come later in the order, fill-in edges included.

    Scan the order from left to right; the later neighbours of a vertex become a
    clique (the new edges are the fill-in), exactly as the challenge describes.
    """
    later = [0] * graph.n
    suffix = 0
    for i in range(graph.n - 1, -1, -1):
        later[i] = suffix
        suffix |= 1 << order[i]
    adjacent = list(graph.neighbours)
    degrees = [0] * graph.n
    for i, u in enumerate(order):
        successors = adjacent[u] & later[i]
        degrees[i] = successors.bit_count()
        for v in members(successors):
            adjacent[v] |= successors ^ (1 << v)
    return degrees


def fitness(graph: Graph, vector: list[int]) -> tuple[int, int]:
    """The official fitness (width, t) of one decision vector, both minimised."""
    order, t = list(vector[:-1]), vector[-1]
    if sorted(order) != list(range(graph.n)) or not 0 <= t < graph.n:
        raise ValueError("a decision vector is a permutation of 0..n-1 followed by t in 0..n-1")
    degrees = out_degrees(graph, order)
    if max(degrees) > MAX_WIDTH:
        return MAX_WIDTH + 1, t
    return max(degrees[t:]), t


def front_of(degrees: list[int]) -> list[tuple[int, int]]:
    """All useful (width, t) points of one order: for every width, the smallest t that reaches it.

    The width for threshold t is max(degrees[t:]), so a scan from the right gives
    every point in one pass.
    """
    if max(degrees) > MAX_WIDTH:
        return [(MAX_WIDTH + 1, 0)]
    points = []
    width = -1
    for t in range(len(degrees) - 1, -1, -1):
        if degrees[t] > width:
            width = degrees[t]
        if points and points[-1][0] == width:
            points[-1] = (width, t)  # same width, smaller t: a better point
        else:
            points.append((width, t))
    return sorted(points)


def hypervolume(points: list[tuple[int, int]], n: int) -> int:
    """Area dominated by the points (both objectives minimised) up to the reference point (n, n)."""
    area = 0
    best_t = n
    staircase = []
    for width, t in sorted(set(points)):
        if width < n and t < best_t:
            staircase.append((width, t))
            best_t = t
    for i, (width, t) in enumerate(staircase):
        next_width = staircase[i + 1][0] if i + 1 < len(staircase) else n
        area += (next_width - width) * (n - t)
    return area


def keep_best(points: list[tuple[int, int]], n: int, k: int = MAX_VECTORS) -> list[tuple[int, int]]:
    """At most k points with a large hypervolume (greedy, not always the best k).

    Repeatedly drop the point whose own share of the area is the smallest. For a
    point between its neighbours on the staircase that share is the rectangle
    (next width - width) x (previous t - t).
    """
    staircase = sorted(points)
    while len(staircase) > k:
        shares = []
        for i, (width, t) in enumerate(staircase):
            next_width = staircase[i + 1][0] if i + 1 < len(staircase) else n
            previous_t = staircase[i - 1][1] if i > 0 else n
            shares.append((next_width - width) * (previous_t - t))
        del staircase[shares.index(min(shares))]
    return staircase


def score(graph: Graph, order: list[int]) -> int:
    """Evaluation function of the search: hypervolume of the best 20 points of one order."""
    return hypervolume(keep_best(front_of(out_degrees(graph, order)), graph.n), graph.n)


def submission(graph: Graph, order: list[int]) -> list[list[int]]:
    points = keep_best(front_of(out_degrees(graph, order)), graph.n)
    return [list(order) + [t] for _, t in points]


def evaluate_submission(graph: Graph, vectors: list[list[int]]) -> int:
    """Official score of a submission: hypervolume of the fitness of every vector (ESA shows -hypervolume)."""
    if not 1 <= len(vectors) <= MAX_VECTORS:
        raise ValueError(f"a submission has 1 to {MAX_VECTORS} decision vectors")
    return hypervolume([fitness(graph, vector) for vector in vectors], graph.n)


def submission_json(name: str, vectors: list[list[int]]) -> list[dict]:
    return [
        {
            "decisionVector": vectors,
            "problem": ESA_PROBLEM_ID.get(name, name),
            "challenge": "spoc-3-torso-decompositions",
        }
    ]


# the initial solution


def min_degree_order(graph: Graph, rng: random.Random | None = None) -> list[int]:
    """Greedy construction: eliminate next the vertex with the fewest remaining neighbours.

    Ties go to the smallest vertex number, or to a random one when rng is given.
    The remaining graph includes the fill-in edges of the vertices eliminated so far.
    """
    adjacent = list(graph.neighbours)
    remaining = set(range(graph.n))
    degree = [graph.degree(v) for v in range(graph.n)]
    order = []
    for _ in range(graph.n):
        fewest = min(degree[v] for v in remaining)
        candidates = [v for v in remaining if degree[v] == fewest]
        u = rng.choice(candidates) if rng else min(candidates)
        order.append(u)
        remaining.discard(u)
        successors = adjacent[u]
        for v in members(successors):
            adjacent[v] = (adjacent[v] | successors) & ~(1 << v) & ~(1 << u)
            degree[v] = adjacent[v].bit_count()
    return order


def landscape(graph: Graph) -> dict:
    digits = math.lgamma(graph.n + 1) / math.log(10)  # log10(n!)
    return {
        "vertices": graph.n,
        "edges": len(graph.edges),
        "max_degree": max(graph.degree(v) for v in range(graph.n)),
        "orders": f"{graph.n}! ≈ 10^{digits:.0f}",
        "decision_vectors": f"{graph.n}! x {graph.n} ≈ 10^{digits + math.log10(graph.n):.0f}",
    }
