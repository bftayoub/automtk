"""Épisode 1 : le raisonnement par récurrence. Le script de référence est dans `script.md`.

Pendant la mise au point, `ACTES=2 manim ...` ne rend que l'acte 2 (`ACTES=13` : actes 1 et 3).
"""

import os
import sys
from math import log10
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from dominos import Domino, DominoRow, Tilt, fall_color
from manim import (
    DEGREES,
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Animation,
    Arc,
    Arrow,
    Brace,
    Circle,
    Create,
    CurvedArrow,
    DashedLine,
    DashedVMobject,
    FadeIn,
    FadeOut,
    Flash,
    GrowFromCenter,
    LaggedStart,
    Line,
    MathTex,
    ParametricFunction,
    ReplacementTransform,
    RoundedRectangle,
    Text,
    Transform,
    TransformMatchingTex,
    ValueTracker,
    VGroup,
    VMobject,
    always_redraw,
    rate_functions,
    there_and_back,
)

from core.short_scene import ShortScene
from core.theme import (
    AMBER,
    BG,
    BORDER,
    CORAL,
    CYAN,
    EARLY,
    EASE_OUT,
    EMERALD,
    EQUATION_POS,
    FONT,
    LATE,
    MUTED,
    SAFE_LEFT,
    SAFE_RIGHT,
    SAFE_X,
    STAGE_POS,
    SURFACE,
    TEXT,
    TITLE_POS,
    Badge,
    card,
    check_mark,
    cross_mark,
    fit_safe,
    glow,
    label,
    shade,
)

STAGE_Y = STAGE_POS[1]

VOIX = {
    1: "La récurrence te paraît floue ? Cette image va tout débloquer.",
    2: "Additionne les nombres impairs. Un, c'est un au carré. Un plus trois, quatre : deux au carré. Un plus trois plus cinq, neuf : trois au carré.",
    3: "À chaque fois, un carré. Mais cette formule marche-t-elle toujours ? Même après dix milliards de vérifications, une seule exception pourrait tout casser.",
    4: "Pour prouver une infinité de cas d'un coup, imagine une file infinie de dominos. Chaque domino, c'est un nombre. S'il tombe, la formule marche pour ce nombre.",
    5: "Pour tous les faire tomber, deux règles suffisent. Un : pousser le premier. Deux : s'assurer que chaque domino entraîne le suivant.",
    6: "En maths, le numéro d'un domino s'appelle le rang. Pousser le premier, c'est l'initialisation : tu vérifies la formule au premier rang.",
    7: "Entraîner le suivant, c'est l'hérédité : si la formule est vraie à un rang n, n'importe lequel, alors elle est vraie au rang suivant, n plus un.",
    8: "Mais supposer que c'est vrai au rang n, ce n'est pas tricher ? Non ! Tu ne dis pas que c'est vrai partout. Tu prouves le lien : si ça marche ici, alors ça marche juste après.",
    9: "Retour à nos nombres impairs. Initialisation : un égale un au carré. C'est validé.",
    10: "Hérédité : on suppose que c'est vrai au rang n. Les n premiers impairs forment donc un carré de côté n : leur somme vaut n au carré.",
    11: "On ajoute l'impair suivant : n carreaux à droite, n carreaux en haut, et un dans le coin. Ça fait deux n plus un. Par hypothèse, tout le début vaut n au carré : on le remplace.",
    12: "Et là, tout s'emboîte ! C'est exactement le carré d'après : n plus un, au carré. Le lien est prouvé.",
    13: "C'est vrai pour un, donc pour deux, donc pour trois... et la réaction en chaîne file jusqu'à l'infini.",
    14: "Sans initialisation, rien ne démarre. Sans hérédité, tout s'arrête. Avec les deux, tu prouves une infinité de cas.",
}

# Relie l'accroche à l'exemple. Phrase à part : la modifier ne refacture qu'elle.
PASSERELLE = "Mais d'abord, prenons un exemple."

# --- Petits composants ---------------------------------------------------------


def line(*parts: tuple[str, str], font_size: float = 52) -> MathTex:
    """Équation active. Chaque morceau (TeX, couleur) est un repère pour `TransformMatchingTex`."""
    tex = MathTex(*(t for t, _ in parts), font_size=font_size)
    for sub, (_, color) in zip(tex, parts, strict=True):
        sub.set_color(color)
    return fit_safe(bold(tex)).move_to(EQUATION_POS)


def bold(tex: MathTex) -> MathTex:
    """Épaissit légèrement une formule : les traits de LaTeX sont trop fins sur un téléphone."""
    return tex.set_stroke(width=1.4)


def tile(i: int, j: int, k: int, color: str, span: float) -> RoundedRectangle:
    """Carreau (colonne i, ligne j) d'un carré k x k de côté `span`, centré sur la scène."""
    pitch = span / k
    size = 0.92 * pitch
    return RoundedRectangle(
        width=size, height=size, corner_radius=0.16 * size, stroke_width=0, fill_color=color, fill_opacity=1
    ).move_to((SAFE_X + (i - (k - 1) / 2) * pitch, STAGE_Y + (j - (k - 1) / 2) * pitch, 0))


def ground(floor: float) -> Line:
    return Line((SAFE_LEFT, floor - 0.05, 0), (SAFE_RIGHT, floor - 0.05, 0), stroke_color=BORDER, stroke_width=6)


def pulse(mob: VMobject, scale: float = 1.15):
    return mob.animate(rate_func=there_and_back).scale(scale)


def infinity(width: float, color: str = EMERALD, stroke: float = 14, lobe: str = "both") -> ParametricFunction:
    start, end = {"both": (-PI / 2, 3 * PI / 2), "right": (-PI / 2, PI / 2), "left": (PI / 2, 3 * PI / 2)}[lobe]
    a = width / 2
    return ParametricFunction(
        lambda t: (a * np.cos(t) / (1 + np.sin(t) ** 2), a * np.sin(t) * np.cos(t) / (1 + np.sin(t) ** 2), 0),
        t_range=(start, end, 0.05),
        stroke_color=color,
        stroke_width=stroke,
    )


def padlock(color: str = CORAL) -> VGroup:
    body = RoundedRectangle(
        width=0.56, height=0.46, corner_radius=0.1, stroke_width=0, fill_color=color, fill_opacity=1
    )
    shackle = Arc(radius=0.17, start_angle=0, angle=PI, stroke_color=color, stroke_width=9).next_to(body, UP, buff=0)
    keyhole = Circle(radius=0.07, stroke_width=0, fill_color=BG, fill_opacity=1).move_to(body)
    return VGroup(shackle, body, keyhole)


def with_math(text: str, tex: str, color: str, font_size: float = 34) -> VGroup:
    """Mot suivi d'une notation (« Rang n »), alignés sur la même ligne de base."""
    word = Text(text, font=FONT, weight="BOLD", font_size=font_size, color=color)
    math = bold(MathTex(tex, font_size=font_size * 1.35, color=color))
    math.next_to(word, RIGHT, buff=0.16)
    letter = math[0][1 if tex.startswith("(") else 0]  # une parenthèse descend sous la ligne de base
    math.shift((0, word[0].get_bottom()[1] - letter.get_bottom()[1], 0))
    return VGroup(word, math)


