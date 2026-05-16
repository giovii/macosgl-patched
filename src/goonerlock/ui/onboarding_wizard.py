from __future__ import annotations

from typing import Any

from ._qt import QLabel, QDialog, QPushButton, QVBoxLayout, require_qt
from ..store import AppStore


class _BenchmarkWorker:
    def __init__(self, model_path: str | None = None):
        self.model_path = model_path

    def run(self) -> dict[str, str]:
        return {"preset": "balanced", "device": "local"}


class OnboardingWizard(QDialog):
    """Free-build onboarding."""

    def __init__(self, store: AppStore | None = None, *_args: Any, **_kwargs: Any):
        require_qt()
        super().__init__()
        self.store = store or AppStore()
        self.setWindowTitle("GoonerLockSub setup")
        self.resize(640, 420)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        label = QLabel(
            "<h1>Welcome</h1>"
            "<p>This free build enables local app features immediately.</p>"
            "<p>Screen-recording permission may still be required for detection.</p>"
        )
        label.setWordWrap(True)
        layout.addWidget(label)
        button = QPushButton("Continue")
        button.clicked.connect(self.accept)
        layout.addWidget(button)

    def _build_language_page(self):
        return None

    def _build_welcome_page(self):
        return None

    def _build_username_page(self):
        return None

    def _build_benchmark_page(self):
        return None

    def _build_targets_page(self):
        return None

    def _start_benchmark(self):
        return _BenchmarkWorker().run()
