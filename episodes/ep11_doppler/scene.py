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
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    Mobject,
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
    Waves,
    arrow,
    bold,
    galaxy,
    halo,
    light_color,
    on_card,
    person,
    pill,
    road,
    words,
)

from core.short_scene import ShortScene
from core.theme import (
    AMBER,
    CORAL,
    CYAN,
    EARLY,
    EASE_OUT,
    EMERALD,
    EQUATION_POS,
    LATE,
    SAFE_X,
    SMOOTH,
    TEXT,
    TITLE_POS,
    Badge,
    fit_safe,
)

# Les vagues avancent image par image : une animation reprise du cache sauterait ces étapes.
config.disable_caching = True

VOIX = {
    1: "Une ambulance te dépasse, et d'un coup, tu entends sa sirène plus grave.",
    2: "C'est l'effet Doppler : le même son t'arrive plus aigu quand sa source s'approche, plus grave quand elle s'éloigne.",
    3: "Le son est une onde : la sirène envoie des vagues dans l'air, à un rythme régulier.",
    4: "Si elle s'approche, chaque vague part de plus près : vagues serrées, son aigu.",
    5: "Si elle s'éloigne, vagues espacées, son grave.",
    6: "La lumière aussi est une onde. Serrée, elle est bleue. Espacée, elle est rouge.",
    7: "Donc si une galaxie s'éloigne, sa lumière se décale vers le rouge : c'est un décalage spectral.",
    8: "Et c'est ce qu'on voit pour presque toutes les galaxies : elles s'éloignent de nous.",
    9: "On est au centre de l'Univers, alors ? Non : l'espace grandit partout entre les galaxies. C'est l'expansion de l'Univers.",
    10: "Et en grandissant, l'espace étire leur lumière : c'est de là que vient le rouge.",
    11: "En remontant le temps, tout se rapproche.",
    12: "Il y a presque quatorze milliards d'années, tout ce qu'on voit tenait dans un espace minuscule : c'est le Big Bang.",
}

ACTES = {
    "1": ("beat_01_hook", "beat_02_definition"),
    "2": ("beat_03_onde", "beat_04_serrees", "beat_05_espacees"),
    "3": ("beat_06_lumiere", "beat_07_spectral"),
    "4": ("beat_08_galaxies", "beat_09_expansion", "beat_10_rouge"),
    "5": ("beat_11_rembobiner", "beat_12_image_finale"),
}

ROAD = -1.35  # hauteur de la route
SIREN_PASS = 1.1  # l'ambulance passe devant l'auditeur à cet instant de `sirene_doppler.wav`
BETA = 0.45  # vitesse de la source dessinée, en part de celle des vagues (exagérée pour se voir)
PACE = 0.45  # vitesse de la source pendant l'explication
LANE = -0.3  # hauteur de la galaxie et de sa lumière
SPACE = np.array([SAFE_X, -0.45, 0])  # « nous », au milieu du quadrillage
# D'un tableau à l'autre, les sorties et les entrées se recouvrent : l'écran n'est jamais vide.
LEAVE = rate_functions.squish_rate_func(SMOOTH, 0, 0.65)
ARRIVE = rate_functions.squish_rate_func(SMOOTH, 0.2, 0.9)


def pulse(mob: Mobject, scale: float = 1.12, **kwargs) -> Animation:
    return mob.animate(rate_func=there_and_back, **kwargs).scale(scale)


