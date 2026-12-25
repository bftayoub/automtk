"""Classe mère de tous les épisodes : voix, SFX et contrôle de la safe zone."""

import os
from collections.abc import Iterator
from contextlib import AbstractContextManager
from itertools import combinations
from pathlib import Path

from dotenv import load_dotenv
from manim import (
    DashedVMobject,
    FadeOut,
    MarkupText,
    Mobject,
    Rectangle,
    SingleStringMathTex,
    Text,
    VGroup,
    config,
    logger,
)
from manim_voiceover import VoiceoverScene
from manim_voiceover.services.base import SpeechService
from manim_voiceover.services.gtts import GTTSService
from manim_voiceover.tracker import VoiceoverTracker

from core.elevenlabs_v4 import ElevenLabsV4Service
from core.theme import (
    BG,
    CORAL,
    EASE_OUT,
    EMERALD,
    MAX_RUN_TIME,
    MIN_RUN_TIME,
    SAFE_BOTTOM,
    SAFE_LEFT,
    SAFE_RIGHT,
    SAFE_TOP,
    Badge,
)

ROOT = Path(__file__).resolve().parents[1]
SFX_DIR = ROOT / "assets" / "sfx"
VOICE_CACHE_DIR = ROOT / "media" / "voiceovers"

# --- Mode audio -------------------------------------------------------------
# "dev" : gTTS, gratuit. "prod" : ElevenLabs, PAYANT, seulement avec l'accord de
# l'utilisateur. Le défaut reste "dev" : prod ne s'active que sur la ligne de commande.
AUDIO_MODE = os.getenv("AUDIO_MODE", "dev")

# --- Identité vocale (mode prod) --------------------------------------------
# Changer une seule de ces valeurs invalide le cache : toute la voix est refacturée.
ELEVENLABS_VOICE_ID = "v4MWqmSgTVvXDLvVS3s7"  # voix « prof »
ELEVENLABS_MODEL_ID = "eleven_v4"
ELEVENLABS_VOICE_SETTINGS = {
    "stability": 0.50,
    "similarity_boost": 0.75,
    "speed": 1.0,  # valeur neutre : eleven_v4 ne gère pas la vitesse
}

SFX_GAIN_DB = -12.0  # les SFX restent sous la voix


class ShortScene(VoiceoverScene):
    """Scène 9:16. Le mode audio se choisit avec la variable d'environnement AUDIO_MODE."""

    SHOW_SAFE_ZONE = True  # False pour le rendu final

    def setup(self) -> None:
        super().setup()
        if abs(config.pixel_width / config.pixel_height - 9 / 16) > 0.01:
            raise RuntimeError(
                f"Rendu {config.pixel_width}x{config.pixel_height} : ce n'est pas du 9:16. "
                "Lancer avec `-c config/manim_dev.cfg` ou `-c config/manim_prod.cfg`, "
                "sans -ql ni -qh."
            )
        self.camera.background_color = BG
        self._missing_sfx: set[str] = set()
        self._reported: set[tuple[int, ...]] = set()
        self._safe_overlay: VGroup | None = None
        self._spoken: set[str] = set()
        self.set_speech_service(_build_speech_service(AUDIO_MODE))
        if self.SHOW_SAFE_ZONE:
            self._safe_overlay = _build_safe_overlay()
            self.add_foreground_mobject(self._safe_overlay)

    def play(self, *args, **kwargs) -> None:
        super().play(*args, **kwargs)
        if self.SHOW_SAFE_ZONE:
            self._check_layout()

    def voiceover(self, text: str | None = None, **kwargs) -> AbstractContextManager[VoiceoverTracker]:
        if text is not None:
            self._spoken.add(text)
        return super().voiceover(text=text, **kwargs)

    def tear_down(self) -> None:
        """En dev, annonce ce que coûterait le passage en prod, sans appeler l'API."""
        super().tear_down()
        if AUDIO_MODE == "dev":
            service = _build_elevenlabs_service()
            chars = sum(service.billable_chars(text) for text in self._spoken)
            logger.info(f"Passage en prod : {chars} caractères ElevenLabs à facturer (hors cache).")

    # --- Outils pour les épisodes -------------------------------------------
    def sfx(self, name: str, time_offset: float = 0.0, gain: float = SFX_GAIN_DB) -> None:
        """Joue `assets/sfx/<name>.wav`. Fichier absent : avertit et continue sans son."""
        path = SFX_DIR / f"{name}.wav"
        if path.is_file():
            self.add_sound(str(path), time_offset=time_offset, gain=gain)
        elif name not in self._missing_sfx:
            self._missing_sfx.add(name)
            logger.warning(f"SFX absent, ignoré : {path.relative_to(ROOT)}")

    def rt(self, tracker: VoiceoverTracker, share: float) -> float:
        """`share` de la durée de la voix, borné au rythme TikTok (0.4 s à 1.2 s)."""
        return min(max(share * tracker.duration, MIN_RUN_TIME), MAX_RUN_TIME)

    def clear_stage(self, run_time: float = 0.4) -> None:
        """Vide l'écran entre deux actes sans effacer le calque de safe zone."""
        mobs = [m for m in self.mobjects if m is not self._safe_overlay]
        if mobs:
            self.play(*(FadeOut(m) for m in mobs), run_time=run_time, rate_func=EASE_OUT)

    # --- Contrôle automatique de la mise en page ----------------------------
    def _check_layout(self) -> None:
        """Signale les textes hors safe zone ou superposés, une seule fois chacun."""
        texts = [t for m in self.mobjects if m is not self._safe_overlay for t in _texts_in(m)]
        for mob in texts:
            out = (
                mob.get_left()[0] < SAFE_LEFT - 0.01
                or mob.get_right()[0] > SAFE_RIGHT + 0.01
                or mob.get_bottom()[1] < SAFE_BOTTOM - 0.01
                or mob.get_top()[1] > SAFE_TOP + 0.01
            )
            if out:
                self._report("HORS SAFE ZONE", mob)
        for a, b in combinations(texts, 2):
            overlap_x = min(a.get_right()[0], b.get_right()[0]) - max(a.get_left()[0], b.get_left()[0])
            overlap_y = min(a.get_top()[1], b.get_top()[1]) - max(a.get_bottom()[1], b.get_bottom()[1])
            if overlap_x > 0.02 and overlap_y > 0.02:
                self._report("CHEVAUCHEMENT", a, b)

    def _report(self, problem: str, *mobs: Mobject) -> None:
        key = tuple(id(m) for m in mobs)
        if key not in self._reported:
            self._reported.add(key)
            names = " / ".join(_describe(m) for m in mobs)
            logger.warning(f"{problem} à t={self.renderer.time:.1f}s : {names}")


