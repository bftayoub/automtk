"""Pièces de l'épisode 11 : vagues autour d'une source, ambulance, galaxies, spectre et quadrillage de l'espace.

Les positions sont en unités Manim. Tout ce qui se redessine modifie ses pièces sur place : en ajouter
ou en retirer pendant une animation laisserait des copies à l'écran.
"""

from collections.abc import Callable
from pathlib import Path

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    TAU,
    UP,
    Arc,
    CapStyleType,
    Circle,
    Dot,
    Group,
    ImageMobject,
    Line,
    ManimColor,
    MathTex,
    Mobject,
    Polygon,
    Rectangle,
    RoundedRectangle,
    Text,
    ValueTracker,
    VGroup,
    VMobject,
    interpolate_color,
)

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
    SAFE_X,
    SURFACE,
    TEXT,
    fit_safe,
    shade,
)

_CIRCLE = Circle(1).points.copy()
DRIVER = Path(__file__).with_name("conducteur.png")  # le chat barbu choisi par l'utilisateur, détouré


# --- Textes -----------------------------------------------------------------------------------------
def bold(content: str, size: float, color: str = TEXT) -> Text:
    return Text(content, font=FONT, weight="BOLD", font_size=size, color=color)


def tex(*parts: tuple[str, str], font_size: float = 56) -> MathTex:
    """Équation active. Chaque morceau (TeX, couleur) se manipule séparément."""
    eq = MathTex(*(t for t, _ in parts), font_size=font_size)
    for sub, (_, color) in zip(eq, parts, strict=True):
        sub.set_color(color)
    return fit_safe(eq.set_stroke(width=1.4)).move_to(EQUATION_POS)


def words(*parts: tuple[str, str], size: float = 44, buff: float = 0.28) -> VGroup:
    """Mots de couleurs différentes sur une ligne, à l'étage de l'équation."""
    row = VGroup(*(bold(w, size, c) for w, c in parts)).arrange(RIGHT, buff=buff)
    base = bold("x", size).get_bottom()[1]  # même ligne de base, avec ou sans jambages
    for word, (text, _) in zip(row, parts, strict=True):
        if text in {"→", "·"}:
            continue
        drop = bold(text + "x", size)[-1].get_bottom()[1] - bold(text + "x", size).get_bottom()[1]
        word.set_y(base - drop + word.height / 2)
    return fit_safe(row).move_to(EQUATION_POS)


def frac(top: tuple[str, str], bottom: tuple[str, str], font_size: float = 50) -> VGroup:
    """Fraction dont le haut et le bas gardent chacun leur couleur : [haut, trait, bas]."""
    up, down = (MathTex(t, font_size=font_size, color=c).set_stroke(width=1.2) for t, c in (top, bottom))
    bar = Line(LEFT, RIGHT, stroke_color=TEXT, stroke_width=4).set_width(max(up.width, down.width) + 0.2)
    return VGroup(up, bar, down).arrange(DOWN, buff=0.16)


def on_card(content: Mobject, size: float = 54) -> VGroup:
    """Texte posé sur une pastille unie : les vagues passent derrière."""
    card = pill(content, BORDER, size)
    return fit_safe(card).move_to(EQUATION_POS)


def patch(content: Mobject, margin: float = 0.1) -> VGroup:
    """Étiquette sur un fond de la couleur de l'écran, pour la poser sur un dessin."""
    back = RoundedRectangle(width=content.width + 2 * margin, height=content.height + 2 * margin, corner_radius=0.1)
    return VGroup(back.set_fill(BG, 1).set_stroke(width=0).move_to(content), content).set_z_index(9)


def pill(content: str | Mobject, color: str, size: float = 34) -> VGroup:
    """Texte dans une pastille de la même couleur."""
    inside = bold(content, size, color) if isinstance(content, str) else content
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
    return VGroup(box, inside.move_to(box)).set_z_index(12)


