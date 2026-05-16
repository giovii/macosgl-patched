"""Bluetooth toy feature (V3.7) — Lovense vibrators, Lovense Diamo, QIUI
Cellmate v2+.  Mirrors the challenge/ subsystem layout: frozen ToySpec
flows through the Dom→Sub WebRTC payload, ToyController owns the armed
lifecycle, devices/ holds per-vendor BLE drivers behind a uniform ABC.

See CLAUDE.md §8.7 for the design overview and safety model.
"""

from .spec import DeviceBinding, ToySpec
from .controller import ToyController

__all__ = ['DeviceBinding', 'ToySpec', 'ToyController']
