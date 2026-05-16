from __future__ import annotations

from . import strings_for_web, t


class I18nBridge:
    def strings(self):
        return strings_for_web()

    def translate(self, key: str) -> str:
        return t(key)

