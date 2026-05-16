from __future__ import annotations

from .spec import ChallengeSpec


class ChallengeEvaluator:
    def __init__(self, spec: ChallengeSpec | None = None):
        self.spec = spec or ChallengeSpec()
        self.progress = 0

    def update(self, event: dict) -> dict:
        if event.get("success"):
            self.progress += 1
        return {"progress": self.progress, "complete": self.progress >= self.spec.goal}


def evaluate(spec: ChallengeSpec, event: dict) -> dict:
    return ChallengeEvaluator(spec).update(event)
