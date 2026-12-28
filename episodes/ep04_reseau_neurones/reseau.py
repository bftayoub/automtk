"""Pièces de l'épisode 4 : réseau en couches, neurone agrandi, courbes, photo en pixels, cartes."""

import numpy as np
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Arc,
    Arrow,
    Circle,
    DashedLine,
    Dot,
    Line,
    ManimColor,
    MathTex,
    Polygon,
    RoundedRectangle,
    ShowPassingFlash,
    Square,
    Text,
    UpdateFromAlphaFunc,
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
    SMOOTH,
    SURFACE,
    TEXT,
    fit_safe,
    label,
    shade,
)

NET_POS = np.array([SAFE_X, -0.95, 0])
SIZES = (4, 5, 5, 3)  # neurones dessinés par couche ; les « ⋮ » rappellent que la taille est libre


def bold(content: str, size: float, color: str = TEXT) -> Text:
    return Text(content, font=FONT, weight="BOLD", font_size=size, color=color)


def pill(content: str, color: str, size: float = 36) -> VGroup:
    """Texte dans une pastille de la même couleur."""
    text = bold(content, size, color)
    box = RoundedRectangle(
        width=text.width + 0.42,
        height=0.0165 * size,
        corner_radius=0.00825 * size,
        fill_color=SURFACE,
        fill_opacity=1,
        stroke_color=color,
        stroke_width=3,
    )
    return VGroup(box, text.move_to(box)).set_z_index(5)


def tex(*parts: tuple[str, str], font_size: float = 56) -> MathTex:
    """Équation active. Chaque morceau (TeX, couleur) se manipule séparément."""
    eq = MathTex(*(t for t, _ in parts), font_size=font_size)
    for sub, (_, color) in zip(eq, parts, strict=True):
        sub.set_color(color)
    return fit_safe(eq.set_stroke(width=1.4)).move_to(EQUATION_POS)


def symbol(content: str, color: str, font_size: float = 48) -> MathTex:
    return MathTex(content, font_size=font_size, color=color).set_stroke(width=1.2).set_z_index(6)


def tagged(content: str, color: str, font_size: float = 48) -> VGroup:
    """Lettre ou produit sur une pastille, lisible par-dessus les liens."""
    mark = symbol(content, color, font_size)
    box = RoundedRectangle(
        width=mark.width + 0.28, height=0.62, corner_radius=0.2, fill_color=BG, fill_opacity=1, stroke_color=color
    ).set_stroke(width=2.5)
    return VGroup(box.set_z_index(5), mark.move_to(box))


def chain(*words: tuple[str, str], size: float = 34, buff: float = 0.16) -> VGroup:
    """Étapes (texte, couleur) reliées par des flèches, à la place de l'équation."""
    parts = VGroup()
    for k, (word, color) in enumerate(words):
        if k:
            parts.add(label("→", MUTED, size, "BOLD"))
        parts.add(label(word, color, size, "BOLD"))
    parts.arrange(RIGHT, buff=buff)
    base = parts[0].get_bottom()[1]
    for (word, _), part in zip(words, parts[::2], strict=True):  # même ligne d'écriture malgré les jambages
        letters = zip(part, word.replace(" ", ""), strict=False)
        part.shift((base - min(g.get_bottom()[1] for g, c in letters if c not in "pqgjy")) * UP)
    return fit_safe(parts).move_to(EQUATION_POS)


