"""Épisode 6 : c'est quoi, la matière noire ? Le script de référence est dans `script.md`.

Pendant la mise au point, `ACTES=3 manim ...` ne rend que la partie 3 (voir `ACTES`).
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from galaxie import (
    Galaxy,
    Orbit,
    Stream,
    arrow,
    bold,
    cat,
    chain,
    cloud,
    curl,
    dark_fill,
    detector,
    earth,
    flight,
    fly,
    fog,
    grain,
    pill,
    star,
    sun,
    symbol,
    tex,
    tile,
    walk,
)
from manim import (
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    TAU,
    UP,
    Animation,
    Circle,
    Create,
    DashedVMobject,
    Dot,
    FadeIn,
    FadeOut,
    Flash,
    Group,
    LaggedStart,
    Line,
    Mobject,
    ReplacementTransform,
    UpdateFromAlphaFunc,
    ValueTracker,
    VGroup,
    VMobject,
    linear,
    rate_functions,
    there_and_back,
)

from core.short_scene import ShortScene
from core.theme import (
    AMBER,
    CORAL,
    CYAN,
    EARLY,
    EASE_OUT,
    EMERALD,
    LATE,
    MUTED,
    SAFE_X,
    SMOOTH,
    TEXT,
    Badge,
    check_mark,
)

VOIX = {
    1: "En ce moment même, une matière invisible traverse sans doute ton corps : la matière noire.",
    2: "Dans l'Univers, il y en aurait cinq fois plus{plusse} que de matière ordinaire : celle des étoiles et de ton corps.",
    3: "Elle n'est pas vraiment noire : elle est transparente. Mais comme toute matière, elle a une masse, et sa gravité attire ce qui l'entoure.",
    4: "C'est ce qui la trahit. Dans les années soixante-dix, l'astronome Vera{véra} Rubin{roubine} mesure la rotation des galaxies : au bord, les étoiles vont trop vite.",
    5: "Trop vite, ça veut dire quoi ? La gravité attire chaque étoile vers le centre de sa galaxie. Trop lente, elle tombe. Trop rapide, elle s'échappe. Il lui faut la bonne vitesse.",
    6: "Plus il y a de masse à l'intérieur de l'orbite, plus ça attire, et plus il faut aller vite. Et à masse égale, plus on est loin, moins ça attire, et moins il faut aller vite.",
    7: "En formule : la vitesse au carré égale une constante, G{gé}, fois cette masse, divisée par la distance au centre.",
    8: "Appliquons-la à une galaxie : on compte toute sa matière visible, ses étoiles et son gaz, et on obtient la vitesse attendue.",
    9: "Sauf que loin du centre, on mesure souvent une vitesse deux fois plus grande. Les étoiles devraient s'échapper, mais une masse invisible les retient.",
    10: "Deux fois plus vite, à la même distance : au carré, ça fait quatre. Il faut donc quatre fois la masse visible. Ici, les trois quarts sont invisibles : c'est la matière noire.",
    11: "Presque chaque galaxie baigne dans un immense halo de matière noire. La nôtre aussi, et nous avec : voilà pourquoi il en passe à travers toi.",
    12: "De quoi est faite la matière noire ? On ne sait pas encore. Peut-être de particules inconnues, qui traversent presque tout sans rien toucher.",
    13: "Pourtant, sans sa gravité, les galaxies n'auraient sans doute pas eu le temps de se former. Pas de Soleil, pas de Terre, et pas de toi.",
}

ACTES = {
    "1": ("beat_01_hook", "beat_02_cinq_fois"),
    "2": ("beat_03_transparente", "beat_04_rubin"),
    "3": ("beat_05_bonne_vitesse", "beat_06_masse_distance"),
    "4": ("beat_07_formule", "beat_08_attendue"),
    "5": ("beat_09_mesuree", "beat_10_calcul"),
    "6": ("beat_11_halo", "beat_12_nature"),
    "7": ("beat_13_image_finale",),
}

CENTER = np.array([SAFE_X, -1.0, 0])  # la galaxie, sous l'étage de l'équation
OPEN = np.array([SAFE_X, 0.35, 0])  # la galaxie, quand il n'y a pas d'équation
FAR = 1.75  # rayon de l'orbite, au bord de la galaxie
START = 60 * DEGREES
FALL = rate_functions.ease_in_quad


def pulse(mob: Mobject, scale: float = 1.12, **kwargs) -> Animation:
    return mob.animate(rate_func=there_and_back, **kwargs).scale(scale)


def spin_to(orbit: Orbit, turn: float) -> float:
    """L'angle le plus proche, en avançant, où l'étoile passe par `turn`."""
    now = orbit.turn.get_value()
    return now + (turn - now) % TAU


class Ep06MatiereNoire(ShortScene):
    SHOW_SAFE_ZONE = False

    def construct(self) -> None:
        self.add_ambience()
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
        return [FadeOut(piece, **{"rate_func": EARLY, **kwargs}) for piece in self._pieces(*mobs)]

    def _whole(self, mob: Mobject) -> Mobject:
        """Remet dans la scène un groupe dont les morceaux ont été animés séparément."""
        self.remove(*mob.get_family())
        self.add(mob)
        return mob

    def _title(self, text: str, color: str = CYAN, size: float = 40) -> list[Animation]:
        return self.swap_title(Badge(text, color, size).set_z_index(20))

    def _burst(self, where, color: str = EMERALD, radius: float = 0.6) -> Flash:
        return Flash(where, color=color, flash_radius=radius, line_length=0.28, num_lines=14, line_stroke_width=6)

    def _sky(self, seed: int = 7, count: int = 60, low: float = -4.5, high: float = 3.8) -> VGroup:
        """Champ d'étoiles lointaines, immobile : en dérivant, elles passeraient derrière les formules."""
        rng = np.random.default_rng(seed)
        dots = VGroup()
        while len(dots) < count:
            x, y = rng.uniform(-4, 4.4), rng.uniform(low, high)
            if 1.05 < y and -3.6 < x < 3.4:  # pas d'étoile derrière les formules
                continue
            if y < -1.6 and -3.4 < x < -2.2:  # ni à côté de « v » et « 2v »
                continue
            dots.add(Dot((x, y, 0), radius=rng.uniform(0.016, 0.042), color=TEXT, fill_opacity=rng.uniform(0.4, 0.9)))
        return dots.set_z_index(-5)

    # ========================= ACTE 1 : l'accroche =========================

    def beat_01_hook(self) -> None:
        flow = self.flow = Stream()
        me = self.me = walk(cat(7.2).move_to((SAFE_X, -0.25, 0)))
        self.title = Badge("En ce moment même", TEXT, 40).set_z_index(20).move_to((SAFE_X, 4.5, 0))
        self.add(self.title, me, flow)
        with self.say(VOIX[1]):
            self.sfx("whoosh_soft")
            self.play(flow.pace.animate(rate_func=there_and_back).set_value(2.4), run_time=1.0)
            self.until("traverse", lead=0.1)
            self.sfx("whoosh_soft")
            self.play(me.animate(rate_func=there_and_back).set_opacity(0.6), run_time=1.2)
            self.until("la matière noire", lead=0.2)
            self.sfx("pop")
            self.play(*self._title("La matière noire", AMBER, 60), run_time=0.5)
            self.play(pulse(self.title, 1.08), run_time=0.7)

    # ========================= ACTE 2 : ce que c'est =========================

    def beat_02_cinq_fois(self) -> None:
        low, left, right, side = -2.7, -2.0, 1.2, 1.12
        me, flow = self.me, self.flow
        mine = tile(CYAN, "", side).move_to((left, low, 0)).set_z_index(5)
        tower = VGroup(*(tile(AMBER, "", side) for _ in range(5))).arrange(UP, buff=0.08).set_z_index(5)
        tower.move_to((right, low - side / 2 + tower.height / 2, 0))
        me.clear_updaters()
        with self.say(VOIX[2]):
            self.sfx("swish")
            self.play(
                me.animate.scale_to_fit_height(3.0).move_to((left, low + side / 2 + 1.48, 0)),
                FadeOut(flow, rate_func=EARLY),
                FadeIn(mine, shift=0.8 * UP, rate_func=LATE),
                *self._title("Cinq fois plus", AMBER),
                run_time=0.8,
            )
            walk(me)
            self.until("cinq fois", lead=0.55)
            for k in range(5):
                self.sfx("tick", time_offset=0.18 + 0.18 * k, gain=-16)
            self.play(
                LaggedStart(*(FadeIn(block, shift=0.9 * DOWN, rate_func=FALL) for block in tower), lag_ratio=0.6),
                run_time=1.05,
            )
            dark = bold("matière noire", 32, AMBER).move_to((right, tower.get_top()[1] + 0.36, 0))
            self.until("matière ordinaire", lead=0.25)
            usual = VGroup(bold("matière", 32, CYAN), bold("ordinaire", 32, CYAN)).arrange(DOWN, buff=0.12)
            usual.move_to((left, 1.85, 0))
            self.play(FadeIn(dark, shift=0.2 * UP), FadeIn(usual, shift=0.2 * UP), pulse(mine, 1.15), run_time=0.45)
            self.until("celle des étoiles", lead=0.05)
            twin = sun(0.24).move_to((-0.35, 0.9, 0)).set_z_index(5)
            self.sfx("pop")
            self.play(FadeIn(twin, scale=0.3), run_time=0.45)
            self.until("et de ton corps", lead=0.05)
            me.clear_updaters()
            self.play(pulse(me, 1.12), run_time=0.6)
            walk(me)
            self.play(pulse(tower, 1.03), twin.animate.rotate(0.6), run_time=0.7)
        self.tower, self.others = tower, Group(me, mine, twin, usual, dark)

    def beat_03_transparente(self) -> None:
        where = np.array([SAFE_X, 0.2, 0])
        sky = self.sky = self._sky()
        behind = Galaxy(2.5, where, spin=0.3)
        shape = dark_fill(cloud(4.1, where)).set_z_index(4)
        edge = DashedVMobject(cloud(4.1, where), 60).set_stroke(AMBER, 6).set_z_index(5)
        mist = fog(2.0, where).stretch(0.82, 1)
        tower, others = getattr(self, "tower", VGroup()), getattr(self, "others", Group())
        with self.say(VOIX[3]):
            self.sfx("pop")
            self.play(
                *self._out(others, tower),
                FadeIn(sky),
                FadeIn(behind, scale=0.6, rate_func=LATE),
                *self._title("Noire ?", TEXT),
                run_time=0.6,
            )
            self.sfx("swish")
            self.play(FadeIn(shape, shift=2.5 * LEFT, rate_func=EASE_OUT), run_time=0.6)
            self.keep_alive("elle est transparente", shape, scale=1.04)
            self.until("elle est transparente", lead=0.2)
            self.sfx("whoosh_soft")
            self.play(
                shape.animate.set_fill(opacity=0).set_stroke(opacity=0),
                FadeIn(edge),
                *self._title("Transparente", TEXT),
                run_time=0.7,
            )
            self.remove(shape)
            self.play(pulse(edge, 1.05), run_time=0.8)
            self.until("Mais comme", lead=0.15)
            weight = pill("une masse", AMBER, 44).move_to(where)
            self.play(*self._out(behind, rate_func=SMOOTH), FadeIn(mist), pulse(edge, 1.04), run_time=0.6)
            self.until("elle a une masse", lead=0.15)
            self.sfx("pop")
            self.play(FadeIn(weight, scale=0.5), *self._title("Elle attire", AMBER), run_time=0.5)
            self.keep_alive("et sa gravité", weight, edge, scale=1.05)
            self.until("et sa gravité", lead=0.1)
            self.sfx("whoosh_soft")
            ways = [np.array([np.cos(t), np.sin(t), 0]) for t in np.linspace(0.25, 0.25 + TAU, 9)[:-1]]
            falling = VGroup(*(star(0.12).move_to(where + w * [3.0, 3.1, 0]) for w in ways))
            pulls = VGroup(*(arrow(where + w * [2.75, 2.8, 0], -w, 0.75, TEXT, 7) for w in ways)).set_z_index(6)
            self.play(FadeIn(falling), FadeIn(pulls), run_time=0.4)
            self.play(
                *(s.animate.move_to(where + w * [2.15, 1.75, 0]) for s, w in zip(falling, ways, strict=True)),
                *(a.animate.shift(-0.75 * w).set_opacity(0) for a, w in zip(pulls, ways, strict=True)),
                run_time=1.1,
                rate_func=FALL,
            )
            self.remove(pulls)
            self.play(pulse(edge, 1.06), pulse(weight, 1.1), run_time=0.6)
        self.leftovers = Group(edge, mist, weight, falling)

    def beat_04_rubin(self) -> None:
        gone = getattr(self, "leftovers", Group())
        if not hasattr(self, "sky"):
            self.sky = self._sky()
            self.add(self.sky)
        galaxy = self.galaxy = Galaxy(2.35, OPEN - [0, 0.35, 0], spin=0.34)
        middle = galaxy.picture.get_center()
        with self.say(VOIX[4]):
            self.sfx("whoosh_soft")
            self.play(*self._out(gone, scale=0.6), FadeIn(galaxy, scale=0.4), *self._title("Un indice", AMBER), run_time=0.8)
            self.until("Dans les années", lead=0.1)
            name = VGroup(bold("Vera Rubin", 46), bold("astronome, années 1970", 30, MUTED)).arrange(DOWN, buff=0.16)
            name.move_to((SAFE_X, 3.25, 0)).set_z_index(9)
            self.play(FadeIn(name, shift=0.2 * UP), *self._title("La rotation des galaxies"), run_time=0.6)
            self.until("mesure la rotation", lead=0.1)
            turns = VGroup(*(curl(middle, 2.62, t, 1.0, TEXT) for t in (0.45, 0.45 + TAU / 2))).set_z_index(5)
            self.sfx("swish")
            self.play(FadeIn(turns), run_time=0.4)
            self.play(turns.animate.rotate(1.1, about_point=middle), run_time=self.rt_to("au bord", 0.8, low=0.6))
            self.until("au bord", lead=0.2)
            angles = np.linspace(0.2, 0.2 + TAU, 8)[:-1]
            grow, turn = ValueTracker(0.55), ValueTracker(0.0)
            rim = VGroup(*(VGroup(arrow(middle, RIGHT, 0.5, EMERALD, 8), star(0.12)) for _ in angles))

            def redraw(mob: VGroup, dt: float = 0) -> None:
                turn.increment_value(dt * 0.55 * grow.get_value())
                for part, t in zip(mob, angles + turn.get_value(), strict=True):
                    out = np.array([np.cos(t), np.sin(t), 0])
                    way = np.array([-out[1], out[0], 0])
                    where = middle + 2.2 * out
                    part[0].become(arrow(where + 0.15 * way, way, grow.get_value(), EMERALD, 8))
                    part[1].move_to(where)

            redraw(rim)
            rim.set_z_index(7)
            self.play(FadeOut(turns), FadeIn(rim), run_time=0.5)
            rim.add_updater(redraw)
            self.until("trop vite", lead=0.15)
            self.sfx("tick")
            self.play(grow.animate.set_value(1.25), *self._title("Trop vite !", CORAL), run_time=0.7, rate_func=EASE_OUT)
            self.wait(0.25)
        rim.clear_updaters()  # sinon les flèches se redessinent pendant leur sortie
        self.leftovers = Group(name, rim)

    # ========================= ACTE 3 : la règle générale =========================

    def _resume_sky(self) -> None:
        if not hasattr(self, "sky"):
            self.sky = self._sky()
            self.add(self.sky)

    def beat_05_bonne_vitesse(self) -> None:
        self._resume_sky()
        if not hasattr(self, "galaxy"):
            self.galaxy = Galaxy(2.35, OPEN - [0, 0.35, 0], spin=0.34)
            self.add(self.galaxy)
        galaxy, gone = self.galaxy, getattr(self, "leftovers", Group())
        where, r = OPEN, 2.2
        ways = {name: flight(share, r) for name, share in (("slow", 0.3), ("fast", 1.75), ("good", 1.0))}
        launch = where + r * np.array([np.cos(START), np.sin(START), 0])
        way = np.array([-np.sin(START), np.cos(START), 0])
        body = star(0.17).move_to(launch)
        with self.say(VOIX[5]):
            self.play(
                *self._out(gone),
                galaxy.animate.scale(0.5).move_to(where),
                FadeIn(body, scale=2, rate_func=LATE),
                *self._title("Trop vite ?", CORAL),
                run_time=0.8,
            )
            self.keep_alive("La gravité", body, scale=1.35)
            self.until("La gravité", lead=0.15)
            pull = arrow(launch - 0.25 * (launch - where) / r, -(launch - where) / r, 1.25, TEXT, 10).set_z_index(6)
            name = pill("gravité", TEXT, 30).next_to(pull, RIGHT, buff=0.15).shift(0.1 * DOWN)
            self.sfx("swish")
            self.play(FadeIn(pull, shift=0.3 * (where - launch) / r), FadeIn(name), *self._title("La gravité", TEXT), run_time=0.5)
            self.keep_alive("Trop lente", pull, galaxy.stars, scale=1.12)
            for key, start, words, length, title, sound in (
                ("slow", "Trop lente", "elle tombe", 0.45, "Trop lente", "thud"),
                ("fast", "Trop rapide", "elle s'échappe", 1.9, "Trop rapide", "swish"),
            ):
                self.until(start, lead=0.35)
                push = arrow(launch + 0.22 * way, way, length, CORAL, 10).set_z_index(6)
                trail = VMobject(stroke_color=CORAL, stroke_width=7, stroke_opacity=0.75).set_z_index(5)
                self.play(
                    *self._out(pull, name),
                    FadeIn(push, shift=0.2 * way),
                    *self._title(title, CORAL),
                    run_time=0.4,
                )
                self.until(words, lead=0.45)
                self.add(trail)
                path = ways[key] if key == "slow" else ways[key][:170]
                self.play(
                    fly(body, trail, path, where, rate_func=FALL if key == "slow" else linear),
                    FadeOut(push, rate_func=EARLY),
                    run_time=0.5,
                )
                self.sfx(sound)
                lost, body = body, star(0.17).move_to(launch)
                self.play(
                    *([self._burst(where, CORAL, 0.7)] if key == "slow" else []),
                    FadeOut(trail),
                    FadeOut(lost, scale=0.3),
                    FadeIn(body, scale=2.5, rate_func=LATE),
                    run_time=0.4,
                )
            self.until("Il lui faut", lead=0.3)
            push = arrow(launch + 0.22 * way, way, 1.05, EMERALD, 10).set_z_index(6)
            trail = VMobject(stroke_color=EMERALD, stroke_width=8).set_z_index(5)
            self.play(FadeIn(push, shift=0.2 * way), *self._title("La bonne vitesse", EMERALD), run_time=0.45)
            self.add(trail)
            self.sfx("swish")
            self.play(fly(body, trail, ways["good"][:501], where, rate_func=SMOOTH), FadeOut(push), run_time=1.2)
            done = check_mark(EMERALD, 0.7).move_to(where + 2.95 * DOWN)
            self.sfx("lock_click")
            self.play(FadeIn(done, scale=1.8), pulse(trail, 1.04), run_time=0.45)
        self.leftovers = Group(body, trail, done)

    def _resume_orbit(self, r: float = FAR, size: float = 0.9, **shown: float) -> Orbit:
        """La galaxie et l'étoile en orbite que la partie précédente aurait laissées."""
        self._resume_sky()
        if not hasattr(self, "galaxy"):
            self.galaxy = Galaxy(size, CENTER)
            self.add(self.galaxy)
        if not hasattr(self, "orbit"):
            self.orbit = Orbit(CENTER, r)
            self.add(self.orbit)
            for name, value in shown.items():
                getattr(self.orbit, name).set_value(value)
        return self.orbit

    def beat_06_masse_distance(self) -> None:
        self._resume_sky()
        gone = getattr(self, "leftovers", Group())
        if not hasattr(self, "galaxy"):
            self.galaxy = Galaxy(1.17, OPEN, spin=0.34)
            self.add(self.galaxy)
        galaxy = self.galaxy
        orbit = self.orbit = Orbit(CENTER, 1.3, 0.55, START)
        orbit.fill.set_value(0.08)
        rng = np.random.default_rng(2)
        extra = VGroup()
        for _ in range(26):
            far, turn = 1.12 * rng.random() ** 0.5, rng.uniform(0, TAU)
            extra.add(Dot(CENTER + far * np.array([np.cos(turn), np.sin(turn), 0]), radius=0.06, color=CYAN))
        extra.set_z_index(4)
        with self.say(VOIX[6]):
            self.play(
                *self._out(gone),
                galaxy.animate.scale(0.62).move_to(CENTER),
                *self._title("La masse"),
                run_time=0.45,
            )
            self.play(FadeIn(orbit), run_time=0.4)
            self.until("masse à l'intérieur", lead=0.1)
            heavy = chain(("masse ↑", CYAN), size=40)
            self.sfx("pop")
            self.play(
                LaggedStart(*(FadeIn(d, scale=0.2) for d in extra), lag_ratio=0.05),
                orbit.fill.animate.set_value(0.2),
                FadeIn(heavy, shift=0.2 * UP),
                run_time=self.rt_to("plus ça attire", 0.8, low=0.8),
            )
            self._whole(extra)
            self.until("plus ça attire", lead=0.2)
            row = chain(("masse ↑", CYAN), ("attire ↑", TEXT), size=40)
            self.play(orbit.m.animate.set_value(1.0), ReplacementTransform(heavy[0], row[0]), FadeIn(row[1], shift=0.2 * UP, rate_func=LATE), run_time=0.6)
            self.until("et plus il faut", lead=0.15)
            full = chain(("masse ↑", CYAN), ("vitesse ↑", EMERALD), size=40)
            self.sfx("swish")
            self.play(
                orbit.m.animate.set_value(1.9),
                ReplacementTransform(row[0], full[0]),
                FadeOut(row[1], shift=0.2 * UP, rate_func=EARLY),
                FadeIn(full[1], shift=0.2 * UP, rate_func=LATE),
                run_time=0.7,
            )
            self.play(pulse(full[1], 1.12), run_time=0.7)
            self.until("Et à masse", lead=0.2)
            self.play(*self._title("La distance", TEXT), *self._out(full), orbit.pace.animate.set_value(0.6), run_time=0.5)
            self.until("plus on est loin", lead=0.1)
            away = chain(("distance ↑", TEXT), size=40)
            self.sfx("whoosh_soft")
            self.play(orbit.r.animate.set_value(2.15), FadeIn(away, shift=0.2 * UP), run_time=1.0)
            self.until("moins ça attire", lead=0.1)
            ring = Circle(1.3, color=MUTED, stroke_width=4).move_to(CENTER)
            before = DashedVMobject(ring, 40).set_z_index(3)
            self.play(FadeIn(before), pulse(away, 1.08), run_time=0.6)
            self.until("et moins il faut", lead=0.15)
            slow = chain(("distance ↑", TEXT), ("vitesse ↓", EMERALD), size=40)
            self.sfx("swish")
            self.play(ReplacementTransform(away[0], slow[0]), FadeIn(slow[1], shift=0.2 * UP, rate_func=LATE), run_time=0.6)
            self.play(pulse(slow[1], 1.12), run_time=0.7)
        self.leftovers = Group(slow, before)
        self.extra = extra

    # ========================= ACTE 4 : la formule, puis l'application =========================

    def _formula(self, speed: str = EMERALD):
        """v² = G M / r, avec la même couleur pour chaque lettre que dans le dessin."""
        eq = tex(("v^2", speed), ("=", TEXT), (r"{G \, M \over r}", TEXT), font_size=72)
        eq[2][1].set_color(CYAN)
        return eq

    def beat_07_formule(self) -> None:
        if not hasattr(self, "orbit"):
            self._resume_orbit(2.15, 0.72).m.set_value(1.9)
        orbit, gone = self.orbit, getattr(self, "leftovers", Group())
        extra = getattr(self, "extra", VGroup())
        orbit.pace.set_value(0)
        with self.say(VOIX[7]):
            self.play(
                *self._out(gone),
                orbit.turn.animate.set_value(spin_to(orbit, START)),
                orbit.r.animate.set_value(FAR),
                orbit.pull.animate.set_value(0),
                *self._title("La formule", TEXT),
                run_time=0.7,
            )
            eq = self.eq = self._formula()
            begin, top = VGroup(eq[0], eq[1]), VGroup(eq[2][0], eq[2][1])
            aside, rise = eq.get_x() - begin.get_x(), top.get_y() - eq[1].get_y()
            begin.shift(aside * RIGHT)
            top.shift(rise * DOWN)
            spots = {
                "v": orbit.tip + [-0.25, -0.35, 0],
                "M": CENTER + [-0.98, -1.0, 0],
                "r": CENTER + 0.55 * FAR * orbit.out + [0.32, -0.12, 0],
            }
            v, m, r = (symbol(name, color, 64).move_to(spots[name]).set_z_index(9) for name, color in (("v", EMERALD), ("M", CYAN), ("r", TEXT)))
            self.until("la vitesse", lead=0.15)
            self.sfx("pop")
            self.play(FadeIn(v, scale=0.4), run_time=0.4)
            self.play(ReplacementTransform(v.copy(), eq[0][0]), FadeIn(eq[0][1], scale=0.3, rate_func=LATE), run_time=0.6)
            self.until("égale", lead=0.1)
            self.play(FadeIn(eq[1]), run_time=0.4)
            self.until("gé", lead=0.15)
            self.sfx("clack")
            self.play(begin.animate.shift(aside * LEFT), FadeIn(eq[2][0], shift=0.3 * DOWN), run_time=0.45)
            self.until("fois cette masse", lead=0.1)
            self.sfx("pop")
            self.play(FadeIn(m, scale=0.4), pulse(extra, 1.08) if len(extra) else pulse(self.galaxy.stars, 1.05), run_time=0.4)
            self.play(ReplacementTransform(m.copy(), eq[2][1]), run_time=0.5)
            self.until("divisée par", lead=0.15)
            line = Line(CENTER, orbit.spot, stroke_color=TEXT, stroke_width=7).set_z_index(5)
            self.sfx("clack")
            self.play(top.animate.shift(rise * UP), FadeIn(eq[2][2], scale=0.3), Create(line), run_time=0.45)
            self.until("la distance", lead=0.1)
            self.play(FadeIn(r, scale=0.4), run_time=0.4)
            self.play(ReplacementTransform(r.copy(), eq[2][3]), run_time=0.5)
            self._whole(eq)
            self.play(pulse(eq, 1.08), run_time=0.5)
        self.tags = VGroup(v, m, r, line)

    def beat_08_attendue(self) -> None:
        orbit = self._resume_orbit(push=1, pull=0)
        orbit.m.set_value(1.9)
        orbit.pace.set_value(0)
        extra, tags = getattr(self, "extra", VGroup()), getattr(self, "tags", VGroup())
        if not hasattr(self, "eq"):
            orbit.turn.set_value(START)
            self.eq = self.add(self._formula()).mobjects[-1]
        eq = self.eq
        old = self.galaxy
        galaxy = Galaxy(1.55, CENTER, stars=70, spin=0.2, seed=6)
        self.galaxy = galaxy
        with self.say(VOIX[8]):
            self.sfx("whoosh_soft")
            self.play(
                *self._out(tags, extra, old),
                FadeIn(galaxy, scale=0.7, rate_func=LATE),
                orbit.push.animate.set_value(0),
                orbit.fill.animate.set_value(0.1),
                *self._title("Tout ce qu'on voit"),
                run_time=0.8,
            )
            self.keep_alive("on compte", galaxy.stars, scale=1.05)
            self.until("toute sa matière", lead=0.1)
            self.play(pulse(eq[2][1], 1.5), galaxy.stars.animate(rate_func=there_and_back).set_color(CYAN).scale(1.1), run_time=0.7)
            goal = eq[2][1].get_center()
            for words, content, color, spot in (("ses étoiles", "étoiles", CYAN, (-1.9, -2.55, 0)), ("et son gaz", "gaz", CYAN, (1.2, -2.55, 0))):
                self.until(words, lead=0.1)
                name = pill(content, color, 38).move_to(spot)
                self.sfx("tick")
                self.play(FadeIn(name, scale=0.5), run_time=0.4)
                self.play(name.animate.scale(0.25).move_to(goal).set_opacity(0), pulse(eq[2][1], 1.35), run_time=0.4)
                self.remove(name)
            self.until("et on obtient", lead=0.05)
            hoped = self._formula(CORAL)
            push = self._push(orbit, 0.8, CORAL, 0)
            self.sfx("clack")
            self.play(ReplacementTransform(eq, hoped), FadeIn(push, shift=0.3 * orbit.way), run_time=0.4)
            self.eq = hoped
            self.until("la vitesse attendue", lead=0.1)
            name = pill("attendue", CORAL, 32).move_to((1.5, 1.05, 0))
            self.play(FadeIn(name, scale=0.6), *self._title("La vitesse attendue", CORAL), run_time=0.45)
            self.play(pulse(push, 1.15), pulse(name, 1.08), run_time=0.7)
        self.hoped = VGroup(push, name)

    def _push(self, orbit: Orbit, length: float, color: str, side: float) -> VGroup:
        """Flèche de vitesse de l'étoile, décalée de `side` vers l'extérieur pour comparer deux flèches."""
        return arrow(orbit.spot + 0.22 * orbit.way + side * orbit.out, orbit.way, length, color, 10).set_z_index(8)

    def beat_09_mesuree(self) -> None:
        orbit = self._resume_orbit(push=0, pull=0, pace=0, fill=0.1)
        if not hasattr(self, "hoped"):
            self.remove(self.galaxy)
            self.galaxy = Galaxy(1.55, CENTER, stars=70, spin=0.2, seed=6)
            self.add(self.galaxy)
            orbit.turn.set_value(START)
            orbit.redraw()
            self.eq = self._formula(CORAL)
            self.hoped = VGroup(self._push(orbit, 0.8, CORAL, 0), pill("attendue", CORAL, 32).move_to((1.5, 1.05, 0)))
            self.add(self.eq, self.hoped)
        push, name = self.hoped
        with self.say(VOIX[9]):
            self.play(pulse(orbit.body, 1.5), pulse(push, 1.1), *self._title("La vitesse mesurée", EMERALD), run_time=0.6)
            self.until("on mesure", lead=0.1)
            real = self._push(orbit, 1.6, EMERALD, 0.3)
            seen = pill("mesurée", EMERALD, 32).move_to((-2.3, 1.05, 0))
            self.play(push.animate.shift(-0.12 * orbit.out), FadeIn(real, shift=0.4 * orbit.way), FadeIn(seen, scale=0.6), run_time=0.6)
            self.until("deux fois plus", lead=0.2)
            ratio = chain(("mesurée", EMERALD), ("= 2 ×", TEXT), ("attendue", CORAL), size=38, buff=0.2)
            self.sfx("pop")
            self.play(*self._out(self.eq), FadeIn(ratio, shift=0.2 * UP, rate_func=LATE), pulse(real, 1.1), run_time=0.6)
            self.play(pulse(ratio[1], 1.2), run_time=0.7)
            self.until("Les étoiles devraient", lead=0.2)
            angles = START + np.linspace(0, TAU, 9)[:-1]
            rim = VGroup(*(star(0.13).move_to(CENTER + FAR * np.array([np.cos(t), np.sin(t), 0])) for t in angles))
            leave = self._leave(rim, angles, 0, 1)
            orbit.clear_updaters()  # sinon elle se redessine pendant sa sortie
            self.play(*self._out(self.hoped, real, seen, orbit), FadeIn(rim), *self._title("Elles devraient partir", CORAL), run_time=0.5)
            self.until("s'échapper", lead=0.35)
            self.sfx("swish")
            self.play(leave, run_time=0.9)
            self.until("mais une masse", lead=0.15)
            mist = fog(2.95, CENTER)
            self.sfx("whoosh_soft")
            self.play(FadeIn(mist, scale=0.6), self._leave(rim, angles, 1, 1.6), *self._title("Une masse invisible", AMBER), run_time=0.7)
            self.play(self._leave(rim, angles, 1.6, 3), run_time=1.1)
            self.sfx("lock_click")
            self.play(pulse(mist, 1.05), self._leave(rim, angles, 3, 3.6), run_time=0.7)
        self.leftovers = Group(ratio, rim, mist)

    def _leave(self, rim: VGroup, angles: np.ndarray, start: float, end: float) -> Animation:
        """Les étoiles du bord partent (0 à 1), puis la masse invisible les ramène sur leur orbite (1 à 3)."""

        def far(t: float) -> float:
            return float(np.interp(t, (0, 0.5, 1, 1.6, 2.4, 3, 4), (0, 0.32, 0.85, 1.0, 0.45, 0.0, 0.0)))

        def move(mob: Mobject, alpha: float) -> None:
            t = start + alpha * (end - start)
            for dot, angle in zip(mob, angles, strict=True):
                turn = angle + 0.42 * t
                dot.move_to(CENTER + (FAR + far(t)) * np.array([np.cos(turn), np.sin(turn), 0]))

        return UpdateFromAlphaFunc(rim, move, rate_func=linear)

    def beat_10_calcul(self) -> None:
        self._resume_sky()
        gone = getattr(self, "leftovers", Group())
        if not hasattr(self, "galaxy"):
            self.galaxy = Galaxy(1.55, CENTER, stars=70, spin=0.2, seed=6)
            self.add(self.galaxy)
        galaxy, where, low = self.galaxy, np.array([SAFE_X, -0.05, 0]), -2.45
        two, four = AMBER, AMBER
        twice = tex(("(", EMERALD), ("2", two), ("v", CORAL), (")", EMERALD), ("^2", EMERALD), font_size=72)
        square = tex(("(", EMERALD), ("2", two), ("v", CORAL), (")", EMERALD), ("^2", EMERALD), ("=", TEXT), ("4", four), (r"\,v^2", CORAL), font_size=72)
        mass = tex(("4", four), (r"\,v^2", CORAL), ("=", TEXT), (r"{G \times 4 \, M \over r}", TEXT), font_size=72)
        mass[3][2].set_color(four)
        mass[3][3].set_color(CYAN)
        speeds = VGroup()
        for name, length, color, y in (("v", 1.9, CORAL, low + 0.45), ("2v", 3.8, EMERALD, low - 0.35)):
            speeds.add(VGroup(arrow((-2.35, y, 0), RIGHT, length, color, 12), symbol(name, color, 56).move_to((-2.85, y, 0))))
        one = tile(CYAN, "M", 1.1).move_to((SAFE_X, low, 0)).set_z_index(8)
        row = VGroup(*(tile(CYAN, "M", 1.1) for _ in range(4))).arrange(RIGHT, buff=0.2).move_to((SAFE_X, low, 0)).set_z_index(8)
        with self.say(VOIX[10]):
            self.play(
                *self._out(gone),
                galaxy.animate.scale(0.72).move_to(where),
                FadeIn(twice, shift=0.2 * UP, rate_func=LATE),
                FadeIn(speeds[0], shift=0.4 * RIGHT, rate_func=LATE),
                *self._title("Deux fois plus vite", EMERALD),
                run_time=0.6,
            )
            self.sfx("swish")
            self.play(ReplacementTransform(speeds[0][0].copy(), speeds[1][0]), FadeIn(speeds[1][1], rate_func=LATE), run_time=0.5)
            self.keep_alive("au carré", twice[1], speeds[1][1], scale=1.3)
            self.until("au carré", lead=0.15)
            self.play(*(ReplacementTransform(twice[k], square[k]) for k in range(5)), run_time=0.45)
            self.sfx("tick")
            self.play(FadeIn(square[5:], shift=0.3 * RIGHT), run_time=0.45)
            self.until("quatre", lead=0.05)
            self.play(pulse(square[6], 1.5), run_time=0.5)
            self.until("Il faut donc", lead=0.25)
            self.sfx("pop")
            self.play(
                FadeOut(square[:6], shift=0.3 * LEFT, rate_func=EARLY),
                *self._out(speeds),
                ReplacementTransform(square[6], mass[0]),
                ReplacementTransform(square[7], mass[1]),
                FadeIn(mass[2:], rate_func=LATE),
                FadeIn(one, shift=0.4 * UP, rate_func=LATE),
                *self._title("Quatre fois la masse"),
                run_time=0.6,
            )
            self._whole(mass)
            self.until("quatre fois", lead=0.1)
            self.sfx("clack")
            self.play(ReplacementTransform(one, row[0]), *(ReplacementTransform(one.copy(), t) for t in row[1:]), pulse(mass[3][2], 1.4), run_time=0.6)
            self.play(LaggedStart(*(pulse(t, 1.1) for t in row), lag_ratio=0.25), run_time=self.rt_to("Ici", 0.7, high=1.0))
            self.until("Ici", lead=0.2)
            self.play(pulse(row[0], 1.15), *self._title("Une part visible, trois non", AMBER), run_time=0.45)
            self.until("les trois quarts", lead=0.1)
            dark = VGroup(*(tile(AMBER, "M", 1.1, ghost=True).move_to(t) for t in row[1:])).set_z_index(8)
            self.sfx("pop")
            self.play(*(FadeOut(t, rate_func=EARLY) for t in row[1:]), *(FadeIn(t, scale=0.8) for t in dark), run_time=0.5)
            self.keep_alive("c'est la matière", *dark, scale=1.08)
            self.until("c'est la matière", lead=0.2)
            mist = fog(2.75, where)
            self.sfx("chime_warm")
            self.play(
                *(FadeOut(t, shift=0.9 * (where - t.get_center()), scale=2.2) for t in dark),
                FadeIn(mist, scale=0.35),
                *self._title("La matière noire", AMBER, 52),
                run_time=0.8,
            )
            self.play(pulse(mist, 1.06), pulse(row[0], 1.06), run_time=0.8)
        self.leftovers = Group(mass, row[0])
        self.mist = mist

    # ========================= ACTE 4 : généralisation et conclusion =========================

    def beat_11_halo(self) -> None:
        self._resume_sky()
        gone, where = getattr(self, "leftovers", Group()), np.array([SAFE_X, 0.25, 0])
        if not hasattr(self, "mist"):
            self.galaxy, self.mist = Galaxy(1.3, where, spin=0.2), fog(2.75, where)
            self.add(self.mist, self.galaxy)
        galaxy, mist = self.galaxy, self.mist
        others = Group()
        for k, ((x, y), size) in enumerate((((-2.5, 2.75), 0.5), ((1.75, 2.85), 0.42), ((-2.65, -1.9), 0.42), ((1.7, -2.1), 0.55), ((-0.4, -2.5), 0.4))):
            spot = np.array([x, y, 0])
            parts = [Galaxy(size, spot, stars=8, spin=0.5, seed=20 + k)]
            if k != 4:  # une galaxie sur les cinq n'a pas de halo : « presque »
                parts.insert(0, fog(2.1 * size, spot))
            others.add(Group(*parts))
        with self.say(VOIX[11]):
            self.sfx("whoosh_soft")
            self.play(
                *self._out(gone),
                galaxy.animate.scale(0.6).move_to(where),
                mist.animate.scale(0.62).move_to(where),
                LaggedStart(*(FadeIn(o, scale=0.4) for o in others), lag_ratio=0.15),
                *self._title("Presque toutes les galaxies"),
                run_time=1.0,
            )
            self.keep_alive("dans un immense", *(o[0] for o in others[:4]), scale=1.1)
            self.until("immense halo", lead=0.1)
            self.play(LaggedStart(*(pulse(o[0], 1.3) for o in others[:4]), pulse(mist, 1.2), lag_ratio=0.12), run_time=1.0)
            self.until("La nôtre", lead=0.2)
            self.sfx("swish")
            self.play(
                *self._out(others),
                galaxy.animate.scale(2.2),
                mist.animate.scale(1.9),
                *self._title("La Voie lactée, notre galaxie"),
                run_time=0.8,
            )
            self.until("et nous avec", lead=0.15)
            home = where + np.array([0.75, -0.55, 0])
            us = VGroup(Dot(home, radius=0.24, color=CYAN, fill_opacity=0.35), Dot(home, radius=0.11, color=TEXT)).set_z_index(8)
            name = pill("nous", CYAN, 38).next_to(us, RIGHT, buff=0.15)
            self.sfx("pop")
            self.play(FadeIn(us, scale=3), FadeIn(name, shift=0.2 * LEFT), run_time=0.45)
            self.play(pulse(us, 1.5), run_time=0.5)
            self.until("voilà pourquoi", lead=0.25)
            me = self.me = cat(6.8).move_to((SAFE_X, -0.2, 0))
            flow = self.flow = Stream()
            self.sfx("whoosh_soft")
            self.play(
                *self._out(name, us),
                FadeIn(me, scale=0.1, target_position=home),
                FadeIn(flow, rate_func=LATE),
                *self._out(galaxy, scale=1.5, rate_func=SMOOTH),
                mist.animate.scale(1.4).set_opacity(0.55),
                *self._title("Elle te traverse", AMBER),
                run_time=0.9,
            )
            walk(me)
            self.play(flow.pace.animate(rate_func=there_and_back).set_value(2.6), run_time=1.0)
        self.leftovers = Group(me, mist)

    def beat_12_nature(self) -> None:
        self._resume_sky()
        gone = getattr(self, "leftovers", Group())
        flow = getattr(self, "flow", Stream())
        spots = ((-2.0, 0.9, 0), (0.95, 1.55, 0), (0.1, -1.5, 0))
        grains = VGroup(*(grain(size, "?").move_to(spot) for spot, size in zip(spots, (0.8, 0.62, 0.95), strict=True)))
        with self.say(VOIX[12]):
            self.sfx("pop")
            self.play(
                *self._out(gone, flow),
                LaggedStart(*(FadeIn(g, scale=0.2) for g in grains), lag_ratio=0.25),
                *self._title("De quoi est-elle faite ?", AMBER),
                run_time=0.9,
            )
            self.keep_alive("On ne sait", *grains, scale=1.1)
            self.until("On ne sait", lead=0.1)
            self.play(LaggedStart(*(g.animate(rate_func=rate_functions.wiggle).rotate(0.18) for g in grains), lag_ratio=0.15), run_time=1.0)
            self.keep_alive("Peut-être", *grains, scale=1.08)
            self.until("Peut-être", lead=0.2)
            flow = self.flow = Stream(56, 8)
            self.play(
                *(FadeOut(g, scale=0.15) for g in grains[:2]),
                grains[2].animate.move_to((SAFE_X, -0.1, 0)),
                FadeIn(flow, rate_func=LATE),
                *self._title("Des particules inconnues ?", AMBER),
                run_time=0.8,
            )
            if (left := self.time_to("qui traversent") - 0.6) > 0.4:
                self.play(pulse(grains[2], 1.12), run_time=min(left, 1.2))
            self.until("qui traversent", lead=0.55)
            globe = earth(2.35).move_to((SAFE_X, -0.35, 0)).set_z_index(3)
            tank = detector(0.62).move_to(globe.get_center() + 1.62 * UP + 0.9 * RIGHT).set_z_index(5)
            name = pill("détecteur", TEXT, 32).move_to((1.3, 2.85, 0))
            link = Line(name.get_bottom(), tank.get_top(), stroke_color=TEXT, stroke_width=4).set_z_index(5)
            self.sfx("whoosh_soft")
            self.play(FadeIn(globe, scale=0.4), FadeOut(grains[2], scale=0.1, rate_func=EARLY), run_time=0.6)
            self.play(flow.pace.animate(rate_func=there_and_back).set_value(2.4), FadeIn(tank), FadeIn(link), FadeIn(name, shift=0.2 * DOWN), run_time=0.8)
            self.until("sans rien", lead=0.1)
            self.play(pulse(tank, 1.15), pulse(name, 1.06), globe[1].animate.shift(0.12 * LEFT), run_time=0.8)
        self.leftovers = Group(globe, tank, link, name)

    def beat_13_image_finale(self) -> None:
        self._resume_sky()
        gone, flow = getattr(self, "leftovers", Group()), getattr(self, "flow", Stream())
        where = np.array([SAFE_X, 0.2, 0])
        galaxy, mist = Galaxy(1.75, where, stars=90, spin=0.25, seed=9), fog(2.95, where)
        rng = np.random.default_rng(12)
        with self.say(VOIX[13]):
            self.sfx("whoosh_soft")
            self.play(
                *self._out(gone, flow),
                FadeIn(mist, scale=0.6, rate_func=LATE),
                FadeIn(galaxy, scale=0.6, rate_func=LATE),
                *self._title("Sans elle ?", CORAL),
                run_time=0.7,
            )
            self.until("sans sa gravité", lead=0.05)
            self.sfx("thud")
            self.play(FadeOut(mist, scale=1.15), pulse(galaxy.stars, 0.97), run_time=0.5)
            self.until("les galaxies", lead=0.05)
            galaxy.clear_updaters()
            picture, stars = galaxy
            self.play(
                picture.animate.scale(1.35).set_opacity(0),
                *(
                    s.animate.move_to(where + (s.get_center() - where) * rng.uniform(1.3, 2.4)).set_opacity(rng.uniform(0.25, 0.8))
                    for s in stars
                ),
                *self._title("Pas de galaxies", CORAL),
                run_time=1.2,
            )
            self.remove(picture)
            lone = sun(0.62).move_to((-2.3, 2.3, 0)).set_z_index(5)
            world = earth(0.78).move_to((1.55, 2.3, 0)).set_z_index(5)
            me = cat(4.7).move_to((SAFE_X, -0.95, 0))
            self.play(stars.animate.shift(0.3 * DOWN), run_time=self.rt_to("temps", 0.6, low=0.4, high=1.0))
            self.until("de se former", lead=0.35)
            self.play(LaggedStart(*(FadeIn(m, scale=0.5) for m in (lone, world, me)), lag_ratio=0.2), run_time=0.6)
            walk(me)
            self.keep_alive("Pas de Soleil", lone, world, scale=1.08)
            for words, mob, title in (("Pas de Soleil", lone, "Pas de Soleil"), ("pas de Terre", world, "Pas de Terre")):
                self.until(words, lead=0.1)
                self.sfx("thud", gain=-16)
                self.play(FadeOut(mob, scale=0.2), *self._title(title, CORAL), run_time=0.45)
            self.until("et pas de toi", lead=0.1)
            flow = Stream()
            self.play(*self._title("Pas de toi", CORAL), FadeIn(flow), run_time=0.45)
            self.sfx("chime_warm")
            self.play(FadeOut(me, scale=0.92), FadeOut(stars), run_time=0.8)
            self.play(flow.pace.animate(rate_func=there_and_back).set_value(2.0), run_time=0.8)
