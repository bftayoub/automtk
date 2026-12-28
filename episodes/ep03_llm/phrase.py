"""Pièces de l'épisode 3 : mots sur tuiles, case vide, blocs de points, curseurs de réglage, bulles."""

from pathlib import Path

import numpy as np
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    DashedVMobject,
    Line,
    MathTex,
    Polygon,
    RoundedRectangle,
    SVGMobject,
    Text,
    Transform,
    Triangle,
    VGroup,
    VMobject,
)

from core.theme import (
    AMBER,
    BORDER,
    CYAN,
    EQUATION_POS,
    FONT,
    MUTED,
    SAFE_X,
    SURFACE,
    TEXT,
    fit_safe,
    label,
    shade,
)

SMALL, BIG = 34, 58  # taille du texte : phrase sur une ligne, ou en grand sur deux lignes
CANDIDATES = ("lait", "café", "jus")
POINT_COLORS = (AMBER, shade(AMBER, 0.3), shade(AMBER, 0.55))
# Logos en une seule couleur, celle du texte. Tracés : lobehub/lobe-icons (licence MIT).
LOGOS = {"ChatGPT": "openai", "Claude": "claude", "Gemini": "gemini"}
LOGO_DIR = Path(__file__).resolve().parents[2] / "assets" / "logos"
FALLING = "pqgjy"  # lettres qui descendent sous la ligne


def _text(content: str, size: float, color: str) -> Text:
    return Text(content, font=FONT, weight="BOLD", font_size=size, color=color)


CAP = _text("L", 100, TEXT).height / 100  # hauteur d'une majuscule, par unité de taille
SLOT_WIDTH = _text("café", 100, TEXT).width / 100  # la case accueille le plus long des trois candidats


class Word(VGroup):
    """Un mot sur sa tuile. Les candidats ont tous la largeur de la case vide, qu'ils recouvrent."""

    def __init__(self, word: str, tint: str = CYAN, size: float = SMALL) -> None:
        self.word, self.tint, self.size = word, tint, size
        text = _text(word, size, tint)
        width = SLOT_WIDTH * size if word in CANDIDATES else text.width
        box = RoundedRectangle(
            width=width + 0.0085 * size,
            height=0.025 * size,
            corner_radius=0.006 * size,
            fill_color=SURFACE,
            fill_opacity=1,
            stroke_color=tint,
            stroke_width=3,
        )
        text.move_to(box)
        # Tous les mots posés sur la même ligne d'écriture, avec ou sans jambage.
        low = min(glyph.get_bottom()[1] for glyph, c in zip(text, word, strict=True) if c not in FALLING)
        text.shift((-CAP * size / 2 - low) * UP)
        super().__init__(box, text)
        self.set_z_index(2)

    def fresh(self, size: float | None = None, tint: str | None = None) -> "Word":
        return Word(self.word, tint or self.tint, size or self.size)


class Slot(VGroup):
    """La case du mot suivant : bord en pointillés et curseur qui clignote."""

    def __init__(self, size: float = SMALL) -> None:
        self.size = size
        box = RoundedRectangle(
            width=(SLOT_WIDTH + 0.0085) * size,
            height=0.025 * size,
            corner_radius=0.006 * size,
            stroke_color=AMBER,
            stroke_width=3.5,
        )
        half = 0.0075 * size
        cursor = Line(half * DOWN, half * UP, stroke_color=AMBER, stroke_width=0.14 * size)
        cursor.clock = 0.0

        def blink(mob: Line, dt: float) -> None:
            # L'épaisseur, pas l'opacité : sinon le curseur reste visible quand la case disparaît.
            mob.clock += dt
            mob.set_stroke(width=9.3 * mob.height if mob.clock % 0.8 < 0.5 else 0)

        super().__init__(DashedVMobject(box, num_dashes=26), cursor.add_updater(blink))
        self.set_z_index(1)

    def fresh(self, size: float | None = None) -> "Slot":
        return Slot(size or self.size)


