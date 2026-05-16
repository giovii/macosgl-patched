from __future__ import annotations

from typing import Any


class CensorOverlay:
    def __init__(self, *_, **__):
        self.rects: list[dict[str, Any]] = []
        self.custom_images: list[str] = []

    def update_rects(self, rects: list[dict[str, Any]]) -> None:
        self.rects = list(rects)

    def set_main_window_rect(self, *_args: Any) -> None:
        return None

    def set_custom_images(self, paths: list[str]) -> None:
        self.custom_images = list(paths)

    def show(self) -> None:
        return None

    def hide(self) -> None:
        return None

