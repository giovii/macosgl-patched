from __future__ import annotations

import time
import json
import os
from typing import Any

from ._qt import QLabel, QObject, QMainWindow, QTabWidget, QVBoxLayout, QWidget, pyqtSignal, pyqtSlot, require_qt
from .web_bridge import SoloBridge
from ..i18n import strings_for_web
from ..resources import resource_path
from ..store import AppStore


def _time_ago(ts: float) -> str:
    secs = max(0, int(time.time() - ts))
    if secs < 60:
        return f"{secs}s ago"
    mins = secs // 60
    if mins < 60:
        return f"{mins}m ago"
    return f"{mins // 60}h ago"


def _format_time(secs: int) -> str:
    secs = max(0, int(secs))
    mins, sec = divmod(secs, 60)
    hrs, mins = divmod(mins, 60)
    return f"{hrs:02d}:{mins:02d}:{sec:02d}" if hrs else f"{mins:02d}:{sec:02d}"


def _initials(name: str) -> str:
    parts = [p for p in name.strip().split() if p]
    if not parts:
        return "GL"
    return "".join(p[0].upper() for p in parts[:2])


def _avatar_color(name: str) -> str:
    colors = ["#db2777", "#2563eb", "#16a34a", "#ea580c", "#7c3aed"]
    return colors[sum(ord(c) for c in name) % len(colors)]


def _format_hours(hours: float) -> str:
    return f"{hours:.1f}h"


class MainWindow(QMainWindow):
    def __init__(self, store: AppStore | None = None, *_args: Any, **_kwargs: Any):
        require_qt()
        super().__init__()
        self.store = store or AppStore()
        self.setWindowTitle("GoonerLockSub")
        self.resize(1100, 780)
        self._setup_ui()

    def _setup_ui(self) -> None:
        tabs = QTabWidget()
        if os.environ.get("GOONERLOCK_USE_WEBENGINE") == "1":
            tabs.addTab(self._web_page("home.html", HomeBridge(self.store), after_load=self._init_home_page), "Home")
            tabs.addTab(self._web_page("solo.html", SoloBridge()), "Solo")
            tabs.addTab(self._web_page("toy.html", ToyBridge(self.store)), "Toys")
        else:
            tabs.addTab(self._native_home_page(), "Home")
            tabs.addTab(self._native_solo_page(), "Solo")
            tabs.addTab(self._native_toy_page(), "Toys")
        tabs.addTab(self._native_settings_page(), "Settings")
        self.setCentralWidget(tabs)

    def _web_page(self, html_name: str, bridge: QObject, after_load=None) -> QWidget:
        try:
            from PyQt5.QtCore import QUrl
            from PyQt5.QtWebChannel import QWebChannel
            from PyQt5.QtWebEngineWidgets import QWebEngineView
        except Exception:
            return self._page(
                html_name,
                "PyQtWebEngine is required to render the recovered HTML UI. Install the app extras and rebuild.",
            )

        view = QWebEngineView()
        channel = QWebChannel(view.page())
        channel.registerObject("bridge", bridge)
        channel.registerObject("i18n", I18nBridge())
        view.page().setWebChannel(channel)
        path = resource_path("ui", "html", html_name)
        view.load(QUrl.fromLocalFile(str(path)))

        def inject(ok: bool) -> None:
            if not ok:
                return
            i18n_json = json.dumps(strings_for_web())
            view.page().runJavaScript(f"window.I18N = {i18n_json}; window.applyI18n && window.applyI18n();")
            if after_load:
                after_load(view)

        view.loadFinished.connect(inject)
        return view

    def _init_home_page(self, view) -> None:
        username = self.store.get("username", "") or "Free User"
        active_session = self.store.get("active_session")
        script = (
            f"setIdentity({json.dumps({'name': username})});"
            f"setSession({json.dumps(active_session) if active_session else 'null'});"
            "setTrustedDoms([]);"
        )
        view.page().runJavaScript(script)

    def _page(self, title: str, body: str) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        label = QLabel(f"<h1>{title}</h1><p>{body}</p>")
        label.setWordWrap(True)
        layout.addWidget(label)
        return page

    def _native_home_page(self) -> QWidget:
        username = self.store.get("username", "") or "Free User"
        active_session = self.store.get("active_session")
        status = "Active session restored." if active_session else "No active session."
        return self._page(
            "GoonerLockSub Free",
            f"Signed in locally as <b>{username}</b>.<br>{status}<br><br>"
            "All recovered local features are available without activation.",
        )

    def _native_solo_page(self) -> QWidget:
        return self._page(
            "Solo Mode",
            "The recovered solo configuration surface is available. Detection and overlay internals are reconstructed "
            "as maintainable Python modules and still need device-level validation before public release.",
        )

    def _native_toy_page(self) -> QWidget:
        return self._page(
            "Toy Control",
            "Local toy binding storage is available. Intiface and device drivers are compatibility stubs until the "
            "compiled integrations are fully reconstructed.",
        )

    def _native_settings_page(self) -> QWidget:
        return self._page(
            "Settings",
            "Language, pairing, and local configuration state are loaded from the recovered resource tree.",
        )


