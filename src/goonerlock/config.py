from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class DetectorConfig:
    targets: list[str] = field(default_factory=lambda: ["person"])
    monitor_index: int = 0
    confidence: float = 0.35
    tile_size: int = 64
    censor_style: str = "mosaic"
    shape: str = "box"
    padding: int = 8
    eyes_only: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "DetectorConfig":
        if not isinstance(data, dict):
            return cls()
        allowed = {field_name for field_name in cls.__dataclass_fields__}
        clean = {k: v for k, v in data.items() if k in allowed}
        return cls(**clean)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class UserConfig:
    username: str = ""
    locale: str = "en"
    onboarding_complete: bool = False
    detector: DetectorConfig = field(default_factory=DetectorConfig)

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "UserConfig":
        if not isinstance(data, dict):
            return cls()
        detector = DetectorConfig.from_dict(data.get("detector"))
        return cls(
            username=str(data.get("username", "")),
            locale=str(data.get("locale", "en")),
            onboarding_complete=bool(data.get("onboarding_complete", False)),
            detector=detector,
        )

    def to_dict(self) -> dict[str, Any]:
        out = asdict(self)
        out["detector"] = self.detector.to_dict()
        return out