# --- Flèches ----------------------------------------------------------------------------------------
def arrow(start, end, color: str, width: float = 9) -> VGroup:
    """Flèche pleine, aux bouts nets, même très courte."""
    start, end = np.array(start, float), np.array(end, float)
    length = max(np.linalg.norm(end - start), 1e-3)
    way = (end - start) / length
    side = np.array([-way[1], way[0], 0])
    head = min(0.034 * width, 0.6 * length)
    shaft = Line(start, end - 0.8 * head * way, stroke_width=width, stroke_color=color)
    base = end - head * way
    point = Polygon(end, base + 0.55 * head * side, base - 0.55 * head * side, fill_color=color, fill_opacity=1)
    return VGroup(shaft, point.set_stroke(color, 2))


def span(left: float, right: float, y: float, color: str, width: float = 7, ends: bool = True) -> VGroup:
    """Cote : un trait horizontal entre deux butées."""
    bar = Line((left, y, 0), (right, y, 0), stroke_color=color, stroke_width=width)
    stops = [Line((x, y - 0.14, 0), (x, y + 0.14, 0), stroke_color=color, stroke_width=width) for x in (left, right)]
    return VGroup(bar, *(stops if ends else ())).set_z_index(8)


# --- Vagues -----------------------------------------------------------------------------------------
class Waves(VGroup):
    """Vagues en cercles, envoyées à rythme régulier depuis un point qui peut bouger.

    Chaque cercle reste centré là où il est parti : c'est ce qui serre les vagues devant la source et
    les écarte derrière. Rien n'est dessiné « à la main ». `marks` garde la trace des points de départ.
    """

    def __init__(
        self,
        where: Callable[[], np.ndarray],
        speed: float = 1.7,
        period: float = 0.5,
        reach: float = 4.6,
        width: float = 6,
        colored: bool = True,
        on_emit: Callable[[], None] | None = None,
        marks: float | None = None,
    ) -> None:
        super().__init__()
        self.where, self.speed, self.period, self.reach, self.pen = where, speed, period, reach, width
        self.colored, self.on_emit = colored, on_emit
        self.level, self.sending = ValueTracker(1.0), True
        self.last = np.array(where(), float)
        self.wait = 0.0
        self.mark_y = marks
        self.rings = [Circle(1, stroke_width=0) for _ in range(int(reach / speed / period) + 3)]
        for ring in self.rings:
            ring.age, ring.origin, ring.way = np.inf, self.last, ORIGIN
        self.add(*self.rings)
        self.marks = [Dot(radius=0.085, color=AMBER, fill_opacity=0) for _ in range(len(self.rings) + 4)]
        for mark in self.marks:
            mark.age = np.inf
            mark.set_z_index(9)
        if marks is not None:
            self.add(*self.marks)
        self.set_z_index(1)
        for mark in self.marks:
            mark.set_z_index(9)
        self.add_updater(self._flow)

    def prefill(self, velocity=ORIGIN) -> "Waves":
        """Comme si la source envoyait déjà ses vagues depuis un moment, à vitesse constante."""
        for k, ring in enumerate(self.rings[:-1]):
            ring.age = k * self.period
            ring.origin = self.last - np.array(velocity, float) * ring.age
            ring.way = np.array(velocity, float)
        self.wait = self.period
        self._draw()
        return self

    def _flow(self, _: Mobject, dt: float) -> None:
        if dt <= 0:
            return
        here = np.array(self.where(), float)
        way = (here - self.last) / dt
        for ring in (*self.rings, *self.marks):
            ring.age += dt
        self.wait -= dt
        if self.wait <= 0 and self.sending:
            share = -self.wait / dt  # le départ tombe entre deux images
            ring = max(self.rings, key=lambda r: r.age)
            ring.age, ring.origin, ring.way = share * dt, here - share * dt * way, way
            self.wait += self.period
            if self.mark_y is not None:
                mark = max(self.marks, key=lambda m: m.age)
                mark.age = 0.0
                mark.move_to((ring.origin[0], self.mark_y, 0))
            if self.on_emit:
                self.on_emit()
        self.last = here
        self._draw()

    def _draw(self) -> None:
        level = self.level.get_value()
        for ring in self.rings:
            radius = self.speed * ring.age
            if radius >= self.reach:
                ring.set_stroke(width=0, opacity=0)
                continue
            ring.set_points(_CIRCLE * max(radius, 0.01) + ring.origin)
            fade = level * min(1, 1.9 * (1 - radius / self.reach))
            pace = np.linalg.norm(ring.way)
            if self.colored and pace > 0.05:
                ring.sheen_direction = ring.way / pace
                ring.set_stroke([CORAL, CORAL, TEXT, CYAN, CYAN], self.pen, fade)
            else:
                ring.set_stroke(TEXT, self.pen, 0.85 * fade)
        for mark in self.marks:
            mark.set_fill(AMBER, level * np.clip(1.6 * (1 - mark.age / (self.period * len(self.marks))), 0, 1))


