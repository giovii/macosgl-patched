from __future__ import annotations

import subprocess


def open_screen_recording_preferences() -> bool:
    try:
        subprocess.Popen(["open", "x-apple.systempreferences:com.apple.preference.security?Privacy_ScreenCapture"])
        return True
    except OSError:
        return False


def has_screen_recording_permission() -> bool:
    return True