ACTES = {
    "1": ("beat_01_hook", "beat_02_impairs", "beat_03_limite"),
    "2": ("beat_04_file", "beat_05_deux_regles"),
    "3": ("beat_06_initialisation", "beat_07_heredite", "beat_08_on_triche"),
    "4": ("beat_09_init_exemple", "beat_10_hypothese", "beat_11_substitution", "beat_12_declic"),
    "5": ("beat_13_reaction", "beat_14_cloture"),
}


class Ep01Recurrence(ShortScene):
    SHOW_SAFE_ZONE = False

    def construct(self) -> None:
        self.add_ambience()
        for acte in os.getenv("ACTES", "12345"):
            for beat in ACTES[acte]:
                getattr(self, beat)()

    def _burst(self, mob: VMobject, color: str, radius: float) -> Flash:
        """Éclat bref qui ponctue une réussite."""
        return Flash(mob, color=color, flash_radius=radius, line_length=0.35, num_lines=16, line_stroke_width=6)

    # ========================= ACTE 1 : le mystère concret =========================

    def beat_01_hook(self) -> None:
        floor = STAGE_Y - 1.9
        domino = self.hero = Domino(SAFE_X - 0.75, floor, 1.6, 3.7, CYAN, pips=(1, 3))
        title = label("La récurrence, enfin claire", font_size=40, weight="BOLD").move_to(TITLE_POS)
        echoes = VGroup(
            *(
                Domino(SAFE_X - 0.75, floor, 1.6, 3.7)
                .pose(angle)
                .front.set_fill(opacity=0)
                .set_stroke(CYAN, 3, opacity)
                for angle, opacity in ((0.0, 0.25), (0.1, 0.4), (0.2, 0.55))
            )
        )
        strength = ValueTracker(0)
        halo = self.hero_halo = always_redraw(lambda: glow(domino.front, AMBER, strength.get_value()))

        self.add(ground(floor), domino)
        with self.say(VOIX[1]):
            self.sfx("whoosh_soft")
            self.play(
                Tilt((domino, 0.3, None), rate_func=EASE_OUT),
                FadeIn(title, shift=0.25 * DOWN, rate_func=EASE_OUT),
                run_time=0.8,
            )
            # Le ralenti : le domino continue de pencher, de moins en moins vite.
            domino.add_updater(lambda m, dt: m.pose(m.angle + (0.5 - m.angle) * 0.4 * dt))
            self.play(LaggedStart(*(FadeIn(e) for e in echoes), lag_ratio=0.3), run_time=0.6)
            self.until("Cette image", lead=0.1)
            self.add(halo)
            self.play(strength.animate.set_value(1), run_time=self.rt_to("débloquer", 0.8))
        domino.clear_updaters()

    def _exemple(self) -> None:
        """Passerelle : le domino tombe et laisse place au carreau « 1 », premier nombre impair."""
        self.play(Tilt((self.hero, 0.9, None)), run_time=0.4, rate_func=rate_functions.ease_in_quad)
        self.hero_halo.clear_updaters()
        self.sfx("clack")
        with self.say(PASSERELLE):
            self._show_example()
        # Respiration avant la consigne, pour ne pas enchaîner les deux phrases.
        self.play(pulse(self.sample, 1.12), run_time=0.45)

    def _show_example(self) -> None:
        self.teaser = Badge("Prenons un exemple", AMBER).move_to(TITLE_POS)
        shape = tile(0, 0, 1, AMBER, 1.9)
        mark = Text("1", font=FONT, weight="BOLD", font_size=80, color=BG).move_to(shape)
        self.sample = VGroup(shape, mark)
        self.sfx("pop", time_offset=0.35)
        self.play(
            *self.exits(shift=0.8 * RIGHT),
            FadeIn(self.teaser, scale=0.8, rate_func=LATE),
            FadeIn(self.sample, scale=0.3, rate_func=LATE),
            run_time=0.6,
        )
        self.play(self.sample.animate(rate_func=rate_functions.wiggle).rotate(10 * DEGREES), run_time=0.8)

    def beat_02_impairs(self) -> None:
        self._exemple()
        badge = Badge("Les nombres impairs", AMBER).move_to(TITLE_POS)
        odds = line(
            ("1", AMBER), (r",\;3", AMBER), (r",\;5", AMBER), (r",\;7", AMBER), (r",\;\dots", AMBER), font_size=60
        )
        with self.say(VOIX[2]):
            self.until("les nombres impairs", lead=0.25)
            self.play(
                FadeOut(self.teaser, shift=0.3 * UP, rate_func=EARLY),
                FadeIn(badge, shift=0.3 * UP, rate_func=LATE),
                LaggedStart(*(FadeIn(part, scale=0.4) for part in odds), lag_ratio=0.25),
                run_time=0.8,
            )

            self.until("Un, c'est", lead=0.15)
            self.eq = line(("1", AMBER), ("{}=1^2", CYAN), font_size=60)
            self.tiles = {(0, 0): tile(0, 0, 1, AMBER, 1.08)}
            self.sfx("pop")
            self.play(
                ReplacementTransform(self.sample[0], self.tiles[0, 0]),
                FadeOut(self.sample[1], scale=0.3, rate_func=EARLY),
                TransformMatchingTex(odds, self.eq),
                run_time=0.5,
            )
            self.sides = VGroup()
            self._add_odd(2, "Un plus trois, quatre", "quatre", "deux au carré")
            self._add_odd(3, "Un plus trois plus cinq", "neuf", "trois au carré")

    def _add_odd(self, k: int, start: str, total: str, square: str) -> None:
        """Emboîte le k-ième nombre impair : bande droite, bande haut, coin. C'est le futur 2n + 1."""
        span = 1.08 * k
        terms = [(f"{{}}+{2 * i + 1}", CYAN) for i in range(1, k - 1)]
        terms = [("1", CYAN), *terms, (f"{{}}+{2 * k - 1}", AMBER)]
        equal = (f"{{}}={k * k}", TEXT)

        right = {(k - 1, j): tile(k - 1, j, k, AMBER, span) for j in range(k - 1)}
        top = {(i, k - 1): tile(i, k - 1, k, AMBER, span) for i in range(k - 1)}
        corner = {(k - 1, k - 1): tile(k - 1, k - 1, k, AMBER, span)}

        self.until(start, lead=0.15)
        run_time = self.rt_to(total, 0.85)
        for i in range(3):
            self.sfx("pop", time_offset=run_time * (0.45 + 0.24 * i), gain=-14)
        eq = line(*terms, font_size=56)
        self.play(
            *(Transform(t, tile(i, j, k, CYAN, span)) for (i, j), t in self.tiles.items()),
            FadeOut(self.sides, rate_func=EARLY),
            TransformMatchingTex(self.eq, eq),
            LaggedStart(
                FadeIn(VGroup(*right.values()), shift=0.9 * LEFT, rate_func=EASE_OUT),
                FadeIn(VGroup(*top.values()), shift=0.6 * DOWN, rate_func=EASE_OUT),
                FadeIn(VGroup(*corner.values()), shift=0.5 * (DOWN + LEFT), rate_func=EASE_OUT),
                lag_ratio=0.35,
            ),
            run_time=run_time,
        )
        self.tiles |= right | top | corner

        self.until(total, lead=0.15)
        self.eq = line(*terms, equal, font_size=56)
        self.play(TransformMatchingTex(eq, self.eq), run_time=0.4)

        self.until(square, lead=0.1)
        eq, self.eq = self.eq, line(*((t, CYAN) for t, _ in terms), equal, (f"{{}}={k}^2", CYAN), font_size=56)
        grid = VGroup(*self.tiles.values())
        self.sides = VGroup(
            bold(MathTex(str(k), font_size=48, color=CYAN)).move_to((SAFE_X - span / 2 - 0.3, STAGE_Y, 0)),
            bold(MathTex(str(k), font_size=48, color=CYAN)).move_to((SAFE_X, STAGE_Y - span / 2 - 0.35, 0)),
        )
        self.play(
            TransformMatchingTex(eq, self.eq),
            grid.animate.set_fill(CYAN),
            FadeIn(self.sides, scale=0.6),
            run_time=0.5,
        )

    def beat_03_limite(self) -> None:
        with self.say(VOIX[3]):
            pattern = line(
                ("1", CYAN), ("{}+3", CYAN), ("{}+5", CYAN), ("{}+7", AMBER), (r"{}+\dots", AMBER), (r"{}=\;?^2", CYAN)
            )
            self._grow(4, 0.45, FadeOut(self.sides), TransformMatchingTex(self.eq, pattern))
            self._grow(5, 0.4)
            self._grow(6, 0.4)
            self.until("Mais cette formule", lead=0.1)
            badge = next(m for m in self.mobjects if isinstance(m, Badge))
            question = Badge("Vrai pour toujours ?", AMBER).move_to(TITLE_POS)
            self._grow(
                7,
                0.5,
                FadeOut(badge, shift=0.3 * UP, rate_func=EARLY),
                FadeIn(question, shift=0.3 * UP, rate_func=LATE),
            )
            self._grow(8, 0.4)
            grid = VGroup(*self.tiles.values())
            self.play(grid.animate.set_fill(CYAN), pulse(question, 1.06), pulse(pattern[-1], 1.35), run_time=0.6)

            # Le compteur : des milliards de cas vérifiés ne prouvent toujours rien.
            self.until("Même après", lead=0.15)
            power, size = ValueTracker(log10(4)), ValueTracker(0.5)
            counter = always_redraw(
                lambda: self._counter(round(10 ** power.get_value()), TEXT, check_mark(size=size.get_value()))
            )
            caption = label("cas vérifiés", color=MUTED, font_size=30).move_to((SAFE_X, 1.55, 0))
            self.sfx("tick")
            self.play(FadeOut(pattern, rate_func=EARLY), FadeIn(counter, caption, rate_func=LATE), run_time=0.4)
            for target, stop in ((2, 0.33), (6, 0.5), (10, 1.0)):  # 100, un million, dix milliards
                run_time = self.rt_to("une seule exception", stop * 0.8, high=0.7)
                for i in range(target):
                    self.sfx("tick", time_offset=run_time * (i / target) ** 0.7, gain=-17)
                self.play(
                    power.animate(rate_func=EASE_OUT).set_value(target),
                    size.animate(rate_func=there_and_back).set_value(0.75),
                    run_time=run_time,
                )

            self.until("une seule exception", lead=0.1)
            counter.clear_updaters()
            self.play(
                Transform(counter, self._counter(10_000_000_001, CORAL, cross_mark(size=0.5))),
                ReplacementTransform(caption, label("une exception !", CORAL, 30, "BOLD").move_to(caption)),
                grid.animate(rate_func=rate_functions.wiggle).shift(0.08 * RIGHT),
                run_time=0.4,
            )
            self.play(counter.animate(rate_func=there_and_back).set_opacity(0.2), run_time=0.4)
            self.until("tout casser", lead=0.1)
            self._crack(grid)

    def _grow(self, k: int, run_time: float, *extra: Animation) -> None:
        """Ajoute l'équerre suivante ; le carré garde la même taille à l'écran."""
        span = 3.24
        new = {
            ij: tile(*ij, k, AMBER, span) for ij in [(k - 1, j) for j in range(k)] + [(i, k - 1) for i in range(k - 1)]
        }
        self.sfx("tick", gain=-18)
        self.play(
            *(Transform(t, tile(i, j, k, CYAN, span), rate_func=EASE_OUT) for (i, j), t in self.tiles.items()),
            FadeIn(VGroup(*new.values()), shift=0.35 * (DOWN + LEFT), rate_func=EASE_OUT),
            *extra,
            run_time=run_time,
        )
        self.tiles |= new

    @staticmethod
    def _counter(value: int, color: str, mark: VMobject) -> VGroup:
        digits = f"{value:,}".replace(",", " ")
        number = Text(digits, font=FONT, weight="BOLD", font_size=44, color=color)
        return VGroup(number, mark).arrange(RIGHT, buff=0.35).move_to(EQUATION_POS)

    def _crack(self, grid: VGroup) -> None:
        """Fend le carré en deux selon une ligne brisée."""
        zigzag = (0.35, -0.3, 0.25, -0.4, 0.3, -0.2, 0.4, -0.3)
        left, right = VGroup(), VGroup()
        for (i, j), t in self.tiles.items():
            edge = 3.5 + 1.6 * zigzag[j]
            (left if i < edge else right).add(t)
            if abs(i - edge) < 0.95:
                t.set_fill(CORAL)
        self.broken = (left, right)
        foot = grid.get_bottom()
        self.sfx("thud", gain=-6)
        self.play(
            left.animate.rotate(7 * DEGREES, about_point=foot).shift(0.16 * LEFT),
            right.animate.rotate(-7 * DEGREES, about_point=foot).shift(0.16 * RIGHT),
            run_time=0.6,
            rate_func=rate_functions.ease_out_elastic,
        )

    # ========================= ACTE 2 : les dominos =========================

    def _setup_row(self) -> None:
        """File de dominos commune aux actes 2 et 3, recréée si l'acte 3 est rendu seul."""
        self.row = DominoRow(5, first_x=-2.65, floor=STAGE_Y - 1.25, pitch=0.95, width=0.5, height=2.4)
        self.floor_line = ground(self.row.floor)
        self.loop = infinity(0.72, TEXT, stroke=9).move_to((2.22, STAGE_Y, 0)).set_z_index(2)

    def _recolor(self, colors: dict[int, str], default: str) -> Tilt:
        """Redresse toute la file et la colore."""
        return Tilt(*((d, 0, colors.get(i, default)) for i, d in enumerate(self.row)))

    def _wave(self) -> LaggedStart:
        return LaggedStart(*(Tilt((d, 0.11, None), rate_func=there_and_back) for d in self.row), lag_ratio=0.2)

    def beat_04_file(self) -> None:
        self._setup_row()
        row = self.row
        for domino in row:
            domino.face.set_opacity(0)
        if not hasattr(self, "broken"):  # acte 2 rendu seul
            self.broken = (VGroup(*(tile(i, j, 8, CYAN, 3.24) for i in range(8) for j in range(8))),)
            self.add(*self.broken)

        with self.say(VOIX[4]):
            endless = infinity(2.4, TEXT).move_to(EQUATION_POS).set_z_index(2)
            self.play(*self.exits(*self.broken, shift=0.3 * UP), Create(endless, rate_func=LATE), run_time=1.0)
            self.play(pulse(endless, 1.18), run_time=0.5)
            self.until("imagine une file", lead=0.15)
            title = Badge("L'idée des dominos", CYAN).move_to(TITLE_POS)
            tiles = sorted((t for part in self.broken for t in part), key=lambda t: t.get_x())
            chunks = [VGroup(*tiles[i * len(tiles) // 5 : (i + 1) * len(tiles) // 5]) for i in range(5)]
            self.sfx("swish")
            self.play(
                FadeIn(title, scale=0.8),
                FadeIn(self.floor_line),
                LaggedStart(*(ReplacementTransform(c, d) for c, d in zip(chunks, row, strict=True)), lag_ratio=0.12),
                run_time=0.9,
            )
            self.play(ReplacementTransform(endless, self.loop), self._wave(), run_time=0.9)

            self.until("Chaque domino", lead=0.1)
            self.play(LaggedStart(*(d.face.animate.set_opacity(1) for d in row), lag_ratio=0.3), run_time=0.8)
            self.play(LaggedStart(*(pulse(d.face, 1.7) for d in row), lag_ratio=0.2), run_time=0.7)

            self.until("S'il tombe", lead=0.1)
            self.sfx("clack", time_offset=0.45)
            others = [(d, 0, MUTED) for d in row if d is not row[2]]
            self.play(Tilt((row[2], row.touch, EMERALD), *others), run_time=0.5, rate_func=rate_functions.ease_in_quad)
            true = Badge("✓ Vrai", EMERALD, font_size=36).move_to((row[2].pivot[0] + 0.1, row.floor + row.h + 0.75, 0))
            self.until("la formule marche", lead=0.2)
            self.play(FadeIn(true, shift=0.3 * UP, scale=0.7, rate_func=rate_functions.ease_out_back), run_time=0.4)
            self.play(pulse(true, 1.12), self._burst(true, EMERALD, 0.95), run_time=0.6)
            self.until("ce nombre", lead=0.05)
            self.play(pulse(row[2].face, 1.9), run_time=0.6)

    def _pair_frame(self, i: int) -> RoundedRectangle:
        a, b = self.row[i], self.row[i + 1]
        x = (a.pivot[0] + b.pivot[0]) / 2 - self.row.w / 2 + 0.07
        frame = RoundedRectangle(
            width=1.95, height=self.row.h + 0.75, corner_radius=0.25, stroke_color=TEXT, stroke_width=4
        )
        return frame.move_to((x, self.row.floor + self.row.h / 2 + 0.1, 0)).set_z_index(-1)

    def _knock(self, i: int, *extra: Animation) -> None:
        """Le domino i tombe sur i + 1, qui bascule à son tour, en même temps que `extra`."""
        row = self.row
        self.sfx("clack", time_offset=0.38)
        self.play(Tilt((row[i], row.touch, EMERALD)), run_time=0.4, rate_func=rate_functions.ease_in_quad)
        self.sfx("clack", time_offset=0.38, gain=-16)
        self.play(
            Tilt(
                (row[i], row.lean_limit(row.touch), None),
                (row[i + 1], row.touch, EMERALD),
                rate_func=rate_functions.ease_in_quad,
            ),
            *extra,
            run_time=0.4,
        )

    def beat_05_deux_regles(self) -> None:
        row = self.row
        with self.say(VOIX[5]):
            two = Badge("2 règles", TEXT).move_to(TITLE_POS)
            self.play(*self.exits(row, self.floor_line, self.loop), self._recolor({}, CYAN), run_time=0.4)
            self.play(self._wave(), run_time=0.8)
            self.until("deux règles", lead=0.2)
            self.play(FadeIn(two, scale=0.6, rate_func=rate_functions.ease_out_back), run_time=0.4)

            # Règle 1
            self.until("Un :", lead=0.2)
            first = Badge("1. Pousser le premier", AMBER).move_to(TITLE_POS)
            halo = always_redraw(lambda: glow(row[0].front, AMBER))
            hand = row.floor + 0.8 * row.h
            arrow = Arrow(
                (-3.48, hand, 0),
                (-2.86, hand, 0),
                color=AMBER,
                stroke_width=16,
                buff=0,
                tip_length=0.32,
                max_stroke_width_to_length_ratio=100,
                max_tip_length_to_length_ratio=1,
            )
            self.sfx("pop")
            self.play(
                FadeOut(two, shift=0.3 * UP, rate_func=EARLY),
                FadeIn(first, shift=0.3 * UP, rate_func=LATE),
                self._recolor({0: AMBER}, CYAN),
                FadeIn(halo, arrow),
                run_time=0.5,
            )
            self.until("pousser", lead=0.0)
            self.sfx("clack", time_offset=0.45)
            self.play(
                arrow.animate.shift(0.4 * RIGHT),
                Tilt((row[0], row.touch, None)),
                run_time=0.5,
                rate_func=rate_functions.ease_in_quad,
            )

            # Règle 2
            self.until("Deux :", lead=0.2)
            second = Badge("2. Chacun entraîne le suivant", CYAN).move_to(TITLE_POS)
            halo.clear_updaters()
            frame = self._pair_frame(0)
            self.sfx("pop")
            self.play(
                FadeOut(first, shift=0.3 * UP, rate_func=EARLY),
                FadeIn(second, shift=0.3 * UP, rate_func=LATE),
                FadeOut(arrow, halo),
                self._recolor({}, CYAN),
                Create(frame),
                run_time=0.5,
            )
            for i in (1, 3):  # n'importe quelle paire de voisins
                if self.time_to("entraîne le suivant") < 1.0:
                    break
                self.play(Transform(frame, self._pair_frame(i)), run_time=0.4, rate_func=EASE_OUT)
            self.play(
                Transform(frame, self._pair_frame(2)),
                self._recolor({2: CYAN, 3: CYAN}, MUTED),
                run_time=0.4,
                rate_func=EASE_OUT,
            )
            self.until("entraîne le suivant", lead=0.3)
            top = row.floor + row.h + 0.6
            arc = CurvedArrow(
                (row[2].pivot[0] - 0.2, top, 0),
                (row[3].pivot[0] - 0.05, top, 0),
                angle=-PI * 0.6,
                color=EMERALD,
                stroke_width=8,
                tip_length=0.2,
            )
            self.play(frame.animate.set_stroke(opacity=0), Create(arc), run_time=0.4)
            self._knock(2)

    # ========================= ACTE 3 : la règle générale =========================

    def beat_06_initialisation(self) -> None:
        if not hasattr(self, "row"):  # acte 3 rendu seul
            self._setup_row()
            self.add(self.floor_line, self.loop, self.row)
        row = self.row
        with self.say(VOIX[6]):
            rank = Badge("Rang = numéro du domino", CYAN, 34).move_to(TITLE_POS)
            self.play(*self.exits(row, self.floor_line, self.loop), self._recolor({}, CYAN), run_time=0.4)
            self.until("le numéro", lead=0.1)
            self.play(LaggedStart(*(pulse(d.face, 1.9) for d in row), lag_ratio=0.25), run_time=0.9)
            self.until("s'appelle le rang", lead=0.2)
            self.play(FadeIn(rank, scale=0.6, rate_func=rate_functions.ease_out_back), run_time=0.4)

            self.until("Pousser le premier", lead=0.15)
            halo = glow(row[0].front, AMBER)
            self.play(self._recolor({0: AMBER}, CYAN), FadeIn(halo), run_time=0.5)
            self.until("c'est l'initialisation", lead=0.35)
            words = VGroup(label("1. Initialisation", AMBER, 40, "BOLD"), label("Vérifier au 1er rang", TEXT, 32))
            box = card(words.arrange(DOWN, buff=0.22), border=AMBER, padding=0.32).move_to((SAFE_X, 4.05, 0))
            self.sfx("pop")
            self.play(
                FadeOut(rank, shift=0.3 * UP, rate_func=EARLY),
                FadeIn(box, shift=0.3 * UP, rate_func=LATE),
                run_time=0.5,
            )

            x = row[0].pivot[0] - row.w / 2
            seal = VGroup(
                Circle(radius=0.3, fill_color=SURFACE, fill_opacity=1, stroke_color=EMERALD, stroke_width=5),
                check_mark(size=0.32),
            ).move_to((x, row.floor + row.h + 0.6, 0))
            link = Line((x, box.get_bottom()[1], 0), seal.get_top(), stroke_color=AMBER, stroke_width=3)
            self.play(pulse(words[0], 1.1), run_time=0.5)
            self.until("tu vérifies", lead=0.1)
            self.play(Create(link), run_time=0.4)
            self.until("au premier rang", lead=0.2)
            self.play(
                self._recolor({0: EMERALD}, CYAN),
                halo.animate.set_stroke(EMERALD),
                link.animate.set_stroke(EMERALD),
                FadeIn(seal, scale=0.3, rate_func=rate_functions.ease_out_back),
                run_time=0.4,
            )
            self.play(pulse(seal, 1.2), self._burst(seal, EMERALD, 0.5), run_time=0.5)

    def beat_07_heredite(self) -> None:
        row = self.row
        with self.say(VOIX[7]):
            frame = self._pair_frame(2)
            self.play(
                *self.exits(row, self.floor_line, self.loop),
                self._recolor({2: CYAN, 3: CYAN}, MUTED),
                Create(frame),
                run_time=0.4,
            )
            name = label("2. Hérédité", TEXT, 40, "BOLD").set_color_by_gradient(CYAN, EMERALD)
            box = card(name, border=CYAN, padding=0.36).move_to((SAFE_X, 4.3, 0))
            self.sfx("whoosh_soft")
            self._knock(2, FadeIn(box, shift=0.3 * DOWN))

            # Zoom sur deux dominos voisins : n'importe lesquels.
            self.until("si la formule", lead=0.4)
            panel = RoundedRectangle(
                width=5.9,
                height=5.0,
                corner_radius=0.35,
                stroke_color=BORDER,
                stroke_width=4,
                fill_color=SURFACE,
                fill_opacity=0.55,
            ).move_to((SAFE_X, -0.6, 0))
            floor = -2.15
            self.left = left = Domino(-1.95, floor, 1.2, 2.7, CYAN, bold(MathTex("n", font_size=60)))
            self.right = right = Domino(1.05, floor, 1.2, 2.7, MUTED, bold(MathTex("n+1", font_size=52)))
            left.face.set_opacity(0)
            right.face.set_opacity(0)
            top, below = 1.3, floor - 0.42
            self.si = Badge("SI vrai", CYAN, 28).move_to((-1.95, top, 0))
            self.play(
                ReplacementTransform(frame, panel),
                ReplacementTransform(row[2], left),
                ReplacementTransform(row[3], right),
                FadeOut(row[0], row[1], row[4], self.floor_line, self.loop),
                FadeIn(self.si, scale=0.6, rate_func=LATE),
                run_time=0.7,
            )
            self.until("à un rang n", lead=0.15)
            name_left = with_math("Rang", "n", CYAN).move_to((-1.95, below, 0))
            self.play(left.face.animate.set_opacity(1), FadeIn(name_left, shift=0.2 * UP), run_time=0.4)
            self.until("n'importe lequel", lead=0.05)
            self.play(Tilt((left, 0.12, None), rate_func=there_and_back), pulse(name_left, 1.15), run_time=0.7)

            self.until("alors elle est", lead=0.1)
            self.implies = bold(MathTex(r"\Rightarrow", font_size=60, color=AMBER)).scale_to_fit_width(1.05)
            self.implies.move_to((-0.33, STAGE_Y - 0.15, 0))
            self.alors = Badge("ALORS vrai", EMERALD, 28).move_to((1.05, top, 0))
            self.play(
                FadeIn(self.implies, shift=0.6 * RIGHT, rate_func=EASE_OUT),
                Tilt((right, 0, EMERALD), rate_func=LATE),
                FadeIn(self.alors, scale=0.6, rate_func=LATE),
                run_time=0.7,
            )
            self.until("au rang suivant", lead=0.1)
            name_right = with_math("Rang", "n+1", EMERALD).move_to((1.05, below, 0))
            self.play(right.face.animate.set_opacity(1), FadeIn(name_right, shift=0.2 * UP), run_time=0.4)
            self.play(pulse(self.implies, 1.25), run_time=0.6)

    def beat_08_on_triche(self) -> None:
        left, right = self.left, self.right
        slot = (SAFE_X, 2.75, 0)
        with self.say(VOIX[8]):
            halo = glow(left.front.copy(), CORAL)
            self.play(FadeIn(halo), pulse(self.si, 1.15), run_time=0.7)
            self.play(pulse(left.face, 1.5), run_time=0.5)
            self.until("ce n'est pas tricher", lead=0.2)
            doubt = Badge("On triche ?", CORAL, 38).move_to(slot)
            self.sfx("pop")
            self.play(FadeIn(doubt, scale=0.5), run_time=0.4, rate_func=rate_functions.ease_out_back)

            self.until("Non", lead=0.1)
            strike = Line(
                doubt.get_left() + 0.2 * LEFT, doubt.get_right() + 0.2 * RIGHT, stroke_color=TEXT, stroke_width=8
            )
            self.play(Create(strike), run_time=0.4, rate_func=EASE_OUT)
            self.until("Tu ne dis pas", lead=0.1)
            self.play(
                VGroup(doubt, strike).animate.set_opacity(0.35),
                halo.animate.set_stroke(CYAN),
                pulse(self.si, 1.2),
                run_time=0.8,
            )

            # Le halo quitte le domino pour le lien : c'est lui qu'on prouve.
            self.until("Tu prouves le lien", lead=0.15)
            around = RoundedRectangle(width=1.35, height=0.95, corner_radius=0.3).move_to(self.implies)
            proof = Badge("On prouve le lien", AMBER, 36).move_to(slot)
            self.sfx("pop", time_offset=0.4)
            self.play(
                Transform(halo, glow(around, AMBER)),
                FadeOut(doubt, strike, shift=0.3 * UP, rate_func=EARLY),
                FadeIn(proof, shift=0.3 * UP, rate_func=LATE),
                run_time=0.7,
            )
            self.until("si ça marche ici", lead=0.05)
            self.play(Tilt((left, 0.13, None), rate_func=there_and_back), pulse(self.si, 1.15), run_time=0.7)
            self.until("alors ça marche", lead=0.15)
            self.play(pulse(VGroup(halo, self.implies), 1.15), run_time=0.4)
            self.play(Tilt((right, 0.13, None), rate_func=there_and_back), pulse(self.alors, 1.1), run_time=0.6)

    # ========================= ACTE 4 : application sur l'exemple =========================

    def beat_09_init_exemple(self) -> None:
        with self.say(VOIX[9]):
            badge = Badge("Notre exemple", CYAN).move_to(TITLE_POS)
            grid = VGroup(*(tile(i, j, 3, CYAN, 3.24) for i in range(3) for j in range(3)))
            recall = line(("1", CYAN), ("{}+3", CYAN), ("{}+5", CYAN), ("{}=3^2", CYAN), font_size=56)
            self.sfx("swish")
            self.play(
                *self.exits(shift=1.2 * LEFT),
                *(FadeIn(m, shift=1.2 * LEFT, rate_func=LATE) for m in (badge, recall, grid)),
                run_time=0.8,
            )

            self.until("Initialisation", lead=0.25)
            head = card(with_math("Initialisation", "(n=1)", AMBER, 34), border=AMBER, padding=0.36)
            head.move_to((SAFE_X, 4.3, 0))
            self.unit = unit = tile(0, 0, 1, AMBER, 1.5)
            self.play(
                FadeOut(badge, recall, shift=0.3 * UP, rate_func=EARLY),
                FadeIn(head, shift=0.3 * UP, rate_func=LATE),
                *(ReplacementTransform(t, unit if i == 0 else unit.copy().set_opacity(0)) for i, t in enumerate(grid)),
                run_time=0.6,
            )
            self.until("un égale", lead=0.15)
            eq = line(("1", AMBER), ("{}=1^2", CYAN), font_size=60)
            self.sfx("pop")
            self.play(FadeIn(eq[0], shift=0.4 * UP), pulse(unit, 1.12), run_time=0.4)
            self.play(FadeIn(eq[1], shift=0.3 * LEFT), run_time=0.4, rate_func=EASE_OUT)

            self.until("C'est validé", lead=0.15)
            check = check_mark(size=0.55).next_to(eq, RIGHT, buff=0.35)
            self.sfx("chime_warm", gain=-15)
            self.play(
                eq.animate.set_color(EMERALD),
                FadeIn(check, scale=1.8),
                FadeIn(glow(unit, EMERALD)),
                self._burst(unit, EMERALD, 1.15),
                run_time=0.6,
            )

    # Figure des beats 10 à 12 : carré de côté n, bandes et coin d'épaisseur 1.
    # Elle est dessinée avec n = 4 carreaux, mais n'est étiquetée qu'avec la lettre n.
    CELLS, UNIT, GAP = 4, 0.6, 0.2
    SIDE = CELLS * UNIT
    CORNER = np.array([-1.71, -2.22, 0.0])  # coin inférieur gauche du carré, beats 11 et 12
    SUM = r"1 + 3 + \dots + (2n{-}1)"

    def _block(self, x: float, y: float, w: float, h: float, color: str, tex: str, font_size: float = 48) -> VGroup:
        """Rectangle quadrillé de la figure, placé par son coin inférieur gauche, étiqueté en son centre."""
        shape = RoundedRectangle(
            width=w - 0.05, height=h - 0.05, corner_radius=0.09, stroke_width=0, fill_color=color, fill_opacity=1
        ).move_to(self.CORNER + [x + w / 2, y + h / 2, 0])
        origin = self.CORNER + [x, y, 0]
        joints = VGroup(
            *(
                Line(origin + [i * self.UNIT, 0.03, 0], origin + [i * self.UNIT, h - 0.03, 0])
                for i in range(1, round(w / self.UNIT))
            ),
            *(
                Line(origin + [0.03, j * self.UNIT, 0], origin + [w - 0.03, j * self.UNIT, 0])
                for j in range(1, round(h / self.UNIT))
            ),
        ).set_stroke(shade(color), width=3)
        name = bold(MathTex(tex, font_size=font_size, color=BG)).move_to(shape).set_z_index(1)
        # Efface le quadrillage derrière l'étiquette pour qu'elle reste lisible.
        patch = RoundedRectangle(
            width=name.width + 0.2,
            height=min(name.height + 0.2, h - 0.08),
            corner_radius=0.06,
            stroke_width=0,
            fill_color=color,
            fill_opacity=1,
        ).move_to(shape)
        return VGroup(shape, joints, VGroup(patch, name))

    @staticmethod
    def _sides(shape: VMobject, tex: str, color: str) -> VGroup:
        """Accolades de cote, à gauche et en bas."""
        sides = VGroup()
        for direction in (LEFT, DOWN):
            brace = Brace(shape, direction, buff=0.08, color=color, sharpness=1.2)
            sides.add(brace, bold(MathTex(tex, font_size=46, color=color)).next_to(brace, direction, buff=0.1))
        return sides

    def beat_10_hypothese(self) -> None:
        with self.say(VOIX[10]):
            name = Badge("Hérédité", EMERALD, 36).move_to(TITLE_POS)
            name[1].set_color_by_gradient(CYAN, EMERALD)
            self.play(*self.exits(self.unit), FadeIn(name, scale=0.8, rate_func=LATE), run_time=0.5)

            tag = label("Hypothèse :", CYAN, 32, "BOLD")
            self.claim = claim = bold(MathTex(self.SUM, "{}= n^2", font_size=44, color=CYAN))
            self.banner = card(VGroup(tag, claim).arrange(DOWN, buff=0.2), border=CYAN, padding=0.26)
            self.banner.move_to((SAFE_X, 4.17, 0))
            box = self.banner[0]
            supposed = with_math("Vrai au rang", "n", CYAN, 36).move_to(claim)
            self.until("on suppose", lead=0.15)
            self.sfx("whoosh_soft")
            self.play(
                ReplacementTransform(name[0], box),
                FadeOut(name[1], rate_func=EARLY),
                FadeIn(tag, rate_func=LATE),
                self.unit.animate.set_fill(CYAN),
                run_time=0.5,
            )
            self.until("vrai au rang", lead=0.15)
            self.play(FadeIn(supposed, scale=0.8), run_time=0.4, rate_func=EASE_OUT)

            # Les équerres de l'Acte 1 s'empilent : 1, puis 3, puis 5… et forment le carré de côté n.
            count = self.CELLS
            layers = [
                VGroup(
                    *(tile(i, j, count, CYAN, self.SIDE) for i in range(k + 1) for j in range(k + 1) if max(i, j) == k)
                )
                for k in range(count)
            ]
            self.until("Les n premiers", lead=0.15)
            self.play(
                ReplacementTransform(self.unit, layers[0], rate_func=EARLY),
                LaggedStart(*(FadeIn(m, shift=0.4 * (DOWN + LEFT)) for m in layers[1:]), lag_ratio=0.45),
                run_time=self.rt_to("un carré de côté", 0.9),
            )
            self.until("un carré de côté", lead=0.15)
            self.square = self._block(0, 0, self.SIDE, self.SIDE, CYAN, "n^2", 60)
            self.square.shift(np.array([SAFE_X, STAGE_Y, 0]) - self.square[0].get_center())
            self.cotes = self._sides(self.square[0], "n", CYAN)
            self.play(FadeIn(self.square[:2]), FadeOut(*layers), FadeIn(self.cotes, scale=1.1), run_time=0.5)

            self.until("leur somme", lead=0.15)
            self.play(
                FadeOut(supposed, rate_func=EARLY), FadeIn(claim[0], shift=0.2 * UP, rate_func=LATE), run_time=0.5
            )
            self.until("n au carré", lead=0.15)
            self.play(FadeIn(claim[1], shift=0.2 * LEFT), FadeIn(self.square[2], scale=1.6), run_time=0.4)
            self.play(pulse(claim[1], 1.2), pulse(self.square[2], 1.2), run_time=0.5)

    def beat_11_substitution(self) -> None:
        s, u, gap = self.SIDE, self.UNIT, self.GAP
        with self.say(VOIX[11]):
            goal = VGroup(label("Cible :", MUTED, 28), bold(MathTex("(n+1)^2", font_size=44, color=MUTED)))
            goal.arrange(RIGHT, buff=0.18).move_to((0, 2.98, 0)).align_to((SAFE_RIGHT - 0.2, 0, 0), RIGHT)
            self.goal = goal
            home = self.CORNER + [s / 2, s / 2, 0] - self.square[0].get_center()
            full = line((self.SUM, CYAN), ("{}+ (2n{+}1)", AMBER), font_size=44)
            self.play(
                VGroup(self.square, self.cotes[:2]).animate.shift(home),
                FadeOut(self.cotes[2:], rate_func=EARLY),
                ReplacementTransform(self.claim[0].copy(), full[0]),
                FadeIn(goal, shift=0.2 * LEFT),
                run_time=0.7,
            )

            # Un morceau à la fois, avec son décompte : n, puis n, puis 1.
            self.tally = bold(MathTex("n", "{}+n", "{}+1", "{}=2n+1", font_size=48, color=AMBER))
            self.tally.move_to((SAFE_X, -2.76, 0))
            self.right = self._block(s, 0, u, s, AMBER, "n").shift((gap, 0, 0))
            self.top = self._block(0, s, s, u, AMBER, "n").shift((0, gap, 0))
            self.coin = self._block(s, s, u, u, AMBER, "1").shift((gap, gap, 0))
            arrivals = (
                ("n carreaux à droite", self.right, 0.8 * LEFT, "swish"),
                ("n carreaux en haut", self.top, 0.5 * DOWN, "swish"),
                ("un dans le coin", self.coin, 0.5 * (DOWN + LEFT), "pop"),
            )
            for (words, piece, shift, sound), part in zip(arrivals, self.tally, strict=False):
                self.until(words, lead=0.15)
                self.sfx(sound, gain=-14)
                self.play(FadeIn(piece, shift=shift, rate_func=EASE_OUT), FadeIn(part, shift=0.15 * UP), run_time=0.5)
            self.until("deux n plus un", lead=0.2)
            self.play(FadeIn(self.tally[3], shift=0.2 * LEFT), run_time=0.4)
            self.play(ReplacementTransform(self.tally[3].copy(), full[1]), run_time=0.6)

            # La substitution : l'hypothèse remplace tout le début de la somme par n².
            self.until("Par hypothèse", lead=0.1)
            brace = Brace(full[0], DOWN, buff=0.08, color=CYAN, sharpness=1.2)
            x = full[0].get_x()
            down = DashedLine(
                (x, self.banner.get_bottom()[1] - 0.05, 0),
                (x, full.get_top()[1] + 0.12, 0),
                color=CYAN,
                stroke_width=5,
                dash_length=0.1,
            ).add_tip(tip_length=0.18, tip_width=0.18)
            halo = glow(self.banner[0], CYAN)
            self.play(FadeIn(halo), Create(down), GrowFromCenter(brace), run_time=0.6)
            self.until("vaut", lead=0.1)
            value = bold(MathTex("n^2", font_size=46, color=CYAN)).next_to(brace, DOWN, buff=0.06)
            self.play(pulse(self.claim[1], 1.3), FadeIn(value, shift=0.2 * DOWN), FadeOut(halo), run_time=0.5)
            self.until("on le remplace", lead=0.05)
            self.eq = line(("n^2", CYAN), ("{}+2n", AMBER), ("{}+1", AMBER), font_size=60)
            self.sfx("pop", time_offset=0.5, gain=-7)
            self.play(
                ReplacementTransform(full[0], self.eq[0]),
                ReplacementTransform(full[1], self.eq[1:]),
                FadeOut(brace, scale=0.3),
                FadeOut(value, target_position=self.eq[0]),
                FadeOut(down),
                run_time=0.7,
            )

    def beat_12_declic(self) -> None:
        s, u, gap = self.SIDE, self.UNIT, self.GAP
        with self.say(VOIX[12]):
            shapes = (self.square, VGroup(self.right, self.top), self.coin)
            self.play(*(pulse(m, 1.05) for m in shapes), *(pulse(part, 1.2) for part in self.eq), run_time=0.4)
            self.until("tout s'emboîte", lead=0.05)
            self.play(
                self.right.animate.shift((-gap, 0, 0)),
                self.top.animate.shift((0, -gap, 0)),
                self.coin.animate.shift((-gap, -gap, 0)),
                FadeOut(self.cotes[:2], self.tally),
                run_time=0.4,
                rate_func=rate_functions.ease_in_quad,
            )
            whole = self._block(0, 0, s + u, s + u, EMERALD, "(n+1)^2", 60)
            sides = self._sides(whole[0], "n{+}1", EMERALD)
            halo = glow(whole[0], EMERALD)
            identity = line(("n^2", CYAN), ("{}+2n", AMBER), ("{}+1", AMBER), ("{}=(n+1)^2", EMERALD), font_size=54)
            self.sfx("chime_warm", gain=-9)
            self.play(
                FadeIn(whole, scale=1.08),
                FadeOut(self.square, self.right, self.top, self.coin),
                FadeIn(halo),
                self._burst(whole, EMERALD, 2.0),
                run_time=0.5,
            )
            self.until("le carré d'après", lead=0.2)
            self.play(FadeIn(sides, scale=1.1), TransformMatchingTex(self.eq, identity), FadeOut(halo), run_time=0.6)
            self.until("n plus un, au carré", lead=0.05)
            result = line(("(n+1)^2", EMERALD), font_size=60)
            check = check_mark(size=0.55).next_to(result, RIGHT, buff=0.35)
            self.play(
                FadeOut(identity[:3], target_position=result, scale=0.4),
                ReplacementTransform(identity[3], result[0]),
                run_time=0.6,
            )
            self.play(FadeIn(check, scale=1.8), self.goal.animate.set_color(EMERALD), run_time=0.4)

            # Le bandeau devient la conclusion : le lien n ⇒ n + 1 est prouvé.
            self.until("Le lien est", lead=0.2)
            here, there = with_math("Rang", "n", CYAN), with_math("Rang", "n+1", EMERALD)
            implies = bold(MathTex(r"\Rightarrow", font_size=60, color=AMBER))
            link = card(VGroup(here, implies, there).arrange(RIGHT, buff=0.3), border=EMERALD, padding=0.36)
            link.move_to((SAFE_X, 4.2, 0))
            self.play(
                ReplacementTransform(self.banner[0], link[0]),
                FadeOut(self.banner[1], self.goal, rate_func=EARLY),
                LaggedStart(*(FadeIn(m, shift=0.3 * RIGHT) for m in (here, implies, there)), lag_ratio=0.3),
                run_time=0.8,
            )
            self.play(pulse(VGroup(*link), 1.04), run_time=0.5)

    def beat_13_reaction(self) -> None:
        count, reach = 46, 0.55
        row = DominoRow(count, first_x=-2.75, floor=STAGE_Y - 1.0, pitch=0.8, width=0.42, height=1.9)
        row[0].paint(AMBER)
        starts = [AMBER] + [CYAN] * (count - 1)
        home = [d.pivot[0] for d in row]
        state = {"t": 0.0}
        onsets: list[float] = []

        def advance(_: VGroup, dt: float) -> None:
            state["t"] += dt
            t = state["t"]
            front = np.interp(t, onsets, range(count)) if onsets else 0.0
            # Travelling : la caméra suit le front de la chute dès qu'il approche du centre.
            pan = 0.35 * np.logaddexp(0, (home[0] + front * row.pitch - reach) / 0.35)
            for domino, x in zip(row, home, strict=True):
                domino.pivot[0] = x - pan
            if onsets:
                row.chain(onsets, t)
            for domino, start in zip(row, starts, strict=True):
                if domino.angle:
                    domino.paint(fall_color(row, domino, start))
                left, right = domino.front.get_left()[0], domino.side.get_right()[0]
                fade_left, fade_right = (left - SAFE_LEFT) / 0.5, (SAFE_RIGHT - 0.1 - right) / 0.5
                domino.set_opacity(float(np.clip(fade_left, 0, 1) * np.clip(fade_right, 0, 1)))

        advance(row, 0)
        with self.say(VOIX[13]):
            title = Badge("Réaction en chaîne", EMERALD).move_to(TITLE_POS)
            floor_line = ground(row.floor)
            self.sfx("swish")
            self.play(
                *self.exits(shift=1.2 * LEFT),
                *(FadeIn(m, shift=0.9 * LEFT, rate_func=LATE) for m in (title, floor_line, row)),
                run_time=0.45,
            )

            steps = ("1", r"\to 2", r"\to 3", r"\to 4", r"\to \cdots", r"\to \infty")
            # Les trois premières chutes suivent la voix, puis la cascade s'emballe.
            cues = ("vrai pour un", "pour deux", "pour trois", "et la réaction", "en chaîne", "jusqu'à l'infini")
            onsets += [max(self.time_to(w), 0.01 * i) for i, w in enumerate(cues[:4])]
            interval = 0.4
            while len(onsets) < count:
                onsets.append(onsets[-1] + interval)
                interval = max(interval * 0.84, 0.12)
            end = self.time_to("jusqu'à l'infini") + 1.0
            for i, t in enumerate(onsets[1:]):
                if t < end:
                    self.sfx("clack", time_offset=t, gain=-13 if i < 4 else -19)
            row.add_updater(advance)

            chain = None
            for k, words in enumerate(cues, start=1):
                self.until(words, lead=0.05)
                longer = line(*((step, EMERALD) for step in steps[:k]), font_size=48)
                self.play(TransformMatchingTex(chain, longer) if chain else FadeIn(longer, scale=0.5), run_time=0.4)
                chain = longer
            self.play(pulse(chain[-1][1], 1.3), run_time=0.6)
        row.clear_updaters()

    def beat_14_cloture(self) -> None:
        def panel(title: str, y: float) -> tuple[RoundedRectangle, Text]:
            box = card(width=5.9, height=3.5).move_to((SAFE_X, y, 0))
            return box, label(title, CORAL, 34, "BOLD").move_to((SAFE_X, y + 1.3, 0))

        size = {"pitch": 0.72, "width": 0.38, "height": 1.55}
        no_start = DominoRow(5, first_x=-1.95, floor=1.55, **size)
        no_link = DominoRow(3, first_x=-2.9, floor=-2.35, **size)
        beyond = VGroup(
            *(Domino(x, -2.35, size["width"], size["height"], CYAN, str(n)) for x, n in ((1.35, 4), (2.0, 5)))
        )
        lock = padlock().scale(1.15).move_to((-2.8, 2.05, 0))
        shut, shut_title = panel("Sans initialisation", 3.1)
        cut, cut_title = panel("Sans hérédité", -0.8)

        with self.say(VOIX[14]):
            self.play(
                *self.exits(shift=1.2 * LEFT),
                FadeIn(shut, shut_title, no_start, cut, cut_title, no_link, beyond, shift=0.9 * LEFT, rate_func=LATE),
                FadeIn(lock, shift=0.5 * DOWN, rate_func=LATE),
                run_time=0.6,
            )
            self.until("rien ne démarre", lead=0.15)
            self.sfx("lock_click")
            self.play(
                lock.animate(rate_func=rate_functions.wiggle).shift(0.1 * RIGHT),
                Tilt(*((d, 0, MUTED) for d in no_start)),
                run_time=0.5,
            )

            self.until("Sans hérédité", lead=0.1)
            clock = ValueTracker(0)
            onsets = [0.0, 0.22, 0.4]

            def topple(row: DominoRow) -> None:
                row.chain(onsets, clock.get_value(), last_angle=PI / 2)
                for domino in row:
                    domino.paint(fall_color(row, domino, CYAN))

            no_link.add_updater(topple)
            for t in onsets[1:]:
                self.sfx("clack", time_offset=t)
            self.sfx("thud", time_offset=0.88)
            self.play(clock.animate(rate_func=rate_functions.linear).set_value(1.0), run_time=1.0)
            no_link.clear_updaters()
            hole = DashedVMobject(
                RoundedRectangle(width=0.7, height=1.55, corner_radius=0.12, stroke_color=CORAL, stroke_width=5),
                num_dashes=22,
            ).move_to((0.7, -1.55, 0))
            cross = cross_mark(size=0.5).move_to(hole)
            self.play(Create(hole), FadeIn(cross, scale=1.8), Tilt(*((d, 0, MUTED) for d in beyond)), run_time=0.4)

            # Clôture : les deux vérifications forment l'infini.
            self.until("Avec les deux", lead=0.2)
            init = Badge("Initialisation", AMBER, 42).move_to((SAFE_X, 1.55, 0))
            here = Badge("Hérédité", CYAN, 42).move_to((SAFE_X, 0.3, 0))
            self.play(
                *self.exits(scale=0.9),
                FadeIn(init, shift=1.0 * RIGHT, rate_func=LATE),
                FadeIn(here, shift=1.0 * LEFT, rate_func=LATE),
                run_time=0.7,
            )
            self.until("tu prouves", lead=0.0)
            center = np.array([SAFE_X, 0.9, 0])
            halves = [infinity(4.4, color, 26, lobe) for color, lobe in ((AMBER, "left"), (CYAN, "right"))]
            VGroup(*halves).move_to(center)
            self.play(
                FadeOut(init, target_position=center, scale=0.3, rate_func=EARLY),
                FadeOut(here, target_position=center, scale=0.3, rate_func=EARLY),
                *(Create(half, rate_func=LATE) for half in halves),
                run_time=0.9,
            )
            loop = infinity(4.4, EMERALD, 26).move_to(center)
            words = VGroup(
                label("2 vérifications,", TEXT, 42, "BOLD"), label("une infinité de cas", EMERALD, 42, "BOLD")
            )
            words.arrange(DOWN, buff=0.25).move_to((SAFE_X, -1.3, 0))
            self.sfx("chime_warm", gain=-7)
            self.play(
                *(h.animate.set_stroke(EMERALD) for h in halves),
                FadeIn(glow(loop, EMERALD)),
                FadeIn(words, shift=0.2 * UP),
                run_time=0.6,
            )
            self.play(pulse(VGroup(*halves), 1.06), run_time=0.9)
        self.wait(0.4)
