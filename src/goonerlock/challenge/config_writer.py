from __future__ import annotations

from pathlib import Path


def write_config(path: str | Path, payload: str) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(payload, encoding="utf-8")
    return p

