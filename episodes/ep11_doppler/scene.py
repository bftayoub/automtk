"""Épisode 11 : l'effet Doppler, de la sirène à l'expansion de l'Univers. Le script de référence est dans `script.md`.

Pendant la mise au point, `ACTES=3 manim ...` ne rend que la partie 3 (voir `ACTES`).
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Animation,
    Arc,
    DashedVMobject,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    LaggedStart,
    Line,
    MathTex,
    Mobject,
    Polygon,
    ReplacementTransform,
    RoundedRectangle,
    ValueTracker,
    VGroup,
    config,
    linear,
    rate_functions,
    there_and_back,
)
from ondes import (
    Ambulance,
    Cosmos,
    LightWave,
    Rays,
    Rhythm,
    Spectrum,
    Trace,
    Waves,
    arrow,
    bold,
    cursor,
    frac,
    galaxy,
    halo,
    light_color,
    on_card,
    patch,
    person,
    pill,
    road,
    span,
    spinning,
    tex,
    words,
)

from core.short_scene import ShortScene
from core.theme import (
    AMBER,
    BG,
    CORAL,
    CYAN,
    EARLY,
    EMERALD,
    EQUATION_POS,
    LATE,
    MUTED,
    SAFE_X,
    SMOOTH,
    SURFACE,
    TEXT,
    Badge,
    fit_safe,
)

# Les vagues avancent image par image : une animation reprise du cache sauterait ces étapes.
config.disable_caching = True

VOIX = {
    1: "Une ambulance te dépasse, et d'un coup, tu entends sa sirène plus grave.",
    2: "C'est l'effet Doppler : le même son t'arrive plus aigu quand sa source s'approche, plus grave quand elle s'éloigne.",
    3: "Le même genre d'effet, dans la lumière des galaxies, a montré que l'Univers grandit.",
    4: "Le son est une onde : la sirène envoie des vagues dans l'air, à un rythme régulier.",
    5: "Si elle s'approche, chaque vague part de plus près : vagues serrées, son aigu. Si elle s'éloigne, vagues espacées, son grave.",
    6: "L'écart entre deux vagues, c'est la longueur d'onde. Quand l'ambulance s'éloigne, divise sa vitesse par celle du son : tu sais de combien l'écart augmente.",
    7: "Disons qu'elle roule dix fois moins vite que le son. Pendant qu'une vague avance d'un mètre, l'ambulance s'éloigne de dix centimètres : l'écart augmente de dix pour cent.",
    8: "La lumière aussi est une onde : serrée, elle est bleue. Espacée, elle est rouge.",
    9: "Même effet : si une galaxie s'approche, sa lumière se décale vers le bleu. Si elle s'éloigne, vers le rouge : c'est le décalage spectral.",
    10: "Pour le mesurer, on étale sa lumière en arc-en-ciel. L'hydrogène des étoiles y laisse toujours le même motif de traits sombres, comme un code-barres.",
    11: "Chez presque toutes les galaxies, ce motif a glissé vers le rouge : elles s'éloignent de nous.",
    12: "La même règle, à l'envers, donne à peu près leur vitesse. Dix pour cent de décalage, c'est dix pour cent de la vitesse de la lumière : trente mille kilomètres par seconde !",
    13: "Si tout s'éloigne, on est au centre de l'Univers ? Non : l'espace grandit partout entre les galaxies. Depuis une autre, on verrait la même chose.",
    14: "Les galaxies ne foncent donc pas dans l'espace : c'est lui qui s'étire, et leur lumière avec lui.",
    15: "Et pour une galaxie deux fois plus loin, deux fois plus d'espace grandit : elle s'éloigne deux fois plus vite.",
    16: "En remontant le temps, tout se rapproche. Il y a presque quatorze milliards d'années, tout ce qu'on voit tenait dans un espace minuscule : c'est le Big Bang, début de l'expansion.",
}

ACTES = {
    "1": ("beat_01_hook", "beat_02_definition", "beat_03_galaxies"),
    "2": ("beat_04_onde", "beat_05_serrees"),
    "3": ("beat_06_longueur", "beat_07_dix_pour_cent"),
    "4": ("beat_08_lumiere", "beat_09_spectral"),
    "5": ("beat_10_code_barres", "beat_11_vers_le_rouge", "beat_12_vitesse"),
    "6": ("beat_13_centre", "beat_14_espace", "beat_15_deux_fois"),
    "7": ("beat_16_image_finale",),
}

ROAD = -1.35  # hauteur de la route
SIREN_PASS = 1.1  # l'ambulance passe devant l'auditeur à cet instant de `sirene_doppler.wav`
BETA = 0.45  # vitesse de la source dessinée, en part de celle des vagues (exagérée pour se voir)
LANE = -0.3  # hauteur de la galaxie et de sa lumière
# D'un tableau à l'autre, les sorties et les entrées se recouvrent : l'écran n'est jamais vide.
LEAVE = rate_functions.squish_rate_func(SMOOTH, 0, 0.65)
ARRIVE = rate_functions.squish_rate_func(SMOOTH, 0.2, 0.9)


def pulse(mob: Mobject, scale: float = 1.12, **kwargs) -> Animation:
    return mob.animate(rate_func=there_and_back, **kwargs).scale(scale)


def nanometers(length: float) -> float:
    """Couleur donnée à une onde dessinée, selon l'écart entre ses vagues."""
    return float(np.interp(length, (0.42, 1.05), (462, 665)))


