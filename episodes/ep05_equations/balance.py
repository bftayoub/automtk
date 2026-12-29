"""Pièces de l'épisode 5 : balance dont le pivot est le signe « = », balle, raquette, pièces de monnaie, blocs."""

import numpy as np
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Animation,
    Arc,
    Circle,
    Ellipse,
    Line,
    MathTex,
    Mobject,
    RoundedRectangle,
    Text,
    UpdateFromAlphaFunc,
    VGroup,
    VMobject,
    linear,
)

from core.theme import (
    AMBER,
    BG,
    BORDER,
    CYAN,
    EQUATION_POS,
    FONT,
    MUTED,
    SAFE_X,
    SMOOTH,
    SURFACE,
    TEXT,
    fit_safe,
    shade,
)

LEFT_PAN, RIGHT_PAN = -1, 1
PIVOT = np.array([SAFE_X, -2.42, 0])
ARM, PAN_WIDTH, PAN_Y = 1.55, 2.4, -1.85
GAP = 0.06  # jour entre deux blocs empilés


def bold(content: str, size: float, color: str = TEXT) -> Text:
    return Text(content, font=FONT, weight="BOLD", font_size=size, color=color)


def tex(*parts: tuple[str, str], font_size: float = 60) -> MathTex:
    """Équation active. Chaque morceau (TeX, couleur) se manipule séparément."""
    eq = MathTex(*(t for t, _ in parts), font_size=font_size)
    for sub, (_, color) in zip(eq, parts, strict=True):
        sub.set_color(color)
    return fit_safe(eq.set_stroke(width=1.4)).move_to(EQUATION_POS)


def symbol(content: str, color: str, font_size: float = 60) -> MathTex:
    return MathTex(content, font_size=font_size, color=color).set_stroke(width=1.4)


def pill(content: str | Mobject, color: str, size: float = 34) -> VGroup:
    """Texte (ou petit groupe) dans une pastille de la même couleur."""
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
    return VGroup(box, inside.move_to(box)).set_z_index(6)


# --- Objets -------------------------------------------------------------------------------------
def ball(radius: float, mark: str = "") -> VGroup:
    """Balle de tennis. `mark` s'écrit entre les deux coutures."""
    skin = Circle(radius=radius, fill_color=CYAN, fill_opacity=1, stroke_color=shade(CYAN, 0.35)).set_stroke(
        width=5 * radius
    )
    seams = VGroup()
    for side in (-1, 1):
        middle = 0 if side < 0 else PI
        seam = Arc(radius=0.95 * radius, start_angle=middle - 0.83, angle=1.66, arc_center=(1.35 * side * radius, 0, 0))
        seams.add(seam.set_stroke(TEXT, width=8 * radius))
    text = VGroup(bold(mark, 95 * radius, BG)) if mark else VGroup()
    return VGroup(skin, seams, text)


def racket(height: float) -> VGroup:
    """Raquette debout, centrée sur l'origine."""
    a, b, up = 0.23 * height, 0.28 * height, 0.22 * height
    strings = VGroup()
    for k in np.linspace(-0.72, 0.72, 7):
        reach = np.sqrt(1 - k**2)
        strings.add(Line((k * a, up - b * reach, 0), (k * a, up + b * reach, 0)))
        strings.add(Line((-a * reach, up + k * b, 0), (a * reach, up + k * b, 0)))
    strings.set_stroke(MUTED, width=0.9 * height)
    head = Ellipse(width=2 * a, height=2 * b).move_to((0, up, 0)).set_stroke(TEXT, width=4.2 * height)
    neck = VGroup(
        *(Line((s * 0.62 * a, up - 0.8 * b, 0), (s * 0.05 * a, -0.17 * height, 0)) for s in (-1, 1))
    ).set_stroke(TEXT, width=3.4 * height)
    grip = RoundedRectangle(
        width=0.085 * height,
        height=0.36 * height,
        corner_radius=0.035 * height,
        fill_color=MUTED,
        fill_opacity=1,
        stroke_width=0,
    ).move_to((0, -0.32 * height, 0))
    return VGroup(strings, neck, head, grip)


