"""Pièces de l'épisode 7 : noyaux en billes, Soleil, balance, vallée du fer, centrale, train de charbon.

Un noyau garde les mêmes billes du début à la fin d'une réaction : on les déplace, on n'en crée pas.
"""

from functools import lru_cache

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    PI,
    RIGHT,
    TAU,
    UP,
    Animation,
    Arrow,
    Circle,
    Dot,
    Ellipse,
    FadeOut,
    Flash,
    Line,
    MathTex,
    Mobject,
    Polygon,
    RoundedRectangle,
    Text,
    Triangle,
    UpdateFromAlphaFunc,
    VGroup,
    VMobject,
)
from scipy.interpolate import PchipInterpolator
from scipy.optimize import linear_sum_assignment

from core.theme import (
    AMBER,
    BG,
    BORDER,
    CORAL,
    CYAN,
    EMERALD,
    EQUATION_POS,
    FONT,
    MUTED,
    SMOOTH,
    SURFACE,
    TEXT,
    fit_safe,
    shade,
)

GOLDEN = PI * (3 - np.sqrt(5))


# --- Textes -------------------------------------------------------------------------------------
def bold(content: str, size: float, color: str = TEXT) -> Text:
    return Text(content, font=FONT, weight="BOLD", font_size=size, color=color)


def tex(*parts: tuple[str, str], font_size: float = 60) -> MathTex:
    """Équation active. Chaque morceau (TeX, couleur) se manipule séparément."""
    eq = MathTex(*(t for t, _ in parts), font_size=font_size)
    for sub, (_, color) in zip(eq, parts, strict=True):
        sub.set_color(color)
    return fit_safe(eq.set_stroke(width=1.4)).move_to(EQUATION_POS)


def chain(*words: tuple[str, str], size: float = 38, buff: float = 0.2) -> VGroup:
    """Mots de couleurs différentes sur une ligne, à l'étage de l'équation. « → » devient une flèche."""
    parts = VGroup()
    for word, color in words:
        if word in "→←":
            way = RIGHT if word == "→" else LEFT
            parts.add(pointer(0.4 * -way, 0.4 * way, color, 6))
        else:
            parts.add(bold(word, size, color))
    parts.arrange(RIGHT, buff=buff)
    middle = 0.0036 * size  # mi-hauteur des minuscules
    for (word, _), part in zip(words, parts, strict=True):
        part.shift(-(part.get_y() if word in "→←+=>" else _baseline(part, word) + middle) * UP)
    return fit_safe(parts).move_to(EQUATION_POS)


def _baseline(text: Text, word: str) -> float:
    """Hauteur du bas des lettres sans jambage : des mots côte à côte s'alignent dessus."""
    letters = word.replace(" ", "")
    return next(m.get_bottom()[1] for m, c in zip(text.submobjects, letters, strict=True) if c not in "gjpqy,;'−")


def pointer(start, end, color: str = TEXT, width: float = 7) -> Arrow:
    return Arrow(
        np.array(start, dtype=float),
        np.array(end, dtype=float),
        buff=0,
        color=color,
        stroke_width=width,
        max_tip_length_to_length_ratio=0.4,
        max_stroke_width_to_length_ratio=20,
        tip_length=0.24,
    )


def pill(content: str, color: str, size: float = 32) -> VGroup:
    """Texte dans une pastille de la même couleur."""
    inside = bold(content, size, color)
    height = 0.0175 * size
    box = RoundedRectangle(
        width=inside.width + 0.4,
        height=height,
        corner_radius=height / 2,
        fill_color=SURFACE,
        fill_opacity=1,
        stroke_color=color,
        stroke_width=3,
    )
    return VGroup(box, inside.move_to(box)).set_z_index(9)


@lru_cache
def _glyph(char: str, size: float, color: str) -> Text:
    return bold(char, size, color)


