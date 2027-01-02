"""Pièces de l'épisode 10 : courbe dans son repère, points et droite qui suivent `a` et `h`, formules, compteur."""

from collections.abc import Callable
from functools import lru_cache

import numpy as np
from manim import (
    DEGREES,
    DOWN,
    RIGHT,
    UP,
    Arc,
    Circle,
    Dot,
    Line,
    ManimColor,
    MathTex,
    Mobject,
    RoundedRectangle,
    Text,
    ValueTracker,
    VGroup,
    VMobject,
    always_redraw,
    interpolate_color,
)
from manim.constants import CapStyleType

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
)

BOX = (-3.25, 2.45, -2.5, 0.95)  # gauche, droite, bas, haut du dessin : les axes sont sur son bord
TINY = 1e-4

Part = str | tuple[str, str]


def bold(content: str, size: float, color: str = TEXT) -> Text:
    return Text(content, font=FONT, weight="BOLD", font_size=size, color=color)


def pill(content: Mobject, color: str) -> VGroup:
    """`content` dans une pastille au fond uni : lisible même posée sur le dessin."""
    box = RoundedRectangle(
        width=content.width + 0.4,
        height=content.height + 0.3,
        corner_radius=min(0.24, (content.height + 0.3) / 2),
        fill_color=SURFACE,
        fill_opacity=1,
        stroke_color=color,
        stroke_width=3,
    )
    return VGroup(box, content.move_to(box)).set_z_index(8)


# --- Le repère et la courbe ------------------------------------------------------------


class Plane:
    """Une fonction dans un cadre fixe de l'écran. `at` place un point, `line` trace une droite de pente donnée."""

    def __init__(
        self,
        f: Callable[[float], float],
        df: Callable[[float], float],
        x: tuple[float, float],
        y: tuple[float, float],
    ) -> None:
        self.f, self.df, self.x, self.y = f, df, x, y
        left, right, bottom, top = BOX
        self.sx, self.sy = (right - left) / (x[1] - x[0]), (top - bottom) / (y[1] - y[0])

    def at(self, x: float, y: float = 0.0) -> np.ndarray:
        return np.array([BOX[0] + (x - self.x[0]) * self.sx, BOX[2] + (y - self.y[0]) * self.sy, 0.0])

    def on(self, x: float) -> np.ndarray:
        return self.at(x, self.f(x))

    def slope(self, a: float, h: float) -> float:
        """Pente de la droite entre `a` et `a + h`, ou de la tangente si h est nul."""
        return self.df(a) if abs(h) < TINY else (self.f(a + h) - self.f(a)) / h

    def axes(self) -> VGroup:
        corner = self.at(min(max(0.0, self.x[0]), self.x[1]), 0)
        across = _rod((BOX[0] - 0.1, corner[1], 0), (BOX[1] + 0.12, corner[1], 0), BORDER, 6)
        up = _rod((corner[0], BOX[2] - 0.1, 0), (corner[0], BOX[3] + 0.1, 0), BORDER, 6)
        return VGroup(across, up).set_z_index(-3)

    def curve(self, low: float, high: float, color: str = CYAN, width: float = 9) -> VMobject:
        path = VMobject(stroke_color=color, stroke_width=width)
        path.set_points_smoothly([self.on(x) for x in np.linspace(low, high, 41)])
        return path.set_cap_style(CapStyleType.ROUND)

    def line(self, a: float, slope: float, reach: float = 20, color: str = AMBER, width: float = 8, tilt=0.0) -> Line:
        """Droite qui passe par le point `a` de la courbe, coupée au bord du cadre ou à `reach` du point."""
        p = self.on(a)
        angle = np.arctan2(slope * self.sy, self.sx) + tilt
        d = np.array([np.cos(angle), np.sin(angle), 0])
        ends = []
        for way in (-1, 1):
            room = [reach]
            for axis, low, high in ((0, BOX[0] - 0.05, BOX[1] + 0.05), (1, BOX[2] + 0.1, BOX[3] + 0.1)):
                step = way * d[axis]
                if abs(step) > 1e-6:
                    room.append(max(((high if step > 0 else low) - p[axis]) / step, 0.05))
            ends.append(p + way * min(room) * d)
        return _rod(ends[0], ends[1], color, width)


