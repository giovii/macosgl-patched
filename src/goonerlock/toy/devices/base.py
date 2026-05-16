from __future__ import annotations


class ToyDevice:
    def connect(self) -> bool:
        return False

    def disconnect(self) -> None:
        return None

    def set_level(self, level: int) -> None:
        self.level = int(level)

