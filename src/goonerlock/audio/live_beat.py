from __future__ import annotations


class LiveBeat:
    def __init__(self, tempo: int = 120):
        self.tempo = tempo
        self.running = False

    def start(self) -> None:
        self.running = True

    def stop(self) -> None:
        self.running = False