def number(value: float, size: float = 34, color: str = TEXT, unit: str = "t") -> VGroup:
    """« − 17 234 561 t » : composé chiffre par chiffre, donc assez rapide pour être refait à chaque image."""
    text = f"− {value:,.0f} {unit}".replace(",", " ")
    width, cells, x = _glyph("0", size, color).width * 1.12, VGroup(), 0.0
    middle = _glyph("0", size, color).height / 2
    for char in text:
        if char == " ":
            x += 0.45 * width
            continue
        cell = _glyph(char, size, color).copy()
        cell.move_to((x + width / 2, 0 if char == "−" else cell.height / 2 - middle, 0))
        cells.add(cell)
        x += width
    return cells


# --- Billes et noyaux ---------------------------------------------------------------------------
def ball(kind: str, r: float) -> VGroup:
    """Proton (`p`, CYAN) ou neutron (`n`, MUTED)."""
    color = CYAN if kind == "p" else MUTED
    disc = Circle(radius=r, fill_color=shade(color, 0.08), fill_opacity=1, stroke_color=shade(color, 0.62))
    disc.set_stroke(width=min(3.2, 26 * r))
    if r < 0.15:
        return VGroup(disc)
    shine = Ellipse(width=0.42 * r, height=0.28 * r, stroke_width=0, fill_color=TEXT, fill_opacity=0.55)
    return VGroup(disc, shine.rotate(PI / 4).move_to((-0.38 * r, 0.42 * r, 0)))


@lru_cache
def _unit_pack(count: int) -> tuple[tuple[float, float], ...]:
    small = {
        1: [(0, 0)],
        2: [(-0.8, 0), (0.8, 0)],
        3: [(-0.8, -0.45), (0.8, -0.45), (0, 0.9)],
        4: [(-0.85, 0), (0.85, 0), (0, 0.85), (0, -0.85)],
    }
    if count in small:
        return tuple(small[count])
    spots = [
        (0.86 * np.sqrt(k + 0.5) * np.cos(k * GOLDEN), 0.86 * np.sqrt(k + 0.5) * np.sin(k * GOLDEN))
        for k in range(count)
    ]
    return tuple(reversed(spots))  # le bord d'abord : les billes du centre passent devant


def pack(count: int, r: float, where=ORIGIN) -> np.ndarray:
    """Centres de `count` billes de rayon `r` serrées en grappe."""
    flat = np.array(_unit_pack(count)) * r
    return np.column_stack([flat, np.zeros(count)]) + np.array(where, dtype=float)


def pack_radius(count: int, r: float) -> float:
    return float(np.linalg.norm(_unit_pack(count), axis=1).max() + 1) * r


def shiver(nucleus: "Nucleus", dt: float) -> None:
    """Les billes frémissent : un noyau n'est jamais immobile."""
    nucleus.clock += dt
    size = 0.13 * nucleus.submobjects[0].width / 2
    for k, mob in enumerate(nucleus.submobjects):
        fresh = size * np.array([np.sin(9 * nucleus.clock + 2.1 * k), np.cos(7.6 * nucleus.clock + 1.3 * k), 0])
        mob.shift(fresh - mob.jitter)
        mob.jitter = fresh