class Rhythm(VGroup):
    """Ligne de temps : un point de plus à chaque départ de vague, à intervalles réguliers."""

    def __init__(self, left: float, right: float, y: float, count: int = 9) -> None:
        card = RoundedRectangle(width=right - left + 0.2, height=1.3, corner_radius=0.25, fill_color=SURFACE, fill_opacity=1)
        card.set_stroke(BORDER, 3).move_to(((left + right) / 2, y + 0.27, 0)).set_z_index(2)
        name = bold("départs des vagues", 30).move_to(((left + right) / 2, y + 0.58, 0)).set_z_index(3)
        line = Line((left + 0.1, y, 0), (right - 0.1, y, 0), stroke_color=MUTED, stroke_width=5).set_z_index(3)
        xs = np.linspace(left + 0.3, right - 0.3, count)
        self.dots = VGroup(*(Dot((x, y, 0), radius=0.13, color=AMBER, fill_opacity=0) for x in xs))
        super().__init__(card, name, line, self.dots.set_z_index(4))
        self.seen = 0

    def beat(self) -> None:
        if self.seen < len(self.dots):
            self.dots[self.seen].set_fill(opacity=1)
            self.seen += 1


class Trace(VGroup):
    """Le son reçu, qui défile : serré et `CYAN` s'il est aigu, espacé et `CORAL` s'il est grave."""

    def __init__(
        self, pitch: Callable[[], float], left: float, right: float, y: float, height: float = 0.36, scroll: float = 2.6
    ) -> None:
        super().__init__()
        self.pitch, self.left, self.right, self.y = pitch, left, right, y
        self.height_, self.scroll = height, scroll
        self.step = 0.02
        count = int((right - left) / self.step) + 2
        self.ratio = [pitch()] * count
        self.rate = 1.7  # périodes par unité de longueur, à l'arrêt
        self.phase = list(-TAU * self.rate * self.step * self.ratio[0] * np.arange(count))
        self.debt = 0.0
        self.level = ValueTracker(1.0)
        self.parts = [VMobject(stroke_width=6) for _ in range(26)]
        self.add(*self.parts)
        self._draw()
        self.add_updater(self._flow)

    def _flow(self, _: Mobject, dt: float) -> None:
        self.debt += dt * self.scroll / self.step
        ratio = self.pitch()
        while self.debt >= 1:
            self.debt -= 1
            self.ratio = [ratio, *self.ratio[:-1]]
            self.phase = [self.phase[0] + TAU * self.rate * self.step * ratio, *self.phase[:-1]]
        self._draw()

    def _draw(self) -> None:
        count = len(self.ratio)
        xs = self.right - (np.arange(count) + self.debt) * self.step
        xs = xs.clip(self.left, self.right)
        ys = self.y + self.height_ * np.sin(self.phase)
        points = np.column_stack([xs, ys, 0 * xs])
        cuts = np.linspace(0, count - 1, len(self.parts) + 1).astype(int)
        for part, a, b in zip(self.parts, cuts, cuts[1:], strict=False):
            part.set_points_as_corners(points[a : b + 1])
            part.set_stroke(pitch_color(float(np.mean(self.ratio[a : b + 1]))), 6, self.level.get_value())


