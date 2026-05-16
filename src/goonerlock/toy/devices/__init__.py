"""Per-vendor BLE drivers.  All implement the ToyDevice ABC in base.py.

Driver registry lives in toy/controller.py — adding a vendor:
  1. Subclass ToyDevice in a new file under devices/
  2. Add the kind string to spec.SUPPORTED_DEVICE_KINDS
  3. Register the driver in controller._DRIVER_REGISTRY
"""

from .base import ToyDevice
from .buttplug_device import ButtplugDevice
from .lovense import LovenseDevice
from .mock import MockDevice
from .qiui_cellmate import QiuiCellmateDevice

__all__ = [
    'ToyDevice',
    'ButtplugDevice',
    'LovenseDevice',
    'MockDevice',
    'QiuiCellmateDevice',
]
