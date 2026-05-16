from __future__ import annotations

from typing import Any

from .body_part_detector import BodyPartDetector


class ScreenScanner:
    def __init__(self, monitor_index: int = 0, detector: BodyPartDetector | None = None, **_kwargs: Any):
        self.monitor_index = monitor_index
        self.detector = detector or BodyPartDetector()
        self._last_frame = None

    def last_frame(self):
        return self._last_frame

    def get_screen_size(self) -> tuple[int, int]:
        return (0, 0)

    def get_monitor_offset(self) -> tuple[int, int]:
        return (0, 0)

    def capture(self):
        return self._last_frame

    def scan(self) -> list[dict[str, Any]]:
        return self.detector.detect(self._last_frame)