def morph(mob: Word | Slot, target: Word | Slot, **kwargs) -> Transform:
    """Amène `mob` à la place, à la taille et à la couleur de `target`."""
    mob.size = target.size
    if isinstance(mob, Word):
        mob.tint = target.tint
    return Transform(mob, target, **kwargs)


def lay(
    rows: list[list[Word | Slot]], size: float, heights: list[float], align: bool = False
) -> dict[int, Word | Slot]:
    """Place de chaque mot, rangée par rangée. `align` : les rangées partent du même bord gauche."""
    places, left = {}, None
    for mobs, y in zip(rows, heights, strict=True):
        fresh = VGroup(*(m.fresh(size) for m in mobs)).arrange(RIGHT, buff=0.003 * size).move_to((SAFE_X, y, 0))
        left = fresh.get_left() if left is None else left
        if align:
            fresh.align_to(left, LEFT)
        places |= {id(m): f for m, f in zip(mobs, fresh, strict=True)}
    return places


def block(where, color: str, width: float = 0.4, height: float = 0.52) -> RoundedRectangle:
    """Un point : un petit bloc arrondi."""
    return RoundedRectangle(
        width=width, height=height, corner_radius=0.09, stroke_width=0, fill_color=color, fill_opacity=1
    ).move_to(where)


def needle() -> Triangle:
    """Curseur du tirage au sort, pointe vers le bas."""
    return Triangle(fill_color=TEXT, fill_opacity=1, stroke_width=0).rotate(PI).scale(0.24).set_z_index(4)


class Panel(VGroup):
    """Les réglages internes : une rangée de curseurs dont les boutons montent et descendent."""

    COUNT = 14

    def __init__(self, center, seed: int = 1, height: float = 1.15) -> None:
        box = RoundedRectangle(
            width=6.0, height=height, corner_radius=0.26, fill_color=SURFACE, fill_opacity=1, stroke_color=BORDER
        ).set_stroke(width=3)
        self.reach = height / 2 - 0.26
        tracks, knobs = VGroup(), VGroup()
        for x in np.linspace(-2.65, 2.65, self.COUNT):
            tracks.add(Line((x, -self.reach, 0), (x, self.reach, 0), stroke_color=MUTED, stroke_width=4))
            knobs.add(
                RoundedRectangle(
                    width=0.27, height=0.17, corner_radius=0.07, stroke_width=0, fill_color=TEXT, fill_opacity=1
                ).move_to((x, 0, 0))
            )
        super().__init__(box, tracks, knobs)
        for knob, y in zip(knobs, self.heights(seed), strict=True):
            knob.set_y(y)
        self.move_to(center)
        self.set_z_index(1)

    def heights(self, seed: int) -> np.ndarray:
        return np.random.default_rng(seed).uniform(-self.reach, self.reach, self.COUNT)

    def tune(self, seed: int, share: float = 1.0) -> list:
        """Animations qui déplacent les boutons vers le réglage `seed`, ou d'une part `share` du chemin."""
        middle = self[1].get_center()[1]
        return [
            k.animate.set_y(k.get_y() + share * (middle + y - k.get_y()))
            for k, y in zip(self[2], self.heights(seed), strict=True)
        ]


def logo(name: str, height: float) -> SVGMobject:
    return SVGMobject(str(LOGO_DIR / f"{LOGOS[name]}.svg"), height=height).set_fill(TEXT, 1).set_stroke(width=0)


def brand(name: str, scale: float = 1.0) -> VGroup:
    """Carte d'un assistant : son logo, et son nom dessous."""
    box = RoundedRectangle(
        width=1.78 * scale,
        height=1.85 * scale,
        corner_radius=0.24 * scale,
        fill_color=SURFACE,
        fill_opacity=1,
        stroke_color=TEXT,
        stroke_width=3,
    )
    picture = logo(name, 1.02 * scale).move_to((0, 0.24 * scale, 0))
    word = _text(name, 25 * scale, TEXT).move_to((0, -0.62 * scale, 0))
    return VGroup(box, picture, word).set_z_index(3)


