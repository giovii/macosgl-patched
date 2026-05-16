from __future__ import annotations


class DetectionThread:
    def __init__(self, *_, **__):
        self.running = False

    def start(self) -> None:
        self.running = True

    def stop(self) -> None:
        self.running = False