def pitch_color(ratio: float) -> ManimColor:
    """Couleur du son reçu : `TEXT` inchangé, `CYAN` plus aigu, `CORAL` plus grave."""
    amount = float(np.clip(3.2 * np.log(ratio), -1, 1))
    return interpolate_color(ManimColor(TEXT), ManimColor(CYAN if amount > 0 else CORAL), abs(amount))


# --- Ambulance et personnage ------------------------------------------------------------------------
class Ambulance(Group):
    """Une ambulance vue de profil, tournée vers la droite. Sa sirène est le point d'où partent les vagues.

    Le conducteur sort la tête par la vitre : il passe devant la cabine, mais derrière la portière.
    """

    def __init__(self, width: float = 2.1) -> None:
        body = RoundedRectangle(width=1.42, height=0.95, corner_radius=0.1).move_to((-0.34, 0.62, 0))
        cab = Polygon((0.3, 0.15, 0), (1.05, 0.15, 0), (1.05, 0.5, 0), (0.78, 0.95, 0), (0.3, 0.95, 0))
        cab.round_corners(0.07)
        for part in (body, cab):
            part.set_fill(TEXT, 1).set_stroke(TEXT, 2)
        glass = Polygon((0.38, 0.52, 0), (0.98, 0.52, 0), (0.75, 0.88, 0), (0.38, 0.88, 0)).round_corners(0.04)
        glass.set_fill(shade(MUTED, 0.3), 1).set_stroke(width=0)
        stripe = Rectangle(width=2.05, height=0.13, fill_color=AMBER, fill_opacity=1, stroke_width=0)
        stripe.move_to((0.0, 0.33, 0))
        cross = VGroup(
            RoundedRectangle(width=0.42, height=0.14, corner_radius=0.03),
            RoundedRectangle(width=0.14, height=0.42, corner_radius=0.03),
        )
        cross.set_fill(AMBER, 1).set_stroke(width=0).move_to((-0.42, 0.72, 0))
        wheels = VGroup(
            *(
                VGroup(Circle(0.21, fill_color=shade(MUTED, 0.75), fill_opacity=1).set_stroke(MUTED, 4), Dot(radius=0.06, color=TEXT))
                .move_to((x, 0.1, 0))
                for x in (-0.68, 0.66)
            )
        )
        beacon = RoundedRectangle(width=0.34, height=0.17, corner_radius=0.07, fill_color=AMBER, fill_opacity=1)
        beacon.set_stroke(width=0).move_to((0.0, 1.17, 0))
        shine = Dot(beacon.get_center(), radius=0.3, color=AMBER, fill_opacity=0.25)
        driver = ImageMobject(str(DRIVER)).scale_to_fit_height(0.58).move_to((0.62, 0.8, 0))
        door = Rectangle(width=0.66, height=0.2, fill_color=TEXT, fill_opacity=1, stroke_width=0).move_to((0.68, 0.43, 0))
        super().__init__(shine, beacon, body, cab, glass, driver, door, stripe, cross, wheels)
        self.driver = driver
        self.beacon, self.shine, self.wheels, self.body = beacon, shine, wheels, body
        self.scale_to_fit_width(width).move_to(ORIGIN)
        self.set_z_index(6)
        self.velocity, self.clock, self.nod = 0.0, 0.0, 0.0
        self.add_updater(self._drive)

    @property
    def siren(self) -> np.ndarray:
        return self.beacon.get_center()

    @property
    def foot(self) -> float:
        return self.wheels.get_bottom()[1]

    def park(self, x: float, y: float) -> "Ambulance":
        """Place la sirène à l'abscisse `x`, les roues à la hauteur `y`."""
        return self.shift((x - self.siren[0], y - self.foot, 0))

    def _drive(self, _: Mobject, dt: float) -> None:
        self.clock += dt
        self.shift(self.velocity * dt * RIGHT)
        glow = 0.14 + 0.3 * (np.sin(11 * self.clock) > 0)
        self.shine.set_fill(AMBER, glow * self.body.get_fill_opacity())  # s'efface avec l'ambulance
        nod = 0.07 * np.sin(5 * self.clock)  # il dodeline un peu de la tête
        self.driver.rotate(nod - self.nod)
        self.nod = nod


