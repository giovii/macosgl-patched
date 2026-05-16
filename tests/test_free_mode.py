from __future__ import annotations

import json
from pathlib import Path

from goonerlock.app import GoonerLockApp
from goonerlock.licence import LicenceValidator
from goonerlock.server_validator import ServerValidator
from goonerlock.store import AppStore


def test_app_does_not_require_onboarding_after_store_flag(tmp_path: Path):
    store = AppStore(tmp_path / "config.json")
    app = GoonerLockApp(argv=["goonerlocksub"], store=store)
    assert app.should_run_onboarding() is True
    app.mark_onboarding_complete()
    assert app.should_run_onboarding() is False


def test_licence_validator_is_local_free_shim():
    validator = LicenceValidator()
    assert validator.is_valid() is True
    assert validator.get_key() == ""
    assert validator.get_plan() == "free"
    ok, message = validator.activate("anything")
    assert ok is True
    assert "not required" in message


def test_server_validator_never_locks_or_calls_remote():
    validator = ServerValidator()
    assert validator.validate() is True
    assert validator.is_valid() is True
    assert validator._fetch_config()["plan"] == "free"
    assert validator._send_heartbeat() is True


def test_store_purges_licence_state(tmp_path: Path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"licence_key": "secret", "username": "user"}), encoding="utf-8")
    store = AppStore(path)
    assert store.get("licence_key") is None
    assert store.get("username") == "user"
    store.set("license_token", "secret")
    assert store.get("license_token") is None