def coin(color: str = TEXT, width: float = 1.05, height: float = 0.22) -> RoundedRectangle:
    """Pièce de 1 € vue par la tranche."""
    return RoundedRectangle(
        width=width,
        height=height - 0.03,
        corner_radius=0.08,
        fill_color=shade(color, 0.12),
        fill_opacity=1,
        stroke_color=shade(color, 0.5),
        stroke_width=2,
    )


def pile(color: str = TEXT) -> VGroup:
    """Dix pièces, de bas en haut, et l'étiquette « 10 € »."""
    coins = VGroup(*(coin(color).shift(0.22 * k * UP) for k in range(10))).center()
    return VGroup(coins, pill("10 €", color, 28))


def euro(content: str = "1 €", color: str = TEXT, radius: float = 0.5) -> VGroup:
    """Pièce vue de face, avec sa valeur."""
    disc = Circle(radius=radius, fill_color=shade(color, 0.12), fill_opacity=1, stroke_color=shade(color, 0.5))
    ring = Circle(radius=0.82 * radius, stroke_color=shade(color, 0.4), stroke_width=2)
    text = bold(content, 34, BG)
    if text.width > 1.35 * radius:
        text.scale_to_fit_width(1.35 * radius)
    return VGroup(disc.set_stroke(width=4), ring, text.move_to(disc))


def block(content: str = "", color: str = MUTED, width: float = 1.0, height: float = 1.0, size: float = 60) -> VGroup:
    """Bloc posé sur un plateau : `x`, un nombre `a` ou `b`, ou sans nom."""
    box = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.16,
        fill_color=shade(color, 0.78),
        fill_opacity=1,
        stroke_color=color,
        stroke_width=4,
    )
    return VGroup(box, *([symbol(content, color, size).move_to(box)] if content else []))


def x_block(side: float = 1.0) -> VGroup:
    return block("x", CYAN, side, side, 66 * side)


def tile(color: str = MUTED) -> RoundedRectangle:
    """Nombre sans nom, dans une équation."""
    return RoundedRectangle(
        width=0.6, height=0.6, corner_radius=0.14, fill_color=SURFACE, fill_opacity=1, stroke_color=color
    ).set_stroke(width=4)


