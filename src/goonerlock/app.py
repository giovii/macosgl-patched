from __future__ import annotations

import sys
import os
from typing import Sequence

from .store import AppStore


def configure_qt_environment() -> None:
    """Make PyQt wheels self-locating outside an activated shell."""
    try:
        from PyQt5.QtCore import QCoreApplication, QLibraryInfo
    except Exception:
        return
    plugins = QLibraryInfo.location(QLibraryInfo.PluginsPath)
    if plugins and os.path.isdir(plugins):
        os.environ.setdefault("QT_PLUGIN_PATH", plugins)
        if plugins not in QCoreApplication.libraryPaths():
            QCoreApplication.addLibraryPath(plugins)
    os.environ.setdefault("QTWEBENGINE_DISABLE_SANDBOX", "1")


class GoonerLockApp:
    """Application coordinator for the recovered free build."""

    def __init__(self, argv: Sequence[str] | None = None, store: AppStore | None = None):
        self.argv = list(argv if argv is not None else sys.argv)
        self.store = store or AppStore()
        self.qt_app = None
        self.window = None

    def should_run_onboarding(self) -> bool:
        return not bool(self.store.get("onboarding_complete", False))

    def mark_onboarding_complete(self) -> None:
        self.store.set("onboarding_complete", True)

    def run(self) -> int:
        try:
            configure_qt_environment()
            from PyQt5.QtCore import Qt
            from PyQt5.QtWidgets import QApplication
            from .ui.main_window import MainWindow
            from .ui.onboarding_wizard import OnboardingWizard
        except Exception as exc:
            raise RuntimeError(
                "PyQt5 is required to run the desktop app. Install with `python -m pip install -e '.[app]'`."
            ) from exc

        QApplication.setAttribute(Qt.AA_ShareOpenGLContexts, True)
        self.qt_app = QApplication.instance() or QApplication(self.argv)

        if self.should_run_onboarding():
            wizard = OnboardingWizard(store=self.store)
            result = wizard.exec_()
            if result:
                self.mark_onboarding_complete()

        self.window = MainWindow(store=self.store)
        self.window.show()
        return int(self.qt_app.exec_())


def main(argv: Sequence[str] | None = None) -> int:
    app = GoonerLockApp(argv=argv)
    return app.run()


if __name__ == "__main__":
    raise SystemExit(main())