class Ep11Doppler(ShortScene):
    SHOW_SAFE_ZONE = True

    def construct(self) -> None:
        self.add_ambience()
        self.faded: list[Mobject] = []
        for acte in os.getenv("ACTES", "12345"):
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
        self.faded = [m for m in mobs if isinstance(m, Waves) and self._pieces(m)]
        kwargs = {"rate_func": EARLY, **kwargs}
        others = [m for m in mobs if not isinstance(m, Waves)]
        return [
            *(m.level.animate(rate_func=kwargs["rate_func"]).set_value(0) for m in self.faded),
            *(FadeOut(piece, **kwargs) for piece in self._pieces(*others)),
        ]

    def _air(self, seconds: float = 0.9) -> None:
        """Une respiration sans voix. L'image continue de bouger : vagues, ambulance ou galaxies."""
        self.wait(seconds)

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

    def _left(self, *names: str) -> list[Mobject]:
        """Les objets laissés par le beat précédent, s'il a été joué."""
        return [getattr(self, name) for name in names if getattr(self, name, None) is not None]

    def _card(self, *parts: tuple[str, str]) -> list[Animation]:
        return self._swap("eq", on_card(words(*parts, size=50)))

    # ========================= ACTE 1 : l'accroche =========================

    def _pass_by(self, cue: str, speed: float) -> None:
        """Place l'ambulance pour qu'elle passe devant toi quand la voix dit `cue`, avec le vrai son."""
        delay = self.time_to(cue)
        self.amb.velocity = speed
        self.amb.park(self.me.get_x() - speed * delay, ROAD)
        self.waves.last = self.amb.siren
        self.sfx("sirene_doppler", time_offset=max(delay - SIREN_PASS, 0), gain=-13)

    def beat_01_hook(self) -> None:
        speed = 1.8
        self.ground, self.me, self.amb = road(ROAD), person(1.55).move_to((SAFE_X, -2.45, 0)), Ambulance(2.2)
        self.waves = Waves(lambda: self.amb.siren, speed / BETA, 0.21, 3.6, 5)
        self.title = Badge("Écoute la sirène", TEXT, 40).set_z_index(20).move_to(TITLE_POS)
        with self.say(VOIX[1]):
            self._pass_by("d'un coup", speed)
            self.waves.prefill([speed, 0, 0])
            self.add(self.ground, self.waves, self.me, self.amb, self.title)
            self.until("d'un coup", lead=0.05)
            self.play(pulse(self.me, 1.12), run_time=0.5)
            self.until("plus grave", lead=0.15)
            self.play(*self._title("Plus grave", CORAL), pulse(self.me, 1.06), run_time=0.5)
        self._air(0.5)

    def beat_02_definition(self) -> None:
        speed, old = 1.25, self.waves  # plus lente : on la voit venir pendant toute la définition
        with self.say(VOIX[2]):
            self.waves = Waves(lambda: self.amb.siren, speed / BETA, 0.3, 3.6, 5)
            self._pass_by("plus grave", speed)
            self.add(self.waves)
            old.where, old.sending = lambda: self.me.get_center(), False
            self.sfx("pop")
            self.play(*self._title("Effet Doppler", AMBER, 47), old.level.animate.set_value(0), run_time=0.45)
            self.remove(old)
            self.play(pulse(self.title, 1.04), run_time=0.5)
            self.until("plus aigu", lead=0.2)
            self.sfx("pop")
            self.play(*self._card(("plus aigu", CYAN)), run_time=0.45)
            source = self.source = pill("source", AMBER, 32)
            source.add_updater(
                lambda m: m.move_to((np.clip(self.amb.siren[0], -2.4, 1.6), self.amb.siren[1] + 0.62, 0))
            )
            self.until("sa source", lead=0.2)
            source.update()
            self.play(FadeIn(source, scale=0.6), run_time=0.4)
            self.until("plus grave", lead=0.1)
            self.sfx("pop")
            self.play(*self._card(("plus grave", CORAL)), run_time=0.45)
            self.play(*self._out(source), pulse(self.me, 1.1), run_time=0.5)
        self._air(0.9)

    # ========================= ACTE 2 : l'idée, avec la même ambulance =========================

    def beat_03_onde(self) -> None:
        gone = self._left("waves", "eq")
        if not gone:
            self.ground, self.me = road(ROAD), person(1.55).move_to((SAFE_X, -2.45, 0))
            self.add(self.ground, self.me)
        self.remove(*self._left("amb"))
        amb = self.amb = Ambulance(2.2).park(-5.4, ROAD)
        self.add(amb)
        waves = Waves(
            lambda: amb.siren, PACE / BETA, 0.55, 5.2, on_emit=lambda: self.sfx("tick", gain=-19), marks=ROAD
        )
        with self.say(VOIX[3]):
            self.play(
                *self._out(*gone),
                amb.animate(rate_func=EASE_OUT).shift(2.8 * RIGHT),
                self.me.animate.move_to((2.1, ROAD + 0.8, 0)),
                *self._title("Le son est une onde"),
                run_time=0.9,
            )
            self.eq, self.waves = None, waves
            self.until("la sirène envoie", lead=0.1)
            waves.wait, waves.last = 0.0, amb.siren
            self.add(waves)
            self.play(pulse(amb, 1.06), run_time=0.5)
        self._air(0.9)

    def beat_04_serrees(self) -> None:
        with self.say(VOIX[4]):
            self.amb.velocity = PACE
            self.play(*self._title("Elle s'approche", AMBER), run_time=0.5)
            self.until("vagues serrées", lead=0.25)
            self.sfx("pop")
            self.play(*self._card(("serrées", CYAN), ("→", TEXT), ("aigu", CYAN)), run_time=0.45)
            self.until("son aigu", lead=0.1)
            self.play(pulse(self.me, 1.1), pulse(self.eq, 1.06), run_time=0.5)
        self._air(0.9)

    def beat_05_espacees(self) -> None:
        amb = self.amb
        with self.say(VOIX[5]):
            amb.velocity = 0
            self.sfx("swish")
            self.play(
                amb.animate.flip(UP, about_point=amb.siren),
                *self._out(self.eq),
                *self._title("Elle s'éloigne", AMBER),
                run_time=0.45,
            )
            self.eq = None
            amb.velocity = -PACE
            self.until("vagues espacées", lead=0.1)
            self.sfx("pop")
            self.play(*self._card(("espacées", CORAL), ("→", TEXT), ("grave", CORAL)), run_time=0.45)
            self.until("son grave", lead=0.1)
            self.play(pulse(self.me, 1.1), pulse(self.eq, 1.06), run_time=0.5)
        self._air(1.5)

    # ========================= ACTE 3 : la lumière =========================

    def beat_06_lumiere(self) -> None:
        gone = self._left("waves", "eq", "me", "amb", "ground")
        star = self.star = galaxy(1.0, seed=3).move_to((-2.3, LANE, 0))
        star.velocity = 0.0
        star.add_updater(lambda m, dt: m.shift(m.velocity * dt * RIGHT).rotate(0.35 * dt, about_point=m[-1].get_center()))
        light = self.light = LightWave(-1.3, 3.1, LANE, 0.7, 0.6)
        light.tint = lambda: light_color(np.interp(light.length.get_value(), (0.42, 1.05), (462, 665)))
        light.level.set_value(0)
        self.add(light)
        with self.say(VOIX[6]):
            self.sfx("whoosh_soft")
            self.play(
                *self._out(*gone, rate_func=LEAVE),
                FadeIn(star, scale=0.5, rate_func=ARRIVE),  # elle prend la place de l'ambulance
                light.level.animate(rate_func=ARRIVE).set_value(1),
                *self._title("La lumière aussi"),
                run_time=0.8,
            )
            self.eq = None
            for cue, name, result, color, length in (
                ("Serrée", "serrée", "bleue", CYAN, 0.42),
                ("Espacée", "espacée", "rouge", CORAL, 1.05),
            ):
                self.until(cue, lead=0.3)
                self.sfx("swish")
                self.play(
                    light.length.animate.set_value(length),
                    *self._card((name, color), ("→", TEXT), (result, color)),
                    run_time=0.8,
                )
        self._air(1.0)

    def beat_07_spectral(self) -> None:
        star, light = self.star, self.light
        me = self.me = person(1.45).move_to((2.1, LANE - 0.1, 0))
        push = self.push = arrow([0.55, 0, 0], [-0.55, 0, 0], AMBER, 10).set_z_index(8)
        push.add_updater(lambda m: m.move_to(star[-1].get_center() + 1.3 * DOWN))
        with self.say(VOIX[7]):
            self.play(
                light.level.animate(rate_func=LEAVE).set_value(0),
                star.animate.shift((0.2 - star[-1].get_center()[0]) * RIGHT),
                FadeIn(me, shift=0.4 * LEFT, rate_func=ARRIVE),
                *self._out(self.eq),
                *self._title("Elle s'éloigne", AMBER),
                run_time=0.6,
            )
            self.eq = None
            self.remove(light)
            star.velocity = -PACE
            rings = self.rings = Waves(lambda: star[-1].get_center(), PACE / BETA, 0.55, 4.6)
            rings.wait = 0.0
            self.add(rings)
            push.update()
            self.play(FadeIn(push, shift=0.4 * LEFT), run_time=0.45)
            self.until("vers le rouge", lead=0.25)
            self.sfx("swish")
            self.play(*self._card(("vers le rouge", CORAL)), run_time=0.5)
            self.until("un décalage spectral", lead=0.3)
            self.sfx("pop")
            self.play(*self._title("Décalage spectral", EMERALD, 50), run_time=0.45)
            self.play(pulse(self.title, 1.05), pulse(me, 1.08), run_time=0.6)
        self._air(1.0)

    # ========================= ACTE 4 : les galaxies, puis l'expansion =========================

    def _resume_cosmos(self, size: float) -> Cosmos:
        """Le quadrillage que le beat précédent aurait laissé."""
        if not hasattr(self, "space"):
            self.space = Cosmos(SPACE, size, radius=0.36)
            self.add(self.space)
        return self.space

    def beat_08_galaxies(self) -> None:
        if hasattr(self, "rings"):
            self.rings.sending = False  # sinon une vague part de la galaxie pendant qu'elle sort
        gone = self._left("rings", "me", "push", "eq", "star")
        space = self._resume_cosmos(1.35)
        space.level.set_value(0)
        rays = self.rays = Rays(space, (0, 0))
        ring, name = halo(SPACE, 0.5), pill("nous", AMBER, 34).move_to(SPACE + 0.78 * UP)
        self.add(rays)
        with self.say(VOIX[8]):
            self.sfx("whoosh_soft")
            self.play(
                *self._out(*gone, rate_func=LEAVE, scale=0.5),
                space.level.animate(rate_func=ARRIVE).set_value(1),
                FadeIn(ring, scale=0.5, rate_func=ARRIVE),
                FadeIn(name, rate_func=ARRIVE),
                *self._title("Presque toutes les galaxies"),
                run_time=0.8,
            )
            self.eq = None
            self.until("elles s'éloignent", lead=0.3)
            self.sfx("whoosh_soft")
            self.play(
                space.size.animate(rate_func=EASE_OUT).set_value(1.75),
                rays.level.animate.set_value(1),
                *self._title("Elles s'éloignent", CORAL),
                run_time=1.2,
            )
            self.play(space.size.animate(rate_func=linear).set_value(1.85), run_time=1.2)
        self.ring, self.name_ = ring, name

    def beat_09_expansion(self) -> None:
        space, ring, name = self._resume_cosmos(1.85), self.ring, self.name_
        with self.say(VOIX[9]):
            self.play(*self._title("Au centre de l'Univers ?", AMBER), pulse(ring, 1.2), run_time=0.5)
            self.keep_alive("Non", ring, name, scale=1.12)
            self.until("Non", lead=0.1)
            self.sfx("thud")
            self.play(
                *self._title("Non", CORAL, 47),
                *self._out(ring, name),
                self.rays.level.animate.set_value(0),
                space.size.animate.set_value(1.35),
                run_time=0.6,
            )
            self.remove(self.rays)
            self.until("grandit partout", lead=0.3)
            self.sfx("whoosh_soft")
            self.play(
                space.ink.animate.set_value(1),
                space.grid_level.animate.set_value(1),
                *self._title("L'espace grandit", AMBER),
                run_time=0.5,
            )
            self.play(
                space.size.animate(rate_func=linear).set_value(1.85),
                run_time=self.rt_to("C'est l'expansion", 0.95, low=0.7, high=2.0),
            )
            self.until("l'expansion", lead=0.25)
            self.sfx("pop")
            self.play(
                *self._title("L'expansion de l'Univers", EMERALD),
                space.size.animate(rate_func=linear).set_value(1.98),
                run_time=0.5,
            )
            self.play(space.size.animate(rate_func=linear).set_value(2.5), run_time=2.0)
        self._air(0.3)

    def beat_10_rouge(self) -> None:
        space = self._resume_cosmos(2.5)
        between = space.nodes[1, 0]
        light = self.light = LightWave(0, 1, LANE, 0.42, 0.42, 9)
        light.level.set_value(0)

        def stretch(_: Mobject, dt: float = 0) -> None:
            a, b = space.spot(0, 0)[0] + 0.62, space.spot(2, 0)[0] - 0.62
            light.left.set_value(a)
            light.right.set_value(max(b, a + 0.1))
            light.length.set_value(max((b - a) / 3.4, 0.05))

        light.tint = lambda: light_color(np.interp(space.size.get_value(), (1.35, 2.5), (462, 665)))
        light.add_updater(stretch, index=0)
        space.shown = {(0, 0), (1, 0), (2, 0)}
        with self.say(VOIX[10]):
            self.play(
                space.focus.animate.set_value(1),
                space.cx.animate.set_value(-2.8),
                space.cy.animate.set_value(LANE),
                space.size.animate.set_value(1.35),
                space.grow.animate.set_value(1.45),
                space.top.animate.set_value(1.3),
                between.level.animate.set_value(0),  # la lumière passe par là
                *self._title("L'espace étire la lumière", AMBER),
                run_time=0.7,
            )
            self.add(light)
            self.play(light.level.animate.set_value(1), run_time=0.4)
            self.sfx("swish")
            self.play(
                space.size.animate.set_value(2.5), run_time=self.rt_to("c'est de là", 1.0, low=0.8, high=2.0)
            )
            self.until("vient le rouge", lead=0.3)
            self.sfx("pop")
            self.play(*self._card(("étirée", AMBER), ("→", TEXT), ("rouge", CORAL)), run_time=0.5)
            self.play(pulse(self.eq, 1.05), run_time=0.7)
        self._air(0.7)

    def beat_11_rembobiner(self) -> None:
        space = self._resume_cosmos(2.5)
        gone, light = self._left("eq"), getattr(self, "light", None)
        self.back, self.age, full = ValueTracker(0.0), 13.8, 1.45
        dates = ["aujourd'hui", "il y a 1 milliard d'années", *(f"il y a {k} milliards d'années" for k in range(2, 14))]
        dates.append("il y a 13,8 milliards d'années")
        counter = self.counter = VGroup(*(fit_safe(bold(d, 38)).move_to(EQUATION_POS) for d in dates)).set_z_index(10)
        for k, date in enumerate(counter):
            date.set_opacity(float(k == 0))

        def rewind(_: Mobject) -> None:
            gone_by = self.back.get_value()
            now = len(dates) - 1 if gone_by > 13.5 else int(round(gone_by))
            for k, date in enumerate(counter):
                date.set_opacity(float(k == now))
            share = max(1 - gone_by / self.age, 0) ** (2 / 3)  # taille de l'Univers, comparée à aujourd'hui
            space.size.set_value(0.012 + full * share)
            space.grow.set_value(max(min(1, 1.5 * share), 0.02))

        with self.say(VOIX[11]):
            self.sfx("whoosh_soft")
            self.play(
                *self._out(*gone),
                *([light.level.animate(rate_func=EARLY).set_value(0)] if light else []),
                space.focus.animate.set_value(0),
                space.cx.animate.set_value(SAFE_X),
                space.cy.animate.set_value(-1.1),
                space.size.animate.set_value(full),
                space.grow.animate.set_value(1),
                space.top.animate.set_value(1.35),
                space.ink.animate.set_value(0),
                space.grid_level.animate.set_value(0.55),
                space.nodes[1, 0].level.animate.set_value(1),
                *self._title("On remonte le temps"),
                FadeIn(counter[0], rate_func=LATE),
                run_time=0.8,
            )
            self.eq = None
            self.remove(counter[0], *([light] if light else []))
            self.add(counter)
            counter.add_updater(rewind)
            self.play(self.back.animate(rate_func=SMOOTH).set_value(7), run_time=2.4)
        self._air(0.3)

    def beat_12_image_finale(self) -> None:
        space, counter, back = self.space, self.counter, self.back
        where = np.array([SAFE_X, -1.1, 0])
        seed = VGroup(
            *(Dot(where, radius=r, color=c, fill_opacity=o) for r, c, o in ((0.5, AMBER, 0.14), (0.28, AMBER, 0.35), (0.13, TEXT, 1)))
        ).set_z_index(9)
        with self.say(VOIX[12]):
            self.sfx("whoosh_soft")
            self.play(
                back.animate(rate_func=linear).set_value(13.55),
                run_time=self.rt_to("milliards", 1.0, low=0.6, high=2.0),
            )
            self.until("tout ce qu'on voit", lead=0.3)
            self.play(
                back.animate(rate_func=linear).set_value(13.8),
                FadeIn(seed, scale=0.1, rate_func=LATE),
                run_time=self.rt_to("espace minuscule", 0.8, low=0.6, high=2.0),
            )
            counter.clear_updaters()
            self.until("espace minuscule", lead=0.2)
            self.play(seed.animate.scale(0.55), *self._title("Un espace minuscule", AMBER), run_time=0.6)
            self.until("le Big Bang", lead=0.15)
            self.sfx("thud", gain=-8)
            rings = Waves(lambda: where, 3.2, 0.42, 9.5, 6, colored=False)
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
            # L'expansion repart, sans voix : les mêmes vagues qu'à la première image.
            self.sfx("chime_warm")
            grow = {"rate_func": rate_functions.ease_out_quad}
            self.play(
                space.size.animate(**grow).set_value(1.6),
                space.grow.animate(**grow).set_value(1.1),
                *self._out(seed),
                run_time=1.6,
            )
            self.play(space.size.animate(rate_func=linear).set_value(2.0), run_time=1.6)