# --- Le réseau ------------------------------------------------------------------------------------
class Net(VGroup):
    """Réseau en couches : `links[l]` relie la couche l à la suivante, `cols[l]` contient ses neurones."""

    def __init__(
        self, sizes=SIZES, center=NET_POS, width: float = 5.0, step: float = 0.6, radius: float = 0.24, dots=True
    ):
        super().__init__()
        self.sizes, self.radius = sizes, radius
        self.links, self.gaps, self.cols = VGroup(), VGroup(), VGroup()
        for x, n in zip(np.linspace(-width / 2, width / 2, len(sizes)), sizes, strict=True):
            slots = n + bool(dots)
            ys = step * ((slots - 1) / 2 - np.arange(slots))
            if dots:
                gap = VGroup(
                    *(
                        Dot((x, ys[n - 1] + d, 0), radius=0.2 * radius, color=MUTED)
                        for d in (0.6 * radius, 0, -0.6 * radius)
                    )
                )
                self.gaps.add(gap)
                ys = np.delete(ys, n - 1)
            self.cols.add(
                VGroup(
                    *(
                        Circle(
                            radius, stroke_color=MUTED, stroke_width=3.5, fill_color=SURFACE, fill_opacity=1
                        ).move_to((x, y, 0))
                        for y in ys
                    )
                )
            )
        for a, b in zip(self.cols, self.cols[1:]):
            self.links.add(
                VGroup(
                    *(
                        Line(p.get_center(), q.get_center(), stroke_color=MUTED, stroke_width=2, stroke_opacity=0.38)
                        for p in a
                        for q in b
                    )
                )
            )
        self.cols.set_z_index(3)
        self.gaps.set_z_index(3)
        self.add(self.links, self.gaps, self.cols)
        self.move_to(center)

    # Les épaisseurs des liens sont les poids.
    def weights(self, seed: int) -> list[np.ndarray]:
        rng = np.random.default_rng(seed)
        return [0.8 + 7.0 * rng.beta(0.75, 1.5, len(layer)) for layer in self.links]

    def weigh(self, widths: list[np.ndarray], color: str = AMBER, opacity: float = 0.75) -> "Net":
        for layer, ws in zip(self.links, widths, strict=True):
            for link, w in zip(layer, ws, strict=True):
                link.set_stroke(color, width=w, opacity=opacity)
        self.now = widths
        return self

    def retune(self, widths: list[np.ndarray], share: float = 1.0, **kwargs) -> UpdateFromAlphaFunc:
        """Fait glisser tous les poids vers `widths`, ou d'une part `share` du chemin."""
        old = self.now
        new = [a + share * (b - a) for a, b in zip(old, widths, strict=True)]
        self.now = new

        def move(links: VGroup, alpha: float) -> None:
            for layer, a, b in zip(links, old, new, strict=True):
                for link, w0, w1 in zip(layer, a, b, strict=True):
                    link.set_stroke(AMBER, width=w0 + (w1 - w0) * alpha, opacity=0.75)

        return UpdateFromAlphaFunc(self.links, move, **kwargs)

    def flashes(
        self, layer: int, color: str = CYAN, back: bool = False, only=None, width: float = 6
    ) -> list[ShowPassingFlash]:
        """Une impulsion parcourt les liens d'une couche, vers la sortie ou vers l'entrée (`back`)."""
        moves = []
        for k, link in enumerate(self.links[layer]):
            if only is None or k in only:
                a, b = link.get_start(), link.get_end()
                ray = Line(b, a) if back else Line(a, b)
                moves.append(ShowPassingFlash(ray.set_stroke(color, width).set_z_index(1), time_width=0.7))
        return moves

    def lit(self, layer: int, color: str = CYAN, seed: int | None = None) -> list:
        """Les neurones d'une couche prennent une valeur : plus ou moins de couleur."""
        rng = np.random.default_rng(10 * layer + (seed or 0))
        return [
            node.animate.set_fill(interpolate_color(ManimColor(SURFACE), ManimColor(color), a)).set_stroke(color)
            for node, a in zip(self.cols[layer], rng.uniform(0.25, 1.0, len(self.cols[layer])), strict=True)
        ]

    def calm(self, *layers: int) -> list:
        return [
            node.animate.set_fill(SURFACE).set_stroke(MUTED)
            for k in (layers or range(len(self.cols)))
            for node in self.cols[k]
        ]

    def frame(self, first: int, last: int | None = None, color: str = TEXT) -> RoundedRectangle:
        box = VGroup(*self.cols[first : (last or first) + 1], *self.gaps[first : (last or first) + 1])
        return (
            RoundedRectangle(
                width=box.width + 0.3, height=box.height + 0.3, corner_radius=0.3, stroke_color=color, stroke_width=4
            )
            .move_to(box)
            .set_z_index(4)
        )

    def squashed(self) -> "Net":
        """Les couches cachées écrasées dans la dernière : il ne reste qu'une couche de liens."""
        flat = self.copy()
        end = self.cols[-1]
        spots = [end[min(k, len(end) - 1)].get_center() for k in range(max(self.sizes))]
        for col in flat.cols[1:-1]:
            for node, spot in zip(col, spots, strict=False):
                node.move_to(spot).set_stroke(opacity=0).set_fill(opacity=0)
        for gap in flat.gaps[1:-1]:
            gap.move_to(self.gaps[-1]).set_fill(opacity=0)
        for layer, a, b in zip(flat.links, flat.cols, flat.cols[1:], strict=False):
            for link, (p, q) in zip(layer, ((p, q) for p in a for q in b), strict=True):
                link.put_start_and_end_on(p.get_center(), q.get_center() + 1e-3 * RIGHT)
        for layer in flat.links[1:]:
            layer.set_stroke(opacity=0)
        return flat


