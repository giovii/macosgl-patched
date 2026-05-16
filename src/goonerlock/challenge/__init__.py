"""Game-challenge feature — Dom-set tasks with proportional session-timer impact.

See docs/design-mockups/game-challenge.html for the UI target and
.claude/plans/majestic-wobbling-sparrow.md for the staged plan.
"""

from .spec import ChallengeSpec
from .evaluator import evaluate
from .controller import ChallengeController

__all__ = ['ChallengeSpec', 'evaluate', 'ChallengeController']
