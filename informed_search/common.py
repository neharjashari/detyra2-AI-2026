"""Helpers shared by all problems: a time limit and number formatting."""

from __future__ import annotations

import time
from decimal import Decimal


class TimeLimitReached(Exception):
    pass


class Timer:
    def __init__(self, time_limit: float | None = None):
        self.time_limit = time_limit
        self.start = time.perf_counter()

    def elapsed(self) -> float:
        return time.perf_counter() - self.start

    def check(self, counter: int, every: int = 1_000) -> None:
        # looking at the clock costs time, so only do it every `every` steps
        if self.time_limit is not None and counter % every == 0 and self.elapsed() > self.time_limit:
            raise TimeLimitReached(f"time limit {self.time_limit}s reached")


def sci(value: int) -> str:
    # 59287247761257140625 -> "5.93e19"; Decimal also works for ints too big for a float
    if value < 10**6:
        return f"{value:,}"
    return f"{Decimal(value):.2e}".replace("e+", "e")