# --- Le neurone agrandi ---------------------------------------------------------------------------
class Neuron(VGroup):
    """Un neurone vu de près : n entrées, un poids par lien, un corps avec sa jauge, une sortie."""

    NAMES = ("1", "2", "n")

    def __init__(self) -> None:
        super().__init__()
        self.body_at = np.array([0.55, -0.7, 0])
        ys = (1.0, -0.3, -2.4)
        self.inputs = VGroup(
            *(
                VGroup(
                    Circle(0.44, stroke_color=CYAN, stroke_width=4, fill_color=SURFACE, fill_opacity=1).set_z_index(3),
                    symbol(f"x_{n}", CYAN),
                ).move_to((-2.95, y, 0))
                for n, y in zip(self.NAMES, ys, strict=True)
            )
        )
        for entry in self.inputs:
            entry[1].move_to(entry[0])
        self.gap = VGroup(*(Dot((-2.95, -1.35 + d, 0), radius=0.055, color=MUTED) for d in (0.2, 0, -0.2)))
        self.links = VGroup(
            *(
                Line(e.get_center(), self.body_at, stroke_color=AMBER, stroke_width=4, stroke_opacity=0.75)
                for e in self.inputs
            )
        )
        self.body = (
            Circle(1.0, stroke_color=TEXT, stroke_width=5, fill_color=SURFACE, fill_opacity=1)
            .move_to(self.body_at)
            .set_z_index(3)
        )
        self.out = Arrow(
            self.body_at + 1.0 * RIGHT,
            (2.6, -0.7, 0),
            buff=0.06,
            color=TEXT,
            stroke_width=6,
            max_tip_length_to_length_ratio=0.32,
        )
        self.add(self.links, self.gap, self.inputs, self.body, self.out)

    def spot(self, k: int, share: float = 0.5) -> np.ndarray:
        """Point du lien `k`, à la fraction `share` du trajet visible."""
        a, b = self.inputs[k].get_center(), self.body_at
        way = (b - a) / np.linalg.norm(b - a)
        start, end = a + 0.44 * way, b - 1.0 * way
        return start + share * (end - start)

    def ball(self, k: int) -> Dot:
        return Dot(self.inputs[k].get_center(), radius=0.13, color=CYAN).set_z_index(4)


def gauge(center: np.ndarray, level: float, height: float = 1.35) -> VGroup:
    """Le total : une barre qui monte ou descend de part et d'autre de zéro (`level` entre -1 et 1)."""
    track = RoundedRectangle(
        width=0.42,
        height=height,
        corner_radius=0.14,
        fill_color=BG,
        fill_opacity=1,
        stroke_color=MUTED,
        stroke_width=2.5,
    ).move_to(center)
    size = max(abs(level) * (height / 2 - 0.08), 0.02)
    bar = RoundedRectangle(
        width=0.3, height=size, corner_radius=min(0.08, size / 2), stroke_width=0, fill_color=TEXT, fill_opacity=1
    ).move_to(center + np.sign(level or 1) * size / 2 * UP)
    zero = Line(center + 0.33 * LEFT, center + 0.33 * RIGHT, stroke_color=TEXT, stroke_width=4)
    return VGroup(track, bar, zero).set_z_index(4)


