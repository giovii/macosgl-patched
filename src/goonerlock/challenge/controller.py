from __future__ import annotations

from .evaluator import ChallengeEvaluator
from .spec import ChallengeSpec


class ChallengeController:
    def __init__(self):
        self.evaluator = ChallengeEvaluator()

    def start(self, spec: ChallengeSpec) -> None:
        self.evaluator = ChallengeEvaluator(spec)

    def stop(self) -> None:
        self.evaluator = ChallengeEvaluator()