def _arch(x: float) -> float:
    """Courbe quelconque des actes 2 et 3 : elle monte fort, passe à plat, puis descend."""
    return 0.5 + 2.3 * x - 0.47 * x**2 + 0.022 * x**3


def general() -> Plane:
    return Plane(_arch, lambda x: 2.3 - 0.94 * x + 0.066 * x**2, (0, 6.1), (0, 4.1))


def square_zoom() -> Plane:
    """x² à droite de zéro, pour le calcul au point 3."""
    return Plane(lambda x: x * x, lambda x: 2 * x, (0, 4.4), (0, 17.6))


def square_whole() -> Plane:
    """x² des deux côtés de zéro."""
    return Plane(lambda x: x * x, lambda x: 2 * x, (-3.3, 3.3), (-0.9, 10.3))


TOP = 3.1355  # où `_arch` est à plat


class Rig:
    """Les objets qui suivent `a` et `h` : deux points, la droite qui les relie, les écarts et les hauteurs.

    Chaque méthode crée un objet redessiné en continu : la créer juste avant de la montrer.
    """

    def __init__(self, plane: Plane, a: float, h: float = 0.0) -> None:
        self.plane = plane
        self.a, self.h = ValueTracker(a), ValueTracker(h)
        self.reach, self.tilt = ValueTracker(20), ValueTracker(0)
        self.green = ValueTracker(0)  # 0 : droite entre deux points ; 1 : tangente
        self.signed = False  # couleur selon le signe de la pente
        self.step = ValueTracker(1)  # longueur de la marche

    @property
    def far(self) -> float:
        return self.a.get_value() + self.h.get_value()

    @property
    def rise(self) -> float:
        return self.plane.slope(self.a.get_value(), self.h.get_value())

    def tint(self) -> ManimColor:
        return sign_color(self.rise) if self.signed else mix(AMBER, EMERALD, self.green.get_value())

    def line(self) -> Mobject:
        return always_redraw(
            lambda: self.plane.line(
                self.a.get_value(),
                self.rise,
                self.reach.get_value(),
                self.tint(),
                tilt=self.tilt.get_value(),
            ).set_z_index(1)
        )

    def near_dot(self) -> Mobject:
        return always_redraw(lambda: point(self.plane.on(self.a.get_value())))

    def far_dot(self) -> Mobject:
        return always_redraw(lambda: point(self.plane.on(self.far), AMBER).set_z_index(3))

    def across(self) -> Mobject:
        """L'écart h, à l'horizontale, à la hauteur du premier point."""

        def draw() -> Line:
            a = self.a.get_value()
            return _rod(self.plane.on(a), self.plane.at(self.far, self.plane.f(a)), AMBER, 8)

        return always_redraw(draw)

    def up(self) -> Mobject:
        """Ce qu'on a monté entre les deux points."""

        def draw() -> Line:
            foot = self.plane.at(self.far, self.plane.f(self.a.get_value()))
            return _rod(foot, self.plane.on(self.far), CYAN, 8)

        return always_redraw(draw)

    def post(self, second: bool = False) -> Mobject:
        """Trait pointillé du point jusqu'à l'axe."""

        def draw() -> VGroup:
            x = self.far if second else self.a.get_value()
            return dashes(self.plane.at(x), self.plane.on(x), MUTED, 4).set_z_index(-1)

        return always_redraw(draw)

    def stair(self, color: str = EMERALD) -> tuple[Mobject, Mobject]:
        """La marche : avancer de `step`, puis monter jusqu'à la droite."""

        def corner() -> np.ndarray:
            a = self.a.get_value()
            return self.plane.at(a + self.step.get_value(), self.plane.f(a))

        def flat() -> Line:
            return _rod(self.plane.on(self.a.get_value()), corner(), TEXT, 7)

        def high() -> Line:
            return _rod(corner(), corner() + self.step.get_value() * self.rise * self.plane.sy * UP, color, 9)

        return always_redraw(flat), always_redraw(high)