# --- La fonction d'activation ---------------------------------------------------------------------
class Plot(VGroup):
    """Carte avec deux axes : le total en bas, ce que le neurone transmet en hauteur."""

    UNIT = 1.0
    REACH = 2.35

    def __init__(self) -> None:
        super().__init__()
        self.origin = np.array([-0.55, -2.0, 0])
        self.box = RoundedRectangle(
            width=6.1,
            height=4.15,
            corner_radius=0.3,
            fill_color=SURFACE,
            fill_opacity=1,
            stroke_color=BORDER,
            stroke_width=3,
        ).move_to((SAFE_X, -0.9, 0))
        style = {"stroke_width": 3.5, "buff": 0, "max_tip_length_to_length_ratio": 0.05, "color": MUTED}
        self.axes = VGroup(
            Arrow(self.at(-2.6), self.at(2.85), **style), Arrow(self.at(0) + 0.15 * DOWN, self.at(0, 2.75), **style)
        ).set_z_index(1)
        names = VGroup(
            bold("total", 32, MUTED).move_to(self.at(2.35, 0) + 0.5 * DOWN).align_to((2.45, 0, 0), RIGHT),
            bold("transmis", 32, MUTED).move_to(self.at(0, 2.6)).align_to(self.at(-0.2), RIGHT),
        )
        self.names = names.set_z_index(2)
        self.add(self.box, self.axes, self.names)

    def at(self, x: float, y: float = 0) -> np.ndarray:
        return self.origin + self.UNIT * np.array([x, y, 0])

    def curve(self, *points: tuple[float, float]) -> VMobject:
        path = VMobject(stroke_color=TEXT, stroke_width=8)
        return path.set_points_as_corners([self.at(*p) for p in points]).set_z_index(3)

    def step(self) -> VMobject:
        return self.curve((-self.REACH, 0), (0, 0), (0, 1), (self.REACH, 1))

    def ramp(self) -> VMobject:
        return self.curve((-self.REACH, 0), (0, 0), (0.001, 0.001), (self.REACH, self.REACH))


def probe(plot: Plot, total: float, sent: float) -> VGroup:
    """Lecture de la courbe : on part du total, on monte à la courbe, on lit ce qui est transmis."""
    color = EMERALD if sent > 0 else CORAL
    low, high, left = plot.at(total), plot.at(total, sent), plot.at(0, sent)
    guides = VGroup()
    for a, b in ((low, high), (high, left)):
        if np.linalg.norm(b - a) > 0.12:
            guides.add(DashedLine(a, b, dash_length=0.1, stroke_color=color, stroke_width=4))
    return VGroup(
        guides,
        Dot(low, radius=0.15, color=TEXT),
        Dot(left, radius=0.15, color=color),
    ).set_z_index(5)


# --- L'erreur -------------------------------------------------------------------------------------
class Slope(VGroup):
    """La courbe de l'erreur, et la bille qui la descend."""

    FLOOR = 1.3

    def __init__(self) -> None:
        super().__init__()
        xs = np.linspace(-1, 1, 60)
        path = VMobject(stroke_color=MUTED, stroke_width=7)
        path.set_points_smoothly([self.at(x) for x in xs])
        self.path = path
        self.base = Line(
            (SAFE_X - 2.95, self.FLOOR, 0), (SAFE_X + 2.95, self.FLOOR, 0), stroke_color=BORDER, stroke_width=4
        )
        self.name = bold("erreur", 36, CORAL).move_to((0.9, 3.3, 0))
        self.ball = Dot(self.rest(-0.93), radius=0.2, color=CORAL).set_z_index(5)
        self.add(self.base, path, self.name, self.ball)

    def height(self) -> Line:
        """Trait vertical sous la bille : l'erreur se lit en hauteur."""
        foot = self.ball.get_center()
        return Line(
            (foot[0], self.FLOOR, 0), foot, stroke_color=self.ball.get_fill_color(), stroke_width=7, stroke_opacity=0.6
        )

    @staticmethod
    def at(x: float) -> np.ndarray:
        """Forme de la courbe : une longue pente, un creux, puis une petite remontée."""
        height = 1.9 * (0.5 * (1 - x) + 0.05) ** 1.6 + 1.1 * max(x - 0.35, 0) ** 2
        return np.array([SAFE_X + 2.85 * x, 1.45 + height, 0])

    def rest(self, x: float) -> np.ndarray:
        """Centre de la bille posée sur la courbe."""
        slope = self.at(x + 0.01) - self.at(x - 0.01)
        normal = np.array([-slope[1], slope[0], 0]) / np.linalg.norm(slope)
        return self.at(x) + 0.24 * normal

    def roll(self, start: float, stop: float, color: str = CORAL, **kwargs) -> UpdateFromAlphaFunc:
        first = ManimColor(self.ball.get_fill_color())

        def move(ball: Dot, alpha: float) -> None:
            ball.move_to(self.rest(start + (stop - start) * alpha))
            ball.set_fill(interpolate_color(first, ManimColor(color), alpha))

        return UpdateFromAlphaFunc(self.ball, move, rate_func=SMOOTH, **kwargs)


