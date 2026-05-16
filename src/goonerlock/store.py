from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any


APP_DIR = "GoonerLockSub"


def default_store_path() -> Path:
    base = os.environ.get("GOONERLOCK_CONFIG_HOME")
    if base:
        return Path(base).expanduser() / "config.json"
    return Path.home() / "Library" / "Application Support" / APP_DIR / "config.json"


class AppStore:
    """Small atomic JSON store.

    The recovered app had a compiled store module. This replacement keeps the
    contract deliberately simple: single-file JSON, atomic replace, and no
    licence-key persistence.
    """

    def __init__(self, path: str | os.PathLike[str] | None = None):
        self.path = Path(path) if path is not None else default_store_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._data: dict[str, Any] = self._load()
        self._purge_licence_state()

    def _load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {}
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
        return raw if isinstance(raw, dict) else {}

    def _write(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=".config.", suffix=".json", dir=str(self.path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=2, sort_keys=True)
                f.write("\n")
            os.replace(tmp_name, self.path)
        finally:
            if os.path.exists(tmp_name):
                os.unlink(tmp_name)

    def _purge_licence_state(self) -> None:
        dirty = False
        for key in list(self._data):
            if "licence" in key.lower() or "license" in key.lower():
                self._data.pop(key, None)
                dirty = True
        if dirty:
            self._write()

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        if "licence" in key.lower() or "license" in key.lower():
            return
        self._data[key] = value
        self._write()

    def remove(self, key: str) -> None:
        if key in self._data:
            del self._data[key]
            self._write()

    def as_dict(self) -> dict[str, Any]:
        return dict(self._data)

