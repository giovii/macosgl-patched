from __future__ import annotations

from typing import Any


class ServerValidator:
    """Local-only entitlement validator for the free recovered build."""

    def __init__(self, *_, **__):
        self.config: dict[str, Any] = {"plan": "free", "valid": True}

    def is_valid(self) -> bool:
        return True

    def validate(self) -> bool:
        return True

    def start_heartbeat(self) -> None:
        return None

    def stop_heartbeat(self) -> None:
        return None

    def _fetch_config(self) -> dict[str, Any]:
        return dict(self.config)

    def _send_heartbeat(self) -> bool:
        return True

