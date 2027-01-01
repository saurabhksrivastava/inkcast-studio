from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class VoiceInfo:
    id: str
    name: str
    engine: str
    language: str = "en"
    gender: str | None = None
    supports_emotion: bool = False
    supports_clone: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "engine": self.engine,
            "language": self.language,
            "gender": self.gender,
            "supportsEmotion": self.supports_emotion,
            "supportsClone": self.supports_clone,
        }


@dataclass
class SynthRequest:
    text: str
    voice: str
    speed: float = 1.0
    pitch: float = 1.0
    emotion: str = "neutral"
    speaker_wav: str | None = None


class TTSEngine(ABC):
    id: str
    name: str
    neural: bool = True

    @abstractmethod
    def available(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    def list_voices(self) -> list[VoiceInfo]:
        raise NotImplementedError

    @abstractmethod
    def synthesize(self, request: SynthRequest, dest: Path) -> Path:
        raise NotImplementedError

    def status(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "available": self.available(),
            "neural": self.neural,
            "voices": [v.to_dict() for v in self.list_voices()] if self.available() else [],
        }