class I18nBridge(QObject):
    @pyqtSlot(result=str)
    def stringsJson(self) -> str:
        return json.dumps(strings_for_web())


class HomeBridge(QObject):
    def __init__(self, store: AppStore):
        super().__init__()
        self.store = store

    @pyqtSlot()
    def onEndSession(self) -> None:
        self.store.remove("active_session")


class ToyBridge(QObject):
    toyStateChanged = pyqtSignal(str)
    testDriveStateChanged = pyqtSignal(bool)

    def __init__(self, store: AppStore):
        super().__init__()
        self.store = store
        self._bindings: list[dict[str, Any]] = list(store.get("toy_bindings", []))
        self._pattern = "off"
        self._level = 0
        self._params: dict[str, Any] = {}
        self._lock_at_start = False

    def _save(self) -> None:
        self.store.set("toy_bindings", self._bindings)
        self.toyStateChanged.emit(json.dumps({"devices": []}))

    @pyqtSlot(result=str)
    def bindingsJson(self) -> str:
        return json.dumps(self._bindings)

    @pyqtSlot(str)
    def setPatternLocal(self, pattern: str) -> None:
        self._pattern = pattern

    @pyqtSlot(int)
    def setLevelLocal(self, level: int) -> None:
        self._level = max(0, min(100, int(level)))

    @pyqtSlot(str)
    def setParamsLocal(self, params_json: str) -> None:
        try:
            self._params = json.loads(params_json or "{}")
        except json.JSONDecodeError:
            self._params = {}

    @pyqtSlot(bool)
    def setLockAtStartLocal(self, on: bool) -> None:
        self._lock_at_start = bool(on)

    @pyqtSlot()
    def manualRelease(self) -> None:
        self._lock_at_start = False

    @pyqtSlot(str, int)
    def startTestDrive(self, pattern: str, level: int) -> None:
        self._pattern = pattern
        self._level = max(0, min(100, int(level)))
        self.testDriveStateChanged.emit(True)

    @pyqtSlot()
    def stopTestDrive(self) -> None:
        self.testDriveStateChanged.emit(False)

    @pyqtSlot(str)
    def openExternalUrl(self, url: str) -> None:
        try:
            from PyQt5.QtGui import QDesktopServices
            from PyQt5.QtCore import QUrl

            QDesktopServices.openUrl(QUrl(url))
        except Exception:
            return None

    @pyqtSlot(result=str)
    def scanIntiface(self) -> str:
        return json.dumps({"devices": [], "error": "Intiface scanning is not reconstructed yet."})

    @pyqtSlot(str, result=str)
    def addBinding(self, payload_json: str) -> str:
        try:
            payload = json.loads(payload_json or "{}")
        except json.JSONDecodeError:
            return json.dumps({"ok": False, "error": "Invalid device payload."})
        binding = {
            "kind": str(payload.get("kind", "mock")),
            "address": str(payload.get("address", "")),
            "nickname": str(payload.get("nickname", "Toy")),
        }
        if not binding["address"]:
            return json.dumps({"ok": False, "error": "Device address is required."})
        self._bindings = [b for b in self._bindings if b.get("address") != binding["address"]]
        self._bindings.append(binding)
        self._save()
        return json.dumps({"ok": True, "bindings": self._bindings})

    @pyqtSlot(str, result=str)
    def removeBinding(self, address: str) -> str:
        self._bindings = [b for b in self._bindings if b.get("address") != address]
        self._save()
        return json.dumps({"ok": True, "bindings": self._bindings})
