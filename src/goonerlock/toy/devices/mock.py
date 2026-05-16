from __future__ import annotations

from .base import ToyDevice


class MockDevice(ToyDevice):
    def connect(self) -> bool:
        return True


MockToyDevice = MockDevice
