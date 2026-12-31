"""Pièces de l'épisode 9 : échelle verticale avec un curseur, cartes d'argent et de dettes, cadre « toi »."""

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
    CubicBezier,
    Dot,
    Line,
    MathTex,
    Mobject,
    Polygon,
    RoundedRectangle,
    Text,
    Triangle,
    UpdateFromAlphaFunc,
    VGroup,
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
    SMOOTH,
    SURFACE,
    TEXT,
    fit_safe,
    shade,
)

AXIS_X = -2.3  # l'échelle
SIDE_X = 0.95  # axe de la colonne de droite, où sont les cartes
FRAME_TOP, FRAME_BOTTOM = -0.05, -3.08
WAITING = np.array([SIDE_X, 0.78, 0])  # une carte au-dessus du cadre ne compte pas encore
SLOTS = [np.array([SIDE_X, y, 0]) for y in (-0.98, -2.25)]
COLUMNS = [SIDE_X + dx for dx in (-1.04, 0, 1.04)]
ROWS = [-0.72, -1.38, -2.04, -2.7]  # la première rangée est celle des dettes ajoutées
MINUS = "−"


def bold(content: str, size: float, color: str = TEXT) -> Text:
    return Text(content, font=FONT, weight="BOLD", font_size=size, color=color)


def tex(*parts: str | tuple[str, str], font_size: float = 60) -> MathTex:
    """Équation active. Chaque morceau, du TeX ou (TeX, couleur), se manipule séparément."""
    pairs = [(p, TEXT) if isinstance(p, str) else p for p in parts]
    eq = MathTex(*(t for t, _ in pairs), font_size=font_size)
    for sub, (_, color) in zip(eq, pairs, strict=True):
        sub.set_color(color)
    return fit_safe(eq.set_stroke(width=1.4)).move_to(EQUATION_POS)


def signed(value: int, plus: bool = False) -> str:
    return f"{MINUS}{-value}" if value < 0 else f"+{value}" if plus and value else f"{value}"


def tone(value: float) -> str:
    """Couleur d'un total : négatif, nul ou positif."""
    return CORAL if value < -1e-3 else CYAN if value > 1e-3 else TEXT


def pill(content: str, color: str, size: float = 34) -> VGroup:
    text = bold(content, size, color)
    height = 0.0175 * size
    box = RoundedRectangle(
        width=text.width + 0.42,
        height=height,
        corner_radius=height / 2,
        fill_color=SURFACE,
        fill_opacity=1,
        stroke_color=color,
        stroke_width=3,
    )
    return VGroup(box, text.move_to(box)).set_z_index(6)


# --- Cartes -------------------------------------------------------------------------------------
def money_card(value: int | None, width: float = 3.0, height: float = 0.98) -> VGroup:
    """Argent (`value` positif) ou dette (négatif). `None` : une dette dont on ne connaît pas le montant."""
    color = CORAL if value is None or value < 0 else CYAN
    box = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.2,
        fill_color=shade(color, 0.76),
        fill_opacity=1,
        stroke_color=color,
        stroke_width=4,
    )
    name = bold("dette", 30, color) if color == CORAL else bold("argent", 27, color)
    amount = bold("? €" if value is None else f"{signed(value, plus=True)} €", 44)
    name.move_to(box.get_left() + (0.2 + name.width / 2) * RIGHT)
    amount.move_to(box.get_right() + (0.2 + amount.width / 2) * LEFT)
    return VGroup(box, name, amount)


def mini_debt(value: int = -2) -> VGroup:
    """Petite dette, pour en montrer beaucoup."""
    box = RoundedRectangle(
        width=0.94,
        height=0.56,
        corner_radius=0.14,
        fill_color=shade(CORAL, 0.76),
        fill_opacity=1,
        stroke_color=CORAL,
        stroke_width=3,
    )
    return VGroup(box, bold(f"{signed(value)} €", 28).move_to(box))


def person_frame() -> VGroup:
    """Le cadre « toi » : seules les cartes posées dedans comptent dans le total."""
    box = RoundedRectangle(
        width=3.36,
        height=FRAME_TOP - FRAME_BOTTOM,
        corner_radius=0.28,
        fill_color=SURFACE,
        fill_opacity=0.75,
        stroke_color=BORDER,
        stroke_width=5,
    ).move_to((SIDE_X, (FRAME_TOP + FRAME_BOTTOM) / 2, 0))
    tag = pill("toi", TEXT, 28).move_to((SIDE_X, FRAME_TOP, 0))
    return VGroup(box, tag).set_z_index(-5)


