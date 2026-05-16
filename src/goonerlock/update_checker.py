from __future__ import annotations


class UpdateChecker:
    def __init__(self, current_version: str = "3.0.1"):
        self.current_version = current_version

    def check(self) -> None:
        return None

