from __future__ import annotations

from collections import Counter
from typing import Any


class StatsTracker:
    def __init__(self):
        self.counters = Counter()

    def increment(self, key: str, amount: int = 1) -> None:
        self.counters[key] += amount

    def snapshot(self) -> dict[str, Any]:
        return dict(self.counters)

