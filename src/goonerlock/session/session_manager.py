from __future__ import annotations

import hashlib
import time
from dataclasses import asdict, dataclass, field
from typing import Any

from ..store import AppStore


@dataclass
class SessionState:
    dom_username: str = ""
    started_at: float = 0.0
    duration_secs: int = 0
    lock_level: str = "none"
    targets: list[str] = field(default_factory=list)
    message: str = ""
    lock_password_hash: str = ""


class SessionManager:
    def __init__(self, store: AppStore | None = None):
        self.store = store or AppStore()
        self._state: SessionState | None = None
        self.recover_session()

    def is_active(self) -> bool:
        return self._state is not None and self.elapsed_secs() < self._state.duration_secs

    def active_dom(self) -> str:
        return self._state.dom_username if self._state else ""

    def elapsed_secs(self) -> int:
        return int(time.time() - self._state.started_at) if self._state else 0

    def targets(self) -> list[str]:
        return list(self._state.targets) if self._state else []

    def lock_level(self) -> str:
        return self._state.lock_level if self._state else "none"

    def hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def verify_password(self, password: str) -> bool:
        if not self._state or not self._state.lock_password_hash:
            return True
        return self.hash_password(password) == self._state.lock_password_hash

    def start_session(
        self,
        secs: int,
        dom_username: str = "",
        targets: list[str] | None = None,
        lock_level: str = "none",
        message: str = "",
        lock_password_hash: str = "",
        **_kwargs: Any,
    ) -> None:
        self._state = SessionState(
            dom_username=dom_username,
            started_at=time.time(),
            duration_secs=int(secs),
            lock_level=lock_level,
            targets=list(targets or []),
            message=message,
            lock_password_hash=lock_password_hash,
        )
        self._persist()

    def adjust_session_duration(self, delta_secs: int) -> None:
        if self._state:
            self._state.duration_secs = max(0, self._state.duration_secs + int(delta_secs))
            self._persist()

    def update_censor_config(self, targets: list[str] | None = None, **_kwargs: Any) -> None:
        if self._state and targets is not None:
            self._state.targets = list(targets)
            self._persist()

    def end_session(self) -> None:
        self._state = None
        self._clear_persisted()

    def recover_session(self) -> dict[str, Any] | None:
        raw = self.store.get("active_session")
        if isinstance(raw, dict):
            try:
                self._state = SessionState(**raw)
            except TypeError:
                self._state = None
        return self.get_state() if self._state else None

    def get_state(self) -> dict[str, Any]:
        if not self._state:
            return {"active": False}
        out = asdict(self._state)
        out["active"] = self.is_active()
        out["elapsed_secs"] = self.elapsed_secs()
        out["remaining_secs"] = max(0, self._state.duration_secs - self.elapsed_secs())
        return out

    def is_soft_lock_cooling(self) -> bool:
        return False

    def start_soft_lock_cooldown(self) -> None:
        return None

    def cancel_soft_lock_cooldown(self) -> None:
        return None

    def on_dom_offline(self, username: str) -> None:
        return None

    def on_dom_online(self, username: str) -> None:
        return None

    def _persist(self) -> None:
        if self._state:
            self.store.set("active_session", asdict(self._state))

    def _clear_persisted(self) -> None:
        self.store.remove("active_session")