def person(height: float = 1.5, color: str = TEXT) -> VGroup:
    """Celui qui reçoit les vagues : toi."""
    head = Circle(0.34, fill_color=shade(color, 0.62), fill_opacity=1).set_stroke(color, 5).move_to((0, 0.72, 0))
    ears = VGroup(
        *(Arc(0.13, start, TAU / 2, stroke_color=color, stroke_width=5).move_to((x, 0.72, 0)) for x, start in ((-0.4, TAU / 4), (0.4, -TAU / 4)))
    )
    bust = Polygon((-0.62, -0.55, 0), (-0.62, -0.1, 0), (-0.3, 0.24, 0), (0.3, 0.24, 0), (0.62, -0.1, 0), (0.62, -0.55, 0))
    bust.round_corners(0.16).set_fill(shade(color, 0.62), 1).set_stroke(color, 5)
    return VGroup(ears, bust, head).scale_to_fit_height(height).set_z_index(5)


def road(y: float) -> VGroup:
    """La route : un trait, et des tirets qui la bordent."""
    line = Line((-4.3, y, 0), (4.3, y, 0), stroke_color=MUTED, stroke_width=5)
    dashes = VGroup(
        *(Line((x, y - 0.22, 0), (x + 0.4, y - 0.22, 0), stroke_color=shade(MUTED, 0.5), stroke_width=5) for x in np.arange(-4.1, 4.2, 0.85))
    )
    return VGroup(line, dashes).set_z_index(2)


# --- Galaxies ---------------------------------------------------------------------------------------
def galaxy(radius: float = 1.0, color: str = MUTED, seed: int = 0, stars: int = 26) -> VGroup:
    """Galaxie spirale vue de dessus, en formes simples : une lueur, deux bras, un cœur."""
    rng = np.random.default_rng(seed)
    glow = VGroup(*(Circle(r, fill_color=color, fill_opacity=o, stroke_width=0) for r, o in ((1.0, 0.1), (0.72, 0.14), (0.42, 0.25))))
    arms = VGroup()
    for start in (0, TAU / 2):
        t = np.linspace(0, 1, 26)
        r, phi = 0.13 + 0.8 * t, start + 3.7 * t**0.8
        points = np.column_stack([r * np.cos(phi), r * np.sin(phi), 0 * t])
        for width, opacity, last in ((34, 0.16, 17), (20, 0.3, 21), (9, 0.6, 24), (4, 0.9, 26)):
            arm = VMobject().set_points_smoothly(points[:last:4])
            tint = interpolate_color(ManimColor(color), ManimColor(TEXT), 0.3 if width > 10 else 0.7)
            arms.add(arm.set_stroke(tint, width * radius, opacity).set_cap_style(CapStyleType.ROUND))
    dots = VGroup()
    for _ in range(stars):
        t, side = rng.random(), rng.integers(2)
        r, phi = 0.2 + 0.78 * t, side * TAU / 2 + 3.7 * t**0.8 + rng.normal(0, 0.3)
        dots.add(Dot((r * np.cos(phi), r * np.sin(phi), 0), radius=rng.uniform(0.012, 0.03), color=TEXT))
    core = VGroup(Circle(0.24, fill_color=TEXT, fill_opacity=0.45, stroke_width=0), Circle(0.14, fill_color=TEXT, fill_opacity=1, stroke_width=0))
    return VGroup(glow, arms, dots, core).scale(radius).rotate(rng.uniform(0, TAU)).set_z_index(6)