class Nucleus(VGroup):
    """Billes `kinds` (« ppnn ») posées en `spots`. `go` les déplace une par une."""

    def __init__(self, kinds: str, r: float, spots: np.ndarray | None = None, where=ORIGIN) -> None:
        self.kinds, self.r, self.clock = kinds, r, 0.0
        spots = pack(len(kinds), r, where) if spots is None else spots
        super().__init__(*(ball(kind, r).move_to(spot) for kind, spot in zip(kinds, spots, strict=True)))
        for mob in self.submobjects:
            mob.jitter = np.zeros(3)
        self.add_updater(shiver)

    def discs(self, kind: str) -> list[Mobject]:
        return [mob for mob, k in zip(self.submobjects, self.kinds, strict=True) if k == kind]

    def swell(self, kind: str = "pn", scale: float = 1.3, **kwargs) -> Animation:
        """Les billes de cette sorte grossissent, puis reviennent."""
        sizes = {id(mob): mob.width for mob in self.submobjects}

        def move(group: "Nucleus", alpha: float) -> None:
            bump = 1 + (scale - 1) * np.sin(PI * alpha)
            for mob, k in zip(group.submobjects, group.kinds, strict=True):
                if k in kind:
                    mob.scale(sizes[id(mob)] * bump / mob.width)

        return UpdateFromAlphaFunc(self, move, **{"rate_func": lambda t: t, **kwargs})

    def go(self, *stops: np.ndarray, r: float | None = None, **kwargs) -> Animation:
        """Chaque bille passe par les positions `stops`. `r` : rayon à l'arrivée."""
        path = np.array([[mob.get_center() for mob in self.submobjects], *stops])
        first, last = self.submobjects[0].width / 2, r
        times = np.linspace(0, 1, len(path))

        def move(group: "Nucleus", alpha: float) -> None:
            k = min(int(np.searchsorted(times, alpha, side="right")) - 1, len(path) - 2)
            share = (alpha - times[k]) / (times[k + 1] - times[k])
            here = path[k] + share * (path[k + 1] - path[k])
            for mob, spot in zip(group.submobjects, here, strict=True):
                if last is not None:
                    mob.scale(2 * (first + alpha * (last - first)) / mob.width)
                mob.move_to(spot)

        return UpdateFromAlphaFunc(self, move, **{"rate_func": SMOOTH, **kwargs})


# Deux noyaux de deux billes, puis le noyau de quatre billes qu'ils forment : mêmes billes, même ordre.
SMALL = "pnpn"


def two_small(r: float, left, right) -> np.ndarray:
    a, b = np.array(left, dtype=float), np.array(right, dtype=float)
    tilt = np.array([0.25, 0.75, 0]) * r
    return np.array([a - tilt, a + tilt, b + tilt * (1, -1, 0), b - tilt * (1, -1, 0)])


def one_small(r: float, where) -> np.ndarray:
    return np.array(where, dtype=float) + r * np.array([(-0.85, 0, 0), (0, 0.85, 0), (0.85, 0, 0), (0, -0.85, 0)])


class Fission:
    """Un très gros noyau (57 billes) et un neutron, puis deux morceaux (22 et 33 billes) et trois neutrons."""

    COUNT = 57

    def __init__(self) -> None:
        whole = pack(self.COUNT, 1)
        order = np.argsort(whole[:, 0])
        free = [k for k in order[20:30] if abs(whole[k, 1]) < 4][:3]
        rest = [k for k in order if k not in free]
        self.left, self.right, self.free = rest[:22], [*rest[22:], self.COUNT], free
        rng = np.random.default_rng(2)
        kinds = ["n"] * (self.COUNT + 1)
        for part, protons in ((self.left, 9), (self.right[:-1], 13)):
            for k in rng.permutation(part)[:protons]:
                kinds[k] = "p"
        self.kinds = "".join(kinds)
        ends = np.zeros((self.COUNT + 1, 3))
        start = np.vstack([whole, [[-5, 0, 0]]])
        for part in (self.left, self.right):
            slots = pack(len(part), 1)
            here = start[part] - start[part].mean(axis=0)
            cost = np.linalg.norm(here[:, None] - slots[None], axis=2)
            ends[np.array(part)[linear_sum_assignment(cost)[0]]] = slots[linear_sum_assignment(cost)[1]]
        self.whole, self.ends = whole, ends

    def before(self, r: float, where, neutron=None) -> np.ndarray:
        """Le gros noyau, et le neutron qui arrive (par défaut contre lui, à gauche)."""
        where = np.array(where, dtype=float)
        neutron = where + LEFT * (pack_radius(self.COUNT, r) + 1.1 * r) if neutron is None else neutron
        return np.vstack([self.whole * r + where, [neutron]])

    def stretched(self, r: float, where) -> np.ndarray:
        """Juste avant la cassure : deux boules encore collées."""
        away = 0.62 * pack_radius(self.COUNT, r)
        return self.after(r, where, (-away, 0, 0), (away, 0, 0), [(0, 0.8 * r, 0), (0, -0.8 * r, 0), (0.6 * r, 0, 0)])

    def after(self, r: float, where, left, right, neutrons) -> np.ndarray:
        """Morceaux et neutrons, placés par rapport à `where`."""
        where, spots = np.array(where, dtype=float), self.ends * r
        spots[self.left] += np.array(left, dtype=float)
        spots[self.right] += np.array(right, dtype=float)
        spots[self.free] = np.array(neutrons, dtype=float)
        return spots + where

    def nucleus(self, r: float, where, neutron=None, lone: float = 1.0) -> Nucleus:
        """`lone` grossit les neutrons libres, pour qu'ils se voient sur un téléphone."""
        nucleus = Nucleus(self.kinds, r, self.before(r, where, neutron))
        for k in (*self.free, self.COUNT):
            nucleus[k].scale(lone)
        return nucleus


