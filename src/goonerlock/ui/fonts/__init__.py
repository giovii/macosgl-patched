"""
Bundled Google Fonts for the Cyberpunk 2077 design system.
Orbitron (display), Rajdhani (body), Share Tech Mono (monospace).
"""

import os
import glob

try:
    from PyQt5.QtGui import QFontDatabase
except Exception:  # pragma: no cover - headless recovery tests
    QFontDatabase = None


def load_bundled_fonts() -> list[str]:
    """Register all .ttf files in this directory with Qt.

    Returns list of font family names that were loaded.
    """
    if QFontDatabase is None:
        return []
    fonts_dir = os.path.dirname(__file__)
    loaded = []
    for ttf in sorted(glob.glob(os.path.join(fonts_dir, '*.ttf'))):
        font_id = QFontDatabase.addApplicationFont(ttf)
        if font_id >= 0:
            families = QFontDatabase.applicationFontFamilies(font_id)
            for f in families:
                if f not in loaded:
                    loaded.append(f)
    return loaded
