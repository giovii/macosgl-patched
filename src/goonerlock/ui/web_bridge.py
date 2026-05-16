from __future__ import annotations

import json
from typing import Any

from ._qt import QObject, pyqtSlot
from ..audio.binaural import list_packs
from ..config import DetectorConfig


class SoloBridge(QObject):
    def __init__(self, controller: Any | None = None):
        super().__init__()
        self.controller = controller
        self.page = None
        self.active = False
        self.config = DetectorConfig()

    def set_page(self, page: Any) -> None:
        self.page = page

    @pyqtSlot(str)
    def onInitiate(self, config_json: str = "{}") -> None:
        try:
            payload = json.loads(config_json or "{}")
        except json.JSONDecodeError:
            payload = {}
        self.config = DetectorConfig.from_dict(payload)
        self.active = True

    @pyqtSlot()
    def onStop(self) -> None:
        self.active = False

    @pyqtSlot(result=str)
    def get_monitors(self) -> str:
        return json.dumps([
            {
                "index": 0,
                "name": "Main display",
                "width": 0,
                "height": 0,
                "is_primary": True,
            }
        ])

    @pyqtSlot(str)
    def set_solo_active(self, lock_level: str = "none") -> None:
        self.active = True

    @pyqtSlot()
    def set_solo_inactive(self) -> None:
        self.active = False

    @pyqtSlot(str)
    def set_countdown_text(self, text: str) -> None:
        self.countdown_text = text

    @pyqtSlot(int)
    def set_image_count(self, count: int) -> None:
        self.image_count = int(count)

    @pyqtSlot(dict)
    def set_challenge_state(self, payload: dict[str, Any]) -> None:
        self.challenge_state = dict(payload)

    @pyqtSlot()
    def clear_challenge_state(self) -> None:
        self.challenge_state = {}

    @pyqtSlot(result=str)
    def listBinauralPacks(self) -> str:
        packs = [{"name": "live_tempo", "title": "Live Tempo", "source": "live"}]
        packs.extend({"name": name, "title": name.replace("_", " ").title(), "source": "bundled"} for name in list_packs())
        return json.dumps(packs)

    @pyqtSlot()
    def onChooseImages(self) -> None:
        self.custom_images = []

    @pyqtSlot(int)
    def onLiveTileSize(self, value: int) -> None:
        self.live_tile_size = int(value)

    @pyqtSlot(float)
    @pyqtSlot(int)
    def onLiveShapePadding(self, value) -> None:
        self.live_shape_padding = float(value)

    @pyqtSlot(int)
    def onShapePadding(self, value: int) -> None:
        self.live_shape_padding = int(value) / 100.0

    @pyqtSlot(str)
    def onLiveToyPattern(self, pattern: str) -> None:
        self.live_toy_pattern = pattern

    @pyqtSlot(int)
    def onLiveToyLevel(self, level: int) -> None:
        self.live_toy_level = int(level)

    @pyqtSlot(str)
    def onLiveToyParams(self, params_json: str) -> None:
        self.live_toy_params = params_json

    @pyqtSlot(bool)
    def onLiveToyLock(self, locked: bool) -> None:
        self.live_toy_locked = bool(locked)

    @pyqtSlot()
    def onLiveToyRelease(self) -> None:
        self.live_toy_locked = False

    @pyqtSlot(int)
    def onLiveBeatTempo(self, bpm: int) -> None:
        self.live_beat_tempo = int(bpm)

    @pyqtSlot(str)
    def onLiveBeatSample(self, sample: str) -> None:
        self.live_beat_sample = sample

    @pyqtSlot(int)
    def onBinauralVolume(self, value: int) -> None:
        self.binaural_volume = int(value) / 100.0

    @pyqtSlot(str)
    def onBinauralPack(self, pack: str) -> None:
        self.binaural_pack = pack

    @pyqtSlot()
    def onEndSession(self) -> None:
        self.active = False

    @pyqtSlot(result=bool)
    def hasChastityDevices(self) -> bool:
        return False