FISSION = Fission()


# --- Énergie ------------------------------------------------------------------------------------
def chip(size: float = 0.42, content: str = "") -> VGroup:
    """Morceau de masse perdue."""
    box = RoundedRectangle(
        width=size, height=size, corner_radius=0.24 * size, fill_color=AMBER, fill_opacity=1, stroke_width=0
    )
    return VGroup(box, *([bold(content, 58 * size, BG).move_to(box)] if content else []))


def burst(where, radius: float = 1.0, color: str = AMBER) -> list[Animation]:
    """Éclair d'énergie : une boule de lumière qui s'ouvre, et des traits."""
    light = Circle(radius=0.55 * radius, fill_color=color, fill_opacity=0.75, stroke_width=0).move_to(where)
    lines = Flash(
        np.array(where, dtype=float),
        color=color,
        flash_radius=0.75 * radius,
        line_length=0.45 * radius,
        num_lines=14,
        line_stroke_width=7,
    )
    return [FadeOut(light, scale=2.1), lines]


# --- Soleil et Terre ----------------------------------------------------------------------------
class Sun(VGroup):
    """Disque ambré, halo qui respire, grains à la surface."""

    def __init__(self, radius: float, where) -> None:
        self.clock, self.radius = 0.0, radius
        self.halo = VGroup(
            *(
                Circle(radius=radius * s, fill_color=AMBER, fill_opacity=o, stroke_width=0)
                for s, o in ((1.42, 0.07), (1.26, 0.12), (1.11, 0.22))
            )
        )
        self.disc = Circle(radius=radius, fill_color=AMBER, fill_opacity=1, stroke_width=0)
        rng = np.random.default_rng(8)
        self.spots = VGroup()
        for k in range(30):
            away, turn = 0.82 * radius * np.sqrt((k + 0.5) / 30), k * GOLDEN
            spot = Ellipse(
                width=radius * rng.uniform(0.14, 0.3),
                height=radius * rng.uniform(0.08, 0.17),
                fill_color=shade(AMBER, 0.2),
                fill_opacity=0.6,
                stroke_width=0,
            )
            spot.home = np.array([away * np.cos(turn), away * np.sin(turn), 0])
            self.spots.add(spot.rotate(rng.uniform(0, PI)).move_to(spot.home))
        super().__init__(self.halo, self.disc, self.spots)
        self.move_to(where).add_updater(self._live)

    @staticmethod
    def _live(sun: "Sun", dt: float) -> None:
        sun.clock += dt
        center, size = sun.disc.get_center(), sun.disc.width / 2 / sun.radius
        for k, spot in enumerate(sun.spots):
            wave = 0.05 * sun.radius * np.array([np.sin(1.9 * sun.clock + k), np.cos(1.5 * sun.clock + 2.3 * k), 0])
            spot.move_to(center + size * (spot.home + wave))
        for k, ring in enumerate(sun.halo):
            goal = 2 * sun.radius * size * ((1.42, 1.26, 1.11)[k] + 0.035 * np.sin(2.6 * sun.clock + k))
            ring.scale(goal / ring.width)