def friend(radius: float = 0.46) -> VGroup:
    """L'ami à qui on doit de l'argent."""
    head = Circle(radius=radius, fill_color=shade(MUTED, 0.35), fill_opacity=1, stroke_color=TEXT, stroke_width=4)
    eyes = VGroup(*(Dot((s * 0.34 * radius, 0.16 * radius, 0), 0.11 * radius, color=TEXT) for s in (-1, 1)))
    smile = Arc(0.48 * radius, 1.15 * PI, 0.7 * PI, stroke_color=TEXT, stroke_width=5).shift(0.02 * radius * DOWN)
    return VGroup(head, eyes, smile)


def slash_over(mob: Mobject, color: str = TEXT) -> Line:
    """Trait en travers d'un objet : annulé."""
    line = Line(mob.get_corner(DOWN + LEFT) + 0.12 * LEFT, mob.get_corner(UP + RIGHT) + 0.12 * RIGHT)
    return line.set_stroke(color, 9).set_z_index(8)


# --- Signes géants ------------------------------------------------------------------------------
def bar(color: str = CORAL, length: float = 1.9, thickness: float = 0.42, upright: bool = False) -> RoundedRectangle:
    """Un signe moins. Deux barres croisées font un plus."""
    shape = RoundedRectangle(
        width=length, height=thickness, corner_radius=thickness / 2, fill_color=color, fill_opacity=1, stroke_width=0
    )
    return shape.rotate(PI / 2) if upright else shape


# --- Échelle ------------------------------------------------------------------------------------
class Ladder(VGroup):
    """Échelle graduée verticale. Une barre part de zéro et suit le curseur, qui affiche sa valeur."""

    def __init__(self, low: int, high: int, step: int = 1, top: float = 1.35, plus: bool = False) -> None:
        self.low, self.high, self.plus, self.value = low, high, plus, 0.0
        bottom = FRAME_BOTTOM
        self.unit = (top - bottom) / (high - low + 1)
        self.zero = bottom + self.unit * (0.5 - low)
        self.half = min(0.24, 0.53 * self.unit)
        self.axis = Line((AXIS_X, bottom, 0), (AXIS_X, top, 0)).set_stroke(MUTED, 7)
        tip = Triangle(fill_color=MUTED, fill_opacity=1, stroke_width=0).scale(0.13).move_to((AXIS_X, top + 0.03, 0))
        self.ticks, self.labels = VGroup(), VGroup()
        for v in range(low, high + 1):
            wide = v % step == 0
            reach = 0.14 if wide else 0.08
            self.ticks.add(
                Line((AXIS_X - reach, self.y(v), 0), (AXIS_X + reach, self.y(v), 0)).set_stroke(
                    TEXT if v == 0 else MUTED, 4
                )
            )
            if wide:
                text = bold(signed(v, plus), 30, tone(v))
                self.labels.add(text.move_to((AXIS_X - 0.3 - text.width / 2, self.y(v), 0)))
        self.level = self._level()
        self.numbers = {v: self._number(v) for v in range(low, high + 1)}
        self.cursor = VGroup(self._tag(), self.numbers[0].copy()).set_z_index(5)
        self._shown = 0
        super().__init__(VGroup(self.axis, tip), self.ticks, self.labels, self.level, self.cursor)

    def y(self, value: float) -> float:
        return self.zero + value * self.unit

    def _level(self) -> RoundedRectangle:
        height = max(abs(self.value) * self.unit, 0.02)
        level = RoundedRectangle(
            width=0.2, height=height, corner_radius=min(0.09, height / 2.1), fill_color=tone(self.value), stroke_width=0
        ).set_fill(opacity=1 if abs(self.value) > 0.01 else 0)
        return level.move_to((AXIS_X, (self.zero + self.y(self.value)) / 2, 0)).set_z_index(2)

    def _tag(self) -> Polygon:
        """Étiquette pointue, dont la pointe touche l'axe."""
        h, left, right, y = self.half, AXIS_X + 0.16, AXIS_X + 1.3, self.y(self.value)
        points = [(left, y, 0), (left + 0.3, y + h, 0), (right, y + h, 0), (right, y - h, 0), (left + 0.3, y - h, 0)]
        color = tone(round(self.value))
        tag = Polygon(*points, fill_color=color, fill_opacity=1, stroke_color=color, stroke_width=5)
        return tag.set_z_index(5)

    def _number(self, value: int) -> Text:
        text = bold(signed(value, self.plus), 40 if self.half > 0.2 else 31, BG)
        return text.move_to((AXIS_X + 0.83, self.zero, 0)).set_z_index(6)

    def place(self, value: float) -> None:
        self.value = value
        self.level.become(self._level())
        self.cursor[0].become(self._tag())
        near = int(np.clip(round(value), self.low, self.high))
        if near != self._shown:
            self._shown = near
            self.cursor[1].become(self.numbers[near])
        self.cursor[1].set_y(self.y(value))

    def go(self, value: float, **kwargs) -> Animation:
        """Le curseur glisse jusqu'à `value`, son nombre change à chaque graduation."""
        start = self.value
        return UpdateFromAlphaFunc(
            self, lambda _, a: self.place(start + a * (value - start)), **{"rate_func": SMOOTH, **kwargs}
        )

    def nod(self, size: float = 0.22, **kwargs) -> Animation:
        """Petit va-et-vient autour de la position actuelle : l'image reste vivante."""
        start = self.value
        return UpdateFromAlphaFunc(
            self,
            lambda _, a: self.place(start + size * np.sin(2 * PI * a) * (1 - a)),
            **{"rate_func": SMOOTH, **kwargs},
        )

    def mark(self, value: int, color: str = EMERALD) -> Dot:
        """Trace laissée sur l'axe par un résultat."""
        return Dot((AXIS_X, self.y(value), 0), 0.1, color=color, stroke_color=BG, stroke_width=3).set_z_index(4)

    def jump(self, low: int, high: int, text: str, color: str = AMBER) -> VGroup:
        """Arc fléché de `low` à `high`, à droite de l'axe, avec son écart."""
        a, b, x = (self.y(low) + 0.05, self.y(high) - (0.05 if high - low <= 2 else self.half + 0.1), AXIS_X + 0.14)
        bulge = 0.36
        curve = CubicBezier((x, a, 0), (x + bulge, a + 0.05, 0), (x + bulge, b - 0.05, 0), (x + 0.02, b, 0))
        curve.set_stroke(color, 5)
        tip = Triangle(fill_color=color, fill_opacity=1, stroke_width=0).scale(0.09).rotate(PI / 3)
        tip.move_to((x + 0.05, b - 0.01, 0))
        size = 25 if high - low <= 2 else 40
        label = bold(text, size, color)
        return VGroup(curve, tip, label.move_to((x + 0.42 + label.width / 2, (a + b) / 2 - 0.03, 0))).set_z_index(3)


