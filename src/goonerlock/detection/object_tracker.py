from __future__ import annotations

from typing import Any


class ObjectTracker:
    def __init__(self):
        self._next_id = 1

    def update(self, detections: list[dict[str, Any]]) -> list[dict[str, Any]]:
        out = []
        for det in detections:
            item = dict(det)
            item.setdefault("track_id", self._next_id)
            self._next_id += 1
            out.append(item)
        return out

