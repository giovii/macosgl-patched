from __future__ import annotations

from importlib import resources
from pathlib import Path


PACKAGE = "goonerlock"


def package_root() -> Path:
    return Path(__file__).resolve().parent


def resource_path(*parts: str) -> Path:
    return package_root().joinpath(*parts)


def model_path(name: str = "nudenet_640m.mlpackage") -> Path:
    return resource_path("models", name)


def asset_path(*parts: str) -> Path:
    return resource_path("assets", *parts)


def text_resource(*parts: str, encoding: str = "utf-8") -> str:
    path = resource_path(*parts)
    return path.read_text(encoding=encoding)

