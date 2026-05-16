from __future__ import annotations


def unlocked(stats: dict[str, int]) -> list[str]:
    return [key for key, value in stats.items() if value > 0]

