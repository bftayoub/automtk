"""Épisode 10 : la dérivée. Le script de référence est dans `script.md`.

Pendant la mise au point, `ACTES=3 manim ...` ne rend que la partie 3 (voir `ACTES`).
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from courbe import (
    TOP,
    Frac,
    Plane,
    Rig,
    bold,
    dashes,
    dial,
    general,
    limit_rate,
    needle,
    pill,
    point,
    rate,
    readout,
    row,
    sign_color,
    square_whole,
    square_zoom,
    word_frac,
    words,
)
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Animation,
    Create,
    FadeIn,
    FadeOut,
    Flash,
    LaggedStart,
    MathTex,
    Mobject,
    ReplacementTransform,
    ShowPassingFlash,
    Transform,
    ValueTracker,
    VGroup,
    always_redraw,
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
    EQUATION_POS,
    LATE,
    MUTED,
    SMOOTH,
    TEXT,
    TITLE_POS,
    Badge,
)

VOIX = {
    1: "Tu as déjà lu une dérivée : sur le compteur de vitesse d'une voiture.",
    2: "Une dérivée, c'est la vitesse à laquelle une valeur change, à un moment précis.",
    3: "Sur une courbe, ça se voit. Là où elle monte fort, la dérivée est grande. À plat, la dérivée vaut zéro. Et si la courbe descend, elle est négative.",
    4: "La dérivée, c'est donc la pente en un point : de combien la courbe monterait en avançant de un, si elle continuait tout droit.",
    5: "Mais pour calculer une pente, il faut deux points : on divise ce qu'on a monté par ce qu'on a avancé.",
    6: "Alors prends une fonction f{effe}, un point a, et un autre un peu plus loin : h{hache}, c'est l'écart entre les deux.",
    7: "La hauteur d'arrivée, moins la hauteur de départ, le tout divisé par h{hache} : c'est le taux d'accroissement, la pente entre les deux points.",
    8: "Mais on veut la pente au point a. Pourquoi ne pas choisir h{hache} égal à zéro ? On aurait zéro divisé par zéro, et ça ne donne rien.",
    9: "Donc on rapproche h{hache} de zéro, sans l'atteindre. La droite qui relie les deux points pivote, et devient la tangente à la courbe.",
    10: "Si le taux s'approche d'un nombre, on l'appelle sa limite : c'est la dérivée au point a, la pente de la tangente.",
    11: "Essayons avec x{ixe} au carré, au point trois. On remplace x{ixe} par trois : neuf. Puis par trois plus{plusse} h{hache} : trois plus{plusse} h{hache}, le tout au carré.",
    12: "On développe, on enlève neuf, on divise par h{hache} : ça donne six plus{plusse} h{hache}. Quand h{hache} s'approche de zéro, il reste six.",
    13: "À n'importe quel point x{ixe}, le même calcul donne deux x{ixe}. Cette formule, qui donne la pente partout, c'est la fonction dérivée.",
    14: "À gauche de zéro, deux x{ixe} est négatif : la courbe descend. En zéro, elle est à plat. À droite, deux x{ixe} est positif : elle monte.",
}

ACTES = {
    "1": ("beat_01_hook", "beat_02_definition"),
    "2": ("beat_03_signe", "beat_04_pente"),
    "3": ("beat_05_deux_points", "beat_06_ecart", "beat_07_taux"),
    "4": ("beat_08_zero", "beat_09_tangente", "beat_10_limite"),
    "5": ("beat_11_remplacer", "beat_12_calcul"),
    "6": ("beat_13_fonction", "beat_14_image_finale"),
}

A, WIDE = 1.0, 2.0  # le point `a` des actes 2 et 3, et l'écart `h` de départ
LEAVE = rate_functions.squish_rate_func(rate_functions.smooth, 0, 0.6)
QUICK = rate_functions.squish_rate_func(rate_functions.smooth, 0, 0.3)  # sort avant que le reste ait bougé
ARRIVE = rate_functions.squish_rate_func(rate_functions.smooth, 0.25, 1)


def pulse(mob: Mobject, scale: float = 1.12, **kwargs) -> Animation:
    return mob.animate(rate_func=there_and_back, **kwargs).scale(scale)


def _same(a: Mobject, b: Mobject) -> bool:
    """Même écriture, avec le même nombre de lettres : sinon elles se tordent en passant de l'une à l'autre."""
    letters = [len(m.family_members_with_points()) for m in (a, b)]
    return getattr(a, "tex_string", None) == getattr(b, "tex_string", None) and letters[0] == letters[1]


def glide(tracker: ValueTracker, value: float, rate_func=SMOOTH) -> Animation:
    return tracker.animate(rate_func=rate_func).set_value(value)


def sym(tex: str, color: str, size: float = 50) -> MathTex:
    return MathTex(tex, font_size=size, color=color).set_stroke(width=1.4)


class Ep10Derivation(ShortScene):
    SHOW_SAFE_ZONE = False

    def construct(self) -> None:
        self.add_ambience()
        for acte in os.getenv("ACTES", "123456"):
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
        """Sorties. Un objet redessiné en continu cesse d'abord de l'être, sinon il revient pendant sa sortie."""
        pieces = self._pieces(*mobs)
        for piece in pieces:
            piece.clear_updaters()
        return [FadeOut(piece, **{"rate_func": EARLY, **kwargs}) for piece in pieces]

    def _whole(self, mob: Mobject) -> Mobject:
        """Remet dans la scène un groupe dont les morceaux ont été animés séparément."""
        self.remove(*mob.get_family())
        self.add(mob)
        return mob

    def _rewrite(self, new: Mobject, links: dict[int, int] | None = None) -> list[Animation]:
        """L'équation devient `new`. `links` : quel morceau de l'ancienne devient quel morceau de la nouvelle.

        Les autres morceaux sortent, puis ceux qui n'ont pas d'origine entrent.
        """
        old, self.eq = getattr(self, "eq", None), new
        if old is None or not self._pieces(old):
            return [FadeIn(new, shift=0.2 * UP)]
        self._whole(old)
        # Deux morceaux écrits autrement ne se déforment pas l'un en l'autre : l'ancien sort, le nouveau entre.
        links = {a: b for a, b in (links or {}).items() if _same(old[a], new[b])}
        moves = [
            ReplacementTransform(part, new[links[k]]) if k in links else FadeOut(part, shift=0.2 * UP, rate_func=EARLY)
            for k, part in enumerate(old)
        ]
        reached = set(links.values())
        enter = [p for k, p in enumerate(new.submobjects) if k not in reached]
        return moves + [FadeIn(part, shift=0.2 * UP, rate_func=LATE) for part in enter]

    def _write(self, new: Mobject, links=None, *others: Animation, run_time: float = 0.5) -> None:
        """Joue `_rewrite`, puis remet l'équation d'un seul tenant."""
        self.play(*self._rewrite(new, links), *others, run_time=run_time)
        self._whole(new)

    def _title(self, text: str, color: str = CYAN) -> list[Animation]:
        return self.swap_title(Badge(text, color, 40))

    def _burst(self, where, color: str = EMERALD, radius: float = 0.35) -> Flash:
        return Flash(where, color=color, flash_radius=radius, line_length=0.24, num_lines=12, line_stroke_width=6)

    def _spare(self, words_: str, *anims: Animation, run_time: float = 0.5) -> None:
        """Joue ces animations seulement s'il reste assez de temps avant `words_`."""
        if self.time_to(words_) > run_time + 0.1:
            self.play(*anims, run_time=run_time)

    def _drift(self, words_: str, *anims: Animation, lead: float = 0.1, low: float = 0.35) -> None:
        """Occupe le temps qui reste avant `words_` par un mouvement : l'image n'est jamais figée."""
        if (span := self.time_to(words_) - lead) > low:
            self.play(*anims, run_time=min(span, 1.2))

    def _shine(self, line: Mobject, color: str = TEXT, width: float = 14) -> ShowPassingFlash:
        """Un éclat parcourt une droite."""
        return ShowPassingFlash(line.copy().clear_updaters().set_stroke(color, width).set_z_index(2), time_width=0.4)

    def _trace(self, color: str = TEXT, width: float = 16) -> ShowPassingFlash:
        """Un éclat parcourt la courbe."""
        return ShowPassingFlash(self.curve.copy().set_stroke(color, width).set_z_index(2), time_width=0.35)

    def _resume(self, plane: Plane, low: float, high: float, a: float, h: float = 0.0, **parts: bool) -> Rig:
        """Le tableau que la partie précédente aurait laissé, quand on ne rend qu'une partie."""
        if not hasattr(self, "rig"):
            self.rig = Rig(plane, a, h)
            self.axes, self.curve = plane.axes(), plane.curve(low, high)
            self.line, self.dot = self.rig.line(), self.rig.near_dot()
            self.title = Badge("La dérivée", EMERALD, 40).move_to(TITLE_POS)
            self.add(self.axes, self.curve, self.line, self.dot, self.title)
        return self.rig

    def _tag(self, content: Mobject, follow) -> Mobject:
        """Étiquette qui suit une position calculée à chaque image."""
        content.add_updater(lambda m: m.move_to(follow()))
        return content.update()

    # ========================= ACTE 1 : l'accroche =========================

    def beat_01_hook(self) -> None:
        speed = ValueTracker(18)
        face, hand, number = dial(), needle(speed), readout(speed)
        unit = bold("km/h", 30, MUTED).move_to(face[0].get_center() + 1.98 * DOWN).set_z_index(3)
        self.title = Badge("C'est quoi, une dérivée ?", CYAN, 40).move_to(TITLE_POS)
        self.add(self.title, face, hand, number, unit)
        with self.say(VOIX[1]):
            self.sfx("whoosh_soft")
            self.play(glide(speed, 96, EASE_OUT), run_time=self.rt_to("une dérivée", 1, high=1.0))
            self.play(
                pulse(self.title, 1.08), glide(speed, 74), run_time=self.rt_to("sur le compteur", 0.9, low=0.6, high=1.2)
            )
            self.until("sur le compteur", lead=0.1)
            self.sfx("pop")
            self.play(pulse(VGroup(face, unit), 1.05), glide(speed, 82), run_time=0.6)
            self.play(self._burst(hand.get_end(), radius=0.25), glide(speed, 88), run_time=0.6)
            self.play(glide(speed, 84), run_time=0.7)
        self.hand, self.face = hand, VGroup(face, number, unit)

    def beat_02_definition(self) -> None:
        plane = general()
        rig = self.rig = Rig(plane, 0.55)
        rig.signed = True
        rig.reach.set_value(1.05)
        self.axes, self.curve = plane.axes(), plane.curve(0, 6.1)
        with self.say(VOIX[2]):
            line = plane.line(0.55, rig.rise, 1.05, EMERALD)
            self.hand.clear_updaters()
            self.sfx("swish")
            self.play(
                *self._out(self.face, rate_func=LEAVE, scale=0.85),
                Transform(self.hand, line),
                FadeIn(self.axes, rate_func=ARRIVE),
                Create(self.curve, rate_func=ARRIVE),
                *self._title("La dérivée", EMERALD),
                run_time=0.9,
            )
            self.remove(self.hand)
            self.line, self.dot = rig.line(), rig.near_dot()
            self.add(self.line)
            post = rig.post()
            self._write(
                words(("dérivée", EMERALD), ("=", EMERALD), ("vitesse", TEXT)),
                None,
                FadeIn(self.dot, scale=0.3),
                FadeIn(post),
                run_time=0.4,
            )
            self.play(glide(rig.a, 2.15, linear), run_time=max(self.time_to("à un moment"), 0.5))
            self.until("à un moment", lead=0.0)
            self.sfx("clack")
            self.play(self._burst(self.dot.get_center()), pulse(self.eq, 1.08), run_time=0.6)
            self.play(glide(rig.reach, 1.4), run_time=0.5)
            self.play(self._shine(self.line), run_time=0.6)
        self.post = post

    # ========================= ACTE 2 : l'idée, sur la courbe =========================

    def beat_03_signe(self) -> None:
        rig = self._resume(general(), 0, 6.1, 2.15)
        rig.signed = True
        rig.reach.set_value(1.05)
        with self.say(VOIX[3]):
            post = [self.post] if hasattr(self, "post") else []
            self.play(
                self._trace(),
                *self._out(*post),
                *self._title("Sur une courbe"),
                run_time=self.rt_to("Là où", 0.6, low=0.8, high=1.2),
            )
            self.until("Là où", lead=0.35)
            self.sfx("swish")
            self.play(glide(rig.a, 0.3), run_time=0.7)
            self._drift("la dérivée est", glide(rig.a, 0.55), lead=0.2)
            self.until("la dérivée est", lead=0.15)
            self.sfx("tick")
            self._write(words(("dérivée", EMERALD), ("grande", EMERALD)), {0: 0}, run_time=0.45)
            self.play(glide(rig.a, 0.3), pulse(self.eq, 1.08), run_time=self.rt_to("À plat", 0.5, low=0.5, high=0.9))
            self._drift("À plat", glide(rig.a, 0.55), lead=0.55)
            # Le mot s'en va dès que le point bouge : jamais « grande » à côté d'une droite à plat.
            self.until("À plat", lead=0.5)
            self.sfx("swish")
            self._write(words(("dérivée", TEXT)), {0: 0}, glide(rig.a, TOP), run_time=0.75)
            self._drift("vaut zéro", self._shine(self.line, MUTED), lead=0.2)
            self.until("vaut zéro", lead=0.15)
            self.sfx("tick")
            self._write(words(("dérivée", TEXT), ("= 0", TEXT)), {0: 0}, self._burst(self.dot.get_center(), TEXT))
            self._spare("Et si", pulse(self.eq, 1.08), run_time=0.5)
            self.until("la courbe descend", lead=0.35)
            self.sfx("swish")
            self._write(
                words(("dérivée", CORAL)), {0: 0}, glide(rig.a, 4.9), run_time=self.rt_to("elle est", 0.9, low=0.7, high=1.1)
            )
            self._drift("négative", glide(rig.a, 5.2), lead=0.35)
            self.until("négative", lead=0.3)
            self.sfx("thud")
            self._write(words(("dérivée", CORAL), ("négative", CORAL)), {0: 0}, run_time=0.45)
            self.play(pulse(self.eq, 1.07), glide(rig.a, 5.5), run_time=0.8)

    def beat_04_pente(self) -> None:
        rig = self._resume(general(), 0, 6.1, 5.4)
        rig.signed = True
        plane = rig.plane
        with self.say(VOIX[4]):
            self.sfx("whoosh_soft")
            self._write(
                words(("dérivée", EMERALD), ("= pente", EMERALD)),
                {0: 0},
                glide(rig.a, A),
                glide(rig.reach, 1.05),
                *self._title("La pente en un point", EMERALD),
                run_time=0.9,
            )
            self._drift("en un point", self._shine(self.line), lead=0.1)
            self.until("en un point", lead=0.05)
            self.play(self._burst(self.dot.get_center(), TEXT), pulse(self.eq, 1.08), run_time=0.6)
            self._drift("de combien", pulse(self.dot, 1.5), lead=0.3)
            self.until("de combien", lead=0.25)
            self.play(glide(rig.reach, 3.2), run_time=self.rt_to("en avançant", 0.8, low=0.5, high=0.9))
            self.until("en avançant", lead=0.1)
            rig.step.set_value(0.01)
            flat, high = rig.stair()
            self.add(flat, self.dot)
            self.sfx("tick")
            self.play(glide(rig.step, 1), run_time=self.rt_to("si elle", 0.55, low=0.45, high=0.6))
            one = sym("1", TEXT).move_to(plane.at(A + 0.5, plane.f(A)) + 0.33 * DOWN)
            up = high.update().copy().clear_updaters()
            climb = bold("pente", 34, EMERALD).next_to(up, RIGHT, buff=0.16)
            self.sfx("tick")
            self.play(Create(up), FadeIn(one, shift=0.15 * UP), FadeIn(climb, shift=0.2 * LEFT, rate_func=LATE), run_time=0.45)
            self.until("si elle", lead=0.0)
            rest = plane.curve(A, 6.1)
            start = plane.curve(0, A)
            self.remove(self.curve)
            self.add(rest, start, self.dot)
            self.play(rest.animate.set_stroke(opacity=0.22), run_time=0.45)
            self.play(self._shine(self.line), run_time=0.8)
            self.play(pulse(climb, 1.15), pulse(up, 1.08), run_time=0.7)
        self.rest, self.start = rest, start
        self.steps = VGroup(flat, up, one, climb)

    # ========================= ACTE 3 : la formule =========================

    def beat_05_deux_points(self) -> None:
        rig = self._resume(general(), 0, 6.1, A)
        plane = rig.plane
        rig.signed = False
        rig.green.set_value(1)
        rig.reach.set_value(3.2)
        with self.say(VOIX[5]):
            fade = []
            if hasattr(self, "rest"):
                fade = [self.rest.animate.set_stroke(opacity=1)]
            self.play(
                *self._out(*(self.steps if hasattr(self, "steps") else [])),
                *self._rewrite(words(("pente", EMERALD), ("= ?", TEXT))),
                *fade,
                glide(rig.green, 0),
                *self._title("Il faut deux points", AMBER),
                run_time=0.5,
            )
            ask = self._whole(self.eq)
            if hasattr(self, "rest"):
                self.remove(self.rest, self.start)
                self.add(self.curve, self.line, self.dot)
            # Avec un seul point, rien ne tient la droite.
            self.sfx("swish")
            span = max(self.time_to("deux points") - 0.15, 0.7)
            for angle, share in ((-0.75, 0.36), (0.38, 0.36), (-0.3, 0.28)):
                self.play(glide(rig.tilt, angle), run_time=span * share)
            self.until("deux points", lead=0.15)
            rig.h.set_value(WIDE)
            far = rig.far_dot()  # la droite suit déjà l'autre point : on garde son angle, puis on la bloque
            gap = np.arctan2(plane.df(A) * plane.sy, plane.sx) - np.arctan2(rig.rise * plane.sy, plane.sx)
            rig.tilt.increment_value(gap)
            self.sfx("clack")
            self.play(
                FadeIn(far, shift=0.8 * DOWN, rate_func=rate_functions.ease_in_quad),
                glide(rig.tilt, 0, EASE_OUT),
                run_time=0.45,
            )
            self.play(self._burst(far.get_center(), AMBER), run_time=0.4)
            self.until("ce qu'on a monté", lead=0.15)
            frac = word_frac("montée", "avancée")
            up, across = rig.up(), rig.across()
            self.sfx("tick")
            self.play(
                Create(up),
                FadeOut(ask, shift=0.2 * UP, rate_func=EARLY),
                FadeIn(frac[0], shift=0.2 * UP, rate_func=LATE),
                run_time=0.45,
            )
            self.until("par ce", lead=0.05)
            self.sfx("tick")
            self.play(Create(across), FadeIn(frac[1:], shift=0.2 * DOWN), run_time=0.5)
            self.eq = self._whole(frac)
            self.play(pulse(frac, 1.08), run_time=0.7)
        self.far_point, self.up, self.across = far, up, across

    def _resume_pair(self, h: float = WIDE) -> Rig:
        """Les deux points reliés, pour reprendre au milieu de l'acte 3."""
        rig = self._resume(general(), 0, 6.1, A, h)
        if not hasattr(self, "across"):
            self.far_point, self.up, self.across = rig.far_dot(), rig.up(), rig.across()
            self.add(self.up, self.across, self.far_point)
        return rig

    def _marks(self, rig: Rig) -> dict[str, Mobject]:
        """Les noms posés sur le dessin : `a` et `a + h` sous l'axe, `h` sous l'écart."""
        plane = rig.plane

        def under(x: float, drop: float = 0.37) -> np.ndarray:
            return plane.at(x) + drop * DOWN

        def middle() -> np.ndarray:
            a = rig.a.get_value()
            return plane.at((a + rig.far) / 2, plane.f(a)) + 0.36 * DOWN

        target = MathTex("a+", "h", font_size=50).set_stroke(width=1.4)
        target[1].set_color(AMBER)
        return {
            "a": self._tag(sym("a", TEXT, 54), lambda: under(rig.a.get_value())),
            "a+h": self._tag(target, lambda: under(rig.far) + 0.03 * UP),
            "h": self._tag(sym("h", AMBER, 54), middle),
        }

    def beat_06_ecart(self) -> None:
        rig = self._resume_pair()
        with self.say(VOIX[6]):
            marks = self.marks = self._marks(rig)
            self.play(
                self._trace(), *self._title("Une fonction f"), run_time=self.rt_to("une fonction", 1, low=0.5, high=0.9)
            )
            name = sym("f", CYAN, 64).move_to(rig.plane.on(5.35) + np.array([0.28, 0.42, 0]))
            self.sfx("pop")
            self.play(FadeIn(name, scale=0.4), run_time=0.4)
            self.until("un point a", lead=0.1)
            posts = [rig.post(), rig.post(True)]
            self.sfx("pop")
            self.play(Create(posts[0]), FadeIn(marks["a"], scale=0.4), pulse(self.dot, 1.5), run_time=0.45)
            self.until("et un autre", lead=0.1)
            self.sfx("pop")
            self.play(Create(posts[1]), pulse(self.far_point, 1.6), run_time=0.5)
            self._spare("c'est l'écart", self._burst(self.far_point.get_center(), AMBER), run_time=0.5)
            self.until("h{hache}, c'est", lead=0.2)
            self.sfx("tick")
            old = self.eq
            new = VGroup(
                bold("montée", 46, CYAN), old[1].copy() if old else word_frac("montée", "avancée")[1], sym("h", AMBER, 62)
            )
            base = old or word_frac("montée", "avancée")
            new[0].move_to(base[0])
            new[2].move_to(base[2])
            self._write(
                new,
                {0: 0, 1: 1},
                FadeIn(marks["h"], scale=0.4),
                FadeIn(marks["a+h"], scale=0.4),
                *self._title("h, l'écart", AMBER),
                run_time=0.5,
            )
            self.play(glide(rig.h, 2.9), run_time=0.5)
            self.play(glide(rig.h, 1.5), run_time=0.6)
            self.play(glide(rig.h, WIDE), run_time=0.45)
        self.name, self.posts = name, posts

    def beat_07_taux(self) -> None:
        rig = self._resume_pair()
        plane = rig.plane
        if not hasattr(self, "marks"):
            self.marks, self.posts = self._marks(rig), [rig.post(), rig.post(True)]
            self.name = sym("f", CYAN, 64).move_to(plane.on(5.35) + np.array([0.28, 0.42, 0]))
            self.eq = word_frac("montée", "avancée")
            self.add(*self.marks.values(), *self.posts, self.name, self.eq)
        with self.say(VOIX[7]):
            goal = rate()
            tall = plane.line(0, 0).copy().put_start_and_end_on(plane.at(A + WIDE), plane.on(A + WIDE))
            tall.set_stroke(CYAN, 13).set_z_index(2)
            short = tall.copy().put_start_and_end_on(plane.at(A), plane.on(A))
            old = self._whole(self.eq)
            self.sfx("tick")
            self.play(
                Create(tall),
                pulse(self.far_point, 1.5),
                FadeOut(old[0], shift=0.2 * UP, rate_func=EARLY),
                FadeOut(old[2], rate_func=EARLY),
                ReplacementTransform(old[1], goal[3]),
                *self._title("La différence"),
                run_time=0.5,
            )
            self.play(
                FadeIn(goal[0], target_position=plane.on(A + WIDE), scale=0.3),
                pulse(tall, 1.03),
                run_time=self.rt_to("moins la", 0.75, low=0.5, high=0.8),
            )
            self.until("moins la", lead=0.15)
            self.sfx("tick")
            self.play(FadeIn(goal[1], scale=0.4), Create(short), pulse(self.dot, 1.5), run_time=0.45)
            self.play(
                FadeIn(goal[2], target_position=plane.on(A), scale=0.3),
                pulse(short, 1.03),
                run_time=self.rt_to("le tout", 0.7, low=0.45, high=0.8),
            )
            self._spare("le tout", pulse(self.up, 1.15), run_time=0.45)
            self.until("divisé par", lead=0.1)
            self.sfx("clack")
            self.play(ReplacementTransform(self.marks["h"].copy().clear_updaters(), goal[4]), run_time=0.5)
            self.eq = self._whole(goal)
            self.until("c'est le taux", lead=0.15)
            self.sfx("lock_click")
            self.play(
                FadeOut(tall, rate_func=EARLY),
                FadeOut(short, rate_func=EARLY),
                pulse(goal, 1.08),
                *self._title("Taux d'accroissement", AMBER),
                run_time=0.6,
            )
            self._spare(
                "la pente", pulse(self.title, 1.06), run_time=min(max(self.time_to("la pente") - 0.15, 0.4), 0.9)
            )
            self.until("la pente", lead=0.15)
            self.play(self._shine(self.line), run_time=0.9)
            self.play(pulse(self.dot, 1.5), pulse(self.far_point, 1.5), run_time=0.7)

    def _resume_rate(self) -> Rig:
        """La fin du beat 7 : les deux points, leurs noms et la formule du taux."""
        rig = self._resume_pair()
        if not hasattr(self, "marks"):
            self.marks, self.posts = self._marks(rig), [rig.post(), rig.post(True)]
            self.name = sym("f", CYAN, 64).move_to(rig.plane.on(5.35) + np.array([0.28, 0.42, 0]))
            self.eq = rate()
            self.add(*self.marks.values(), *self.posts, self.name, self.eq)
        return rig

    def beat_08_zero(self) -> None:
        rig = self._resume_rate()
        plane, marks = rig.plane, self.marks
        with self.say(VOIX[8]):
            wanted = plane.line(A, plane.df(A), 1.5, EMERALD).set_z_index(2)
            self.play(pulse(marks["a"], 1.01), pulse(self.dot, 1.6), run_time=0.5)
            self.until("la pente au", lead=0.1)
            self.sfx("pop")
            self.play(
                FadeIn(wanted, scale=0.3), *self._title("La pente au point a ?", EMERALD), run_time=0.5
            )
            self._spare("Pourquoi", pulse(wanted, 1.25), run_time=0.7)
            self.until("Pourquoi", lead=0.25)
            self.play(FadeOut(wanted, rate_func=EARLY), *self._title("Et avec h = 0 ?", AMBER), run_time=0.5)
            # Tout ce qui dépend du second point s'efface avec l'écart.
            self._drift("h{hache} égal", glide(rig.h, 1.6), lead=0.3)
            self.until("h{hache} égal", lead=0.25)
            self.sfx("swish")
            gone = self._out(marks["h"], marks["a+h"], self.posts[1], rate_func=QUICK)
            self.play(glide(rig.h, 0.02, rate_functions.ease_in_quad), *gone, run_time=0.7)
            held = plane.slope(A, 0.02)
            self.remove(self.up, self.across)
            self.sfx("thud")
            self.remove(self.line)
            rig.h.set_value(0)
            loose = ValueTracker(0)
            spin = always_redraw(lambda: plane.line(A, held, 20, AMBER, tilt=loose.get_value()).set_z_index(1))
            self.add(spin)
            self.play(self._burst(self.dot.get_center(), AMBER), glide(loose, -0.5), run_time=0.4)
            self._drift("On aurait", glide(loose, 0.2), lead=0.3)
            self.until("On aurait", lead=0.25)
            zero = row(Frac([("f(a)", CYAN), "-", ("f(a)", CYAN)], [("0", CORAL)]), size=54)
            self._write(zero, {0: 0, 1: 1, 2: 2, 3: 3}, glide(loose, 0.55), run_time=0.45)
            self.until("zéro divisé", lead=0.1)
            self.sfx("tick")
            void = row(Frac([("0", CORAL)], [("0", CORAL)]), size=70)
            self._write(void, {3: 1, 4: 2}, glide(loose, -0.9), run_time=0.45)
            self._spare("et ça ne", pulse(void, 1.15), glide(loose, 0.3), run_time=0.6)
            self._drift("ça ne donne", glide(loose, -0.5), lead=0.15)
            self.until("ça ne donne", lead=0.1)
            self.sfx("thud")
            spin.clear_updaters()
            self.play(
                FadeOut(spin, rate_func=LEAVE),
                pulse(void, 1.25),
                *self._title("Impossible", CORAL),
                run_time=0.55,
            )
            self.play(void.animate(rate_func=there_and_back).rotate(PI / 16), pulse(self.dot, 1.4), run_time=0.8)

    def beat_09_tangente(self) -> None:
        rig = self._resume_rate()
        plane = rig.plane
        rig.green.set_value(0)
        rig.reach.set_value(20)
        with self.say(VOIX[9]):
            rig.h.set_value(0.05)
            self.remove(self.far_point, self.line, self.dot, self.up, self.across)
            for mob in (self.marks["h"], self.marks["a+h"], self.posts[1]):
                self.remove(mob)
            self.line, self.far_point, self.dot = rig.line(), rig.far_dot(), rig.near_dot()
            self.up, self.across = rig.up(), rig.across()
            second = rig.post(True)
            self.marks |= {k: v for k, v in self._marks(rig).items() if k != "a"}
            self.add(self.line, self.up, self.across, self.far_point, self.dot)
            self.sfx("swish")
            self._write(
                rate(),
                None,
                glide(rig.h, WIDE, EASE_OUT),
                *self._title("h s'approche de 0", AMBER),
                run_time=0.6,
            )
            self.play(FadeIn(self.marks["a+h"]), FadeIn(self.marks["h"]), FadeIn(second), run_time=0.2)
            self.add(self.marks["a+h"], self.marks["h"], second)
            self.sfx("tick")
            self.play(glide(rig.h, 1.3, EASE_OUT), run_time=self.rt_to("sans l'atteindre", 0.5, high=0.8))
            self.sfx("tick")
            self.play(
                glide(rig.h, 0.38, EASE_OUT),
                *self._out(self.marks["h"], self.marks["a+h"], second, rate_func=QUICK),
                run_time=self.rt_to("sans l'atteindre", 0.9, high=0.8),
            )
            self.until("sans l'atteindre", lead=0.05)
            self.play(pulse(self.far_point, 1.4), pulse(self.dot, 1.4), run_time=0.5)  # encore deux points
            self._drift("La droite", glide(rig.h, 0.3), lead=0.35)
            self.until("La droite", lead=0.3)
            self.play(glide(rig.h, WIDE), run_time=0.5)
            self.play(self._shine(self.line), run_time=self.rt_to("pivote", 0.55, low=0.5, high=0.9))
            # La droite laisse une trace à chaque étape : on la voit pivoter.
            fan = VGroup(*(plane.line(A, plane.slope(A, h), 20, AMBER, 4) for h in (2.0, 1.5, 1.05, 0.65, 0.3)))
            fan.set_stroke(opacity=0.45).set_z_index(0)
            self.until("pivote", lead=0.3)
            self.sfx("swish")
            self.play(
                glide(rig.h, 0.24),
                LaggedStart(*(FadeIn(line, run_time=0.2) for line in fan), lag_ratio=0.7),
                run_time=self.rt_to("la tangente", 0.7, low=0.8, high=1.3),
            )
            self.until("la tangente", lead=0.25)
            self.sfx("lock_click")
            self.play(
                glide(rig.h, 0.02),
                glide(rig.green, 1),
                FadeOut(fan),
                *self._title("La tangente", EMERALD),
                run_time=0.55,
            )
            self.remove(self.up, self.across)
            self.play(self._burst(self.dot.get_center()), run_time=0.5)
            self.play(self._shine(self.line), run_time=0.7)

    def beat_10_limite(self) -> None:
        rig = self._resume_rate()
        plane = rig.plane
        with self.say(VOIX[10]):
            # La marche de 1 du beat 4 : sa hauteur est le taux.
            self.remove(self.up, self.across)
            rig.h.set_value(max(rig.h.get_value(), 0.02))
            flat = plane.line(A, 0, 0.01, TEXT, 7).put_start_and_end_on(plane.on(A), plane.at(A + 1, plane.f(A)))
            foot = plane.at(A + 1, plane.f(A))

            def top() -> np.ndarray:
                return foot + rig.rise * plane.sy * UP

            bar = always_redraw(lambda: flat.copy().put_start_and_end_on(foot, top()).set_stroke(rig.tint(), 11))
            one = sym("1", TEXT).move_to(plane.at(A + 0.5, plane.f(A)) + 0.33 * DOWN)
            tag = self._tag(
                pill(bold("taux", 32, AMBER), AMBER), lambda: np.array([foot[0] + 0.82, (foot[1] + top()[1]) / 2, 0])
            )
            self.play(
                glide(rig.h, WIDE),
                glide(rig.green, 0),
                FadeIn(flat),
                FadeIn(one),
                *self._title("La limite du taux", AMBER),
                run_time=0.45,
            )
            self.remove(self.dot)
            self.add(bar.update(), tag.update(), self.dot)
            # Le repère : la hauteur dont le taux s'approche, sans la dépasser.
            level = plane.on(A)[1] + plane.df(A) * plane.sy
            mark = dashes((foot[0] - 0.56, level, 0), (foot[0] + 0.3, level, 0), EMERALD, 6, count=4)
            word = bold("limite", 29, EMERALD).next_to(mark, LEFT, buff=0.06)
            goal = VGroup(mark, word)
            self.sfx("tick")
            self.play(
                glide(rig.h, 0.3, EASE_OUT),
                FadeIn(mark, rate_func=LATE),
                run_time=self.rt_to("on l'appelle", 0.9, low=0.8, high=1.5),
            )
            self.until("on l'appelle", lead=0.05)
            limit = limit_rate()
            middle = limit[2:].copy().move_to(EQUATION_POS)  # centré tant que « f'(a) = » n'est pas là
            self.sfx("tick")
            old = self._whole(self.eq)
            self.play(
                glide(rig.h, 0.02),
                *(ReplacementTransform(a, b) for a, b in zip(old, middle[1:], strict=True)),
                FadeIn(middle[0], shift=0.3 * RIGHT, rate_func=LATE),
                FadeIn(word, shift=0.2 * RIGHT, rate_func=LATE),
                run_time=0.55,
            )
            self._drift("c'est la dérivée", pulse(middle[0], 1.08), pulse(word, 1.15), lead=0.25)
            self.until("c'est la dérivée", lead=0.2)
            self.sfx("lock_click")
            self.play(
                *(ReplacementTransform(a, b) for a, b in zip(middle, limit[2:], strict=True)),
                FadeIn(limit[:2], shift=0.3 * RIGHT, rate_func=LATE),
                glide(rig.green, 1),
                FadeOut(tag.clear_updaters(), scale=0.6),
                *self._title("La dérivée au point a", EMERALD),
                run_time=0.5,
            )
            self.eq = self._whole(limit)
            self.play(pulse(limit, 1.03), run_time=0.5)
            self._drift("la pente de", pulse(bar, 1.08), lead=0.2)
            self.until("la pente de", lead=0.15)
            self.sfx("chime_warm")
            self.play(
                self._shine(self.line),
                FadeOut(goal),
                run_time=0.7,
            )
            self.play(pulse(bar.clear_updaters(), 1.08), self._burst(self.dot.get_center()), run_time=0.8)
        self.leftovers = [flat, bar, one, self.name, self.marks["a"], self.posts[0], self.far_point]

    # ========================= ACTE 4 : application à x² =========================

    def beat_11_remplacer(self) -> None:
        plane = square_zoom()
        with self.say(VOIX[11]):
            if hasattr(self, "rig"):
                self.line.clear_updaters()
                self.dot.clear_updaters()
                where = [self.line, self.dot, *self.leftovers, self.eq]
            else:
                start = general()
                self.axes, self.curve = start.axes(), start.curve(0, 6.1)
                self.title = Badge("La dérivée", EMERALD, 40).move_to(TITLE_POS)
                self.add(self.axes, self.curve, self.title)
                where = []
            outs = self._out(*where)
            self.eq = None
            square = row([("f(x)", CYAN), "=", ("x^2", CYAN)], size=64)
            self.sfx("whoosh_soft")
            self.play(
                *outs,
                Transform(self.curve, plane.curve(0, 4.19)),
                Transform(self.axes, plane.axes()),
                *self._title("Essayons avec x²"),
                *self._rewrite(square),
                run_time=0.9,
            )
            self._whole(square)
            self._spare("au point trois", self._trace(), run_time=0.6)
            rig = self.rig = Rig(plane, 3.0, 1.0)
            self.until("au point trois", lead=0.15)
            self.dot = rig.near_dot()
            posts = [rig.post(), rig.post(True)]
            three = sym("3", TEXT, 54).move_to(plane.at(3) + 0.37 * DOWN)
            self.sfx("pop")
            self.play(FadeIn(self.dot, scale=0.3), Create(posts[0]), FadeIn(three, scale=0.4), run_time=0.45)
            self._spare("On remplace", self._burst(self.dot.get_center(), TEXT), run_time=0.5)
            self.until("On remplace", lead=0.15)
            self._write(row([("f(3)", CYAN), "=", ("3^2", CYAN)], size=64), {1: 1}, run_time=0.5)
            self._drift("neuf", pulse(three, 1.4), pulse(self.dot, 1.5), lead=0.2)
            self.until("neuf", lead=0.15)
            nine = self._height(plane, 3, sym("9", CYAN, 54))
            self.sfx("tick")
            self._write(
                row([("f(3)", CYAN), "=", ("3^2", CYAN), "=", ("9", CYAN)], size=64),
                {0: 0, 1: 1, 2: 2},
                FadeIn(nine, shift=0.5 * LEFT),
                run_time=0.45,
            )
            self.play(pulse(self.eq, 1.06), run_time=0.45)
            self._drift("Puis par", pulse(nine[1], 1.15), lead=0.2)
            self.until("Puis par", lead=0.15)
            self.far_point = rig.far_dot()
            there = MathTex("3+", "h", font_size=50).set_stroke(width=1.4)
            there[1].set_color(AMBER)
            self._tag(there, lambda: plane.at(rig.far) + 0.36 * DOWN)
            self.sfx("pop")
            self._write(
                row([("f(3+h)", CYAN), "=", (r"\;?", CYAN)], size=64),
                {1: 1},
                FadeIn(self.far_point, scale=0.3),
                Create(posts[1]),
                FadeIn(there, scale=0.4),
                run_time=0.5,
            )
            second = ": trois plus{plusse} h"
            if self.time_to(second) > 0.9:
                self.play(glide(rig.h, 0.7), run_time=self.rt_to(second, 0.4, low=0.4, high=0.6))
                self.play(glide(rig.h, 1.0), run_time=self.rt_to(second, 0.7, low=0.4, high=0.6))
            self.until(second, lead=0.0)
            value = MathTex("(3+", "h", ")^2", font_size=46, color=CYAN).set_stroke(width=1.4)
            value[1].set_color(AMBER)
            tall = self._height(plane, 4, value)
            self.sfx("tick")
            self._write(
                row([("f(3+h)", CYAN), "=", ("(3+h)^2", CYAN)], size=64),
                {0: 0, 1: 1},
                FadeIn(tall, shift=0.5 * LEFT),
                run_time=0.5,
            )
            self._drift("le tout", pulse(there, 1.15), self._burst(self.far_point.get_center(), AMBER), lead=0.15)
            self.until("le tout", lead=0.05)
            self.play(pulse(self.eq, 1.03), pulse(tall[1], 1.12), run_time=0.6)
            # Le taux s'assemble pendant la respiration, prêt à être développé.
            self.line, self.up, self.across = rig.line(), rig.up(), rig.across()
            gap = self._tag(
                sym("h", AMBER, 54),
                lambda: plane.at((3 + rig.far) / 2, 9) + 0.34 * DOWN,
            )
            self.sfx("clack")
            start = row(Frac([("(3+h)^2", CYAN), "-", ("9", CYAN)], [("h", AMBER)]), size=60)
            self._write(
                start,
                {2: 0},
                FadeIn(self.line),
                FadeIn(self.across),
                FadeIn(self.up),
                FadeIn(gap, scale=0.4),
                *self._title("Le taux", AMBER),
                run_time=0.6,
            )
            self.add(self.line, self.across, self.up, self.far_point, self.dot)
        self.posts, self.named = posts, [three, there, gap, nine, tall]

    def _height(self, plane: Plane, x: float, name: Mobject) -> VGroup:
        """Hauteur du point `x` reportée sur l'axe vertical, avec sa valeur."""
        y = plane.on(x)[1]
        dash = VGroup(
            *(
                plane.line(0, 0, 0.01, CYAN, 4).put_start_and_end_on((s, y, 0), (s + 0.12, y, 0))
                for s in np.arange(plane.at(0)[0] + 0.1, plane.on(x)[0] - 0.25, 0.26)
            )
        ).set_stroke(opacity=0.65)
        label = pill(name, CYAN)
        return VGroup(dash, label.move_to((plane.at(0)[0] + 0.25 + label.width / 2, y, 0)))

    def beat_12_calcul(self) -> None:
        if not hasattr(self, "named"):
            self._resume_square()
        rig = self.rig
        three, there, gap, nine, tall = self.named
        with self.say(VOIX[12]):
            # On développe : le carré se déplie en trois morceaux.
            whole = self._whole(self.eq)
            spread = row(
                Frac(
                    [("9", CYAN), "+", ("6h", AMBER), "+", ("h^2", AMBER), "-", ("9", CYAN)],
                    [("h", AMBER)],
                ),
                size=60,
            )
            self.sfx("tick")
            opened = whole[0].copy()
            self.add(opened)
            self.remove(whole[0])
            self.play(
                FadeOut(opened, rate_func=EARLY, scale=1.25),
                LaggedStart(*(FadeIn(spread[k], scale=0.5) for k in range(5)), lag_ratio=0.15, rate_func=ARRIVE),
                *(ReplacementTransform(whole[a], spread[b]) for a, b in ((1, 5), (2, 6), (3, 7), (4, 8))),
                *self._title("On développe", AMBER),
                run_time=0.75,
            )
            self.eq = self._whole(spread)
            self._drift("on enlève", LaggedStart(*(pulse(spread[k], 1.15) for k in (0, 2, 4)), lag_ratio=0.3), lead=0.15)
            self.until("on enlève", lead=0.1)
            self.sfx("swish")
            nines = VGroup(spread[0], spread[6])
            self.play(nines.animate.set_color(CORAL).scale(1.15), FadeOut(nine, tall), run_time=0.3)
            lean = row(Frac([("6h", AMBER), "+", ("h^2", AMBER)], [("h", AMBER)]), size=64)
            self._write(lean, {2: 0, 3: 1, 4: 2, 7: 3, 8: 4}, run_time=0.45)
            self.until("on divise", lead=0.1)
            # Chaque terme contient un h : on le met devant, puis il s'en va avec celui du bas.
            factor = row(
                Frac([("h", AMBER), "(", ("6", EMERALD), "+", ("h", AMBER), ")"], [("h", AMBER)]), size=64
            )
            self._write(factor, {1: 3, 3: 6, 4: 7}, run_time=0.45)
            out = VGroup(factor[0], factor[7])
            self.sfx("tick")
            self.play(out.animate.set_color(CORAL), run_time=0.3)
            self._drift("ça donne", pulse(out[0], 1.3), pulse(out[1], 1.3), lead=0.25)
            six = row([("6", EMERALD), "+", ("h", AMBER)], size=72)
            self.until("ça donne", lead=0.2)
            self.sfx("clack")
            self._write(six, {2: 0, 3: 1, 4: 2}, *self._title("Il reste 6 + h", AMBER), run_time=0.5)
            self.play(pulse(six, 1.1), run_time=0.6)
            self._drift("Quand h", pulse(six[2], 1.3), glide(rig.h, 0.8), lead=0.15)
            self.until("Quand h", lead=0.1)
            # h fond : sa valeur s'affiche pendant que les deux points se rejoignent.
            labels = self._out(gap, there, self.posts[1], rate_func=QUICK)
            self.sfx("swish")
            self._write(
                row([("6", EMERALD), "+", ("0{,}1", AMBER)], size=72),
                {0: 0, 1: 1, 2: 2},
                glide(rig.h, 0.35),
                *labels,
                run_time=0.5,
            )
            self.until("de zéro", lead=0.3)
            self._write(
                row([("6", EMERALD), "+", ("0{,}01", AMBER)], size=72),
                {0: 0, 1: 1, 2: 2},
                glide(rig.h, 0.1),
                run_time=0.45,
            )
            self.until("il reste", lead=0.1)
            self.sfx("lock_click")
            self._write(
                row([("f'(3)", EMERALD), "=", ("6", EMERALD)], size=72),
                {0: 2, 1: 1},
                glide(rig.h, 0.02),
                glide(rig.green, 1),
                *self._title("La dérivée en 3", EMERALD),
                run_time=0.5,
            )
            self.remove(self.up, self.across)
            self.play(self._burst(self.dot.get_center()), pulse(self.eq, 1.1), run_time=0.7)
            self.play(self._shine(self.line), run_time=0.6)
        self.named = [three, self.posts[0], self.far_point]

    def _resume_square(self) -> None:
        """La fin du beat 11, quand on ne rend que la suite."""
        plane = square_zoom()
        rig = self._resume(plane, 0, 4.19, 3.0, 1.0)
        self.up, self.across, self.far_point = rig.up(), rig.across(), rig.far_dot()
        self.posts = [rig.post(), rig.post(True)]
        value = MathTex("(3+", "h", ")^2", font_size=46, color=CYAN)
        self.named = [
            sym("3", TEXT, 54).move_to(plane.at(3) + 0.37 * DOWN),
            sym("3+h", TEXT).move_to(plane.at(4) + 0.36 * DOWN),
            sym("h", AMBER, 54).move_to(plane.at(3.5, 9) + 0.34 * DOWN),
            self._height(plane, 3, sym("9", CYAN, 54)),
            self._height(plane, 4, value),
        ]
        self.eq = row(Frac([("(3+h)^2", CYAN), "-", ("9", CYAN)], [("h", AMBER)]), size=60)
        self.add(self.up, self.across, self.far_point, *self.posts, *self.named, self.eq)

    def beat_13_fonction(self) -> None:
        plane = square_whole()
        with self.say(VOIX[13]):
            if hasattr(self, "rig"):
                self.line.clear_updaters()
                self.dot.clear_updaters()
                outs = self._out(*self.named)
            else:
                self._resume(square_zoom(), 0, 4.19, 3.0)
                self.line.clear_updaters()
                self.dot.clear_updaters()
                outs, self.eq = [], row([("f'(3)", EMERALD), "=", ("6", EMERALD)], size=72)
                self.add(self.eq)
            rig = self.rig = Rig(plane, 3.0)
            rig.signed = True
            rig.reach.set_value(1.5)
            any_x = row(Frac([("(x+h)^2", CYAN), "-", ("x^2", CYAN)], [("h", AMBER)]), size=60)
            self.sfx("swish")
            self.play(
                *outs,
                Transform(self.curve, plane.curve(-3.2, 3.2)),
                Transform(self.axes, plane.axes()),
                Transform(self.line, plane.line(3, 6, 1.5, EMERALD)),
                Transform(self.dot, point(plane.on(3))),
                *self._rewrite(any_x),
                *self._title("N'importe quel x"),
                run_time=0.8,
            )
            self._whole(any_x)
            self.remove(self.line, self.dot)
            self.line, self.dot = rig.line(), rig.near_dot()
            self.add(self.line, self.dot)
            post = rig.post()
            name = self._tag(sym("x", TEXT, 54), lambda: plane.at(rig.a.get_value()) + 0.34 * DOWN)
            self.add(post, name)
            self.play(glide(rig.a, 2.0), run_time=self.rt_to("le même", 0.8, low=0.4, high=0.9))
            self.until("le même", lead=0.1)
            self.sfx("tick")
            self._write(
                row([("2x", EMERALD), "+", ("h", AMBER)], size=72), {0: 0, 1: 1, 4: 2}, glide(rig.a, 1.2), run_time=0.5
            )
            self.until("deux x{ixe}", lead=0.2)
            self.sfx("tick")
            self._write(row([("f'(x)", EMERALD), "=", ("2x", EMERALD)], size=72), {0: 2, 1: 1}, run_time=0.45)
            self.play(pulse(self.eq, 1.08), glide(rig.a, 1.9), run_time=self.rt_to("Cette formule", 0.6, high=0.9))
            self._drift("Cette formule", glide(rig.a, 1.0), lead=0.1)
            self.until("Cette formule", lead=0.1)
            # La pente se lit partout : 2 en x = 1, 4 en x = 2, 6 en x = 3, comme dans le calcul.
            left = max(self.time_to("c'est la fonction") - 0.1, 1.2)
            tag = None
            for x in (1, 2, 3):
                new = self._slope_tag(plane, x)
                leaving = tag or name.clear_updaters()
                self.sfx("tick", time_offset=0.15)
                self.play(
                    FadeOut(leaving, rate_func=EARLY), FadeIn(new, rate_func=LATE), glide(rig.a, x), run_time=left / 3
                )
                tag = new
            self.until("c'est la fonction", lead=0.1)
            self.sfx("lock_click")
            self.play(
                pulse(self.eq, 1.1),
                pulse(tag[0], 1.1),
                *self._title("La fonction dérivée", EMERALD),
                run_time=0.6,
            )
            self.play(self._trace(EMERALD), run_time=0.9)
        self.tag, self.post_x = tag, post

    def _slope_tag(self, plane: Plane, x: int) -> VGroup:
        """« 2 × 3 = 6 » au creux de la courbe, et le nombre `x` sous l'axe."""
        text = MathTex("2", r"\times", str(x), "=", str(2 * x), font_size=46, color=TEXT).set_stroke(width=1.3)
        text[0].set_color(EMERALD)
        text[4].set_color(EMERALD)
        number = sym(str(x), TEXT, 54).move_to(plane.at(x) + 0.34 * DOWN)
        return VGroup(pill(text, EMERALD).move_to(plane.at(0, 6)), number)

    def beat_14_image_finale(self) -> None:
        if not hasattr(self, "tag"):
            plane = square_whole()
            rig = self._resume(plane, -3.2, 3.2, 3.0)
            rig.signed = True
            rig.reach.set_value(1.5)
            self.eq = row([("f'(x)", EMERALD), "=", ("2x", EMERALD)], size=72)
            self.tag, self.post_x = self._slope_tag(plane, 3), rig.post()
            self.add(self.eq, self.tag, self.post_x)
        rig, plane = self.rig, self.rig.plane
        low, high = -2.9, 2.9
        # Chaque position de la tangente laisse sa trace : ensemble, elles dessinent la courbe.
        spots = np.linspace(low, high, 24)  # nombre pair : aucune trace ne recouvre l'axe
        traces = VGroup(
            *(plane.line(x, 2 * x, 20, sign_color(2 * x), 3.5).set_stroke(opacity=0) for x in spots)
        ).set_z_index(-2)
        seen = ValueTracker(low - 1)

        def reveal(group: VGroup) -> None:
            for x, line in zip(spots, group, strict=True):
                line.set_stroke(opacity=0.5 * float(np.clip((seen.get_value() - x) / 0.25, 0, 1)))

        with self.say(VOIX[14]):
            self.sfx("swish")
            self.play(
                glide(rig.a, low),
                *self._out(self.tag),
                *self._title("À gauche de zéro", CORAL),
                run_time=0.8,
            )
            name = self._tag(sym("x", TEXT, 54), lambda: plane.at(rig.a.get_value()) + 0.34 * DOWN)
            traces.add_updater(reveal)
            self.add(traces, name)
            self.until("deux x{ixe}", lead=0.1)
            self.sfx("thud")
            self._write(
                row([("2x", CORAL), "<", "0"], size=72),
                {2: 0, 1: 1},
                glide(rig.a, -2.5),
                glide(seen, -2.5),
                run_time=0.5,
            )
            self._drift("la courbe descend", glide(rig.a, -2.1), glide(seen, -2.1), lead=0.3)
            self.until("la courbe descend", lead=0.25)
            self.play(
                glide(rig.a, -0.7), glide(seen, -0.7), run_time=min(max(self.time_to("En zéro") - 0.45, 0.8), 1.8)
            )
            self.until("En zéro", lead=0.35)
            self.sfx("tick")
            self._write(
                row(["2x", "=", "0"], size=72),
                {0: 0, 1: 1, 2: 2},
                glide(rig.a, 0),
                glide(seen, 0),
                *self._title("À plat", TEXT),
                run_time=0.55,
            )
            self.play(
                self._burst(self.dot.get_center(), TEXT), pulse(self.eq, 1.1), run_time=self.rt_to("À droite", 0.6, high=0.7)
            )
            self._drift("À droite", self._shine(self.line, MUTED), lead=0.25)
            self.until("À droite", lead=0.2)
            self._write(
                row([("2x", EMERALD)], size=72),
                {0: 0},
                glide(rig.a, 0.6),
                glide(seen, 0.6),
                *self._title("À droite de zéro", EMERALD),
                run_time=0.5,
            )
            self.until("deux x{ixe}", lead=0.1)
            self.sfx("tick")
            self._write(
                row([("2x", EMERALD), ">", "0"], size=72),
                {0: 0},
                glide(rig.a, 1.0),
                glide(seen, 1.0),
                run_time=0.5,
            )
            self._drift("elle monte", pulse(self.eq, 1.08), glide(rig.a, 1.3), glide(seen, 1.3), lead=0.5)
            self.until("elle monte", lead=0.45)
            self.play(glide(rig.a, high), glide(seen, high + 0.4), run_time=1.2)
            self.sfx("chime_warm")
            final = row([("f'(x)", EMERALD), "=", ("2x", EMERALD)], size=72)
            self._write(
                final,
                {0: 2, 1: 1},
                *self._title("La dérivée", EMERALD),
                *self._out(name, self.post_x),
                self._burst(self.dot.get_center()),
                run_time=0.6,
            )
            self.play(pulse(final, 1.1), self._trace(TEXT, 14), run_time=0.9)
