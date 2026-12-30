"""Pièces de l'épisode 6 : galaxie, halo, grains de matière noire, orbites et silhouette.

Les positions sont en unités Manim. La galaxie et le halo sont des images calculées ici, sans fichier.
"""

from functools import lru_cache
from pathlib import Path

import numpy as np
from manim import (
    DEGREES,
    LEFT,
    ORIGIN,
    RIGHT,
    TAU,
    UP,
    Animation,
    Arc,
    Circle,
    DashedVMobject,
    Dot,
    Group,
    ImageMobject,
    Line,
    ManimColor,
    MathTex,
    Mobject,
    Polygon,
    RoundedRectangle,
    Text,
    Union,
    UpdateFromAlphaFunc,
    ValueTracker,
    VGroup,
    VMobject,
    linear,
)

from core.theme import (
    AMBER,
    BG,
    CYAN,
    EMERALD,
    EQUATION_POS,
    FONT,
    MUTED,
    SURFACE,
    TEXT,
    fit_safe,
    shade,
)

CAT = Path(__file__).with_name("chat.png")
PULL = TEXT  # la flèche de la gravité : ni matière visible, ni matière noire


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


def chain(*words: tuple[str, str], size: float = 40, buff: float = 0.4) -> VGroup:
    """Mots de couleurs différentes sur une ligne, à l'étage de l'équation."""
    return fit_safe(VGroup(*(bold(w, size, c) for w, c in words)).arrange(RIGHT, buff=buff)).move_to(EQUATION_POS)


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
    return VGroup(box, inside.move_to(box)).set_z_index(9)


# --- Images calculées -----------------------------------------------------------------------------
def _rgb(color: str) -> np.ndarray:
    return 255 * np.array(ManimColor(color).to_rgb())


def _grid(size: int) -> tuple[np.ndarray, np.ndarray]:
    axis = np.linspace(-1, 1, size)
    x, y = np.meshgrid(axis, axis)
    return np.hypot(x, y), np.arctan2(y, x)


def _picture(rgb: np.ndarray, alpha: np.ndarray, width: float) -> ImageMobject:
    pixels = np.dstack([rgb, 255 * alpha.clip(0, 1)]).clip(0, 255).astype(np.uint8)
    return ImageMobject(pixels).scale_to_fit_width(width)