class Ep11Doppler(ShortScene):
    SHOW_SAFE_ZONE = True

    def construct(self) -> None:
        self.add_ambience()
        self.faded: list[Mobject] = []
        for acte in os.getenv("ACTES", "1234567"):
            for beat in ACTES[acte]:
                getattr(self, beat)()

    # --- Outils ---------------------------------------------------------------------
    def _pieces(self, *mobs: Mobject) -> list[Mobject]:
        """Les morceaux de `mobs` tels qu'ils sont vraiment dans la scène, même entrés un par un."""
        wanted = {id(m) for mob in mobs for m in mob.get_family()}

        def dig(mob: Mobject) -> list[Mobject]:
            if id(mob) in wanted:
                return [mob]
            return [part for sub in mob.submobjects for part in dig(sub)]

        return [part for mob in self.mobjects for part in dig(mob)]

    def _out(self, *mobs: Mobject, **kwargs) -> list[Animation]:
        """Sorties en fondu. Ce qui se redessine à chaque image s'efface par son propre réglage, `level`."""
        self.remove(*self.faded)
        self.faded = [m for m in mobs if isinstance(m, (Trace, Waves)) and self._pieces(m)]
        kwargs = {"rate_func": EARLY, **kwargs}
        others = [m for m in mobs if not isinstance(m, (Trace, Waves))]
        return [
            *(m.level.animate(rate_func=kwargs["rate_func"]).set_value(0) for m in self.faded),
            *(FadeOut(piece, **kwargs) for piece in self._pieces(*others)),
        ]

    def _whole(self, mob: Mobject) -> Mobject:
        """Remet dans la scène un groupe dont les morceaux ont été animés séparément."""
        self.remove(*mob.get_family())
        self.add(mob)
        return mob

    def _title(self, text: str, color: str = TEXT, size: float = 40) -> list[Animation]:
        return self.swap_title(Badge(text, color, size).set_z_index(20))

    def _swap(self, name: str, new: Mobject, shift=0.2 * UP) -> list[Animation]:
        """Remplace l'objet rangé sous `name` par `new`, à la même place, sans superposition."""
        old = getattr(self, name, None)
        setattr(self, name, new)
        gone = self._out(old, shift=shift) if old is not None else []
        return [*gone, FadeIn(new, shift=shift, rate_func=LATE if gone else SMOOTH)]

    def _equation(self, new: Mobject) -> list[Animation]:
        return self._swap("eq", new.set_z_index(10))

    def _burst(self, where, color: str = EMERALD, radius: float = 0.7) -> Flash:
        return Flash(where, color=color, flash_radius=radius, line_length=0.28, num_lines=14, line_stroke_width=6)

    def _spare(self, cue: str, *anims: Animation, run_time: float = 0.5) -> None:
        """Joue ces animations seulement s'il reste assez de temps avant `cue`."""
        if self.time_to(cue) > run_time + 0.1:
            self.play(*anims, run_time=run_time)

    def _left(self, *names: str) -> list[Mobject]:
        """Les objets laissés par le beat précédent, s'il a été joué."""
        return [getattr(self, name) for name in names if getattr(self, name, None) is not None]

    # ========================= ACTE 1 : l'accroche =========================

    def _pitch(self) -> float:
        """Son entendu, par rapport au son envoyé : plus de 1 si l'ambulance s'approche."""
        gap = self.me.get_x() - self.amb.siren[0]
        toward = gap / np.hypot(gap, 0.5) * np.sign(self.amb.velocity)
        return 1 / (1 - BETA * toward)

    def _pass_by(self, cue: str, speed: float) -> float:
        """Place l'ambulance pour qu'elle passe devant toi quand la voix dit `cue`, avec le vrai son."""
        delay = self.time_to(cue)
        self.amb.velocity = speed
        self.amb.park(self.me.get_x() - speed * delay, ROAD)
        self.waves.last = self.amb.siren
        self.sfx("sirene_doppler", time_offset=max(delay - SIREN_PASS, 0), gain=-13)
        return delay

    def beat_01_hook(self) -> None:
        speed = 1.8
        self.ground, self.me = road(ROAD), person(1.55).move_to((-1.0, -2.45, 0))
        self.amb = Ambulance(2.2)
        self.waves = Waves(lambda: self.amb.siren, speed / BETA, 0.21, 3.6, 5)
        self.title = Badge("Écoute la sirène", TEXT, 40).set_z_index(20).move_to((SAFE_X, 4.5, 0))
        with self.say(VOIX[1]):
            self._pass_by("d'un coup", speed)
            self.waves.prefill([speed, 0, 0])
            self.heard = Trace(lambda: self._pitch(), -1.6, 2.65, 2.15)
            self.heard_name = bold("entendu", 30, TEXT).move_to((-2.65, 2.15, 0))
            self.add(self.ground, self.waves, self.me, self.amb, self.heard, self.heard_name, self.title)
            self.until("d'un coup", lead=0.05)
            self.play(pulse(self.me, 1.12), run_time=0.5)
            self.until("plus grave", lead=0.15)
            self.play(*self._title("Plus grave", CORAL), pulse(self.me, 1.06), run_time=0.5)

    def beat_02_definition(self) -> None:
        speed, old = 1.25, self.waves  # plus lente : on la voit venir pendant toute la définition
        with self.say(VOIX[2]):
            self.waves = Waves(lambda: self.amb.siren, speed / BETA, 0.3, 3.6, 5)
            self._pass_by("plus grave", speed)
            self.add(self.waves)
            old.where = lambda: self.me.get_center()
            old.sending = False
            self.sfx("pop")
            self.play(*self._title("Effet Doppler", AMBER, 47), old.level.animate.set_value(0), run_time=0.45)
            self.remove(old)
            self.play(pulse(self.title, 1.04), run_time=0.5)
            self.until("le même son", lead=0.35)
            sent = self.sent = Trace(lambda: 1.0, -1.6, 2.65, 3.25)
            self.sent_name = bold("envoyé", 30, TEXT).move_to((-2.65, 3.25, 0))
            self.play(FadeIn(sent), FadeIn(self.sent_name, shift=0.2 * RIGHT), run_time=0.45)
            self.until("plus aigu", lead=0.2)
            self.tag = pill("plus aigu", CYAN, 38).move_to((1.1, -2.45, 0))
            self.sfx("pop")
            self.play(FadeIn(self.tag, shift=0.2 * UP), run_time=0.4)
            source = self.source = pill("source", AMBER, 32)
            source.add_updater(
                lambda m: m.move_to((np.clip(self.amb.siren[0], -2.4, 1.6), self.amb.siren[1] + 0.62, 0))
            )
            self.until("sa source", lead=0.2)
            source.update()
            self.play(FadeIn(source, scale=0.6), run_time=0.4)
            self.until("plus grave", lead=0.1)
            self.sfx("pop")
            self.play(*self._swap("tag", pill("plus grave", CORAL, 38).move_to((1.1, -2.45, 0))), run_time=0.45)
            self.play(*self._out(source), pulse(self.tag, 1.08), run_time=0.5)
            self.keep_alive("éloigne", self.tag, scale=1.05)

    def beat_03_galaxies(self) -> None:
        where = np.array([SAFE_X, -0.2, 0])
        gone = self._left("ground", "me", "amb", "waves", "heard", "heard_name", "sent", "sent_name", "tag")
        star = self.star = spinning(galaxy(1.3, seed=3).move_to(where))
        rings = self.rings = Waves(lambda: where, 1.7, 0.5, 3.8, colored=False).prefill()
        rings.level.set_value(0)
        with self.say(VOIX[3]):
            self.sfx("whoosh_soft")
            self.add(rings)
            self.play(
                *self._out(*gone, rate_func=LEAVE),
                FadeIn(star, scale=0.5, rate_func=ARRIVE),
                rings.level.animate(rate_func=ARRIVE).set_value(1),
                *self._title("La lumière des galaxies"),
                run_time=0.8,
            )
            self.until("a montré", lead=0.35)
            cosmos = self.cosmos = Cosmos(where, 1.05)
            cosmos.nodes[0, 0].level.set_value(0)
            cosmos.level.set_value(0)
            self.add(cosmos)
            star.clear_updaters()
            self.play(
                star.animate.scale(0.3 / 1.3),
                rings.level.animate.set_value(0),
                cosmos.level.animate.set_value(1),
                run_time=0.6,
            )
            self.remove(rings)
            self.sfx("whoosh_soft")
            self.play(
                cosmos.size.animate(rate_func=linear).set_value(1.45),
                *self._title("L'Univers grandit", EMERALD),
                run_time=self.rt_to("grandit", 1.0, low=0.5),
            )
            self.play(cosmos.size.animate(rate_func=linear).set_value(1.85), run_time=1.0)

    # ========================= ACTE 2 : l'idée, avec la même ambulance =========================

    def beat_04_onde(self) -> None:
        cosmos = getattr(self, "cosmos", None)
        self.ground, self.amb = road(ROAD), Ambulance(2.2).park(-2.5, ROAD)
        beats = self.beats = Rhythm(-3.3, 2.5, 2.05)

        def sent() -> None:
            beats.beat()
            self.sfx("tick", gain=-19)

        waves = self.waves = Waves(lambda: self.amb.siren, 0.55 / BETA, 0.5, 5.2, on_emit=sent, marks=ROAD)
        waves.sending = False
        with self.say(VOIX[4]):
            leave = [cosmos.level.animate(rate_func=LEAVE).set_value(0), *self._out(self.star, rate_func=LEAVE)] if cosmos else []
            self.play(
                *leave,
                FadeIn(self.ground, rate_func=ARRIVE),
                FadeIn(self.amb, shift=1.2 * RIGHT, rate_func=ARRIVE),
                *self._title("Le son est une onde"),
                run_time=0.7,
            )
            if cosmos:
                self.remove(cosmos)
            self.until("la sirène envoie", lead=0.1)
            waves.sending, waves.wait, waves.last = True, 0.0, self.amb.siren
            self.add(waves)
            self.play(pulse(self.amb, 1.06), FadeIn(beats), run_time=0.5)
            self.until("à un rythme", lead=0.2)
            self.play(*self._title("À un rythme régulier", AMBER), run_time=0.5)

    def _resume_road(self, x: float, facing_left: bool = False) -> None:
        """La route, l'ambulance et ses vagues que la partie précédente aurait laissées."""
        if not hasattr(self, "amb"):
            self.ground, self.amb = road(ROAD), Ambulance(2.2).park(x, ROAD)
            if facing_left:
                self.amb.flip(UP, about_point=self.amb.siren)
            self.add(self.ground, self.amb)

    def beat_05_serrees(self) -> None:
        amb, waves, pace = self.amb, self.waves, 0.55
        me = self.me = person(1.55).move_to((2.1, ROAD + 0.8, 0))
        with self.say(VOIX[5]):
            amb.velocity = pace
            self.play(
                *self._out(self.beats),
                FadeIn(me, shift=0.4 * LEFT, rate_func=LATE),
                *self._title("Elle s'approche", AMBER),
                run_time=0.6,
            )
            self.until("vagues serrées", lead=0.25)
            self.sfx("pop")
            self.play(*self._equation(on_card(words(("serrées", CYAN), ("→", TEXT), ("aigu", CYAN), size=50))), run_time=0.45)
            self.until("son aigu", lead=0.1)
            self.play(pulse(me, 1.1), pulse(self.eq, 1.06), run_time=0.5)
            self.until("Si elle s'éloigne", lead=0.45)
            amb.velocity = 0
            self.sfx("swish")
            self.play(
                amb.animate.flip(UP, about_point=amb.siren),
                *self._title("Elle s'éloigne", AMBER),
                run_time=0.45,
            )
            amb.velocity = -pace
            self.until("vagues espacées", lead=0.2)
            self.sfx("pop")
            self.play(*self._equation(on_card(words(("espacées", CORAL), ("→", TEXT), ("grave", CORAL), size=50))), run_time=0.45)
            self.until("son grave", lead=0.1)
            self.play(pulse(me, 1.1), pulse(self.eq, 1.06), run_time=0.5)

    # ========================= ACTE 3 : la règle =========================

    def _front(self, center, radius: float, color: str = TEXT) -> Arc:
        """Un morceau de vague, vu de côté."""
        reach = np.arcsin(0.75 / max(radius, 0.9))  # même hauteur pour toutes les vagues
        return Arc(radius, -reach, 2 * reach, arc_center=center, stroke_color=color, stroke_width=8).set_z_index(3)

    def beat_06_longueur(self) -> None:
        self._resume_road(-1.2, facing_left=True)
        amb, start, extra = self.amb, -2.0, 0.55
        amb.velocity = 0
        siren = np.array([start, amb.siren[1], 0])
        y = siren[1]
        far, near = self._front(siren, 3.55), self._front(siren, 1.6)
        gone = self._left("waves", "me", "eq")
        with self.say(VOIX[6]):
            self.play(
                *self._out(*gone),
                amb.animate.shift((start - amb.siren[0]) * RIGHT),
                FadeIn(far, shift=0.6 * RIGHT, rate_func=LATE),
                FadeIn(near, shift=0.6 * RIGHT, rate_func=LATE),
                *self._title("Entre deux vagues"),
                run_time=0.6,
            )
            self.eq = None
            left, right = start + 1.6, start + 3.55
            gap = span(left, right, y, TEXT)
            self.play(FadeIn(gap, scale=0.3), run_time=0.45)
            self.until("la longueur d'onde", lead=0.25)
            name = MathTex(r"\lambda", font_size=72, color=TEXT).set_stroke(width=1.6).move_to(((left + right) / 2, y + 0.55, 0))
            self.sfx("pop")
            self.play(FadeIn(name, scale=0.5), *self._title("La longueur d'onde"), run_time=0.45)
            self.keep_alive("Quand l'ambulance", name, gap, scale=1.1)
            self.until("Quand l'ambulance", lead=0.05)
            ghost = DashedVMobject(near.copy().set_stroke(MUTED, 5), 16).set_z_index(2)
            added = span(left - extra, left, y, AMBER)
            more = MathTex(r"\Delta\lambda", font_size=54, color=AMBER).set_stroke(width=1.4).move_to((left - 0.35, y + 1.02, 0))
            self.add(ghost)
            self.sfx("swish")
            self.play(amb.animate.shift(extra * LEFT), near.animate.shift(extra * LEFT), run_time=0.8)
            self.play(FadeIn(added, shift=0.2 * LEFT), FadeIn(more, shift=0.2 * UP), run_time=0.4)
            self.until("divise sa vitesse", lead=0.3)
            rate = frac((r"v_{\text{ambulance}}", AMBER), (r"v_{\text{son}}", TEXT)).move_to(EQUATION_POS).set_z_index(10)
            push = arrow(amb.siren + [0.55, 0.55, 0], amb.siren + [-0.65, 0.55, 0], AMBER, 9).set_z_index(8)
            self.sfx("clack")
            self.play(FadeIn(rate[0], shift=0.3 * UP), FadeIn(push, shift=0.3 * LEFT), run_time=0.45)
            self.until("par celle du son", lead=0.15)
            wind = arrow((right + 0.12, y, 0), (right + 1.0, y, 0), TEXT, 9).set_z_index(8)
            self.sfx("clack")
            self.play(FadeIn(rate[1]), FadeIn(rate[2], shift=0.3 * DOWN), FadeIn(wind, shift=0.3 * RIGHT), run_time=0.45)
            self.until("tu sais", lead=0.1)
            share, equal = frac((r"\Delta\lambda", AMBER), (r"\lambda", TEXT)), MathTex("=", font_size=54)
            whole = VGroup(share, equal, rate.copy()).arrange(RIGHT, buff=0.3).move_to(EQUATION_POS).set_z_index(10)
            self.sfx("pop")
            self.play(
                rate.animate.move_to(whole[2]),
                FadeIn(VGroup(share, equal), shift=0.3 * RIGHT, rate_func=LATE),
                *self._title("La règle", EMERALD),
                run_time=0.6,
            )
            self.keep_alive("augmente", added, more, scale=1.12)
            self.play(pulse(added, 1.15), pulse(more, 1.15), pulse(share[0], 1.15), run_time=0.6)
        self.tableau = VGroup(far, near, gap, name, ghost, added, more, push, wind)
        self.eq = VGroup(share, equal, rate)

    def beat_07_dix_pour_cent(self) -> None:
        self._resume_road(-2.0, facing_left=True)
        amb, unit, start = self.amb, 0.36, -1.75  # dix centimètres, et la place de la sirène au départ
        y, low = amb.siren[1], ROAD - 0.55
        gone = self._left("tableau", "eq")
        ticks = VGroup(
            *(
                Line((x, low, 0), (x, low + (0.3 if k in (0, 10) else 0.18), 0), stroke_color=TEXT, stroke_width=5)
                for k in range(-1, 11)
                for x in [start + k * unit]
            ),
            Line((start - unit, low, 0), (start + 10 * unit, low, 0), stroke_color=TEXT, stroke_width=5),
        ).set_z_index(4)
        move = ValueTracker(0.0)
        wave = self._front((start, y, 0), 0.1)
        bar, back = span(start, start + 0.01, low - 0.4, TEXT, 9), span(start - 0.01, start, low - 0.4, AMBER, 9)

        def advance(_: Mobject) -> None:
            go = max(move.get_value(), 0.02)
            wave.become(self._front((start, y, 0), 10 * unit * go))
            bar.become(span(start, start + 10 * unit * go, low - 0.4, TEXT, 9))
            back.become(span(start - unit * go, start, low - 0.4, AMBER, 9))
            amb.shift((start - unit * move.get_value() - amb.siren[0]) * RIGHT)

        with self.say(VOIX[7]):
            self.play(
                *self._out(*gone),
                amb.animate.shift((start - amb.siren[0]) * RIGHT),
                FadeIn(ticks, shift=0.2 * UP, rate_func=LATE),
                *self._title("Dix fois moins vite"),
                run_time=0.6,
            )
            self.eq = None
            slow = pill("≈ 120 km/h", AMBER, 34).move_to((start - 0.1, y + 0.72, 0))
            fast = pill("son : ≈ 1 200 km/h", TEXT, 32).move_to((0, 1.6, 0)).align_to([2.55, 0, 0], RIGHT)
            self.until("dix fois moins", lead=0.25)
            self.sfx("pop")
            self.play(FadeIn(slow, shift=0.2 * UP), run_time=0.4)
            self.until("que le son", lead=0.15)
            self.sfx("pop")
            self.play(FadeIn(fast, shift=0.2 * UP), run_time=0.4)
            self.keep_alive("une vague", slow, fast, scale=1.05)
            self.until("une vague", lead=0.1)
            length = self.time_to("dix centimètres") - 0.15
            for k in range(1, 11):
                self.sfx("tick", time_offset=length * k / 10, gain=-18)
            self.add(wave, bar, back)
            wave.add_updater(advance)
            self.play(
                move.animate(rate_func=linear).set_value(0.45),
                *self._out(fast),
                *self._title("Pendant ce temps…", AMBER),
                run_time=0.45 * length,
            )
            meter = bold("1 m", 36).move_to((start + 5 * unit, low - 0.85, 0))
            self.play(
                move.animate(rate_func=linear).set_value(1),
                FadeIn(meter, shift=0.2 * UP),
                *self._out(slow),
                run_time=0.55 * length,
            )
            wave.clear_updaters()
            tenth = bold("10 cm", 36, AMBER).move_to((start - 1.0 * unit, low - 0.85, 0))
            self.sfx("pop")
            self.play(FadeIn(tenth, shift=0.2 * UP), pulse(back, 1.2), run_time=0.45)
            share = frac((r"10\ \text{cm}", AMBER), (r"1\ \text{m}", TEXT))
            result = MathTex(r"=\ +10\,\%", font_size=58, color=EMERALD).set_stroke(width=1.4)
            eq = VGroup(share, result).arrange(RIGHT, buff=0.3).move_to(EQUATION_POS).set_z_index(10)
            self._spare("l'écart augmente", FadeIn(share, shift=0.2 * UP), run_time=0.45)
            self.until("l'écart augmente", lead=0.35)
            drift, after = ValueTracker(0.0), self._front(amb.siren, 0.1)
            total = VGroup(span(0, 1, y, EMERALD), patch(bold("1,10 m", 36, EMERALD)))

            def spread(_: Mobject) -> None:
                go = drift.get_value()
                after.become(self._front(amb.siren, 0.1 + 1.2 * go))
                wave.become(self._front((start, y, 0), 10 * unit + 0.1 + 1.2 * go))

            after.add_updater(spread)
            self.add(after)
            self.sfx("swish")
            self.play(drift.animate.set_value(1), run_time=0.6)
            after.clear_updaters()
            a = amb.siren[0] + 1.3
            total[0].become(span(a, a + 11 * unit, y, EMERALD))
            total[1].move_to((a + 1.9, y + 0.5, 0))
            self.play(FadeIn(total, scale=0.7), *([] if self._pieces(share) else [FadeIn(share)]), run_time=0.4)
            self.until("dix pour cent", lead=0.15)
            self.sfx("lock_click")
            self.play(FadeIn(result, shift=0.2 * RIGHT), *self._title("L'écart : +10 %", EMERALD), run_time=0.45)
            self.play(pulse(total[1], 1.1), pulse(result, 1.1), run_time=0.7)
        self.eq = eq
        self.tableau = VGroup(ticks, wave, bar, back, meter, tenth, after, total, slow, fast)

    def beat_08_lumiere(self) -> None:
        gone = self._left("tableau", "eq", "amb", "ground")
        star = self.star = galaxy(0.85, seed=3).move_to((-2.55, LANE, 0))
        star.velocity = 0.0
        star.add_updater(lambda m, dt: m.shift(m.velocity * dt * RIGHT).rotate(0.35 * dt, about_point=m[-1].get_center()))
        light = self.light = LightWave(-1.75, 2.75, LANE, 0.7)
        light.tint = lambda: light_color(nanometers(light.length.get_value()))
        band = self.band = Spectrum(5.8, 0.55, (SAFE_X, -2.45, 0), lines=False)
        self.nm = ValueTracker(nanometers(0.7))
        mark = self.mark = cursor()
        mark.add_updater(lambda m: m.move_to((band.x_of(self.nm.get_value()), -1.93, 0)))
        light.level.set_value(0)
        self.add(light)
        with self.say(VOIX[8]):
            self.sfx("whoosh_soft")
            self.play(
                *self._out(*gone, rate_func=LEAVE),
                FadeIn(star, scale=0.5, rate_func=ARRIVE),  # elle prend la place de l'ambulance
                light.level.animate(rate_func=ARRIVE).set_value(1),
                *self._title("La lumière aussi"),
                run_time=0.7,
            )
            self.eq = None
            mark.update()
            self.play(FadeIn(band, shift=0.3 * UP), FadeIn(mark, shift=0.3 * DOWN), run_time=0.45)
            for cue, text, color_name, color, length, sound in (
                ("serrée", "serrée", "bleue", CYAN, 0.42, "swish"),
                ("Espacée", "espacée", "rouge", CORAL, 1.05, "swish"),
            ):
                self.until(cue, lead=0.3)
                self.sfx(sound)
                self.play(
                    light.length.animate.set_value(length),
                    self.nm.animate.set_value(nanometers(length)),
                    *self._equation(words((text, color), ("→", TEXT), (color_name, color), size=54)),
                    run_time=0.7,
                )
                self.play(pulse(self.eq, 1.06), run_time=0.5)

    def beat_09_spectral(self) -> None:
        star, band, light, pace = self.star, self.band, self.light, 0.55
        me = self.me = person(1.45).move_to((2.1, LANE - 0.1, 0))
        rings = self.rings = Waves(lambda: star[-1].get_center(), pace / BETA, 0.5, 4.6).prefill([pace, 0, 0])
        rings.level.set_value(0)
        push = self.push = arrow([-0.5, 0, 0], [0.5, 0, 0], AMBER, 10).set_z_index(8)
        push.add_updater(lambda m: m.move_to(star[-1].get_center() + 1.12 * DOWN))
        self.add(rings)
        with self.say(VOIX[9]):
            star.velocity = pace
            push.update()
            self.play(
                light.level.animate(rate_func=EARLY).set_value(0),
                rings.level.animate(rate_func=LATE).set_value(1),
                FadeIn(me, shift=0.4 * LEFT, rate_func=LATE),
                *self._out(self.eq),
                *self._title("Même effet"),
                self.nm.animate.set_value(555),
                run_time=0.6,
            )
            self.eq = None
            self.remove(light)
            self.until("si une galaxie", lead=0.1)
            self.play(FadeIn(push, shift=0.4 * RIGHT), *self._title("Elle s'approche", AMBER), run_time=0.45)
            self.keep_alive("se décale", self.mark, scale=1.2)
            self.until("se décale", lead=0.2)
            self.sfx("swish")
            self.play(
                self.nm.animate.set_value(470),
                *self._equation(on_card(words(("vers le bleu", CYAN), size=50))),
                run_time=0.7,
            )
            self.play(pulse(me, 1.08), run_time=0.5)
            self.until("Si elle s'éloigne", lead=0.3)
            star.velocity = 0
            push.clear_updaters()
            self.play(
                push.animate.flip(UP), self.nm.animate.set_value(555), *self._title("Elle s'éloigne", AMBER), run_time=0.45
            )
            push.add_updater(lambda m: m.move_to(star[-1].get_center() + 1.12 * DOWN))
            star.velocity = -pace
            self.until("vers le rouge", lead=0.25)
            self.sfx("swish")
            self.play(
                self.nm.animate.set_value(660),
                *self._equation(on_card(words(("vers le rouge", CORAL), size=50))),
                run_time=0.7,
            )
            self.until("le décalage spectral", lead=0.3)
            self.sfx("pop")
            self.play(*self._title("Décalage spectral", EMERALD, 50), run_time=0.45)
            self.play(pulse(self.title, 1.06), run_time=0.6)
            self.play(pulse(self.mark, 1.25), run_time=0.5)

    # ========================= ACTE 4 : l'application =========================

    def _resume_star(self) -> Mobject:
        if not hasattr(self, "star"):
            self.star = spinning(galaxy(0.85, seed=3).move_to((-2.0, LANE, 0)))
            self.add(self.star)
        self.star.velocity = 0.0
        return self.star

    def beat_10_code_barres(self) -> None:
        star = self._resume_star()
        gone = self._left("me", "rings", "push", "band", "mark", "eq")
        if hasattr(self, "rings"):
            self.rings.sending = False  # sinon une vague part de la galaxie pendant qu'elle monte
        middle, high = -0.75, 1.5
        band = self.band = Spectrum(5.8, high, (SAFE_X, middle, 0))
        lines = band.lines
        top = middle + high / 2
        beam = Polygon((SAFE_X, 1.75, 0), (SAFE_X - 2.85, top, 0), (SAFE_X + 2.85, top, 0), stroke_width=0)
        beam.set_fill(TEXT, 0.16).set_z_index(2)
        ray = Polygon((SAFE_X, 1.75, 0), (SAFE_X - 0.06, top, 0), (SAFE_X + 0.06, top, 0), stroke_width=0)
        ray.set_fill(TEXT, 0.5).set_z_index(2)
        full = band.band.copy()
        with self.say(VOIX[10]):
            self.play(
                *self._out(*gone),
                star.animate.scale(0.9).move_to((SAFE_X, 2.2, 0)),
                *self._title("Étaler la lumière"),
                run_time=0.7,
            )
            self.eq = None
            self.until("on étale", lead=0.2)
            band.band.stretch_to_fit_width(0.12).set_fill(TEXT, 1)
            self.play(FadeIn(ray, shift=0.5 * DOWN), FadeIn(band.band, shift=0.3 * DOWN), run_time=0.4)
            self.sfx("whoosh_soft")
            self.play(ray.animate.become(beam), band.band.animate.become(full), run_time=0.9)
            self.keep_alive("L'hydrogène", star, scale=1.08)
            self.until("L'hydrogène", lead=0.15)
            name = pill("hydrogène", TEXT, 36).move_to((SAFE_X, top + 0.5, 0))
            self.sfx("pop")
            self.play(FadeIn(name, scale=0.6), *self._title("Des traits sombres"), run_time=0.45)
            self.until("le même motif", lead=0.2)
            for k in range(4):
                self.sfx("tick", time_offset=0.15 + 0.2 * k)
            self.play(LaggedStart(*(FadeIn(line, shift=0.5 * DOWN) for line in lines), lag_ratio=0.45), run_time=1.0)
            self.play(*self._title("Toujours le même motif", EMERALD), run_time=0.5)
            self.until("comme un code", lead=0.25)
            paper = RoundedRectangle(width=5.8, height=0.95, corner_radius=0.14, fill_color=TEXT, fill_opacity=1)
            paper.set_stroke(width=0).move_to((SAFE_X, -2.35, 0)).set_z_index(3)
            bars = VGroup(
                *(
                    Line((line.get_x(), -1.98, 0), (line.get_x(), -2.72, 0), stroke_color=BG, stroke_width=14).set_z_index(4)
                    for line in lines
                )
            )
            self.sfx("swish")
            self.play(
                FadeIn(paper, shift=0.3 * DOWN),
                *(ReplacementTransform(line.copy(), b) for line, b in zip(lines, bars, strict=True)),
                run_time=0.6,
            )
            self.play(pulse(VGroup(paper, bars), 1.03), run_time=0.6)
        self.code = VGroup(ray, beam, name, paper, bars)

    def beat_11_vers_le_rouge(self) -> None:
        star = self._resume_star()
        gone, old = self._left("code"), getattr(self, "band", None)
        here = self.here = Spectrum(5.8, 0.75, (SAFE_X, 0.4, 0))
        there = self.there = Spectrum(5.8, 0.75, (SAFE_X, -1.42, 0))
        left = SAFE_X - 2.9
        names = self.names = VGroup(bold("sur Terre", 30), bold("galaxie lointaine", 30))
        for name, band in zip(names, (here, there), strict=True):
            name.next_to(band.band, UP, buff=0.14).align_to([left + 0.05, 0, 0], LEFT)
        row_y = -2.45
        us = VGroup(Dot((left + 0.32, row_y, 0), radius=0.14, color=AMBER), bold("nous", 30, AMBER).move_to((left + 0.32, -2.97, 0)))
        row = VGroup(*(galaxy(0.24, seed=20 + k, stars=0).move_to((x, row_y, 0)) for k, x in enumerate((-1.3, -0.25, 0.55, 1.35, 2.15))))
        near = bold("Andromède", 30, CYAN).move_to((row[0].get_x() + 0.25, -2.97, 0))
        flow = VGroup(
            *(
                arrow((g.get_x() + 0.27 * s, row_y, 0), (g.get_x() + 0.6 * s, row_y, 0), c, 8).set_z_index(7)
                for g, s, c in zip(row, (-1, 1, 1, 1, 1), (CYAN, *4 * (CORAL,)), strict=True)
            )
        )
        with self.say(VOIX[11]):
            self.play(
                *self._out(*gone),
                *([ReplacementTransform(self._whole(old), here)] if old else [FadeIn(here)]),
                FadeIn(there, shift=0.4 * DOWN, rate_func=LATE),
                FadeIn(names, rate_func=LATE),
                star.animate.scale(0.85),
                *self._title("Presque toutes les galaxies"),
                run_time=0.6,
            )
            self.play(FadeIn(us), LaggedStart(*(FadeIn(g, scale=0.4) for g in row), lag_ratio=0.2), run_time=0.6)
            self.until("a glissé", lead=0.15)
            self.sfx("swish")
            there.add_updater(there.place_lines)
            self.play(there.shift_.animate.set_value(0.1), *self._title("Décalé vers le rouge", CORAL), run_time=1.0)
            there.clear_updaters()
            self.until("elles s'éloignent", lead=0.2)
            self.sfx("whoosh_soft")
            self.play(LaggedStart(*(FadeIn(a, shift=0.25 * (1 if k else -1) * RIGHT) for k, a in enumerate(flow)), lag_ratio=0.12), FadeIn(near), run_time=0.6)
            self.play(*(g.animate.shift(0.06 * (1 if k else -1) * RIGHT) for k, g in enumerate(row)), run_time=0.9)
        self.row = VGroup(us, row, near, flow)

    def beat_12_vitesse(self) -> None:
        here, there, star = self.here, self.there, self.star
        before, after = here.x_of(656.3), here.x_of(656.3 * 1.1)
        y = there.band.get_top()[1] + 0.24
        gauge_y = -2.5
        with self.say(VOIX[12]):
            rule = VGroup(
                frac((r"\Delta\lambda", AMBER), (r"\lambda", TEXT)),
                MathTex(r"\approx", font_size=54),
                frac((r"v_{\text{galaxie}}", AMBER), (r"v_{\text{lumière}}", TEXT)),
            ).arrange(RIGHT, buff=0.3)
            self.sfx("clack")
            self.play(
                *self._out(self.row, star), *self._equation(rule.move_to(EQUATION_POS)), *self._title("La même règle, à l'envers"), run_time=0.7
            )
            self.until("donne à peu près", lead=0.1)
            note = self.note = bold("petits décalages", 30, MUTED).move_to((0, 1.0, 0)).align_to([2.45, 0, 0], RIGHT)
            self.play(FadeIn(note, shift=0.2 * UP), pulse(rule[2][0], 1.12), run_time=0.5)
            self.keep_alive("Dix pour cent", rule[2], rule[0], scale=1.08)
            self.until("Dix pour cent", lead=0.3)
            drop = DashedVMobject(Line((before, here.band.get_bottom()[1], 0), (before, y - 0.1, 0), stroke_color=AMBER, stroke_width=5), 7)
            slide = arrow((before, y, 0), (after, y, 0), AMBER, 9)
            tag = pill("+10 %", AMBER, 32).move_to(((before + after) / 2 + 0.12, y + 0.45, 0))
            VGroup(drop, slide).set_z_index(8)
            self.sfx("tick")
            self.play(FadeIn(drop), FadeIn(slide, shift=0.3 * RIGHT), FadeIn(tag, scale=0.6), run_time=0.45)
            self.until("c'est dix pour cent", lead=0.2)
            frame = RoundedRectangle(width=5.8, height=0.42, corner_radius=0.12, fill_color=SURFACE, fill_opacity=1).set_stroke(MUTED, 3)
            frame.move_to((SAFE_X, gauge_y, 0)).set_z_index(3)
            part = RoundedRectangle(width=0.58, height=0.42, corner_radius=0.12, fill_color=EMERALD, fill_opacity=1, stroke_width=0)
            part.move_to(frame).align_to(frame, LEFT).set_z_index(4)
            speed = bold("lumière : 300 000 km/s", 28).next_to(frame, DOWN, buff=0.1).align_to(frame, RIGHT)
            value = tex(("v", AMBER), (r"\approx", TEXT), (r"10\,\%", AMBER), (r"\times", TEXT), (r"300\,000\ \text{km/s}", TEXT), font_size=52)
            self.sfx("tick")
            self.play(
                *self._equation(value), *self._out(note), FadeIn(frame), FadeIn(speed), *self._title("Dix fois moins vite"), run_time=0.6
            )
            self.play(FadeIn(part, shift=0.3 * RIGHT), run_time=0.45)
            self.keep_alive("trente mille", part, value[2], scale=1.1)
            self.until("trente mille", lead=0.2)
            result = tex(("v", AMBER), (r"\approx", TEXT), (r"30\,000\ \text{km/s}", EMERALD), font_size=60)
            self.sfx("chime_warm")
            self.play(*self._equation(result), *self._title("30 000 km/s", EMERALD, 50), run_time=0.5)
            self.play(self._burst(EQUATION_POS, EMERALD, 1.9), pulse(result[2], 1.08), pulse(part, 1.15), run_time=0.7)
            self.play(pulse(result, 1.04), run_time=0.8)
        self.measure = VGroup(here, there, self.names, drop, slide, tag, frame, part, speed)

    def _resume_cosmos(self, size: float, home: tuple[int, int] = (0, 0), center=(SAFE_X, -0.45)) -> Cosmos:
        """Le quadrillage que la partie précédente aurait laissé."""
        if not hasattr(self, "space"):
            self.space = Cosmos(center, size)
            self.space.home_x.set_value(home[0])
            self.space.home_y.set_value(home[1])
            self.add(self.space)
        return self.space

    OTHER = (1, -1)  # la galaxie depuis laquelle on recommence

    def beat_13_centre(self) -> None:
        gone = self._left("measure", "eq")
        space = self._resume_cosmos(1.15)
        space.level.set_value(0)
        rays = Rays(space, (0, 0))
        ring, name = halo(space.spot(0, 0), 0.44), pill("nous", AMBER, 30)
        name.add_updater(lambda m: m.move_to(space.spot(0, 0) + [0.32, 0.66, 0])).update()
        self.add(rays)
        with self.say(VOIX[13]):
            self.play(
                *self._out(*gone),
                space.level.animate(rate_func=LATE).set_value(1),
                FadeIn(ring, scale=0.5, rate_func=LATE),
                FadeIn(name, rate_func=LATE),
                *self._title("Tout s'éloigne", CORAL),
                run_time=0.5,
            )
            self.eq = None
            self.sfx("whoosh_soft")
            self.play(
                space.size.animate.set_value(1.5),
                rays.level.animate.set_value(1),
                run_time=self.rt_to("au centre", 0.7, high=0.8),
            )
            self.until("au centre", lead=0.3)
            self.play(*self._title("Au centre de l'Univers ?", AMBER), pulse(ring, 1.2), run_time=0.5)
            self.keep_alive("Non", ring, name, scale=1.12)
            self.until("Non", lead=0.1)
            self.sfx("thud")
            self.play(
                *self._title("Pas de centre", EMERALD),
                *self._out(ring),
                rays.level.animate.set_value(0),
                space.size.animate.set_value(1.15),
                run_time=0.5,
            )
            self.remove(rays)
            self.until("grandit partout", lead=0.35)
            self.sfx("whoosh_soft")
            self.play(space.ink.animate.set_value(1), space.grid_level.animate.set_value(0.95), run_time=0.4)
            self.play(space.size.animate(rate_func=linear).set_value(1.6), run_time=self.rt_to("Depuis", 0.75, low=0.7))
            self.until("Depuis une autre", lead=0.25)
            i, j = self.OTHER
            again = Rays(space, self.OTHER)
            ring = halo(space.spot(i, j), 0.44).add_updater(lambda m: m.move_to(space.spot(i, j)))
            self.add(again)
            self.play(FadeIn(ring, scale=1.8), *self._title("Depuis une autre galaxie", AMBER), run_time=0.4)
            self.play(
                space.home_x.animate.set_value(i),
                space.home_y.animate.set_value(j),
                space.size.animate.set_value(1.15),
                space.ink.animate.set_value(0),
                space.grid_level.animate.set_value(0.55),
                run_time=0.7,
            )
            self.until("la même chose", lead=0.35)
            self.sfx("whoosh_soft")
            self.play(space.size.animate.set_value(1.5), again.level.animate.set_value(1), run_time=0.8)
            ring.clear_updaters()
            self.play(pulse(ring, 1.15), run_time=0.6)
        name.clear_updaters()
        again.clear_updaters()
        self.around = VGroup(ring, again, name)

    def _row(self, size: float) -> list[Animation]:
        """Ne garde qu'une rangée bien visible : celle de la galaxie d'où l'on regarde, posée à gauche."""
        space, (i, j) = self.space, self.OTHER
        space.shown = {(i + k, j) for k in range(3)}
        return [
            space.focus.animate.set_value(1),
            space.cx.animate.set_value(-2.85),
            space.cy.animate.set_value(LANE),
            space.size.animate.set_value(size),
            space.top.animate.set_value(1.3),
        ]

    def beat_14_espace(self) -> None:
        space = self._resume_cosmos(1.5, self.OTHER)
        gone = self._left("around")
        i, j = self.OTHER
        light = self.light = LightWave(0, 1, LANE, 0.42, 0.34, 8)
        light.level.set_value(0)

        def stretch(_: Mobject, dt: float = 0) -> None:
            a, b = space.spot(i, j)[0] + 0.42, space.spot(i + 2, j)[0] - 0.42
            light.left.set_value(a)
            light.right.set_value(max(b, a + 0.1))
            light.length.set_value(max((b - a) / 4.4, 0.05))

        light.tint = lambda: light_color(np.interp(space.size.get_value(), (1.35, 2.5), (462, 665)))
        light.add_updater(stretch, index=0)
        with self.say(VOIX[14]):
            between = space.nodes[i + 1, j]
            self.eq = words(("chacune reste sur sa case", TEXT), size=40).set_z_index(10)
            self.play(
                *self._out(*gone),
                *self._row(1.35),
                between.level.animate.set_value(0),  # la lumière passera par là
                FadeIn(self.eq, rate_func=LATE),
                *self._title("Elles ne foncent pas"),
                run_time=0.8,
            )
            pins = VGroup(*(halo(space.spot(i + k, j), 0.42, TEXT) for k in (0, 2)))
            self.play(LaggedStart(*(FadeIn(p, scale=1.8) for p in pins), lag_ratio=0.25), run_time=0.6)
            self.add(light)
            self.until("c'est lui", lead=0.45)
            self.play(*self._out(pins), light.level.animate.set_value(1), run_time=0.4)
            self.sfx("swish")
            self.play(
                space.size.animate.set_value(1.85),
                space.ink.animate.set_value(1),
                space.grid_level.animate.set_value(0.95),
                *self._title("L'espace s'étire", AMBER),
                run_time=self.rt_to("et leur lumière", 0.95, low=0.6),
            )
            self.play(
                space.size.animate.set_value(2.5),
                *self._equation(words(("espace étiré", AMBER), ("→", TEXT), ("onde étirée", CORAL), size=40)),
                *self._title("La lumière aussi", CORAL),
                run_time=1.1,
            )

    def beat_15_deux_fois(self) -> None:
        space = self._resume_cosmos(2.5, self.OTHER, (-2.85, LANE))
        if space.top.get_value() > 2:
            self.play(*self._row(2.5), run_time=0.1)
        i, j = self.OTHER
        between = space.nodes[i + 1, j]
        small, big, x0 = 1.7, 2.45, -2.85
        rows = VGroup()
        for k, y in ((1, -1.45), (2, -2.15)):
            base = span(x0, x0 + k * small, y, TEXT, 9)
            more = VGroup(*(span(x0, x0 + 0.01, y, AMBER, 9) for _ in range(k)))
            rows.add(VGroup(base, more))

        def measure(_: Mobject) -> None:
            size = space.size.get_value()
            extra = max(size - small, 0.01)
            for k, y, row in zip((1, 2), (-1.45, -2.15), rows, strict=True):
                for n, piece in enumerate(row[1]):
                    a = x0 + k * small + n * extra
                    piece.become(span(a, a + extra, y, AMBER, 9))

        with self.say(VOIX[15]):
            light = getattr(self, "light", None)
            self.play(
                *([light.level.animate.set_value(0)] if light else []),
                space.size.animate.set_value(small),
                between.level.animate.set_value(1),
                *self._out(*self._left("eq")),
                space.ink.animate.set_value(0),
                space.grid_level.animate.set_value(0.55),
                *self._title("Deux fois plus loin"),
                run_time=0.7,
            )
            if light:
                self.remove(light)
            self.eq = None
            self.until("deux fois plus loin", lead=0.1)
            self.sfx("tick")
            self.sfx("tick", time_offset=0.3)
            self.play(LaggedStart(*(FadeIn(r[0], shift=0.3 * RIGHT) for r in rows), lag_ratio=0.5), run_time=0.7)
            self.until("deux fois plus d'espace", lead=0.15)
            parts = VGroup(*(r[1] for r in rows))
            parts.add_updater(measure)
            self.add(parts)
            self.sfx("whoosh_soft")
            self.play(
                space.size.animate.set_value(big),
                space.ink.animate.set_value(1),
                *self._equation(words(("distance × 2", TEXT), ("→", TEXT), ("ajout × 2", AMBER), size=44)),
                *self._title("Deux fois plus d'espace", AMBER),
                run_time=self.rt_to("elle s'éloigne", 0.8, low=0.7),
            )
            parts.clear_updaters()
            self.until("elle s'éloigne", lead=0.1)
            speeds = VGroup(
                *(
                    arrow(space.spot(i + k, j) + [-0.55 * k / 2, 0.62, 0], space.spot(i + k, j) + [0.55 * k / 2, 0.62, 0], EMERALD, 11)
                    for k in (1, 2)
                )
            ).set_z_index(8)
            law = tex(("v", EMERALD), ("=", TEXT), ("H_0", AMBER), (r"\times", TEXT), ("d", TEXT), font_size=60)
            self.sfx("swish")
            self.play(FadeIn(speeds[0], shift=0.2 * RIGHT), FadeIn(speeds[1], shift=0.4 * RIGHT), *self._equation(law), run_time=0.5)
            self.sfx("lock_click")
            self.play(*self._title("Loi de Hubble-Lemaître", EMERALD), run_time=0.45)
            self.play(pulse(speeds, 1.08), pulse(law, 1.06), run_time=0.8)
        self.bars = VGroup(rows, parts, speeds)

    def beat_16_image_finale(self) -> None:
        space = self._resume_cosmos(2.45, self.OTHER, (-2.85, LANE))
        gone = self._left("bars", "eq")
        middle, top = -1.1, 1.35
        back, age, full = ValueTracker(0.0), 13.8, 1.3
        dates = ["aujourd'hui", "il y a 1 milliard d'années", *(f"il y a {k} milliards d'années" for k in range(2, 14)), "il y a 13,8 milliards d'années"]
        counter = VGroup(*(fit_safe(bold(d, 38)).move_to(EQUATION_POS) for d in dates)).set_z_index(10)
        for k, date in enumerate(counter):
            date.set_opacity(float(k == 0))

        def rewind(_: Mobject) -> None:
            gone_by = back.get_value()
            shown = len(dates) - 1 if gone_by > 13.5 else int(round(gone_by))
            for k, date in enumerate(counter):
                date.set_opacity(float(k == shown))
            share = max(1 - gone_by / age, 0) ** (2 / 3)  # taille de l'Univers, comparée à aujourd'hui
            space.size.set_value(0.012 + full * share)
            space.grow.set_value(max(min(1, 1.5 * share), 0.02))

        seed = VGroup(*(Dot((SAFE_X, middle, 0), radius=r, color=c, fill_opacity=o) for r, c, o in ((0.5, AMBER, 0.14), (0.28, AMBER, 0.35), (0.13, TEXT, 1))))
        seed.set_z_index(9)
        with self.say(VOIX[16]):
            self.sfx("whoosh_soft")
            self.play(
                *self._out(*gone),
                space.cx.animate.set_value(SAFE_X),
                space.cy.animate.set_value(middle),
                space.size.animate.set_value(full),
                space.top.animate.set_value(top),
                space.ink.animate.set_value(0),
                space.focus.animate.set_value(0),
                space.home_x.animate.set_value(0),
                space.home_y.animate.set_value(0),
                *self._title("On remonte le temps"),
                FadeIn(counter[0], rate_func=LATE),
                run_time=0.8,
            )
            self.eq = None
            self.remove(counter[0])
            self.add(counter)
            counter.add_updater(rewind)
            self.play(back.animate(rate_func=SMOOTH).set_value(8), run_time=self.rt_to("Il y a", 0.95, low=0.6, high=1.6))
            self.until("Il y a presque", lead=0.1)
            self.sfx("whoosh_soft")
            self.play(
                back.animate(rate_func=linear).set_value(13.55), run_time=self.rt_to("milliards", 1.0, low=0.5, high=1.6)
            )
            self.until("tout ce qu'on voit", lead=0.3)
            self.play(
                back.animate(rate_func=linear).set_value(13.8),
                FadeIn(seed, scale=0.1, rate_func=LATE),
                run_time=self.rt_to("espace minuscule", 0.75, low=0.6, high=1.6),
            )
            counter.clear_updaters()
            self.keep_alive("espace minuscule", seed, scale=1.35)
            self.until("espace minuscule", lead=0.2)
            self.play(seed.animate.scale(0.55), *self._title("Un espace minuscule", AMBER), run_time=0.6)
            self.until("le Big Bang", lead=0.15)
            self.sfx("thud", gain=-8)
            where = np.array([SAFE_X, middle, 0])
            rings = Waves(lambda: where, 4.2, 0.28, 9.5, 6, colored=False)
            rings.wait = 0.0
            self.add(rings)
            self.play(
                *self._title("Le Big Bang", AMBER, 48),
                self._burst(where, AMBER, 1.6),
                seed.animate(rate_func=there_and_back).scale(4),
                *self._out(counter),
                space.top.animate.set_value(3.7),
                run_time=0.6,
            )
            self.until("début de l'expansion", lead=0.1)
            self.sfx("chime_warm")
            grow = {"rate_func": rate_functions.ease_out_quad}
            self.play(
                space.size.animate(**grow).set_value(1.7), space.grow.animate(**grow).set_value(1.15), *self._out(seed), run_time=1.2
            )
            self.play(space.size.animate(rate_func=linear).set_value(1.95), run_time=0.7)
