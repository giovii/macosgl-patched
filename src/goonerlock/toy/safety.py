from __future__ import annotations


def clamp_level(level: int, minimum: int = 0, maximum: int = 100) -> int:
    return max(minimum, min(maximum, int(level)))