# --- Balance ------------------------------------------------------------------------------------
class Balance(VGroup):
    """Balance à deux plateaux. Un angle positif la fait pencher à gauche.

    `loads` contient les objets posés sur chaque plateau : ils montent et descendent avec lui.
    """

    def __init__(self) -> None:
        self.angle = 0.0
        self.loads: dict[int, list[Mobject]] = {LEFT_PAN: [], RIGHT_PAN: []}
        column = Line(PIVOT, PIVOT + 0.6 * DOWN).set_stroke(BORDER, 20)
        foot = RoundedRectangle(
            width=1.9, height=0.17, corner_radius=0.08, fill_color=BORDER, fill_opacity=1, stroke_width=0
        ).move_to(PIVOT + 0.65 * DOWN)
        self.beam = Line(PIVOT + ARM * LEFT, PIVOT + ARM * RIGHT).set_stroke(MUTED, 12)
        self.pans = VGroup(*(self._pan(side) for side in (LEFT_PAN, RIGHT_PAN)))
        self.disc = Circle(radius=0.37, fill_color=SURFACE, fill_opacity=1, stroke_color=TEXT, stroke_width=4)
        self.equal = symbol("=", TEXT, 56)
        self.pivot = VGroup(self.disc.move_to(PIVOT), self.equal.move_to(PIVOT)).set_z_index(4)
        super().__init__(column, foot, self.beam, self.pans, self.pivot)

    def _pan(self, side: int) -> VGroup:
        end = PIVOT + side * ARM * RIGHT
        rod = Line(end, (end[0], PAN_Y - 0.08, 0)).set_stroke(MUTED, 8)
        plate = RoundedRectangle(
            width=PAN_WIDTH, height=0.15, corner_radius=0.07, fill_color=MUTED, fill_opacity=1, stroke_width=0
        ).move_to((end[0], PAN_Y - 0.075, 0))
        return VGroup(rod, plate)

    def drop(self, side: int, angle: float | None = None) -> float:
        """Hauteur ajoutée au plateau par l'inclinaison."""
        return side * ARM * np.sin(self.angle if angle is None else angle)

    def spot(self, side: int, x: float = 0.0, y: float = 0.0) -> np.ndarray:
        """Point du plateau : `x` depuis son milieu, `y` au-dessus de sa surface."""
        return np.array([PIVOT[0] + side * ARM + x, PAN_Y + y + self.drop(side), 0])

    def put(self, side: int, mob: Mobject, x: float = 0.0, y: float = 0.0) -> Mobject:
        """Pose `mob` sur un plateau, `y` au-dessus de sa surface."""
        mob.move_to(self.spot(side, x, y) + mob.height / 2 * UP)
        self.loads[side].append(mob)
        return mob

    def free(self, *mobs: Mobject) -> None:
        """Ces objets quittent la balance : ils ne suivent plus les plateaux."""
        gone = {id(m) for m in mobs}
        for side, loads in self.loads.items():
            self.loads[side] = [m for m in loads if id(m) not in gone]

    def empty(self) -> list[Mobject]:
        mobs = [m for loads in self.loads.values() for m in loads]
        self.loads = {LEFT_PAN: [], RIGHT_PAN: []}
        return mobs

    def lean(self, angle: float) -> None:
        for pan, side in zip(self.pans, (LEFT_PAN, RIGHT_PAN), strict=True):
            shift = (self.drop(side, angle) - self.drop(side)) * UP
            for mob in (pan, *self.loads[side]):
                mob.shift(shift)
        self.beam.rotate(angle - self.angle, about_point=PIVOT)
        self.angle = angle

    def tilt(self, goal: float, spring: bool = False, **kwargs) -> Animation:
        """Penche jusqu'à `goal`. `spring` : oscille avant de se stabiliser."""
        start = self.angle

        def move(_: Mobject, alpha: float) -> None:
            left = np.cos(3 * PI * alpha) * (1 - alpha) ** 2 if spring else 1 - alpha
            self.lean(goal + (start - goal) * left)

        return UpdateFromAlphaFunc(self, move, **{"rate_func": linear if spring else SMOOTH, **kwargs})

    def sway(self, size: float = 0.05, **kwargs) -> Animation:
        """Petit balancement autour de la position actuelle."""
        start = self.angle

        def move(_: Mobject, alpha: float) -> None:
            self.lean(start + size * np.sin(2 * PI * alpha) * (1 - alpha))

        return UpdateFromAlphaFunc(self, move, **{"rate_func": linear, **kwargs})


def price_tag() -> VGroup:
    """Étiquette de magasin : boîte, œillet et ficelle, prix caché, remise, prix payé."""
    center = np.array([SAFE_X, -1.0, 0])
    box = RoundedRectangle(
        width=5.4, height=3.7, corner_radius=0.4, fill_color=SURFACE, fill_opacity=1, stroke_color=TEXT, stroke_width=5
    ).move_to(center)
    hole = Circle(radius=0.13, fill_color=BG, fill_opacity=1, stroke_color=TEXT, stroke_width=4).move_to(
        center + 1.5 * UP
    )
    string = VMobject().set_stroke(MUTED, 5)
    string.set_points_smoothly([center + p for p in np.array([[0, 1.5, 0], [0.3, 2.05, 0], [1.1, 2.3, 0]])])
    before = bold("avant", 38, MUTED).move_to(center + np.array([-1.4, 0.8, 0]))
    off = pill("−20 %", AMBER, 38).move_to(center + np.array([-1.4, -0.15, 0]))
    left = bold("reste 80 %", 32, AMBER).move_to(center + np.array([1.15, -0.15, 0]))
    now = bold("40 €", 76, TEXT).move_to(center + np.array([0, -1.15, 0]))
    return VGroup(VGroup(string, box, hole), before, off, left, now)
