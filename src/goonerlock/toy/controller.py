from __future__ import annotations

from .safety import clamp_level


class ToyController:
    def __init__(self):
        self.level = 0
        self.locked = False

    def set_level(self, level: int) -> None:
        self.level = clamp_level(level)

    def lock(self) -> None:
        self.locked = True

    def release(self) -> None:
        self.locked = False