def point(where: np.ndarray, color: str = TEXT, radius: float = 0.13) -> Dot:
    return Dot(where, radius=radius, color=color, stroke_color=BG, stroke_width=4).set_z_index(4)


def dashes(start, end, color: str, width: float, count: int = 9) -> VGroup:
    """Pointillé au nombre de tirets fixe : il s'étire sans clignoter quand sa longueur change."""
    start, end = np.array(start, float), np.array(end, float)
    step = (end - start) / count
    return VGroup(*(_rod(start + (k + 0.2) * step, start + (k + 0.7) * step, color, width) for k in range(count)))


def mix(first: str, second: str, share: float) -> ManimColor:
    return interpolate_color(ManimColor(first), ManimColor(second), float(np.clip(share, 0, 1)))


def sign_color(slope: float) -> ManimColor:
    """Vert quand ça monte, blanc à plat, corail quand ça descend."""
    return mix(TEXT, EMERALD if slope > 0 else CORAL, abs(slope) / 0.45)


def _rod(start, end, color, width: float) -> Line:
    """Trait aux bouts arrondis. Jamais de longueur nulle : Manim ne saurait plus l'orienter."""
    start, end = np.array(start, float), np.array(end, float)
    if np.linalg.norm(end - start) < 1e-3:
        end = end + np.array([1e-3, 0, 0])
    return Line(start, end, stroke_color=color, stroke_width=width).set_cap_style(CapStyleType.ROUND)


# --- Les formules ----------------------------------------------------------------------


class Frac:
    """Fraction à placer dans `row` : le numérateur et le dénominateur, morceau par morceau."""

    def __init__(self, above: list[Part], below: list[Part]) -> None:
        self.above, self.below = above, below


def row(*items: list[Part] | Frac, size: float = 56) -> VGroup:
    """Équation à sa place fixe, en un groupe plat : chaque morceau se retrouve par son numéro.

    Une fraction compte ses morceaux du haut, puis sa barre, puis ceux du bas.
    """
    blocks, anchors = [], []
    for item in items:
        if isinstance(item, Frac):
            above, below = _inline(item.above, size), _inline(item.below, size)
            bar = _rod((0, 0, 0), (max(above.width, below.width) + 0.2, 0, 0), TEXT, 4)
            above.next_to(bar, UP, buff=0.16)
            below.next_to(bar, DOWN, buff=0.18)
            blocks.append(VGroup(*above, bar, *below))
            anchors.append(bar.get_y())
        else:
            block = _inline(item, size)
            blocks.append(block)
            anchors.append(_axis(block))
    x = 0.0
    for block, anchor in zip(blocks, anchors, strict=True):
        block.shift((x - block.get_left()[0]) * RIGHT - anchor * UP)
        x = block.get_right()[0] + 0.2
    return fit_safe(VGroup(*(part for block in blocks for part in block))).move_to(EQUATION_POS)


def _inline(parts: list[Part], size: float) -> VGroup:
    pairs = [(p, TEXT) if isinstance(p, str) else p for p in parts]
    eq = MathTex(*(t for t, _ in pairs), font_size=size).set_stroke(width=1.4)
    for sub, (text, color) in zip(eq, pairs, strict=True):
        sub.set_color(color)
        if "h" in text and color != AMBER:  # le h garde sa couleur partout
            k = {"f(a+h)": 4, "(3+h)^2": 3, "(x+h)^2": 3, "f(3+h)": 4}.get(text)
            if k is not None:
                _glyphs(sub)[k].set_color(AMBER)
    return VGroup(*eq)


def _glyphs(sub: Mobject) -> list[Mobject]:
    return [m for m in sub.get_family() if len(m.points)]