def _texts_in(mob: Mobject) -> Iterator[Mobject]:
    if isinstance(mob, (Text, MarkupText, SingleStringMathTex, Badge)):
        if mob.width > 0:
            yield mob
        return
    for sub in mob.submobjects:
        yield from _texts_in(sub)


def _describe(mob: Mobject) -> str:
    source = mob[1] if isinstance(mob, Badge) else mob
    content = getattr(source, "original_text", None) or getattr(source, "tex_string", "?")
    return f"« {content} » (x={mob.get_x():.1f}, y={mob.get_y():.1f})"


def _build_safe_overlay() -> VGroup:
    """Teinte les zones couvertes par l'interface TikTok et trace la limite."""
    half_w, half_h = config.frame_width / 2, config.frame_height / 2
    bands = (
        (-half_w, half_w, SAFE_TOP, half_h),
        (-half_w, half_w, -half_h, SAFE_BOTTOM),
        (-half_w, SAFE_LEFT, SAFE_BOTTOM, SAFE_TOP),
        (SAFE_RIGHT, half_w, SAFE_BOTTOM, SAFE_TOP),
    )
    overlay = VGroup()
    for left, right, bottom, top in bands:
        band = Rectangle(
            width=right - left, height=top - bottom, stroke_width=0, fill_color=CORAL, fill_opacity=0.15
        )
        overlay.add(band.move_to(((left + right) / 2, (bottom + top) / 2, 0)))
    frame = Rectangle(
        width=SAFE_RIGHT - SAFE_LEFT, height=SAFE_TOP - SAFE_BOTTOM, stroke_color=EMERALD, stroke_width=2
    ).move_to(((SAFE_LEFT + SAFE_RIGHT) / 2, (SAFE_BOTTOM + SAFE_TOP) / 2, 0))
    overlay.add(DashedVMobject(frame, num_dashes=80))
    return overlay.set_z_index(1000)


def _build_speech_service(mode: str) -> SpeechService:
    if mode == "dev":
        return GTTSService(lang="fr", cache_dir=VOICE_CACHE_DIR / "gtts")
    if mode == "prod":
        load_dotenv(ROOT / ".env")
        return _build_elevenlabs_service()
    raise ValueError(f'AUDIO_MODE doit valoir "dev" ou "prod", pas {mode!r}.')


def _build_elevenlabs_service() -> ElevenLabsV4Service:
    return ElevenLabsV4Service(
        voice_id=ELEVENLABS_VOICE_ID,
        model_id=ELEVENLABS_MODEL_ID,
        voice_settings=ELEVENLABS_VOICE_SETTINGS,
        cache_dir=VOICE_CACHE_DIR / "elevenlabs",
    )
