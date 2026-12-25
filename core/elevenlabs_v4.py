"""Voix ElevenLabs par appel HTTP direct, avec le cache natif de manim-voiceover.

Remplace `manim_voiceover.services.elevenlabs.ElevenLabsService`, qui dépend d'un
SDK abandonné (< 0.3) et interroge l'API à chaque rendu, même si tout est en cache.
"""

import os
from pathlib import Path

import requests
from manim import logger
from manim_voiceover._typing import VoiceoverData
from manim_voiceover.helper import remove_bookmarks
from manim_voiceover.services.base import PathLike, SpeechService

from core.sync import WithPauses

API_URL = "https://api.elevenlabs.io/v1/text-to-speech"
OUTPUT_FORMAT = "mp3_44100_128"


class ElevenLabsV4Service(WithPauses, SpeechService):
    """Une phrase déjà générée avec les mêmes réglages n'est jamais redemandée à l'API."""

    def __init__(self, voice_id: str, model_id: str, voice_settings: dict[str, float], cache_dir: PathLike) -> None:
        super().__init__(cache_dir=cache_dir)
        self.voice_id = voice_id
        self.model_id = model_id
        self.voice_settings = voice_settings
        self.billed_chars = 0

    def billable_chars(self, text: str) -> int:
        """Caractères que `text` coûterait maintenant : 0 s'il est en cache. N'appelle pas l'API."""
        data = self._input_data(text)
        return 0 if self._audio_path(data).is_file() else len(data["input_text"])

    def generate_from_text(
        self, text: str, cache_dir: PathLike | None = None, path: PathLike | None = None, **kwargs: object
    ) -> VoiceoverData:
        """`cache_dir` et `path` sont ignorés : le hash du texte et des réglages nomme le fichier."""
        data = self._input_data(text)
        audio = self._audio_path(data)
        # Le MP3 fait foi : si cache.json est perdu, l'audio payé reste utilisable.
        if not audio.is_file():
            content = self._request(data["input_text"])
            partial = audio.with_suffix(".part")
            partial.write_bytes(content)
            partial.replace(audio)
        return self.get_cached_result(data, self.cache_dir) or {
            "input_text": text,
            "input_data": data,
            "original_audio": audio.name,
        }

    def _input_data(self, text: str) -> dict:
        return {
            "input_text": " ".join(remove_bookmarks(text).split()),
            "service": "elevenlabs",
            "config": {
                "voice_id": self.voice_id,
                "model_id": self.model_id,
                "voice_settings": self.voice_settings,
                "output_format": OUTPUT_FORMAT,
            },
        }

    def _audio_path(self, data: dict) -> Path:
        return Path(self.cache_dir) / f"{self.get_audio_basename(data)}.mp3"

    def _request(self, text: str) -> bytes:
        """Appel PAYANT. Jamais relancé automatiquement : chaque essai peut être facturé."""
        api_key = os.getenv("ELEVEN_API_KEY")
        if not api_key:
            raise RuntimeError("ELEVEN_API_KEY manquante : copier .env.example en .env et y mettre la clé.")

        self.billed_chars += len(text)
        logger.warning(
            f"ElevenLabs : {len(text)} caractères absents du cache, appel payant "
            f"({self.billed_chars} depuis le début du rendu) : « {text} »"
        )
        response = requests.post(
            f"{API_URL}/{self.voice_id}",
            params={"output_format": OUTPUT_FORMAT},
            headers={"xi-api-key": api_key},
            json={"text": text, "model_id": self.model_id, "voice_settings": self.voice_settings},
            timeout=120,
        )
        if not response.ok or not response.headers.get("content-type", "").startswith("audio/"):
            raise RuntimeError(f"ElevenLabs a répondu {response.status_code} : {response.text[:500]}")
        return response.content