def small_galaxy(radius: float, seed: int) -> VGroup:
    """La même galaxie, en quatre formes : le quadrillage en dessine une centaine à chaque image."""
    rng = np.random.default_rng(seed)
    glow = Circle(1.0, fill_color=MUTED, fill_opacity=0.24, stroke_width=0)
    arms = VGroup()
    for start in (0, TAU / 2):
        t = np.linspace(0, 1, 6)
        r, phi = 0.13 + 0.75 * t, start + 3.5 * t**0.8
        arm = VMobject().set_points_smoothly(np.column_stack([r * np.cos(phi), r * np.sin(phi), 0 * t]))
        arms.add(arm.set_stroke(TEXT, 4, 0.75).set_cap_style(CapStyleType.ROUND))
    core = Circle(0.24, fill_color=TEXT, fill_opacity=1, stroke_width=0)
    return VGroup(glow, *arms, core).scale(radius).rotate(rng.uniform(0, TAU)).set_z_index(6)


def spinning(mob: Mobject, pace: float = 0.35) -> Mobject:
    """La galaxie tourne sur elle-même autour de son cœur, tant qu'elle est à l'écran."""
    return mob.add_updater(lambda m, dt: m.rotate(pace * dt, about_point=m[-1].get_center()))


# --- Lumière ----------------------------------------------------------------------------------------
# Couleurs de l'arc-en-ciel avec la palette, selon la longueur d'onde en nanomètres.
_RAINBOW = ((380, shade(MUTED, 0.35)), (425, MUTED), (465, CYAN), (535, EMERALD), (585, AMBER), (645, CORAL), (760, shade(CORAL, 0.35)))
RED_END, BLUE_END = 760, 380
HYDROGEN = (410.2, 434.0, 486.1, 656.3)  # traits de l'hydrogène visibles, en nanomètres


def light_color(wavelength: float) -> ManimColor:
    for (a, first), (b, second) in zip(_RAINBOW, _RAINBOW[1:], strict=False):
        if wavelength <= b:
            return interpolate_color(ManimColor(first), ManimColor(second), float(np.clip((wavelength - a) / (b - a), 0, 1)))
    return ManimColor(_RAINBOW[-1][1])


class Spectrum(VGroup):
    """Bande arc-en-ciel, et les traits sombres de l'hydrogène décalés de `shift` (0,1 pour dix pour cent)."""

    def __init__(self, width: float, height: float, where, lines: bool = True, color: str = TEXT) -> None:
        super().__init__()
        self.band = RoundedRectangle(width=width, height=height, corner_radius=0.16, stroke_width=0)
        shades = [light_color(w) for w in np.linspace(BLUE_END, RED_END, 40)]
        self.band.set_sheen_direction(RIGHT).set_fill(shades, 1).move_to(where).set_z_index(3)
        self.shift_ = ValueTracker(0.0)
        self.lines = VGroup(*(Line(DOWN, UP) for _ in HYDROGEN)) if lines else VGroup()
        for line in self.lines:
            line.set_stroke(BG, 9).set_z_index(4)
        self.add(self.band, self.lines)
        self.place_lines()

    def x_of(self, wavelength: float) -> float:
        share = (wavelength - BLUE_END) / (RED_END - BLUE_END)
        return self.band.get_left()[0] + share * self.band.width

    def place_lines(self, *_: object) -> None:
        low, high = self.band.get_bottom()[1], self.band.get_top()[1]
        for line, wavelength in zip(self.lines, HYDROGEN, strict=False):
            x = self.x_of(wavelength * (1 + self.shift_.get_value()))
            line.put_start_and_end_on((x, low, 0), (x, high, 0))