def error_bar(level: float, center=(-0.5, 2.0, 0), width: float = 1.75) -> VGroup:
    """Barre d'erreur, remplie de `level` entre 0 et 1."""
    center = np.array(center)
    track = RoundedRectangle(
        width=width, height=0.4, corner_radius=0.16, fill_color=BG, fill_opacity=1, stroke_color=MUTED, stroke_width=2.5
    ).move_to(center)
    size = max(level * (width - 0.12), 0.14)
    bar = (
        RoundedRectangle(width=size, height=0.28, corner_radius=0.07, stroke_width=0, fill_color=CORAL, fill_opacity=1)
        .move_to(center)
        .align_to(track.get_left() + 0.06 * RIGHT, LEFT)
    )
    return VGroup(track, bar).set_z_index(4)


def nudge(where: np.ndarray, up: bool) -> VGroup:
    """Le sens de la correction d'un poids : « + » ou « − »."""
    disc = Circle(0.21, stroke_width=0, fill_color=AMBER, fill_opacity=1)
    bars = VGroup(Line(0.11 * LEFT, 0.11 * RIGHT, stroke_color=BG, stroke_width=6))
    if up:
        bars.add(Line(0.11 * DOWN, 0.11 * UP, stroke_color=BG, stroke_width=6))
    return VGroup(disc.set_z_index(5), bars.set_z_index(6)).move_to(where)


# --- Les images -----------------------------------------------------------------------------------
FACE = (  # 2 : peau, 1 : contour, 0 : fond, yeux et sourire
    "000011110000",
    "001122221100",
    "011222222110",
    "012222222210",
    "122022220221",
    "122022220221",
    "122222222221",
    "122222222221",
    "012022220210",
    "011200002110",
    "001122221100",
    "000011110000",
)
GRID = len(FACE)  # pixels par côté


def photo(size: float = 1.5) -> VGroup:
    """La photo d'un visage, telle que le réseau la reçoit : une grille de pixels."""
    side = size / GRID
    pixels = VGroup(
        *(
            Square(0.92 * side, stroke_width=0, fill_opacity=1)
            .set_fill(interpolate_color(ManimColor(SURFACE), ManimColor(CYAN), (0.06, 0.5, 1.0)[int(FACE[r][c])]))
            .move_to(((c - (GRID - 1) / 2) * side, ((GRID - 1) / 2 - r) * side, 0))
            for r in range(GRID)
            for c in range(GRID)
        )
    )
    frame = RoundedRectangle(
        width=size + 0.18,
        height=size + 0.18,
        corner_radius=0.14,
        fill_color=BG,
        fill_opacity=1,
        stroke_color=CYAN,
        stroke_width=3,
    )
    return VGroup(frame, pixels).set_z_index(4)


def face(size: float = 1.0) -> VGroup:
    head = Circle(0.5, stroke_color=CYAN, stroke_width=6, fill_color=shade(CYAN, 0.75), fill_opacity=1)
    eyes = VGroup(*(Dot((x, 0.1, 0), radius=0.07, color=CYAN) for x in (-0.17, 0.17)))
    smile = Arc(radius=0.24, start_angle=PI + 0.5, angle=PI - 1.0, stroke_color=CYAN, stroke_width=6)
    return VGroup(head, eyes, smile.move_to((0, -0.2, 0))).scale(size)


def task(kind: str) -> VGroup:
    """Carte d'une tâche : une image, et son nom dessous."""
    if kind == "visage":
        picture = face(1.05)
    elif kind == "texte":
        picture = VGroup(bold("chat", 33, CYAN), bold("↓", 30, MUTED), bold("cat", 33, CYAN)).arrange(DOWN, buff=0.1)
    else:
        bubble = RoundedRectangle(
            width=1.25,
            height=0.9,
            corner_radius=0.25,
            fill_color=shade(CYAN, 0.75),
            fill_opacity=1,
            stroke_color=CYAN,
            stroke_width=5,
        )
        tail = Polygon(
            (-0.3, -0.43, 0), (0.05, -0.43, 0), (-0.32, -0.7, 0), fill_color=CYAN, fill_opacity=1, stroke_width=0
        )
        picture = VGroup(tail, bubble, bold("?", 48, CYAN).move_to(bubble))
    box = RoundedRectangle(
        width=1.86,
        height=2.2,
        corner_radius=0.26,
        fill_color=SURFACE,
        fill_opacity=1,
        stroke_color=CYAN,
        stroke_width=3,
    )
    name = bold(kind, 27, TEXT)
    return VGroup(box, picture.move_to((0, 0.27, 0)), name.move_to((0, -0.78, 0))).set_z_index(4)