class Flow(VGroup):
    """Pièces redessinées à chaque image, opacité comprise.

    Un fondu ordinaire ne les efface pas : passer par `shine`, ou par `clear_updaters` avant une sortie.
    """

    strength = 1.0

    def shine(self, goal: float, **kwargs) -> Animation:
        start = self.strength

        def move(flow: "Flow", alpha: float) -> None:
            flow.strength = start + (goal - start) * alpha

        return UpdateFromAlphaFunc(self, move, suspend_mobject_updating=False, **{"rate_func": SMOOTH, **kwargs})


class Rays(Flow):
    """Grains de masse qui quittent le Soleil et deviennent des rayons."""

    def __init__(self, sun: Sun, count: int = 34, reach: float = 1.05, strength: float = 1.0) -> None:
        self.strength = strength
        self.center, self.start, self.reach, self.clock = sun.disc.get_center(), sun.radius, reach, 0.0
        super().__init__(*(Line(ORIGIN, 0.01 * RIGHT).set_stroke(AMBER, 5) for _ in range(count)))
        self._flow(self, 0.4)
        self.add_updater(self._flow)

    @staticmethod
    def _flow(rays: "Rays", dt: float) -> None:
        rays.clock += dt
        for k, ray in enumerate(rays):
            age = rays.clock * 0.62 + k * 0.618
            life = age % 1
            # Aucun rayon vers le bas : ils passeraient derrière le compteur.
            turn = PI * (-0.17 + 1.34 * ((k * 0.382 + 0.271 * np.floor(age)) % 1))
            way = np.array([np.cos(turn), np.sin(turn), 0])
            near = rays.start + rays.reach * life
            ray.put_start_and_end_on(rays.center + near * way, rays.center + (near + 0.05 + 0.28 * life) * way)
            ray.set_stroke(opacity=rays.strength * min(1, 6 * life) * (1 - life) ** 0.7)


def earth(radius: float) -> VGroup:
    """La Terre, avec sa moitié dans la nuit."""
    sea = Circle(radius=radius, fill_color=shade(CYAN, 0.25), fill_opacity=1, stroke_width=0)
    lands = VGroup(
        *(
            Ellipse(
                width=w * radius, height=h * radius, fill_color=shade(EMERALD, 0.15), fill_opacity=1, stroke_width=0
            )
            .rotate(turn)
            .move_to((x * radius, y * radius, 0))
            for x, y, w, h, turn in (
                (-0.35, 0.35, 0.7, 0.42, 0.5),
                (0.3, -0.2, 0.5, 0.75, 0.3),
                (0.35, 0.62, 0.42, 0.22, 0),
            )
        )
    )
    night = Circle(radius=1.03 * radius, fill_color=BG, fill_opacity=0.72, stroke_width=0)
    return VGroup(sea, lands, night)


