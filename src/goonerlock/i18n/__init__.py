"""Lightweight i18n primitive — single source of truth for both Python
widgets and the QWebEngineView HTML layer.

Usage (Python):
    from .i18n import t, set_locale, get_locale, AVAILABLE_LOCALES
    label.setText(t('home.title'))
    label.setText(t('home.session.unlock_in', secs=42))

Usage (web layer): app.py stamps `window.I18N` and `window.t` into every
HTML page's WebEngine context before page load via the QWebChannel
bridge — pages call `t('key')` exactly like Python.

Locale data lives next to this file as `<code>.json` (en.json,
es.json, ...).  Missing keys fall back to `en` (and missing keys in
`en` return the literal key as a debug surface).
"""
from __future__ import annotations

import json
import os
from typing import Any

try:
    from PyQt5.QtCore import QObject, pyqtSignal
except Exception:  # pragma: no cover - used in headless recovery tests
    class QObject:
        pass

    def pyqtSignal(*_args, **_kwargs):
        class _Signal:
            def connect(self, *_args, **_kwargs):
                return None

            def emit(self, *_args, **_kwargs):
                return None

        return _Signal()


# ── Canonical 20-locale list (popularity-weighted, see plan) ────────────
# Each entry: (code, native_name, english_name, dir).
# `dir` is 'rtl' for right-to-left scripts, otherwise 'ltr'.
AVAILABLE_LOCALES: list[tuple[str, str, str, str]] = [
    ('en',    'English',              'English',              'ltr'),
    ('es',    'Español',              'Spanish',              'ltr'),
    ('pt-BR', 'Português (Brasil)',   'Portuguese (Brazil)',  'ltr'),
    ('zh-CN', '简体中文',             'Chinese (Simplified)', 'ltr'),
    ('zh-TW', '繁體中文',             'Chinese (Traditional)','ltr'),
    ('ja',    '日本語',               'Japanese',             'ltr'),
    ('ko',    '한국어',               'Korean',               'ltr'),
    ('fr',    'Français',             'French',               'ltr'),
    ('de',    'Deutsch',              'German',               'ltr'),
    ('it',    'Italiano',             'Italian',              'ltr'),
    ('ru',    'Русский',              'Russian',              'ltr'),
    ('pl',    'Polski',               'Polish',               'ltr'),
    ('nl',    'Nederlands',           'Dutch',                'ltr'),
    ('tr',    'Türkçe',               'Turkish',              'ltr'),
    ('ar',    'العربية',              'Arabic',               'rtl'),
    ('id',    'Bahasa Indonesia',     'Indonesian',           'ltr'),
    ('th',    'ไทย',                  'Thai',                 'ltr'),
    ('vi',    'Tiếng Việt',           'Vietnamese',           'ltr'),
    ('uk',    'Українська',           'Ukrainian',            'ltr'),
    ('sv',    'Svenska',              'Swedish',              'ltr'),
]
LOCALE_CODES: list[str] = [code for code, *_ in AVAILABLE_LOCALES]
DEFAULT_LOCALE = 'en'

_HERE = os.path.dirname(os.path.abspath(__file__))
_cache: dict[str, dict[str, Any]] = {}
_active_locale: str = DEFAULT_LOCALE


# ── Signal hub: emits when locale changes (so live UI can re-render) ───

class _LocaleSignals(QObject):
    """Singleton QObject emitting `locale_changed(code)` when set_locale
    succeeds.  Wire any live widget that needs to retranslate to its
    `locale_changed` signal."""
    locale_changed = pyqtSignal(str)


_signals: _LocaleSignals | None = None


def signals() -> _LocaleSignals:
    """Return the global locale-signal hub (lazy-init so QApplication is
    available before construction)."""
    global _signals
    if _signals is None:
        _signals = _LocaleSignals()
    return _signals


# ── JSON loader ────────────────────────────────────────────────────────

