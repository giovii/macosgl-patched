from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ChallengeSpec:
    game: str = ""
    objective: str = ""
    goal: int = 1
    metadata: dict = field(default_factory=dict)

