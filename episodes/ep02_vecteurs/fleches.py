"""Pièces de l'épisode 2 : quadrillage, flèche redessinable, colonne de coordonnées, vue 3D."""

from functools import lru_cache

import numpy as np
from manim import (
    Animation,
    CapStyleType,
    Circle,
    DashedLine,
    Dot,
    Line,
    LineJointType,
    MathTex,
    Polygon,
    RoundedRectangle,
    VGroup,
    VMobject,
)

from core.theme import AMBER, BG, BORDER, CORAL, CYAN, SAFE_X, SURFACE, TEXT, glow, shade

U = 0.84  # côté d'une case
COLS, ROWS = 7, 5
GRID_Y = -1.0
ROW_GAP = 0.6  # entre deux nombres d'une colonne


def at(i: float, j: float) -> np.ndarray:
    """Centre de la case (colonne i, ligne j), comptées depuis le coin inférieur gauche."""
    return np.array([SAFE_X + (i - (COLS - 1) / 2) * U, GRID_Y + (j - (ROWS - 1) / 2) * U, 0.0])


# --- Quadrillage -----------------------------------------------------------------


def cell(i: int, j: int, color: str = SURFACE, border: str = BORDER) -> RoundedRectangle:
    size = 0.92 * U
    shape = RoundedRectangle(
        width=size,
        height=size,
        corner_radius=0.16 * size,
        fill_color=color,
        fill_opacity=1,
        stroke_color=border,
        stroke_width=2.5,
    )
    return shape.move_to(at(i, j)).set_z_index(-10)


def board() -> VGroup:
    return VGroup(*(cell(i, j) for j in range(ROWS) for i in range(COLS)))


def lit(i: int, j: int, color: str = CYAN) -> RoundedRectangle:
    """Case allumée, sous les flèches."""
    return cell(i, j, shade(color, 0.6), color).set_z_index(-5)


# --- Flèche ----------------------------------------------------------------------


class Vec(VGroup):
    """Flèche épaisse aux bouts arrondis. `put` la redessine entre deux points."""

    TIP = 0.42

    def __init__(self, start, end, color: str = CYAN, width: float = 13) -> None:
        shaft = VMobject(stroke_color=color, stroke_width=width).set_cap_style(CapStyleType.ROUND)
        head = VMobject(
            stroke_color=color, stroke_width=6, fill_color=color, fill_opacity=1, joint_type=LineJointType.ROUND
        )
        super().__init__(shaft, head)
        self.put(start, end)
        self.set_z_index(2)

    @property
    def start(self) -> np.ndarray:
        return self[0].points[0].copy()

    @property
    def end(self) -> np.ndarray:
        return self[1].points[3].copy()

    def put(self, start, end) -> "Vec":
        start, end = np.array(start, float), np.array(end, float)
        length = max(np.linalg.norm(end - start), 1e-4)
        along = (end - start) / length if length > 1e-4 else np.array([1.0, 0, 0])
        side = np.array([-along[1], along[0], 0])
        tip = min(self.TIP, 0.7 * length)
        base = end - tip * along
        self[0].set_points_as_corners([start, base + 0.3 * tip * along])
        self[1].set_points_as_corners(
            [base + 0.48 * tip * side, end, base - 0.48 * tip * side, base + 0.48 * tip * side]
        )
        return self

    def halo(self, color: str = AMBER, strength: float = 1.0) -> VGroup:
        return glow(VGroup(*self).family_members_with_points()[0], color, strength)


class Grow(Animation):
    """Trace la flèche depuis son point de départ."""

    def __init__(self, vec: Vec, **kwargs) -> None:
        self.a, self.b = vec.start, vec.end
        super().__init__(vec, introducer=True, **kwargs)

    def interpolate_mobject(self, alpha: float) -> None:
        t = self.rate_func(alpha)
        self.mobject.put(self.a, self.a + max(t, 0.01) * (self.b - self.a)).set_opacity(float(t > 0.03))


