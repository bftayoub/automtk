"""Classe mère de tous les épisodes : voix, SFX et contrôle de la safe zone."""

import os
import re
from collections.abc import Iterator
from contextlib import contextmanager
from itertools import combinations
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from manim import (
    UP,
    Animation,
    DashedVMobject,
    FadeIn,
    FadeOut,
    LaggedStart,
    MarkupText,
    Mobject,
    Rectangle,
    RoundedRectangle,
    SingleStringMathTex,
    Text,
    VGroup,
    config,
    logger,
    there_and_back,
)
from manim_voiceover import VoiceoverScene
from manim_voiceover.services.base import SpeechService
from manim_voiceover.services.gtts import GTTSService
from manim_voiceover.tracker import VoiceoverTracker

from core.elevenlabs_v4 import ElevenLabsV4Service
from core.sync import SpeechClock, WithPauses
from core.theme import (
    BG,
    CORAL,
    EARLY,
    EASE_OUT,
    EMERALD,
    LATE,
    MAX_RUN_TIME,
    MIN_RUN_TIME,
    SAFE_BOTTOM,
    SAFE_LEFT,
    SAFE_RIGHT,
    SAFE_TOP,
    SURFACE,
    TITLE_POS,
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

# gTTS parle plus lentement que la voix « prof » : on l'accélère pour que le rythme validé en
# dev soit celui du rendu prod. Rapport mesuré sur les 14 beats de l'épisode 1.
# La variable d'environnement sert à `scripts/controle.py` pour simuler une voix plus rapide.
GTTS_SPEED = float(os.getenv("GTTS_SPEED", "1.23"))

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
        self._ambience: VGroup | None = None
        self.title: Mobject | None = None
        self.set_speech_service(_build_speech_service(AUDIO_MODE))
        if self.SHOW_SAFE_ZONE:
            self._safe_overlay = _build_safe_overlay()
            self.add_foreground_mobject(self._safe_overlay)

    def play(self, *args, **kwargs) -> None:
        super().play(*args, **kwargs)
        self._check_layout()

    @contextmanager
    def voiceover(self, text: str | None = None, **kwargs) -> Iterator[VoiceoverTracker]:
        with super().voiceover(text=text, **kwargs) as tracker:
            spoken = tracker.data["input_text"]
            self._spoken.add(spoken)
            self._clock = SpeechClock(spoken, Path(tracker.cache_dir) / tracker.data["final_audio"])
            self._clock_start = tracker.start_t
            self._cursor = 0
            yield tracker

    def tear_down(self) -> None:
        """En dev, annonce ce que coûterait le passage en prod, sans appeler l'API."""
        super().tear_down()
        if AUDIO_MODE == "dev":
            service = _build_elevenlabs_service()
            chars = sum(service.billable_chars(text) for text in self._spoken)
            logger.info(f"Passage en prod : {chars} caractères ElevenLabs à facturer (hors cache).")

    # --- Voix et synchronisation --------------------------------------------
    def say(self, text: str):
        """`voiceover` pour un texte lisible, dont les sous-titres gardent l'orthographe normale.

        Un « n » isolé est lu « ènne ». `mot{prononciation}` impose une prononciation :
        `tous{tousse} les faire tomber`.
        """
        return self.voiceover(text=_spoken(text), subcaption=_PRONOUNCED.sub(r"\1", text))

    def time_to(self, words: str) -> float:
        """Secondes avant que la voix n'atteigne `words` (0 si c'est passé)."""
        return max(self._cue(words)[0] - self.renderer.time, 0.0)

    def until(self, words: str, lead: float = 0.0) -> None:
        """Attend que la voix atteigne `words`, moins `lead` secondes.

        La recherche part du dernier repère atteint : les répétitions se suivent dans l'ordre.
        """
        time, index = self._cue(words)
        self._cursor = index + 1
        delay = time - lead - self.renderer.time
        if delay > 1 / config.frame_rate:
            self.wait(delay)
        elif delay < -0.3:
            logger.warning(f"RETARD de {-delay:.1f}s sur la voix à « {words} »")

    def rt_to(self, words: str, share: float = 1.0, low: float = MIN_RUN_TIME, high: float = MAX_RUN_TIME) -> float:
        """`run_time` qui occupe `share` du temps restant avant `words`, borné au rythme TikTok."""
        return min(max(share * self.time_to(words), low), high)

    def _cue(self, words: str) -> tuple[float, int]:
        index = self._clock.text.find(_spoken(words), self._cursor)
        if index < 0:
            raise ValueError(f"« {words} » introuvable dans la suite de : {self._clock.text[self._cursor :]}")
        return self._clock_start + self._clock.time_at(index), index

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

    def stage(self, *keep: Mobject) -> list[Mobject]:
        """Objets à l'écran, hors calque de safe zone, fond animé et `keep`.

        Un élément de `keep` est gardé même s'il est entré en scène seul ou dans un autre groupe
        (une animation sur plusieurs objets les regroupe) : ce groupe est alors décomposé.
        """
        kept = {
            id(m)
            for group in (self._safe_overlay, self._ambience, *keep)
            if group is not None
            for m in group.get_family()
        }

        def loose(mob: Mobject) -> list[Mobject]:
            if id(mob) in kept:
                return []
            if any(id(m) in kept for m in mob.get_family()):
                return [part for sub in mob.submobjects for part in loose(sub)]
            return [mob]

        return [part for mob in self.mobjects for part in loose(mob)]

    def exits(self, *keep: Mobject, **kwargs) -> list[FadeOut]:
        """Animations de sortie de tout ce qui est à l'écran, sauf `keep`, à combiner dans un `play`.

        Elles occupent la première moitié du `run_time` : donner `rate_func=LATE` aux entrées qui
        prennent la même place.
        """
        return [FadeOut(m, **{"rate_func": EARLY, **kwargs}) for m in self.stage(*keep)]

    def swap_title(self, new: Mobject) -> list[Animation]:
        """Animations qui remplacent le titre du beat, à combiner dans un `play` : l'ancien sort, puis le nouveau entre.

        Avec `exits`, garder l'ancien titre (`self.exits(self.title)`) : il a déjà sa sortie ici.
        """
        old, self.title = self.title, new.move_to(TITLE_POS)
        enter = FadeIn(new, shift=0.3 * UP, rate_func=LATE)
        return [FadeOut(old, shift=0.3 * UP, rate_func=EARLY), enter] if old else [enter]

    def keep_alive(self, words: str, *mobs: Mobject, scale: float = 1.07) -> None:
        """Fait battre `mobs` l'un après l'autre jusqu'à l'approche de `words` : pas de temps mort."""
        while (left := self.time_to(words)) > 0.75:
            beats = (m.animate(rate_func=there_and_back).scale(scale) for m in mobs)
            self.play(LaggedStart(*beats, lag_ratio=0.35), run_time=min(left - 0.1, MAX_RUN_TIME))

    def clear_stage(self, run_time: float = 0.4) -> None:
        """Vide l'écran entre deux actes sans effacer le calque de safe zone."""
        if exits := self.exits():
            self.play(*exits, run_time=run_time, rate_func=EASE_OUT)

    def add_ambience(self) -> None:
        """Formes très discrètes qui dérivent en fond : l'image n'est jamais figée pendant une phrase."""
        self._ambience = _build_ambience()
        self.add(self._ambience)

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
        for box, text in (pill for m in self.mobjects if m is not self._safe_overlay for pill in _pills_in(m)):
            if box.get_left()[0] < SAFE_LEFT - 0.01 or box.get_right()[0] > SAFE_RIGHT + 0.01:
                self._report("HORS SAFE ZONE", text)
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
        if mob.width > 0 and max(m.get_fill_opacity() for m in mob.family_members_with_points()) > 0.02:
            yield mob
        return
    for sub in mob.submobjects:
        yield from _texts_in(sub)


def _pills_in(mob: Mobject) -> Iterator[tuple[Mobject, Mobject]]:
    """Étiquettes (fond arrondi, puis texte) : le texte peut être dans la safe zone et son contour en dehors."""
    if len(mob.submobjects) == 2 and isinstance(mob[0], RoundedRectangle) and mob[0].height < 1:
        if text := next(_texts_in(mob[1]), None):
            yield mob[0], text
        return
    for sub in mob.submobjects:
        yield from _pills_in(sub)


def _describe(mob: Mobject) -> str:
    source = mob[1] if isinstance(mob, Badge) else mob
    content = getattr(source, "original_text", None) or getattr(source, "tex_string", "?")
    return f"« {content} » (x={mob.get_x():.1f}, y={mob.get_y():.1f})"


_PRONOUNCED = re.compile(r"([\w'’-]+)\{([^{}]+)\}")  # mot{prononciation}


def _spoken(text: str) -> str:
    """Texte envoyé à la voix : prononciations imposées, et « n » isolé lu « ènne » (pas « n'importe »)."""
    return re.sub(r"\bn\b(?!['’])", "ènne", _PRONOUNCED.sub(r"\2", text))


def _build_ambience() -> VGroup:
    rng = np.random.default_rng(3)
    half_w, half_h = config.frame_width / 2, config.frame_height / 2
    shapes = VGroup()
    for _ in range(16):
        size = rng.uniform(0.35, 1.5)
        shape = RoundedRectangle(
            width=size,
            height=size,
            corner_radius=size * 0.28,
            stroke_width=0,
            fill_color=SURFACE,
            fill_opacity=rng.uniform(0.35, 0.8),
        )
        shape.rotate(rng.uniform(0, np.pi / 2))
        shape.move_to((rng.uniform(-half_w, half_w), rng.uniform(-half_h, half_h), 0))
        shape.speed, shape.spin = rng.uniform(0.12, 0.35), rng.uniform(-0.15, 0.15)
        shapes.add(shape)

    def drift(group: VGroup, dt: float) -> None:
        for shape in group:
            shape.shift((0, shape.speed * dt, 0)).rotate(shape.spin * dt)
            if shape.get_y() > half_h + 1:
                shape.shift((0, -2 * half_h - 2, 0))

    return shapes.add_updater(drift).set_z_index(-100)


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
        band = Rectangle(width=right - left, height=top - bottom, stroke_width=0, fill_color=CORAL, fill_opacity=0.15)
        overlay.add(band.move_to(((left + right) / 2, (bottom + top) / 2, 0)))
    frame = Rectangle(
        width=SAFE_RIGHT - SAFE_LEFT, height=SAFE_TOP - SAFE_BOTTOM, stroke_color=EMERALD, stroke_width=2
    ).move_to(((SAFE_LEFT + SAFE_RIGHT) / 2, (SAFE_BOTTOM + SAFE_TOP) / 2, 0))
    overlay.add(DashedVMobject(frame, num_dashes=80))
    return overlay.set_z_index(1000)


class FreeVoice(WithPauses, GTTSService):
    """gTTS, avec les mêmes respirations que la voix de production."""


def _build_speech_service(mode: str) -> SpeechService:
    if mode == "dev":
        return FreeVoice(lang="fr", global_speed=GTTS_SPEED, cache_dir=VOICE_CACHE_DIR / f"gtts_x{GTTS_SPEED:g}")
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