def _axis(block: VGroup) -> float:
    """Hauteur à laquelle aligner la barre de fraction : celle du « = », sinon le milieu des lettres."""
    for sub in block:
        if getattr(sub, "tex_string", "").strip() in ("=", "<", ">", "-"):
            return sub.get_y()
    first = _glyphs(block[0])[0]
    return first.get_y()


def rate(size: float = 54) -> VGroup:
    """(f(a+h) − f(a)) / h : morceaux 0 à 4."""
    return row(Frac([("f(a+h)", CYAN), "-", ("f(a)", CYAN)], [("h", AMBER)]), size=size)


def limit_rate(size: float = 54) -> VGroup:
    """f'(a) = lim (f(a+h) − f(a)) / h : morceaux 0 à 7, le taux commence au morceau 3."""
    return row(
        [("f'(a)", EMERALD), "="],
        [r"\lim_{h \to 0}"],
        Frac([("f(a+h)", CYAN), "-", ("f(a)", CYAN)], [("h", AMBER)]),
        size=size,
    )


def words(*parts: tuple[str, str], size: float = 50) -> VGroup:
    """Phrase courte à la place de l'équation, un morceau par couleur."""
    whole = fit_safe(bold(" ".join(text for text, _ in parts), size)).move_to(EQUATION_POS)
    groups, start = VGroup(), 0
    for text, color in parts:
        count = len(text.replace(" ", ""))
        groups.add(VGroup(*whole[start : start + count]).set_color(color))
        start += count
    return groups


def word_frac(above: str, below: str) -> VGroup:
    """« montée » sur « avancée » : trois morceaux."""
    top, low = bold(above, 46, CYAN), bold(below, 46, AMBER)
    bar = _rod((0, 0, 0), (max(top.width, low.width) + 0.3, 0, 0), TEXT, 5)
    return VGroup(top.next_to(bar, UP, buff=0.17), bar, low.next_to(bar, DOWN, buff=0.17)).move_to(EQUATION_POS)


# --- Le compteur -----------------------------------------------------------------------

HUB = np.array([SAFE_X, 0.2, 0])
REACH = 2.05  # longueur de l'aiguille


def _angle(speed: float) -> float:
    """De 0 km/h en bas à gauche à 120 km/h en bas à droite."""
    return (215 - 250 * speed / 120) * DEGREES


def _toward(angle: float, radius: float) -> np.ndarray:
    return HUB + radius * np.array([np.cos(angle), np.sin(angle), 0])


def dial() -> VGroup:
    """Cadran d'un compteur de vitesse, sans son aiguille."""
    face = Circle(radius=2.8, fill_color=SURFACE, fill_opacity=1, stroke_color=BORDER, stroke_width=8).move_to(HUB)
    lane = Arc(
        radius=2.5, start_angle=_angle(0), angle=_angle(120) - _angle(0), arc_center=HUB, stroke_color=CYAN
    ).set_stroke(width=9)
    ticks = VGroup(
        *(
            _rod(_toward(_angle(v), 2.5), _toward(_angle(v), 2.2 if v % 20 == 0 else 2.34), TEXT, 6 if v % 20 == 0 else 4)
            for v in range(0, 121, 10)
        )
    )
    numbers = VGroup(*(bold(str(v), 30, MUTED).move_to(_toward(_angle(v), 1.8)) for v in range(0, 121, 20)))
    return VGroup(face, lane, ticks, numbers)


def needle(speed: ValueTracker) -> Mobject:
    def draw() -> Line:
        angle = _angle(speed.get_value())
        return _rod(_toward(angle + np.pi, 0.35), _toward(angle, REACH), EMERALD, 14).set_z_index(3)

    return always_redraw(draw)


@lru_cache(maxsize=200)
def _digits(value: int) -> Text:
    return bold(str(value), 74, EMERALD)


def readout(speed: ValueTracker) -> Mobject:
    """La vitesse en chiffres, sous l'axe de l'aiguille."""
    return always_redraw(lambda: _digits(round(speed.get_value())).copy().move_to(HUB + 1.28 * DOWN).set_z_index(3))
