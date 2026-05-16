from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class VoicePack:
    name: str
    files: list[str] = field(default_factory=list)


class VoicePackManager:
    def list_packs(self) -> list[str]:
        return []