class Reach(Animation):
    """Amène la flèche sur un nouveau départ et une nouvelle arrivée, en restant une vraie flèche."""

    def __init__(self, vec: Vec, start, end, **kwargs) -> None:
        self.to = np.array(start, float), np.array(end, float)
        super().__init__(vec, **kwargs)

    def begin(self) -> None:
        self.origin = self.mobject.start, self.mobject.end
        super().begin()

    def interpolate_mobject(self, alpha: float) -> None:
        t = self.rate_func(alpha)
        self.mobject.put(*(a + t * (b - a) for a, b in zip(self.origin, self.to, strict=True)))


def legs(start, end, h_color: str = CYAN, v_color: str = CYAN) -> VGroup:
    """Côté horizontal puis côté vertical d'une flèche."""
    start, end = np.array(start, float), np.array(end, float)
    corner = np.array([end[0], start[1], 0.0])
    sides = VGroup()
    for a, b, color in ((start, corner, h_color), (corner, end, v_color)):
        if np.linalg.norm(b - a) > 0.08:
            sides.add(DashedLine(a, b, dash_length=0.14, dashed_ratio=0.6, stroke_color=color, stroke_width=7))
        else:
            sides.add(VGroup())
    return sides.set_z_index(1)


def bar(a, b, color: str) -> Line:
    """Trait plein et épais, pour mettre des côtés bout à bout."""
    line = Line(a, b, stroke_color=color, stroke_width=12).set_cap_style(CapStyleType.ROUND)
    return line.set_z_index(1)


# --- Points et punaise -------------------------------------------------------------


def bold(tex: MathTex, width: float = 1.4) -> MathTex:
    return tex.set_stroke(width=width)


def point(where) -> Dot:
    return Dot(where, radius=0.13, color=TEXT, stroke_color=BG, stroke_width=4).set_z_index(3)


def letter(name: str, where, offset, color: str = TEXT) -> VGroup:
    """Nom d'un point, sur une pastille unie pour rester lisible sur le quadrillage."""
    disc = Circle(radius=0.29, fill_color=BG, fill_opacity=1, stroke_color=color, stroke_width=3)
    text = bold(MathTex(name, font_size=44, color=color))
    return VGroup(disc, text.move_to(disc)).move_to(np.array(where) + np.array([*offset, 0])).set_z_index(4)


def pin(where) -> VGroup:
    """Punaise dont la pointe touche `where`."""
    x, y, _ = where
    needle = Line((x, y, 0), (x + 0.13, y + 0.4, 0), stroke_color=TEXT, stroke_width=6)
    head = Circle(radius=0.27, fill_color=CORAL, fill_opacity=1, stroke_color=shade(CORAL), stroke_width=4)
    shine = Circle(radius=0.1, fill_color=TEXT, fill_opacity=0.75, stroke_width=0)
    head.move_to((x + 0.17, y + 0.52, 0))
    return VGroup(needle, head, shine.move_to((x + 0.1, y + 0.6, 0))).set_z_index(6)


# --- Colonnes de coordonnées ---------------------------------------------------------


@lru_cache(maxsize=256)
def _number(text: str, color: str, font_size: float) -> VGroup:
    if text.startswith("-"):  # le signe moins est ce qu'on apprend : il se voit
        tex = MathTex("-", text[1:], font_size=font_size, color=color)
        tex[0].set_color(CORAL)
        return bold(tex)
    return bold(MathTex(text, font_size=font_size, color=color))


def number(text: str, color: str = CYAN, font_size: float = 50) -> MathTex:
    return _number(str(text), color, font_size).copy()


def paren(height: float, side: int, color: str) -> VMobject:
    """Parenthèse dessinée, de n'importe quelle hauteur. `side` : -1 à gauche, +1 à droite."""
    h, depth = height / 2, 0.16
    curve = VMobject(stroke_color=color, stroke_width=5)
    curve.set_points_smoothly(
        [
            np.array([0, h, 0]),
            np.array([side * depth, 0.45 * h, 0]),
            np.array([side * depth, -0.45 * h, 0]),
            np.array([0, -h, 0]),
        ]
    )
    return curve.set_cap_style(CapStyleType.ROUND)


