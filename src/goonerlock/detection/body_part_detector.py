from __future__ import annotations

from pathlib import Path
from typing import Any

from ..resources import model_path


class BodyPartDetector:
    def __init__(self, model: str | Path | None = None, confidence: float = 0.35):
        self.model_path = Path(model) if model is not None else model_path()
        self.confidence = float(confidence)

    def is_available(self) -> bool:
        return self.model_path.exists()

    def detect(self, frame: Any) -> list[dict[str, Any]]:
        if frame is None:
            return []
        return []

    def close(self) -> None:
        return None

