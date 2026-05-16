from __future__ import annotations

from dataclasses import dataclass


SUPPORTED_DEVICE_KINDS = ["mock", "lovense", "qiui_cellmate", "buttplug"]


@dataclass
class DeviceBinding:
    kind: str = "mock"
    name: str = ""
    address: str = ""


@dataclass
class ToySpec:
    name: str
    supports_lock: bool = False
    supports_vibration: bool = True