# --- Balance ------------------------------------------------------------------------------------
class Scales(VGroup):
    """Petite balance : « avant » à gauche, « après » à droite. `lean` emporte aussi les objets posés."""

    def __init__(self, where, arm: float = 1.7, plate: float = 2.35) -> None:
        self.pivot, self.arm, self.angle = np.array(where, dtype=float), arm, 0.0
        foot = Triangle(fill_color=BORDER, fill_opacity=1, stroke_width=0).scale_to_fit_height(0.42)
        foot.move_to(self.pivot + 0.23 * DOWN)
        self.beam = Line(self.pivot + arm * LEFT, self.pivot + arm * RIGHT).set_stroke(MUTED, 9)
        self.plates = VGroup(
            *(
                RoundedRectangle(
                    width=plate, height=0.12, corner_radius=0.06, fill_color=TEXT, fill_opacity=0.9, stroke_width=0
                ).move_to(self.pivot + side * arm * RIGHT + 0.06 * UP)
                for side in (-1, 1)
            )
        )
        super().__init__(foot, self.beam, self.plates)

    def lift(self, angle: float | None = None) -> float:
        """Hauteur gagnée par le plateau de droite."""
        return self.arm * np.sin(self.angle if angle is None else angle)

    def tilt(self, goal: float, left: list[Mobject], right: list[Mobject], **kwargs) -> Animation:
        start = self.angle

        def move(_: Mobject, alpha: float) -> None:
            swing = np.cos(3 * PI * alpha) * (1 - alpha) ** 2
            angle = goal + (start - goal) * swing
            step = (self.lift(angle) - self.lift()) * UP
            for mob in (self.plates[1], *right):
                mob.shift(step)
            for mob in (self.plates[0], *left):
                mob.shift(-step)
            self.beam.rotate(angle - self.angle, about_point=self.pivot)
            self.angle = angle

        return UpdateFromAlphaFunc(self, move, **{"rate_func": lambda t: t, **kwargs})


# --- Jauge et vallée ----------------------------------------------------------------------------
class Gauge(VGroup):
    """Masse des billes : une barre CYAN qui baisse, et la part perdue en AMBER au-dessus."""

    def __init__(self, where, height: float = 3.2, width: float = 0.5) -> None:
        self.foot, self.full, self.level = np.array(where, dtype=float), height, 1.0
        frame = RoundedRectangle(width=width + 0.14, height=height + 0.14, corner_radius=0.16)
        frame.set_fill(SURFACE, 1).set_stroke(BORDER, 4).move_to(self.foot + height / 2 * UP)
        self.lost = self._bar(width, height, AMBER)
        self.mass = self._bar(width, height, CYAN)
        super().__init__(frame, self.lost, self.mass)

    def _bar(self, width: float, height: float, color: str) -> RoundedRectangle:
        bar = RoundedRectangle(width=width, height=height, corner_radius=0.1, fill_color=color, fill_opacity=1)
        return bar.set_stroke(width=0).move_to(self.foot + height / 2 * UP)

    def top(self) -> np.ndarray:
        return self.foot + self.level * self.full * UP

    def drop(self, level: float, **kwargs) -> Animation:
        start = self.level

        def move(_: Mobject, alpha: float) -> None:
            self.level = start + (level - start) * alpha
            self.mass.stretch_to_fit_height(self.level * self.full).move_to(self.foot + self.level * self.full / 2 * UP)

        return UpdateFromAlphaFunc(self, move, **{"rate_func": SMOOTH, **kwargs})


class Valley(VGroup):
    """Masse moyenne d'une bille selon la taille du noyau : un creux au fer.

    Les hauteurs suivent la racine carrée des vraies valeurs, pour que la pente de droite se voie.
    """

    LEFT_X, SPAN, FLOOR, RISE = -2.72, 4.85, -2.35, 0.98
    HEIGHTS = {1: 2.95, 4: 1.75, 12: 1.02, 28: 0.52, 56: 0.27, 84: 0.36, 120: 0.6, 170: 0.92, 236: 1.3}

    def __init__(self) -> None:
        sizes = np.array(list(self.HEIGHTS))
        self._law = PchipInterpolator(np.cbrt(sizes), list(self.HEIGHTS.values()))
        self.axes = VGroup(
            pointer((-3.15, self.FLOOR - 0.12, 0), (-3.15, 1.3, 0), MUTED, 5),
            pointer((-3.15, self.FLOOR - 0.12, 0), (2.62, self.FLOOR - 0.12, 0), MUTED, 5),
        )
        self.curve = VMobject().set_stroke(TEXT, 7)
        self.curve.set_points_smoothly([self.at(a) for a in np.linspace(1, np.cbrt(236), 60) ** 3])
        super().__init__(self.axes, self.curve)

    def at(self, size: float, above: float = 0.0) -> np.ndarray:
        """Point de la courbe pour un noyau de `size` protons et neutrons, `above` au-dessus."""
        root = np.cbrt(size)
        x = self.LEFT_X + self.SPAN * (root - 1) / (np.cbrt(236) - 1)
        return np.array([x, self.FLOOR + self.RISE * float(self._law(root)) + above, 0])