@lru_cache
def _spiral(size: int = 640) -> tuple[np.ndarray, np.ndarray]:
    """Galaxie spirale vue de dessus : un cœur clair, deux bras, des grumeaux d'étoiles."""
    r, phi = _grid(size)
    wind = 2 * (phi - np.log(r + 0.06) / np.tan(0.34))
    arms = np.exp(3.2 * (np.cos(wind) - 1))
    noise = np.random.default_rng(4).random((size // 8, size // 8))
    noise = np.kron(noise, np.ones((8, 8)))
    kernel = np.hanning(17) / np.hanning(17).sum()
    for axis in (0, 1):
        noise = np.apply_along_axis(np.convolve, axis, noise, kernel, mode="same")
    edge = 1 / (1 + np.exp((r - 0.8) / 0.055))
    disc = np.exp(-r / 0.36) * (0.4 + 1.9 * arms * (0.35 + 1.3 * noise)) * edge
    core = np.exp(-((r / 0.12) ** 2))
    alpha = (1.05 * disc + core).clip(0, 1)
    white = (0.95 * core + 0.42 * disc**1.5).clip(0, 1)[..., None]
    return (1 - white) * _rgb(CYAN) + white * _rgb(TEXT), alpha


@lru_cache
def _fog(size: int = 520) -> tuple[np.ndarray, np.ndarray]:
    """Halo de matière noire : une boule de brume, semée de grains."""
    r, _ = _grid(size)
    fade = np.clip(1 - r, 0, 1)
    alpha = 0.5 * fade**1.25
    rng = np.random.default_rng(11)
    for _ in range(520):
        where, turn = rng.random() ** 0.7, rng.uniform(0, TAU)
        x, y = (int((1 + 0.97 * where * f(turn)) * size / 2) for f in (np.cos, np.sin))
        alpha[max(y - 1, 0) : y + 2, max(x - 1, 0) : x + 2] += 0.55 * (1 - where) + 0.12
    return np.broadcast_to(_rgb(AMBER), (size, size, 3)), alpha


def fog(radius: float, where=ORIGIN) -> ImageMobject:
    return _picture(*_fog(), 2 * radius).move_to(where).set_z_index(1)


class Galaxy(Group):
    """La galaxie : une image qui tourne d'un bloc, et des étoiles qui tournent toutes à la même vitesse."""

    def __init__(self, radius: float, where=ORIGIN, stars: int = 46, spin: float = 0.22, seed: int = 1) -> None:
        self.radius = radius
        self.spin = spin
        picture = _picture(*_spiral(), 2.3 * radius).move_to(where).set_z_index(2)
        rng = np.random.default_rng(seed)
        dots = VGroup()
        for _ in range(stars):
            far, turn = radius * (0.2 + 0.78 * rng.random() ** 0.7), rng.uniform(0, TAU)
            dot = Dot(
                np.array(where) + far * np.array([np.cos(turn), np.sin(turn), 0]),
                radius=rng.uniform(0.012, 0.024) * radius**0.5,
                color=TEXT,
                fill_opacity=rng.uniform(0.6, 1),
            )
            dots.add(dot)
        super().__init__(picture, dots.set_z_index(3))
        self.add_updater(self._turn)

    @property
    def picture(self) -> ImageMobject:
        return self[0]

    @property
    def stars(self) -> VGroup:
        return self[1]

    def _turn(self, _: Mobject, dt: float) -> None:
        center, radius = self.picture.get_center(), self.picture.width / 2.3
        self.picture.rotate(self.spin * dt)
        for dot in self.stars:
            far = max(np.linalg.norm(dot.get_center() - center), 0.15 * radius)
            dot.rotate(1.6 * self.spin * dt * radius / far, about_point=center)


# --- Matière noire --------------------------------------------------------------------------------
class Stream(VGroup):
    """Flot de grains de matière noire : ils traversent tout l'écran en ligne droite, sans dévier."""

    BOX = np.array([4.9, 8.2])

    def __init__(self, count: int = 60, seed: int = 5, speed: float = 3.4) -> None:
        super().__init__()
        rng = np.random.default_rng(seed)
        self.pace = ValueTracker(1.0)
        for _ in range(count):
            turn = (-118 + rng.uniform(-7, 7)) * DEGREES
            way = np.array([np.cos(turn), np.sin(turn), 0])
            size = rng.uniform(0.045, 0.08)
            trail = VGroup(
                *(
                    Line(ORIGIN, -share * 11 * size * way, stroke_width=70 * size, stroke_color=AMBER).set_stroke(
                        opacity=opacity
                    )
                    for share, opacity in ((1.0, 0.16), (0.55, 0.3))
                )
            )
            grain = VGroup(trail, Dot(radius=2.1 * size, color=AMBER, fill_opacity=0.2), Dot(radius=size, color=AMBER))
            grain.velocity = speed * rng.uniform(0.75, 1.25) * way
            grain.place = np.array([rng.uniform(-1, 1) * self.BOX[0], rng.uniform(-1, 1) * self.BOX[1], 0])
            self.add(grain.shift(grain.place))
        self.set_z_index(6).add_updater(self._flow)

    def _flow(self, _: Mobject, dt: float) -> None:
        for grain in self:
            old = grain.place.copy()
            grain.place = grain.place + self.pace.get_value() * dt * grain.velocity
            for k in (0, 1):
                limit = self.BOX[k]
                grain.place[k] = (grain.place[k] + limit) % (2 * limit) - limit
            grain.shift(grain.place - old)


def grain(radius: float, mark: str = "") -> VGroup:
    """Un grain de matière noire, en gros plan."""
    body = Circle(radius, fill_color=shade(AMBER, 0.55), fill_opacity=1, stroke_color=AMBER, stroke_width=6)
    ring = Circle(1.35 * radius, stroke_color=AMBER, stroke_width=5, stroke_opacity=0.3)
    text = bold(mark, 90 * radius, AMBER).move_to(body) if mark else VGroup()
    return VGroup(ring, body, text).set_z_index(7)


def cloud(width: float, where) -> VMobject:
    """Contour d'un nuage arrondi."""
    puffs = ((-1.15, -0.05, 0.72), (-0.4, 0.42, 0.95), (0.65, 0.36, 0.82), (1.3, -0.1, 0.62), (0.35, -0.42, 0.85), (-0.55, -0.42, 0.78))
    shape = Union(*(Circle(r).move_to((x, y, 0)) for x, y, r in puffs))
    return shape.scale_to_fit_width(width).move_to(where)


def tile(color: str, content: str = "", side: float = 1.0, ghost: bool = False) -> VGroup:
    """Un bloc de masse. `ghost` : invisible, donc en pointillés."""
    box = RoundedRectangle(
        width=side,
        height=side,
        corner_radius=0.2 * side,
        fill_color=shade(color, 0.72),
        fill_opacity=0.45 if ghost else 1,
        stroke_color=color,
        stroke_width=5,
    )
    outline = VGroup(box.copy().set_stroke(width=0), DashedVMobject(box.copy().set_fill(opacity=0), 26)) if ghost else box
    return VGroup(outline, symbol(content, color, 56 * side).move_to(box) if content else VGroup())


# --- Orbites --------------------------------------------------------------------------------------
def arrow(start, way, length: float, color: str, width: float = 9) -> VGroup:
    """Flèche pleine, aux bouts nets, même très courte."""
    start, way = np.array(start, float), np.array(way, float)
    side = np.array([-way[1], way[0], 0])
    head = min(0.34, 0.6 * length)
    neck, tip = start + (length - 0.8 * head) * way, start + length * way
    base = start + (length - head) * way
    shaft = Line(start, neck, stroke_width=width, stroke_color=color)
    point = Polygon(tip, base + 0.55 * head * side, base - 0.55 * head * side, fill_color=color, fill_opacity=1)
    return VGroup(shaft, point.set_stroke(color, 2))


def _ghost_arrow() -> VGroup:
    return arrow(ORIGIN, RIGHT, 0.5, TEXT).set_opacity(0)


def sun(radius: float) -> VGroup:
    """Une étoile, ou le Soleil : de la matière visible, donc claire et cerclée de CYAN."""
    rays = VGroup(
        *(
            Line(1.35 * radius * RIGHT, 1.75 * radius * RIGHT, stroke_color=CYAN, stroke_width=22 * radius).rotate(
                t, about_point=ORIGIN
            )
            for t in np.linspace(0, TAU, 10, endpoint=False)
        )
    )
    return VGroup(
        Circle(1.5 * radius, fill_color=CYAN, fill_opacity=0.16, stroke_width=0),
        rays,
        Circle(radius, fill_color=TEXT, fill_opacity=1, stroke_color=CYAN, stroke_width=6),
    )


def star(radius: float = 0.13) -> VGroup:
    return VGroup(
        Dot(radius=2.3 * radius, color=CYAN, fill_opacity=0.25),
        Dot(radius=radius, color=TEXT).set_stroke(CYAN, 3),
    ).set_z_index(7)


class Orbit(VGroup):
    """Une étoile en orbite. La masse `m` et la distance `r` fixent sa vitesse, comme dans v² = G M / r."""

    def __init__(self, where, r: float = 1.5, m: float = 1.0, turn: float = 60 * DEGREES, color: str = EMERALD) -> None:
        super().__init__()
        self.where = np.array(where, float)
        self.r, self.m, self.turn = ValueTracker(r), ValueTracker(m), ValueTracker(turn)
        self.pace, self.fill = ValueTracker(1.0), ValueTracker(0.16)
        self.push, self.pull = ValueTracker(1.0), ValueTracker(1.0)  # 0 : flèche cachée
        self.color_v = color
        self.body = star()
        disc, ring = Circle(1).set_z_index(1), Circle(1).set_z_index(3)
        self.parts = VGroup(disc, ring, _ghost_arrow().set_z_index(6), _ghost_arrow().set_z_index(5))
        self.add(self.parts, self.body)
        self.redraw()
        self.add_updater(self._move)

    # Le dessin, à l'instant présent
    @property
    def speed(self) -> float:
        return float(np.sqrt(self.m.get_value() / self.r.get_value()))

    @property
    def out(self) -> np.ndarray:
        turn = self.turn.get_value()
        return np.array([np.cos(turn), np.sin(turn), 0])

    @property
    def way(self) -> np.ndarray:
        return np.array([-self.out[1], self.out[0], 0])

    @property
    def spot(self) -> np.ndarray:
        return self.where + self.r.get_value() * self.out

    @property
    def tip(self) -> np.ndarray:
        return self.spot + (0.25 + 1.35 * self.speed) * self.way

    def redraw(self) -> None:
        """Redessine sur place : remplacer les pièces en laisserait une copie à l'écran."""
        r, push, pull = self.r.get_value(), self.push.get_value(), self.pull.get_value()
        disc, ring, speed, force = self.parts
        disc.become(Circle(r, fill_color=CYAN, fill_opacity=self.fill.get_value(), stroke_width=0).move_to(self.where))
        ring.become(Circle(r, stroke_color=TEXT, stroke_width=4, stroke_opacity=0.55).move_to(self.where))
        length = max(push * (0.05 + 1.2 * self.speed), 0.05)
        speed.become(arrow(self.spot + 0.2 * self.way, self.way, length, self.color_v).set_opacity(min(4 * push, 1)))
        length = max(pull * max(min(0.95 * self.m.get_value() / r**2, 0.62 * r), 0.3), 0.05)
        force.become(arrow(self.spot - 0.2 * self.out, -self.out, length, PULL, 7).set_opacity(min(4 * pull, 1)))
        self.body.move_to(self.spot)

    def _move(self, _: Mobject, dt: float) -> None:
        self.turn.increment_value(self.pace.get_value() * dt * self.speed / self.r.get_value())
        self.redraw()


@lru_cache
def flight(share: float, radius: float, period: float = 5.0, turn: float = 60 * DEGREES, time: float = 6.0) -> np.ndarray:
    """Positions d'une étoile lancée à `share` fois la bonne vitesse, à pas de temps réguliers (100 par seconde).

    Calcul de l'attraction vers le centre, pas à pas : la trajectoire est la vraie.
    """
    push = (TAU / period) ** 2 * radius**3
    p = radius * np.array([np.cos(turn), np.sin(turn)])
    v = share * TAU * radius / period * np.array([-np.sin(turn), np.cos(turn)])
    dt, path = 0.001, [p.copy()]
    for step in range(int(time / dt)):
        gap = np.linalg.norm(p)
        if gap < 0.22:  # elle est tombée au centre
            break
        v = v - dt * push * p / gap**3
        p = p + dt * v
        if step % 10 == 0:
            path.append(p.copy())
    return np.column_stack([np.array(path), np.zeros(len(path))])


def fly(body: Mobject, trail: VMobject, path: np.ndarray, where, **kwargs) -> Animation:
    """`body` parcourt `path` (100 points par seconde), et `trail` dessine le chemin déjà fait."""
    points = path + np.array(where, float)

    def move(mob: Mobject, alpha: float) -> None:
        k = max(int(alpha * (len(points) - 1)), 1)
        mob.move_to(points[k])
        trail.set_points_as_corners(points[: k + 1])

    return UpdateFromAlphaFunc(body, move, **{"rate_func": linear, **kwargs})


# --- Personnages et décors --------------------------------------------------------------------------
def cat(height: float) -> ImageMobject:
    """Le chat en costume : c'est toi, donc de la matière visible. Tête choisie par l'utilisateur, corps dessiné."""
    return ImageMobject(str(CAT)).scale_to_fit_height(height).set_z_index(4)


def walk(mob: Mobject, swing: float = 1.6) -> Mobject:
    """Il marche sur place : un balancement et un rebond, tant qu'il est à l'écran."""
    mob.clock, mob.lean, mob.lift = 0.0, 0.0, 0.0

    def step(who: Mobject, dt: float) -> None:
        who.clock += dt
        lean, lift = swing * DEGREES * np.sin(4.4 * who.clock), 0.018 * who.height * abs(np.sin(4.4 * who.clock))
        who.shift((lift - who.lift) * UP).rotate(lean - who.lean, about_point=who.get_bottom())
        who.lean, who.lift = lean, lift

    return mob.add_updater(step)


# Côtes simplifiées (longitude, latitude), vues depuis l'espace au-dessus de l'Afrique.
_COASTS = (
    (  # Afrique
        (-6, 35), (10, 37), (11, 33), (20, 31), (32, 31), (35, 25), (39, 16), (43, 11), (51, 12), (47, 4), (40, -4),
        (40, -15), (35, -22), (32, -29), (26, -34), (18, -34), (14, -23), (12, -14), (13, -5), (9, 3), (4, 6), (-8, 4),
        (-13, 9), (-17, 15), (-16, 22), (-10, 30),
    ),
    (  # Europe et Asie
        (-9, 37), (-9, 43), (-2, 44), (-4, 48), (3, 51), (8, 54), (10, 57), (20, 55), (24, 60), (18, 62), (10, 59), (6, 62),
        (15, 69), (28, 71), (45, 68), (62, 69), (75, 60), (75, 30), (68, 24), (57, 26), (50, 30), (56, 24), (59, 21),
        (52, 16), (44, 13), (39, 21), (35, 28), (36, 36), (28, 37), (26, 41), (23, 37), (19, 41), (13, 45), (18, 40),
        (15, 38), (9, 44), (3, 42), (-1, 37),
    ),
    ((44, -25), (47, -25), (50, -16), (48, -13), (44, -17)),  # Madagascar
    ((-35, -8), (-39, -14), (-41, -22), (-48, -26), (-56, -20), (-52, -4), (-44, -2)),  # Brésil
    ((-5, 50), (1, 51), (0, 54), (-3, 58), (-5, 56), (-3, 54)),  # Grande-Bretagne
)


def earth(radius: float, facing: tuple[float, float] = (14, 12)) -> VGroup:
    """La Terre : de la matière visible, avec ses continents en clair."""
    sea = Circle(radius, fill_color=shade(CYAN, 0.6), fill_opacity=1, stroke_color=CYAN, stroke_width=6)
    lon0, lat0 = np.radians(facing)
    lands = VGroup()
    for coast in _COASTS:
        lon, lat = np.radians(np.array(coast, float)).T
        x = np.cos(lat) * np.sin(lon - lon0)
        y = np.cos(lat0) * np.sin(lat) - np.sin(lat0) * np.cos(lat) * np.cos(lon - lon0)
        land = Polygon(*(0.97 * radius * np.column_stack([x, y, 0 * x])), stroke_width=0)
        lands.add(land.round_corners(0.012 * radius).set_fill(shade(CYAN, 0.12), 1))
    return VGroup(sea, lands)


def detector(size: float) -> VGroup:
    """Cuve d'un détecteur enterré, avec le puits qui y descend."""
    tank = RoundedRectangle(
        width=size, height=0.8 * size, corner_radius=0.15 * size, fill_color=SURFACE, fill_opacity=1
    ).set_stroke(TEXT, 5)
    level = Line(0.36 * size * LEFT, 0.36 * size * RIGHT, stroke_color=TEXT, stroke_width=4).shift(0.12 * size * UP)
    shaft = Line(tank.get_top(), tank.get_top() + 0.75 * size * UP, stroke_color=TEXT, stroke_width=5)
    return VGroup(shaft, tank, level)


def dark_fill(shape: VMobject) -> VMobject:
    """« Noire » : elle cache tout ce qui est derrière."""
    return shape.set_fill(BG, 1).set_stroke(MUTED, 5)


def curl(where, radius: float, start: float, sweep: float, color: str) -> VGroup:
    """Flèche courbe : le sens de rotation."""
    arc = Arc(radius, start, sweep, arc_center=where, stroke_color=color, stroke_width=8)
    end = start + sweep
    way = np.array([-np.sin(end), np.cos(end), 0]) * np.sign(sweep)
    tip = np.array(where) + radius * np.array([np.cos(end), np.sin(end), 0])
    side = np.array([-way[1], way[0], 0])
    head = Polygon(tip + 0.3 * way, tip + 0.17 * side, tip - 0.17 * side, fill_color=color, fill_opacity=1)
    return VGroup(arc, head.set_stroke(color, 2))

