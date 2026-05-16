from __future__ import annotations

from typing import Any

from ._qt import QLabel, QDialog, QLineEdit, QPushButton, QVBoxLayout, require_qt
from ..store import AppStore


class SetupWindow(QDialog):
    def __init__(self, store: AppStore | None = None, *_args: Any, **_kwargs: Any):
        require_qt()
        super().__init__()
        self.store = store or AppStore()
        self.setWindowTitle("Setup")
        self.username_input = QLineEdit()
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Choose a username"))
        layout.addWidget(self.username_input)
        button = QPushButton("Continue")
        button.clicked.connect(self._on_continue)
        layout.addWidget(button)

    def _on_text_changed(self, *_args: Any) -> None:
        return None

    def _on_continue(self) -> None:
        username = self.username_input.text().strip()
        if username:
            self.store.set("username", username)
        self.accept()

    def _on_register_failed(self, *_args: Any) -> None:
        return None