# --- Abonnement ---------------------------------------------------------------------------------
def subscription() -> VGroup:
    """Carte d'abonnement : un bouton lecture et le prix par mois."""
    box = RoundedRectangle(
        width=5.4,
        height=1.05,
        corner_radius=0.24,
        fill_color=SURFACE,
        fill_opacity=1,
        stroke_color=TEXT,
        stroke_width=4,
    ).move_to((SAFE_X, 0.62, 0))
    screen = RoundedRectangle(
        width=0.92, height=0.62, corner_radius=0.14, fill_color=MUTED, fill_opacity=1, stroke_width=0
    ).move_to(box.get_left() + 0.75 * RIGHT)
    play = Triangle(fill_color=TEXT, fill_opacity=1, stroke_width=0).scale(0.17).rotate(-PI / 2).move_to(screen)
    price = bold("10 € par mois", 40).move_to(box.get_right() + 2.25 * LEFT)
    return VGroup(box, screen, play, price)


def calendar() -> VGroup:
    """Douze mois, chacun avec son paiement de dix euros : (case, mois, paiement)."""
    months = VGroup()
    names = ["janv.", "févr.", "mars", "avril", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
    for k, name in enumerate(names):
        cell = RoundedRectangle(
            width=1.34,
            height=0.95,
            corner_radius=0.16,
            fill_color=SURFACE,
            fill_opacity=1,
            stroke_color=BORDER,
            stroke_width=4,
        ).move_to((SAFE_X + (k % 4 - 1.5) * 1.46, -0.65 - (k // 4) * 1.03, 0))
        month = bold(name, 23, MUTED).move_to(cell.get_top() + 0.24 * DOWN)
        months.add(VGroup(cell, month, bold(f"{MINUS}10 €", 32, CORAL).move_to(cell.get_bottom() + 0.3 * UP)))
    return months