class LightWave(VGroup):
    """Une onde lumineuse entre deux points : plus elle est étirée, plus elle va vers le rouge."""

    def __init__(self, left: float, right: float, y: float, length: float, height: float = 0.5, width: float = 9) -> None:
        super().__init__()
        self.left, self.right, self.y = ValueTracker(left), ValueTracker(right), y
        self.length, self.height_, self.width_ = ValueTracker(length), height, width
        self.level, self.clock, self.pace = ValueTracker(1.0), 0.0, 1.1
        self.tint: Callable[[], ManimColor] | None = None
        self.curve = VMobject()
        self.add(self.curve)
        self.set_z_index(5)
        self._flow(self, 0)
        self.add_updater(self._flow)

    def _flow(self, _: Mobject, dt: float) -> None:
        self.clock += dt * self.pace / self.length.get_value()  # le nombre de périodes déjà passées
        a, b = self.left.get_value(), self.right.get_value()
        xs = np.linspace(a, b, 160)
        calm = np.minimum(1, np.minimum(xs - a, b - xs) / 0.25)  # l'onde s'amincit à ses deux bouts
        ys = self.y + self.height_ * calm * np.sin(TAU * ((xs - a) / self.length.get_value() - self.clock))
        self.curve.set_points_as_corners(np.column_stack([xs, ys, 0 * xs]))
        color = self.tint() if self.tint else TEXT
        self.curve.set_stroke(color, self.width_, self.level.get_value())


def cursor(color: str = TEXT) -> Polygon:
    """Pointe qui se promène au-dessus d'une bande."""
    return Polygon((0, 0, 0), (-0.19, 0.33, 0), (0.19, 0.33, 0), fill_color=color, fill_opacity=1, stroke_width=0).round_corners(0.04)


# --- L'espace qui grandit ---------------------------------------------------------------------------
class Cosmos(VGroup):
    """Des galaxies posées sur les nœuds d'un quadrillage. Le quadrillage s'étire, elles ne bougent pas dessus.

    `size` : côté d'une case. `home` : le nœud qui reste au même endroit de l'écran (celui d'où l'on regarde).
    """

    def __init__(self, center, size: float = 1.25, reach: float = 7.6, radius: float = 0.3) -> None:
        super().__init__()
        self.cx, self.cy, self.size = ValueTracker(center[0]), ValueTracker(center[1]), ValueTracker(size)
        self.ink = ValueTracker(0.0)  # 0 : quadrillage discret ; 1 : `AMBER`, c'est l'espace qui grandit
        self.home_x, self.home_y = ValueTracker(0.0), ValueTracker(0.0)
        self.level, self.grid_level = ValueTracker(1.0), ValueTracker(0.55)
        self.top = ValueTracker(3.75)  # rien au-dessus : la place du titre, ou de l'équation
        self.grow = ValueTracker(1.0)  # taille des galaxies
        self.focus, self.shown = ValueTracker(0.0), set()  # 1 : seuls les nœuds de `shown` restent bien visibles
        steps = range(-int(reach), int(reach) + 1)
        self.chords = [(k, np.sqrt(reach**2 - k**2)) for k in steps]  # un disque : l'espace n'a pas de coins
        self.cols, self.rows = [Line(DOWN, UP) for _ in steps], [Line(LEFT, RIGHT) for _ in steps]
        self.lines = VGroup(*self.cols, *self.rows).set_z_index(1)
        self.nodes: dict[tuple[int, int], VGroup] = {}
        for i in steps:
            for j in steps:
                if np.hypot(i, j) > reach:
                    continue
                mob = small_galaxy(radius, 500 + 17 * i + j)
                mob.node, mob.level, mob.drawn = (i, j), ValueTracker(1.0), 1.0
                mob.base = [(p, p.get_fill_opacity(), p.get_stroke_opacity()) for p in mob.family_members_with_points()]
                self.nodes[i, j] = mob
        self.galaxies = VGroup(*self.nodes.values())
        self.add(self.lines, self.galaxies)
        self.redraw()
        self.add_updater(self.redraw)

    def spot(self, i: float, j: float) -> np.ndarray:
        size = self.size.get_value()
        x, y = i - self.home_x.get_value(), j - self.home_y.get_value()
        return np.array([self.cx.get_value() + size * x, self.cy.get_value() + size * y, 0])

    def redraw(self, *_: object) -> None:
        level, size = self.level.get_value(), self.size.get_value()
        top = self.top.get_value()
        ink = level * self.grid_level.get_value() * min(1, size / 0.7)
        tint = interpolate_color(ManimColor(MUTED), ManimColor(AMBER), self.ink.get_value())
        for line, (k, half) in zip(self.cols, self.chords, strict=True):
            (x, low, _), high = self.spot(k, -half), min(self.spot(k, half)[1], top)
            line.put_start_and_end_on((x, low, 0), (x, max(high, low + 1e-3), 0)).set_stroke(tint, 2.5, ink)
        for line, (k, half) in zip(self.rows, self.chords, strict=True):
            (left, y, _), right = self.spot(-half, k), self.spot(half, k)[0]
            line.put_start_and_end_on((left, y, 0), (right + 1e-3, y, 0)).set_stroke(tint, 2.5, ink * (y <= top))
        grow = self.grow.get_value()
        for (i, j), mob in self.nodes.items():
            mob.scale(grow / mob.drawn, about_point=mob[-1].get_center())
            mob.drawn = grow
            where = self.spot(i, j)
            mob.shift(where - mob[-1].get_center())
            dim = 1 if (i, j) in self.shown else 1 - 0.93 * self.focus.get_value()
            seen = dim * level * mob.level.get_value() * (abs(where[0]) < 4.8 and -8 < where[1] < top - 0.25)
            for part, fill, stroke in mob.base:
                part.set_fill(opacity=fill * seen)
                part.set_stroke(opacity=stroke * seen)