def column(values, colors=CYAN, width: float = 0.5, font_size: float = 50, color: str | None = None) -> VGroup:
    """Coordonnées en colonne : (parenthèse, nombres, parenthèse), centrée sur l'origine."""
    colors = [colors] * len(values) if isinstance(colors, str) else colors
    rows = VGroup()
    for k, (value, tint) in enumerate(zip(values, colors, strict=True)):
        rows.add(number(value, tint, font_size).move_to((0, ((len(values) - 1) / 2 - k) * ROW_GAP, 0)))
    height = len(values) * ROW_GAP + 0.1
    sides = [paren(height, s, color or colors[0]).move_to((s * (width / 2 + 0.16), 0, 0)) for s in (-1, 1)]
    return VGroup(sides[0], rows, sides[1])


def slot(color: str = CYAN) -> RoundedRectangle:
    """Place vide dans une colonne, avant de connaître le nombre."""
    return RoundedRectangle(
        width=0.42,
        height=0.46,
        corner_radius=0.1,
        stroke_color=color,
        stroke_width=3,
        fill_color=SURFACE,
        fill_opacity=1,
    )


# --- Troisième dimension -------------------------------------------------------------


def project(i: float, j: float, k: float, tilt: float) -> np.ndarray:
    """Point (i à droite, j vers le haut, k vers le spectateur), à plat (`tilt` = 0) ou en perspective (1)."""
    yaw, pitch = np.radians(34) * tilt, np.radians(37) * tilt
    x, y, z = (i - (COLS - 1) / 2) * U, (j - (ROWS - 1) / 2) * U, k * U
    near = z * np.cos(yaw) - x * np.sin(yaw)
    flat = np.array([x * np.cos(yaw) + z * np.sin(yaw), y * np.cos(pitch) - near * np.sin(pitch), 0])
    return (1 + 0.12 * tilt) * flat + np.array([SAFE_X - 0.35 * tilt, GRID_Y + 1.1 * tilt, 0])


def wall(tilt: float) -> VGroup:
    """Le quadrillage, basculé. Ses bords s'effacent pour laisser la place au sol."""
    r, tiles = 0.46, VGroup()
    flat = 1 - min(tilt, 1)
    for j in range(ROWS):
        for i in range(COLS):
            low = -r * flat if j == 0 else -r
            corners = [project(i + a, j + b, 0, tilt) for a, b in ((-r, low), (r, low), (r, r), (-r, r))]
            shown = flat if i > 5 or j > 2 else 1
            tiles.add(_tile(corners, SURFACE, shown))
    return tiles.set_z_index(-10)


def floor(tilt: float) -> VGroup:
    """Le sol, devant le quadrillage : on y compte les cases en profondeur."""
    r, tiles = 0.46, VGroup()
    for k in range(3):
        for i in range(6):
            back = max(k - r, 0)
            corners = [project(i + a, 0, c, tilt) for a, c in ((-r, back), (r, back), (r, k + r), (-r, k + r))]
            tiles.add(_tile(corners, BORDER, 0.55 * min(tilt, 1)))
    return tiles.set_z_index(-9)


def _tile(corners: list, color: str, opacity: float) -> Polygon:
    return Polygon(
        *corners, fill_color=color, fill_opacity=opacity, stroke_color=BORDER, stroke_width=2.5, stroke_opacity=opacity
    )


def box_edges(tilt: float, depth: float, i: int = 1, j: int = 0, w: int = 3, h: int = 1) -> VGroup:
    """Arêtes de la boîte dont la flèche est la diagonale : elles donnent la profondeur à lire."""
    p = lambda a, b, c: project(i + a * w, j + b * h, c * depth, tilt)  # noqa: E731
    edges = VGroup()
    for a, b in (
        ((0, 0, 0), (0, 1, 0)),
        ((0, 1, 0), (1, 1, 0)),
        ((0, 0, 1), (1, 0, 1)),
        ((1, 0, 1), (1, 1, 1)),
        ((1, 1, 1), (0, 1, 1)),
        ((0, 1, 1), (0, 0, 1)),
        ((0, 0, 0), (0, 0, 1)),
        ((0, 1, 0), (0, 1, 1)),
        ((1, 0, 0), (1, 0, 1)),
    ):
        edges.add(Line(p(*a), p(*b), stroke_color=TEXT, stroke_width=2.5, stroke_opacity=0.45))
    return edges.set_z_index(0)