def bricks(left: float, right: float, y: float, seed: int) -> VGroup:
    """Une réponse vue de loin : deux lignes de mots réduits à des traits, le dernier en AMBER."""
    rng, words = np.random.default_rng(seed), VGroup()
    for row, end in ((0.2, right), (-0.2, right - rng.uniform(0.6, 1.6))):
        x = left
        while x < end - 0.2:
            width = min(rng.uniform(0.28, 0.8), end - x)
            bar = RoundedRectangle(
                width=width, height=0.2, corner_radius=0.09, stroke_width=0, fill_color=CYAN, fill_opacity=1
            )
            words.add(bar.move_to((x + width / 2, y + row, 0)))
            x += width + 0.13
    words[-1].set_fill(AMBER)
    return words


def vector(where, seed: int) -> VGroup:
    """Le vecteur d'un mot : une colonne de nombres entre parenthèses."""
    values = np.random.default_rng(seed).uniform(-2, 2, 4)
    rows = VGroup(*(_text(f"{v:.1f}".replace(".", ",").replace("-", "−"), 30, CYAN) for v in values))
    rows.arrange(DOWN, buff=0.15)
    half, bend = rows.height / 2 + 0.1, 0.13
    sides = VGroup()
    for side in (-1, 1):
        curve = VMobject(stroke_color=CYAN, stroke_width=4)
        curve.set_points_smoothly(
            [np.array([side * x, y, 0]) for x, y in ((0, half), (bend, 0.45 * half), (bend, -0.45 * half), (0, -half))]
        )
        sides.add(curve.shift(side * (rows.width / 2 + 0.09) * RIGHT))
    return VGroup(rows, sides).move_to(where)


def bubble(text: str, right: bool = True, size: float = 36) -> VGroup:
    """Bulle de conversation."""
    words = _text(text, size, TEXT)
    box = RoundedRectangle(
        width=words.width + 0.8,
        height=words.height + 0.55,
        corner_radius=0.32,
        fill_color=SURFACE,
        fill_opacity=1,
        stroke_color=MUTED,
        stroke_width=3,
    )
    side = 1 if right else -1
    corner = box.get_corner(DOWN + side * RIGHT)
    tail = Polygon(
        corner + np.array([-side * 0.75, 0.03, 0]),
        corner + np.array([-side * 0.32, 0.03, 0]),
        corner + np.array([-side * 0.2, -0.28, 0]),
        fill_color=MUTED,
        fill_opacity=1,
        stroke_width=0,
    )
    return fit_safe(VGroup(tail, box, words.move_to(box)))


def chain(*words: str, size: float = 34, buff: float = 0.16) -> VGroup:
    """Étapes reliées par des flèches, à la place de l'équation. Les étapes sont les éléments pairs."""
    parts = VGroup()
    for k, word in enumerate(words):
        if k:
            parts.add(label("→", MUTED, size, "BOLD"))
        parts.add(label(word, TEXT, size, "BOLD"))
    parts.arrange(RIGHT, buff=buff)
    base = parts[0].get_bottom()[1]
    for word, part in zip(words, parts[::2], strict=True):  # même ligne d'écriture malgré les jambages
        low = min(g.get_bottom()[1] for g, c in zip(part, word.replace(" ", ""), strict=True) if c not in FALLING)
        part.shift((base - low) * UP)
    return fit_safe(parts).move_to(EQUATION_POS)


def tex(*parts: tuple[str, str], font_size: float = 56) -> MathTex:
    """Équation active. Chaque morceau (TeX, couleur) se manipule séparément."""
    eq = MathTex(*(t for t, _ in parts), font_size=font_size)
    for sub, (_, color) in zip(eq, parts, strict=True):
        sub.set_color(color)
    return fit_safe(eq.set_stroke(width=1.4)).move_to(EQUATION_POS)


def halo(mob, color: str, pad: float = 0.12) -> RoundedRectangle:
    """Contour arrondi autour d'un groupe de blocs."""
    return RoundedRectangle(
        width=mob.width + 2 * pad, height=mob.height + 2 * pad, corner_radius=0.18, stroke_color=color, stroke_width=6
    ).move_to(mob)