# --- Centrale, thermomètre, plasma, charbon -----------------------------------------------------
def tower(height: float = 2.0) -> VGroup:
    """Tour de refroidissement : taille serrée, sommet évasé."""
    levels = np.linspace(0, 1, 16)
    half = height * (0.27 + 0.26 * (levels - 0.72) ** 2 * 1.9)
    side = [(w, height * y, 0) for w, y in zip(half, levels, strict=True)]
    body = Polygon(*side, *[(-x, y, 0) for x, y, _ in reversed(side)], stroke_color=MUTED, stroke_width=4)
    body.set_fill(SURFACE, 1)
    band = Ellipse(width=2 * half[-1], height=0.12 * height, stroke_color=MUTED, stroke_width=4)
    return VGroup(body, band.set_fill(BORDER, 1).move_to((0, height, 0)))


class Steam(Flow):
    """Panache qui sort d'une tour."""

    def __init__(self, where, count: int = 6, size: float = 0.3) -> None:
        self.foot, self.size, self.clock, self.strength = np.array(where, dtype=float), size, 0.0, 0.0
        super().__init__(*(Circle(radius=size, fill_color=TEXT, stroke_width=0) for _ in range(count)))
        self._rise(self, 0)
        self.add_updater(self._rise)

    @staticmethod
    def _rise(steam: "Steam", dt: float) -> None:
        steam.clock += dt
        for k, puff in enumerate(steam):
            life = (0.45 * steam.clock + k / len(steam)) % 1
            puff.scale(2 * steam.size * (0.45 + 0.9 * life) / puff.width)
            puff.move_to(steam.foot + np.array([0.35 * life + 0.05 * np.sin(5 * life + k), 1.25 * life, 0]))
            puff.set_fill(opacity=0.3 * steam.strength * min(1, 5 * life) * (1 - life))


class Thermometer(VGroup):
    """Colonne CORAL qui monte."""

    def __init__(self, where, height: float = 2.9) -> None:
        self.foot, self.full, self.level = np.array(where, dtype=float), height, 0.0
        tube = RoundedRectangle(width=0.4, height=height + 0.3, corner_radius=0.2).set_fill(SURFACE, 1)
        tube.set_stroke(TEXT, 4).move_to(self.foot + (height / 2 + 0.1) * UP)
        bulb = Circle(radius=0.36, fill_color=SURFACE, fill_opacity=1, stroke_color=TEXT, stroke_width=4)
        core = Circle(radius=0.25, fill_color=CORAL, fill_opacity=1, stroke_width=0)
        self.column = Line(self.foot, self.foot + 0.3 * UP).set_stroke(CORAL, 15)
        super().__init__(tube, bulb.move_to(self.foot), core.move_to(self.foot), self.column)

    def rise(self, level: float, **kwargs) -> Animation:
        start = self.level

        def move(_: Mobject, alpha: float) -> None:
            self.level = start + (level - start) * alpha
            self.column.put_start_and_end_on(self.foot, self.foot + (0.3 + self.level * (self.full - 0.3)) * UP)

        return UpdateFromAlphaFunc(self, move, **{"rate_func": SMOOTH, **kwargs})


