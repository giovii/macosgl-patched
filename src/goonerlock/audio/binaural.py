from __future__ import annotations

from pathlib import Path

from ..resources import resource_path


def list_packs() -> list[str]:
    base = resource_path("audio", "binaural_packs")
    return sorted(p.stem for p in base.glob("*.yaml")) if base.exists() else []


class BinauralPlayer:
    def __init__(self):
        self.active_pack = ""

    def play(self, pack: str) -> None:
        self.active_pack = pack

    def stop(self) -> None:
        self.active_pack = ""

