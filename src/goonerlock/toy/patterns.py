from __future__ import annotations


PATTERNS = ["steady", "pulse", "wave"]


def get_pattern(name: str) -> str:
    return name if name in PATTERNS else "steady"