class Rays(VGroup):
    """Vitesses des huit voisines du nœud d'où l'on regarde : toutes s'en éloignent."""

    def __init__(self, cosmos: Cosmos, home: tuple[int, int], color: str = CORAL) -> None:
        super().__init__()
        self.cosmos, self.home, self.level = cosmos, home, ValueTracker(0.0)
        self.ways = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0)]
        self.color_ = color
        self.add(*(arrow(ORIGIN, RIGHT, color, 8) for _ in self.ways)).set_z_index(7)
        self._aim()
        self.add_updater(self._aim)

    def _aim(self, *_: object) -> None:
        level = self.level.get_value()
        for mob, (i, j) in zip(self, self.ways, strict=True):
            far = np.hypot(i, j)
            way, spot = np.array([i, j, 0]) / far, self.cosmos.spot(self.home[0] + i, self.home[1] + j)
            start = spot + 0.36 * way
            mob.become(arrow(start, start + (0.05 + 0.42 * far * level) * way, self.color_, 8).set_opacity(min(1, 2 * level)))
            mob.set_z_index(7)


def halo(where, radius: float, color: str = AMBER) -> VGroup:
    """Anneau lumineux autour de la galaxie dont on parle."""
    return VGroup(
        Circle(radius, stroke_color=color, stroke_width=6).move_to(where),
        Circle(1.14 * radius, stroke_color=color, stroke_width=10, stroke_opacity=0.22).move_to(where),
    ).set_z_index(8)


__all__ = [
    "Ambulance",
    "Cosmos",
    "Rays",
    "LightWave",
    "Rhythm",
    "Spectrum",
    "Trace",
    "Waves",
    "arrow",
    "bold",
    "cursor",
    "frac",
    "galaxy",
    "halo",
    "on_card",
    "patch",
    "light_color",
    "person",
    "pill",
    "road",
    "span",
    "spinning",
    "tex",
    "words",
    "SAFE_X",
]
