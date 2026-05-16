from __future__ import annotations


try:
    from PyQt5.QtCore import QObject, Qt, QTimer, pyqtSignal, pyqtSlot
    from PyQt5.QtWidgets import (
        QApplication,
        QDialog,
        QLabel,
        QLineEdit,
        QMainWindow,
        QPushButton,
        QTabWidget,
        QVBoxLayout,
        QWidget,
    )
except Exception:  # pragma: no cover - exercised only without PyQt
    QObject = object
    Qt = None
    QTimer = None

    def pyqtSignal(*_, **__):
        class _Signal:
            def connect(self, *_args, **_kwargs):
                return None

            def emit(self, *_args, **_kwargs):
                return None

        return _Signal()

    def pyqtSlot(*_, **__):
        def decorator(func):
            return func

        return decorator

    class _Widget:
        def __init__(self, *_, **__):
            self._title = ""

        def setWindowTitle(self, title):
            self._title = title

        def resize(self, *_args):
            return None

        def show(self):
            return None

        def hide(self):
            return None

        def setCentralWidget(self, *_args):
            return None

        def setWordWrap(self, *_args):
            return None

    class QApplication(_Widget):
        @staticmethod
        def instance():
            return None

        def exec_(self):
            return 0

    class QDialog(_Widget):
        def exec_(self):
            return 1

        def accept(self):
            return 1

    class QLabel(_Widget):
        pass

    class QLineEdit(_Widget):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._text = ""

        def text(self):
            return self._text

    class QMainWindow(_Widget):
        pass

    class _Clicked:
        def connect(self, *_args, **_kwargs):
            return None

    class QPushButton(_Widget):
        clicked = _Clicked()

    class QTabWidget(_Widget):
        def addTab(self, *_args):
            return None

    class QVBoxLayout:
        def __init__(self, *_args, **_kwargs):
            pass

        def addWidget(self, *_args):
            return None

    class QWidget(_Widget):
        pass


def require_qt() -> None:
    if Qt is None:
        raise RuntimeError("PyQt5 is required for this UI component.")