class Plasma(VGroup):
    """Anneau de plasma d'un tokamak : des filets de lumière tournent dans une chambre en couronne."""

    def __init__(self, where, width: float = 3.2) -> None:
        self.where, self.half, self.clock = np.array(where, dtype=float), width / 2, 0.0
        shell = Ellipse(width=1.24 * width, height=0.66 * width, stroke_color=MUTED, stroke_width=5)
        glow = Ellipse(width=width, height=0.44 * width).set_stroke(AMBER, 38, opacity=0.22)
        core = Ellipse(width=width, height=0.44 * width).set_stroke(AMBER, 14, opacity=0.55)
        hole = Ellipse(width=0.62 * width, height=0.2 * width, stroke_color=MUTED, stroke_width=5)
        fixed = VGroup(shell.set_fill(SURFACE, 1), glow, core, hole.set_fill(BG, 1)).move_to(self.where)
        self.sparks = VGroup(*(Dot(radius=0.075, color=TEXT) for _ in range(16)))
        super().__init__(fixed, self.sparks)
        self._spin(self, 0)
        self.add_updater(self._spin)

    @staticmethod
    def _spin(ring: "Plasma", dt: float) -> None:
        ring.clock += dt
        for k, spark in enumerate(ring.sparks):
            turn = 3.2 * ring.clock + TAU * k / len(ring.sparks)
            wide = 1 + 0.07 * np.sin(5 * turn + k)
            spark.move_to(ring.where + ring.half * wide * np.array([np.cos(turn), 0.44 * np.sin(turn), 0]))


def bulb(size: float = 1.0) -> VGroup:
    """Ampoule éteinte."""
    glass = Circle(radius=0.42 * size, stroke_color=MUTED, stroke_width=5).set_fill(SURFACE, 1)
    foot = RoundedRectangle(width=0.36 * size, height=0.3 * size, corner_radius=0.06 * size)
    foot.set_fill(MUTED, 1).set_stroke(width=0).move_to((0, -0.55 * size, 0))
    wire = VMobject().set_stroke(MUTED, 4)
    wire.set_points_as_corners(
        [np.array([x, y, 0]) * size for x, y in ((-0.12, -0.36), (-0.12, 0), (0, 0.14), (0.12, 0), (0.12, -0.36))]
    )
    return VGroup(foot, glass, wire)


def train(wagons: int = 16) -> VGroup:
    """Wagons remplis de charbon, à faire défiler."""
    rng, cars = np.random.default_rng(5), VGroup()
    for k in range(wagons):
        lumps = VGroup(
            *(
                Circle(radius=rng.uniform(0.11, 0.19), fill_color=shade(MUTED, 0.62), fill_opacity=1)
                .set_stroke(shade(MUTED, 0.35), 2)
                .move_to((x, 0.3 + 0.12 * np.cos(2.2 * x) + rng.uniform(-0.03, 0.05), 0))
                for x in np.linspace(-0.44, 0.44, 6)
            )
        )
        body = Polygon((-0.6, 0.3, 0), (0.6, 0.3, 0), (0.5, -0.22, 0), (-0.5, -0.22, 0))
        body.set_fill(BORDER, 1).set_stroke(MUTED, 4)
        wheels = VGroup(
            *(Circle(radius=0.12).set_fill(BG, 1).set_stroke(MUTED, 4).move_to((x, -0.32, 0)) for x in (-0.3, 0.3))
        )
        link = Line((0.52, -0.12, 0), (0.88, -0.12, 0)).set_stroke(MUTED, 5)
        cars.add(VGroup(link, lumps, body, wheels).shift(1.38 * k * RIGHT))
    return cars


def dots_in_disc(count: int, radius: float, where, size: float) -> tuple[VMobject, np.ndarray]:
    """`count` points répartis dans un disque, en un seul objet (mille objets séparés seraient trop lents)."""
    k = np.arange(count) + 0.5
    away, turn = radius * np.sqrt(k / count), k * GOLDEN
    spots = np.column_stack([away * np.cos(turn), away * np.sin(turn), 0 * k]) + np.array(where, dtype=float)
    cloud = VMobject(stroke_width=0, fill_opacity=1)
    model = Circle(radius=size, num_components=6).points
    cloud.points = np.vstack([model + spot for spot in spots])
    return cloud, spots
