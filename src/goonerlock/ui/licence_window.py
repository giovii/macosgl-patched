from __future__ import annotations

from typing import Any


class LicenceWindow:
    """Removed from the active free-build flow."""

    def __init__(self, *_args: Any, **_kwargs: Any):
        self.message = "Free build: activation is not required."

    def exec_(self) -> int:
        return 1

    def set_error(self, message: str) -> None:
        self.message = message

    def set_success(self, message: str) -> None:
        self.message = message

    def reset(self) -> None:
        self.message = "Free build: activation is not required."
