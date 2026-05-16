from __future__ import annotations

import importlib
from pathlib import Path

from goonerlock.detection.body_part_detector import BodyPartDetector
from goonerlock.i18n import set_locale, strings_for_web, t
from goonerlock.resources import model_path, resource_path
from goonerlock.session.session_manager import SessionManager
from goonerlock.store import AppStore


def test_locale_loading_has_no_onboarding_licence_section():
    set_locale("en")
    strings = strings_for_web()
    assert t("common.next") == "Next"
    assert "licence" not in strings.get("onboarding", {})
    assert "license" not in strings.get("onboarding", {})


def test_model_resource_is_present():
    manifest = model_path() / "Manifest.json"
    assert manifest.exists()
    assert BodyPartDetector().is_available() is True


def test_session_manager_roundtrip(tmp_path: Path):
    store = AppStore(tmp_path / "config.json")
    manager = SessionManager(store)
    manager.start_session(60, dom_username="dom", targets=["person"], lock_level="soft")
    state = manager.get_state()
    assert state["active"] is True
    assert state["dom_username"] == "dom"
    recovered = SessionManager(AppStore(tmp_path / "config.json"))
    assert recovered.active_dom() == "dom"
    recovered.end_session()
    assert recovered.is_active() is False


def test_reconstructed_compiled_module_imports():
    modules = [
        "goonerlock.config",
        "goonerlock.constants",
        "goonerlock.store",
        "goonerlock.app",
        "goonerlock.ui.main_window",
        "goonerlock.ui.onboarding_wizard",
        "goonerlock.ui.web_bridge",
        "goonerlock.detection.screen_scanner",
        "goonerlock.overlay.censor_overlay",
        "goonerlock.toy.controller",
        "goonerlock.webrtc.peer_client",
    ]
    for module in modules:
        importlib.import_module(module)


def test_no_removed_entitlement_endpoints_in_recovered_source():
    root = resource_path()
    forbidden = ["api/activate", "/validate", "48 hours without server contact"]
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix in {".png", ".icns", ".ico", ".ttf", ".mlmodel", ".bin"}:
            continue
        if ".git" in path.parts or path.name.endswith(".pyc"):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for needle in forbidden:
            assert needle not in text, f"{needle!r} found in {path}"
