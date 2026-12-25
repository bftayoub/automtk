"""Dominos 2.5D de l'épisode 1 : géométrie, bascule et réaction en chaîne."""

from bisect import bisect_right
from math import acos, asin, atan2, cos, degrees, sin

import numpy as np
from manim import (
    DEGREES,
    Animation,
    Circle,
    Line,
    ManimColor,
    Mobject,
    RoundedRectangle,
    Text,
    VGroup,
    VMobject,
    interpolate_color,
)
from scipy.spatial import ConvexHull

from core.theme import BG, CYAN, EMERALD, FONT, shade


class Domino(VGroup):
    """Domino vu de face, avec une tranche en relief. `pose(angle)` le fait basculer vers la droite.

    L'angle est mesuré depuis la verticale. Le pivot est le coin inférieur droit.
    """

    def __init__(
        self,
        x: float,
        floor: float,
        width: float,
        height: float,
        color: str = CYAN,
        face: Mobject | str | None = None,
        pips: tuple[int, int] | None = None,
    ) -> None:
        super().__init__()
        self.pivot = np.array([x + width / 2, floor, 0.0])
        self.relief = np.array([0.24, 0.17, 0]) * width**0.5 * 0.9
        center = np.array([x, floor + height / 2, 0])

        self.front = RoundedRectangle(
            width=width, height=height, corner_radius=0.2 * width, stroke_width=0, fill_opacity=1
        ).move_to(center)
        self.side = VMobject(stroke_width=0, fill_opacity=1)
        self.groove = Line(center + [-0.3 * width, 0, 0], center + [0.3 * width, 0, 0], stroke_width=5 * width**0.5)
        self.pips = VGroup()
        for half, count in zip((1, -1), pips or (0, 0), strict=True):
            for dx, dy in {0: [], 1: [(0, 0)], 3: [(-1, 1), (0, 0), (1, -1)]}[count]:
                spot = [dx * 0.24 * width, half * height / 4 + dy * 0.24 * width, 0]
                self.pips.add(Circle(radius=0.085 * width, stroke_width=0, fill_opacity=1).move_to(center + spot))
        if isinstance(face, str):
            face = Text(face, font=FONT, weight="BOLD", font_size=34).scale_to_fit_height(0.24)
        self.face = face if face is not None else VGroup()
        if face is not None:
            face.scale_to_fit_width(min(face.width, 0.8 * width)).move_to(center + [0, height / 4, 0])
        self.add(
            self.side, self.front, self.groove, *([self.pips] if pips else []), *([face] if face is not None else [])
        )
        self.paint(color)
        self._rest = [
            (mob, mob.points - self.pivot) for mob in self.family_members_with_points() if mob is not self.side
        ]
        self.pose(0)

    def pose(self, angle: float) -> "Domino":
        self.angle = angle
        turn = np.array([[cos(angle), -sin(angle), 0], [sin(angle), cos(angle), 0], [0, 0, 1]])
        for mob, points in self._rest:
            mob.points = points @ turn + self.pivot
        # Début et milieu de chaque courbe : la tranche garde des coins arrondis.
        p0, p1, p2, p3 = (self.front.points[k::4] for k in range(4))
        outline = np.vstack([p0, (p0 + 3 * p1 + 3 * p2 + p3) / 8])
        cloud = np.vstack([outline, outline + self.relief])
        self.side.set_points_as_corners(cloud[np.append(h := ConvexHull(cloud[:, :2]).vertices, h[0])])
        return self

    def paint(self, color: str | ManimColor) -> "Domino":
        self.tint = ManimColor(color)
        self.front.set_fill(self.tint)
        self.side.set_fill(shade(self.tint))
        self.groove.set_stroke(shade(self.tint, 0.35))
        self.pips.set_fill(BG)
        self.face.set_color(BG)
        return self

    @property
    def top(self) -> np.ndarray:
        return self.front.get_top()


class Tilt(Animation):
    """Bascule un ou plusieurs dominos vers des angles donnés, avec changement de couleur éventuel."""

    def __init__(self, *moves: tuple[Domino, float, str | None], **kwargs) -> None:
        self.moves = moves
        super().__init__(VGroup(*(m[0] for m in moves)), **kwargs)

    def begin(self) -> None:
        self.starts = [(d.angle, d.tint) for d, _, _ in self.moves]
        super().begin()

    def interpolate_mobject(self, alpha: float) -> None:
        a = self.rate_func(alpha)
        for (domino, angle, color), (angle0, tint0) in zip(self.moves, self.starts, strict=True):
            domino.pose(angle0 + a * (angle - angle0))
            if color:
                domino.paint(interpolate_color(tint0, ManimColor(color), min(max(a, 0), 1)))


class DominoRow(VGroup):
    """File régulière de dominos numérotés, posée sur `floor`."""

    def __init__(
        self,
        count: int,
        first_x: float,
        floor: float,
        pitch: float,
        width: float,
        height: float,
        color: str = CYAN,
        numbered: bool = True,
    ) -> None:
        self.pitch, self.floor = pitch, floor
        self.w, self.h = width, height
        super().__init__(
            *(
                Domino(first_x + i * pitch, floor, width, height, color, str(i + 1) if numbered else None)
                for i in range(count)
            )
        )
        self.touch = asin((pitch - width) / height)  # angle où un domino touche son voisin debout
        self.rest = acos(width / pitch)  # angle d'une file entièrement tombée

    def lean_limit(self, next_angle: float) -> float:
        """Angle maximal d'un domino appuyé sur un voisin incliné de `next_angle` : aucune interpénétration."""
        p, w, h = self.pitch, self.w, self.h
        on_face = next_angle + asin(np.clip((p * cos(next_angle) - w) / h, -1, 1))
        on_corner = atan2(p - w * cos(next_angle), w * sin(next_angle))
        return min(on_face, on_corner)

    def chain(self, onsets: list[float], t: float, last_angle: float | None = None) -> None:
        """Pose la file à l'instant `t` d'une réaction en chaîne ; `onsets[i]` est le départ du domino i."""
        count = len(onsets)
        started = bisect_right(onsets, t)
        following = None
        for i in range(count - 1, -1, -1):
            if i >= started:
                angle = 0.0
            else:
                step = (onsets[i + 1] if i + 1 < count else 2 * onsets[i] - onsets[i - 1]) - onsets[i]
                u = (t - onsets[i]) / step
                final = last_angle if i == count - 1 and last_angle else self.rest
                angle = min(self.touch * u**2, final)  # chute accélérée ; contact avec le suivant à u = 1
                if following is not None:
                    angle = min(angle, self.lean_limit(following))
            self[i].pose(angle)
            following = angle


def fall_color(row: DominoRow, domino: Domino, start: str, end: str = EMERALD) -> ManimColor:
    """Couleur d'un domino selon sa chute : `end` dès qu'il touche le suivant."""
    return interpolate_color(ManimColor(start), ManimColor(end), min(domino.angle / row.touch, 1))


if __name__ == "__main__":  # contrôle rapide de la physique
    row = DominoRow(6, 0, 0, 0.95, 0.5, 2.0)
    row.chain([0.2 * i for i in range(6)], 10)
    print([round(degrees(d.angle), 1) for d in row], "repos", round(row.rest / DEGREES, 1))
