"""Platform-specific utilities — auto-selects macOS or Windows backend."""

from __future__ import annotations

import sys

PLATFORM = 'darwin' if sys.platform == 'darwin' else (
    'win32' if sys.platform == 'win32' else 'unsupported'
)