def _load(code: str) -> dict[str, Any]:
    """Load and cache the JSON dict for a locale.  Returns an empty
    dict if the file doesn't exist (caller falls back to `en`)."""
    if code in _cache:
        return _cache[code]
    path = os.path.join(_HERE, f'{code}.json')
    if os.path.isfile(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                _cache[code] = json.load(f)
                return _cache[code]
        except (OSError, json.JSONDecodeError) as e:
            print(f'[i18n] failed to load {code}.json: {e}')
    _cache[code] = {}
    return _cache[code]


def _lookup(code: str, key: str) -> str | None:
    """Walk the dot-path key into the locale dict; return None on miss."""
    d: Any = _load(code)
    for part in key.split('.'):
        if not isinstance(d, dict) or part not in d:
            return None
        d = d[part]
    return d if isinstance(d, str) else None


# ── Public API ─────────────────────────────────────────────────────────

def get_locale() -> str:
    return _active_locale


def set_locale(code: str) -> bool:
    """Switch the active locale.  Returns True on success, False if the
    locale isn't in AVAILABLE_LOCALES.  Emits locale_changed."""
    global _active_locale
    if code not in LOCALE_CODES:
        print(f'[i18n] rejecting unsupported locale: {code}')
        return False
    if code == _active_locale:
        return True
    _active_locale = code
    print(f'[i18n] locale -> {code}')
    signals().locale_changed.emit(code)
    return True


def t(key: str, **kwargs: Any) -> str:
    """Lookup a string by dot-path key in the active locale.  Falls back
    to English on miss; returns the key itself if neither has it.
    Substitutes {var}-style placeholders from kwargs."""
    val = _lookup(_active_locale, key)
    if val is None and _active_locale != DEFAULT_LOCALE:
        val = _lookup(DEFAULT_LOCALE, key)
    if val is None:
        return key  # surface the key so missing strings are obvious
    if kwargs:
        try:
            return val.format(**kwargs)
        except (KeyError, IndexError):
            return val
    return val


def strings_for_web() -> dict[str, Any]:
    """Return the active locale's full dict for injection into HTML
    pages as `window.I18N`.  Includes a `_meta` block with locale code +
    direction so JS knows what to do with bidi text."""
    data = dict(_load(_active_locale))
    # Always merge English on top so JS sees a key set even if a
    # particular locale is partial.
    if _active_locale != DEFAULT_LOCALE:
        en = _load(DEFAULT_LOCALE)
        merged: dict[str, Any] = {}
        _deep_merge(merged, en)
        _deep_merge(merged, data)
        data = merged
    direction = next((d for c, _n, _e, d in AVAILABLE_LOCALES
                      if c == _active_locale), 'ltr')
    data['_meta'] = {'locale': _active_locale, 'dir': direction}
    return data


def _deep_merge(dst: dict, src: dict) -> None:
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            _deep_merge(dst[k], v)
        else:
            dst[k] = v


def detect_system_locale() -> str:
    """Return the system locale code if it's in AVAILABLE_LOCALES,
    else DEFAULT_LOCALE.  Used by Option-A pre-existing-user logic
    only as a hint, NEVER as an automatic switch.

    Matches strict code first, then lang-only prefix:
        en_GB → en        pt_BR → pt-BR       de_DE → de
    """
    try:
        from PyQt5.QtCore import QLocale
        sys_code = QLocale.system().name()  # e.g. 'en_GB', 'de_DE'
    except Exception:
        return DEFAULT_LOCALE
    if not sys_code:
        return DEFAULT_LOCALE
    # Direct match against our codes (with hyphen instead of underscore)
    norm = sys_code.replace('_', '-')
    if norm in LOCALE_CODES:
        return norm
    # Prefix match: 'de_DE' → 'de'
    lang = norm.split('-')[0]
    if lang in LOCALE_CODES:
        return lang
    # Special case: pt → pt-BR (we don't ship pt-PT separately)
    if lang == 'pt':
        return 'pt-BR'
    return DEFAULT_LOCALE
