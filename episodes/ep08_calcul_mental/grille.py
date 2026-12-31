"""Pièces de l'épisode 8 : rectangles de carreaux, cotes, compte à rebours, étiquette de prix."""

import numpy as np
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    TAU,
    UP,
    Animation,
    Arc,
    Circle,
    FadeIn,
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
    CORAL,
    CYAN,
    EQUATION_POS,
    FONT,
    MUTED,
    SAFE_X,
    SURFACE,
    TEXT,
    fit_safe,
    shade,
)

DIM = 0.28  # les carreaux sont un peu sombres : ils s'allument quand la voix les nomme


# --- Textes -------------------------------------------------------------------------------------
def bold(content: str, size: float, color: str = TEXT) -> Text:
    return Text(content, font=FONT, weight="BOLD", font_size=size, color=color)


def tex(*parts: str | tuple[str, str], font_size: float = 60) -> MathTex:
    """Équation active. Chaque morceau, `"TeX"` ou `("TeX", couleur)`, se manipule séparément."""
    pairs = [(p, TEXT) if isinstance(p, str) else p for p in parts]
    eq = MathTex(*(t for t, _ in pairs), font_size=font_size)
    for sub, (_, color) in zip(eq, pairs, strict=True):
        sub.set_color(color)
    return fit_safe(eq.set_stroke(width=1.4)).move_to(EQUATION_POS)


def pill(content: str | Mobject, color: str, size: float = 36) -> VGroup:
    """Texte dans une pastille unie : il reste lisible sur les carreaux."""
    inside = bold(content, size, color) if isinstance(content, str) else content
    height = 0.0175 * size
    box = RoundedRectangle(
        width=inside.width + 0.42,
        height=height,
        corner_radius=height / 2,
        fill_color=SURFACE,
        fill_opacity=1,
        stroke_color=color,
        stroke_width=3,
    )
    return VGroup(box, inside.move_to(box)).set_z_index(6)


# --- Carreaux -----------------------------------------------------------------------------------
def strip(cols: int, cell: float, color: str = CYAN) -> VMobject:
    """Une rangée de carreaux, en un seul objet : 630 carreaux restent rapides à dessiner."""
    side = 0.86 * cell
    one = RoundedRectangle(width=side, height=side, corner_radius=0.2 * side).points
    line = VMobject(stroke_width=0, fill_color=shade(color, DIM), fill_opacity=1)
    line.points = np.concatenate([one + np.array([(i - (cols - 1) / 2) * cell, 0, 0]) for i in range(cols)])
    return line


class Field(VGroup):
    """Rectangle de `rows` rangées de `cols` carreaux, rangé de haut en bas."""

    def __init__(self, cols: int, rows: int, cell: float, left: float, top: float, color: str = CYAN) -> None:
        self.cols, self.cell = cols, cell
        super().__init__(
            *(
                strip(cols, cell, color).move_to((left + cols * cell / 2, top - (k + 0.5) * cell, 0))
                for k in range(rows)
            )
        )


def tint(rows: Mobject, color: str, amount: float = DIM) -> Mobject:
    """Copie des rangées dans une autre couleur, à utiliser comme but d'une animation."""
    return rows.copy().set_fill(shade(color, amount))


# --- Cotes --------------------------------------------------------------------------------------
def side_mark(rows: Mobject, content: str, color: str = TEXT, size: float = 42) -> VGroup:
    """Hauteur du rectangle, à gauche : un trait et son nombre."""
    x, low, high = rows.get_left()[0] - 0.16, rows.get_bottom()[1] + 0.03, rows.get_top()[1] - 0.03
    line = VGroup(Line((x, low, 0), (x, high, 0)), *(Line((x, y, 0), (x + 0.1, y, 0)) for y in (low, high)))
    text = bold(content, size, color)
    return VGroup(line.set_stroke(color, 4), text.move_to((x - 0.14 - text.width / 2, (low + high) / 2, 0)))


def top_mark(rows: Mobject, content: str, color: str = TEXT, size: float = 42) -> VGroup:
    """Largeur du rectangle, au-dessus : un trait et son nombre."""
    y, left, right = rows.get_top()[1] + 0.16, rows.get_left()[0] + 0.03, rows.get_right()[0] - 0.03
    line = VGroup(Line((left, y, 0), (right, y, 0)), *(Line((x, y, 0), (x, y - 0.1, 0)) for x in (left, right)))
    text = bold(content, size, color)
    return VGroup(line.set_stroke(color, 4), text.move_to(((left + right) / 2, y + 0.12 + text.height / 2, 0)))


# --- Compte à rebours ---------------------------------------------------------------------------
class Countdown(VGroup):
    """Anneau qui se vide, avec les secondes qui restent."""

    def __init__(self, center: tuple[float, float, float], seconds: int = 5, radius: float = 1.05) -> None:
        self.center_point, self.seconds, self.radius = np.array(center), seconds, radius
        self.track = Circle(radius=radius, stroke_color=BORDER, stroke_width=20).move_to(center)
        self.arc = self._arc(1.0)
        self.number = self._digit(seconds)
        super().__init__(self.track, self.arc, self.number)

    def _color(self, left: float) -> str:
        return CORAL if left <= 1 else AMBER

    def _arc(self, share: float) -> Arc:
        arc = Arc(radius=self.radius, start_angle=PI / 2, angle=max(share, 0.001) * TAU, arc_center=self.center_point)
        return arc.set_stroke(self._color(share * self.seconds), 20)

    def _digit(self, left: int) -> Text:
        return bold(str(left), 110, self._color(left)).move_to(self.center_point)

    def second(self, left: int) -> list[Animation]:
        """Animations d'une seconde : l'anneau se vide pendant que « left » s'affiche."""

        def drain(arc: Mobject, alpha: float) -> None:
            arc.become(self._arc((left - alpha) / self.seconds))

        return [
            UpdateFromAlphaFunc(self.arc, drain, run_time=1, rate_func=linear),
            FadeIn(self.number, scale=1.5, run_time=0.25),
        ]


# --- Étiquette de prix --------------------------------------------------------------------------
def price_tag(width: float = 3.6, height: float = 2.5) -> VGroup:
    """Étiquette vide, avec son œillet et sa ficelle, centrée sur l'axe de la safe zone."""
    box = RoundedRectangle(
        width=width, height=height, corner_radius=0.32, fill_color=SURFACE, fill_opacity=1, stroke_color=MUTED
    ).set_stroke(width=5)
    hole = Circle(radius=0.13, fill_color=BG, fill_opacity=1, stroke_color=MUTED, stroke_width=4)
    hole.move_to(box.get_top() + 0.32 * DOWN)
    string = VGroup(
        *(Line(hole.get_center(), box.get_top() + 0.55 * UP + 0.28 * side) for side in (LEFT, RIGHT))
    ).set_stroke(MUTED, 4)
    return VGroup(string, box, hole).move_to((SAFE_X, -0.7, 0))
