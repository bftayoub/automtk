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
    AnimationGroup,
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
    GrowArrow,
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
)

STAGE_Y = STAGE_POS[1]

VOIX = {
    1: "Si le raisonnement par récurrence t'a toujours paru flou, cette image va tout débloquer.",
    2: "Regarde cette curiosité avec les nombres impairs. Un, c'est un au carré. Un plus trois, ça fait quatre : "
    "deux au carré. Un plus trois plus cinq, ça fait neuf : trois au carré.",
    3: "On dirait qu'additionner les premiers nombres impairs donne toujours un carré parfait. Mais comment prouver "
    "que c'est vrai pour toujours ? Même si un ordinateur vérifiait dix milliards de cas, une seule exception cachée "
    "plus loin suffirait à tout casser.",
    4: "Pour prouver une infinité de cas d'un coup, les maths utilisent une idée toute simple : celle des dominos. "
    "Imagine une file infinie de dominos numérotés : un, deux, trois, quatre... Chaque domino représente un nombre. "
    "Quand il tombe, ça veut simplement dire que ta formule marche pour ce nombre-là.",
    5: "Pour faire tomber toute la file, tu n'as besoin que de deux règles. Un : pousser le tout premier domino. "
    "Deux : t'assurer que si n'importe quel domino tombe, il fait forcément tomber le suivant.",
    6: "Dans une vraie démonstration en maths, le raisonnement par récurrence traduit exactement ces deux règles. "
    "Pousser le premier domino, c'est l'initialisation : tu vérifies simplement que ta formule marche au tout "
    "premier rang.",
    7: "Et garantir qu'un domino fait tomber le suivant, c'est l'hérédité. En maths, ça veut dire une chose très "
    "précise : tu dois montrer que si ta formule est vraie à un rang quelconque, qu'on note n, alors elle est "
    "automatiquement vraie au rang suivant, n plus un.",
    8: "C'est souvent là qu'on bloque : on a l'impression de tricher en supposant que c'est vrai au rang n. Pas du "
    "tout ! Tu n'affirmes pas que ta formule marche partout. Tu testes juste le passage d'une étape à la suivante : "
    "si celle-là marche, est-ce que la prochaine suit forcément ?",
    9: "Voyons ce que ça donne concrètement sur notre exemple des nombres impairs. D'abord, l'initialisation : pour "
    "le premier nombre impair, un égale bien un au carré. Le départ est validé.",
    10: "Ensuite, l'hérédité. On suppose que la formule est vraie à un rang n quelconque : la somme des n premiers "
    "impairs vaut donc n au carré — autrement dit, elle forme un carré de côté n. C'est ce qu'on appelle l'hypothèse "
    "de récurrence.",
    11: "Maintenant, on passe au rang d'après, n plus un, en ajoutant le nombre impair suivant, qui vaut deux n plus "
    "un. Grâce à notre hypothèse, tout le début de la somme vaut déjà n au carré : on le remplace directement. Il "
    "reste donc n au carré, plus deux n, plus un.",
    12: "Et regarde : en dessin, un carré de côté n, deux bandes de taille n et un petit coin, ça forme exactement le "
    "carré d'après. Et en calcul, c'est l'identité remarquable : n plus un, le tout au carré. On vient donc de "
    "prouver le lien : si la formule est vraie au rang n, elle est forcément vraie au rang n plus un.",
    13: "Maintenant, on relie tout : c'est vrai pour un, donc c'est vrai pour deux, donc pour trois, et la réaction "
    "en chaîne prouve la formule jusqu'à l'infini.",
    14: "Sans l'initialisation, rien ne démarre. Sans l'hérédité, la chaîne s'arrête net. Mais ensemble, deux "
    "vérifications finies suffisent à prouver une infinité de cas.",
}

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
    SHOW_SAFE_ZONE = True

    def construct(self) -> None:
        self.add_ambience()
        for acte in os.getenv("ACTES", "12345"):
            for beat in ACTES[acte]:
                getattr(self, beat)()

    # ========================= ACTE 1 : le mystère concret =========================

    def beat_01_hook(self) -> None:
        floor = STAGE_Y - 1.9
        domino = Domino(SAFE_X - 0.75, floor, 1.6, 3.7, CYAN, pips=(1, 3))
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
        halo = always_redraw(lambda: glow(domino.front, AMBER, strength.get_value()))

        self.add(ground(floor), domino)
        with self.say(VOIX[1]):
            self.sfx("whoosh_soft")
            self.play(
                Tilt((domino, 0.3, None), rate_func=EASE_OUT),
                FadeIn(title, shift=0.25 * DOWN, rate_func=EASE_OUT),
                run_time=1.0,
            )
            # Le ralenti : le domino continue de pencher, de moins en moins vite.
            domino.add_updater(lambda m, dt: m.pose(m.angle + (0.52 - m.angle) * 0.3 * dt))
            self.play(LaggedStart(*(FadeIn(e) for e in echoes), lag_ratio=0.3), run_time=0.8)
            self.until("cette image", lead=0.1)
            self.add(halo)
            self.play(strength.animate.set_value(1), run_time=self.rt_to("débloquer", 0.8))
            self.play(strength.animate(rate_func=there_and_back).set_value(0.4), run_time=0.8)
        domino.clear_updaters()
        halo.clear_updaters()

    def beat_02_impairs(self) -> None:
        badge = Badge("Les nombres impairs", AMBER).move_to(TITLE_POS)
        odds = line(
            ("1", AMBER), (r",\;3", AMBER), (r",\;5", AMBER), (r",\;7", AMBER), (r",\;\dots", AMBER), font_size=60
        )
        with self.say(VOIX[2]):
            self.play(*self.exits(shift=0.4 * LEFT), FadeIn(badge, scale=0.8, rate_func=LATE), run_time=0.6)
            self.play(LaggedStart(*(FadeIn(part, scale=0.4) for part in odds), lag_ratio=0.3), run_time=1.1)

            if self.time_to("Un, c'est") > 1.0:
                self.play(LaggedStart(*(pulse(part, 1.35) for part in odds), lag_ratio=0.25), run_time=0.8)
            self.until("Un, c'est", lead=0.15)
            self.eq = line(("1", AMBER), ("{}=1^2", CYAN), font_size=60)
            self.tiles = {(0, 0): tile(0, 0, 1, AMBER, 1.08)}
            self.sfx("pop")
            self.play(
                GrowFromCenter(self.tiles[0, 0], rate_func=rate_functions.ease_out_back),
                TransformMatchingTex(odds, self.eq),
                run_time=0.6,
            )
            self.sides = VGroup()
            self._add_odd(2, "Un plus trois", "ça fait quatre", "deux au carré")
            self._add_odd(3, "Un plus trois plus cinq", "ça fait neuf", "trois au carré")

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
            FadeOut(self.sides),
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

        self.until(total, lead=0.1)
        self.eq = line(*terms, equal, font_size=56)
        self.play(TransformMatchingTex(eq, self.eq), run_time=0.4)

        self.until(square, lead=0.1)
        eq, self.eq = self.eq, line(*((t, CYAN) for t, _ in terms), equal, (f"{{}}={k}^2", CYAN), font_size=56)
        grid = VGroup(*self.tiles.values())
        self.sides = VGroup(
            MathTex(str(k), font_size=48, color=CYAN).move_to((SAFE_X - span / 2 - 0.3, STAGE_Y, 0)),
            MathTex(str(k), font_size=48, color=CYAN).move_to((SAFE_X, STAGE_Y - span / 2 - 0.35, 0)),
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
            self.play(FadeOut(self.sides), TransformMatchingTex(self.eq, pattern), run_time=0.5)
            for k in range(4, 9):
                self._grow(k, run_time=min(max(self.time_to("Mais comment") / (9 - k) * 0.8, 0.4), 0.7))

            self.until("Mais comment", lead=0.1)
            grid = VGroup(*self.tiles.values())
            question = Badge("Vrai pour toujours ?", AMBER).move_to(TITLE_POS)
            old = [m for m in self.mobjects if isinstance(m, Badge)]
            self.play(
                FadeOut(*old, shift=0.3 * UP),
                FadeIn(question, shift=0.3 * UP),
                grid.animate.set_fill(CYAN),
                run_time=0.5,
            )
            self.until("vrai pour toujours", lead=0.1)
            self.play(pulse(question, 1.06), pulse(pattern[-1], 1.35), run_time=0.7)

            # Le compteur : des milliards de cas vérifiés ne prouvent toujours rien.
            self.until("Même si", lead=0.15)
            power, size = ValueTracker(log10(4)), ValueTracker(0.5)
            counter = always_redraw(
                lambda: self._counter(round(10 ** power.get_value()), TEXT, check_mark(size=size.get_value()))
            )
            caption = label("cas vérifiés", color=MUTED, font_size=30).move_to((SAFE_X, 1.55, 0))
            self.sfx("tick")
            self.play(FadeOut(pattern), FadeIn(counter, caption), run_time=0.4)
            for target, stop in ((2, 0.33), (6, 0.5), (10, 1.0)):  # 100, un million, dix milliards
                run_time = self.rt_to("une seule exception", stop * 0.75, high=0.9)
                for i in range(target):
                    self.sfx("tick", time_offset=run_time * (i / target) ** 0.7, gain=-17)
                self.play(
                    power.animate(rate_func=EASE_OUT).set_value(target),
                    size.animate(rate_func=there_and_back).set_value(0.75),
                    run_time=run_time,
                )
                self.wait(0.1)

            self.until("une seule exception", lead=0.1)
            counter.clear_updaters()
            self.play(
                Transform(counter, self._counter(10_000_000_001, CORAL, cross_mark(size=0.5))),
                ReplacementTransform(caption, label("une exception !", CORAL, 30, "BOLD").move_to(caption)),
                grid.animate(rate_func=rate_functions.wiggle).shift(0.08 * RIGHT),
                run_time=0.5,
            )
            for _ in range(2):
                self.play(counter.animate(rate_func=there_and_back).set_opacity(0.2), run_time=0.4)
            self.until("suffirait", lead=0.05)
            self._crack(grid)

    def _grow(self, k: int, run_time: float) -> None:
        span = 3.24
        new = {
            ij: tile(*ij, k, AMBER, span) for ij in [(k - 1, j) for j in range(k)] + [(i, k - 1) for i in range(k - 1)]
        }
        self.sfx("tick", gain=-18)
        self.play(
            *(Transform(t, tile(i, j, k, CYAN, span)) for (i, j), t in self.tiles.items()),
            FadeIn(VGroup(*new.values()), shift=0.35 * (DOWN + LEFT)),
            run_time=run_time,
            rate_func=EASE_OUT,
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

    def _new_row(self) -> DominoRow:
        return DominoRow(5, first_x=-2.65, floor=STAGE_Y - 1.0, pitch=0.95, width=0.5, height=2.0)

    def _setup_row(self) -> None:
        """File de dominos commune aux actes 2 et 3, recréée si l'acte 3 est rendu seul."""
        self.row = DominoRow(5, first_x=-2.65, floor=STAGE_Y - 1.25, pitch=0.95, width=0.5, height=2.4)
        self.floor_line = ground(self.row.floor)
        self.loop = infinity(0.72, TEXT, stroke=9).move_to((2.22, STAGE_Y, 0)).set_z_index(2)

    def _recolor(self, colors: dict[int, str], default: str) -> Tilt:
        """Redresse toute la file et la colore."""
        return Tilt(*((d, 0, colors.get(i, default)) for i, d in enumerate(self.row)))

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
            self.play(*self.exits(*self.broken, shift=0.3 * UP), Create(endless, rate_func=LATE), run_time=1.2)

            self.until("une idée toute simple", lead=0.2)
            title = Badge("L'idée des dominos", CYAN).move_to(TITLE_POS)
            tiles = sorted((t for part in self.broken for t in part), key=lambda t: t.get_x())
            chunks = [VGroup(*tiles[i * len(tiles) // 5 : (i + 1) * len(tiles) // 5]) for i in range(5)]
            self.sfx("swish")
            self.play(
                FadeIn(title, scale=0.8),
                FadeIn(self.floor_line),
                LaggedStart(*(ReplacementTransform(c, d) for c, d in zip(chunks, row, strict=True)), lag_ratio=0.12),
                run_time=1.1,
            )
            self.until("Imagine une file", lead=0.1)
            self.play(
                ReplacementTransform(endless, self.loop),
                LaggedStart(*(Tilt((d, 0.1, None), rate_func=there_and_back) for d in row), lag_ratio=0.2),
                run_time=1.1,
            )
            for domino, words in zip(row, ("un, deux", "deux, trois", "trois, quatre", "quatre"), strict=False):
                self.until(words, lead=0.15)
                self.play(domino.face.animate.set_opacity(1), run_time=0.4)
            self.play(row[4].face.animate.set_opacity(1), run_time=0.4)

            self.until("Chaque domino", lead=0.1)
            self.play(LaggedStart(*(pulse(d.face, 1.6) for d in row), lag_ratio=0.25), run_time=1.2)

            self.until("Quand il tombe", lead=0.1)
            self.sfx("clack", time_offset=0.45)
            others = [(d, 0, MUTED) for d in row if d is not row[2]]
            self.play(Tilt((row[2], row.touch, EMERALD), *others), run_time=0.6, rate_func=rate_functions.ease_in_quad)
            true = Badge("✓ Vrai", EMERALD, font_size=36).move_to((row[2].pivot[0] + 0.1, row.floor + row.h + 0.75, 0))
            self.until("ta formule marche", lead=0.2)
            self.play(FadeIn(true, shift=0.3 * UP, scale=0.7), run_time=0.4, rate_func=rate_functions.ease_out_back)
            self.play(pulse(true, 1.1), run_time=0.7)

    def _pair_frame(self, i: int) -> RoundedRectangle:
        a, b = self.row[i], self.row[i + 1]
        x = (a.pivot[0] + b.pivot[0]) / 2 - self.row.w / 2 + 0.07
        return (
            RoundedRectangle(
                width=1.95, height=self.row.h + 0.75, corner_radius=0.25, stroke_color=TEXT, stroke_width=4
            )
            .move_to((x, self.row.floor + self.row.h / 2 + 0.1, 0))
            .set_z_index(-1)
        )

    def _knock(self, i: int) -> None:
        """Le domino i tombe sur i + 1, qui bascule à son tour."""
        row = self.row
        self.sfx("clack", time_offset=0.38)
        self.play(Tilt((row[i], row.touch, EMERALD)), run_time=0.4, rate_func=rate_functions.ease_in_quad)
        self.sfx("clack", time_offset=0.38, gain=-16)
        self.play(
            Tilt((row[i], row.lean_limit(row.touch), None), (row[i + 1], row.touch, EMERALD)),
            run_time=0.4,
            rate_func=rate_functions.ease_in_quad,
        )

    def beat_05_deux_regles(self) -> None:
        row = self.row
        with self.say(VOIX[5]):
            self.play(*self.exits(row, self.floor_line, self.loop), self._recolor({}, CYAN), run_time=0.5)
            self.play(
                LaggedStart(*(Tilt((d, 0.1, None), rate_func=there_and_back) for d in row), lag_ratio=0.2), run_time=1.0
            )
            self.until("de deux règles", lead=0.4)
            two = Badge("2 règles", TEXT).move_to(TITLE_POS)
            self.play(FadeIn(two, scale=0.7), run_time=0.4, rate_func=EASE_OUT)

            # Règle 1
            self.until("Un :", lead=0.2)
            first = Badge("1. Pousser le premier", AMBER).move_to(TITLE_POS)
            halo = always_redraw(lambda: glow(row[0].front, AMBER))
            self.sfx("pop")
            self.play(ReplacementTransform(two, first), self._recolor({0: AMBER}, CYAN), FadeIn(halo), run_time=0.5)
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
            self.until("pousser", lead=0.15)
            self.play(GrowArrow(arrow), run_time=0.4, rate_func=EASE_OUT)
            self.sfx("clack", time_offset=0.55)
            self.play(
                arrow.animate.shift(0.38 * RIGHT),
                Tilt((row[0], row.touch, None)),
                run_time=0.6,
                rate_func=rate_functions.ease_in_quad,
            )

            # Règle 2
            self.until("Deux :", lead=0.2)
            second = Badge("2. Chacun entraîne le suivant", CYAN).move_to(TITLE_POS)
            halo.clear_updaters()
            self.sfx("pop")
            self.play(ReplacementTransform(first, second), FadeOut(arrow, halo), self._recolor({}, CYAN), run_time=0.5)
            self.until("si n'importe quel", lead=0.15)
            frame = self._pair_frame(1)
            self.play(Create(frame), run_time=0.4)
            self.play(Transform(frame, self._pair_frame(3)), run_time=0.45, rate_func=EASE_OUT)
            self.play(
                Transform(frame, self._pair_frame(2)),
                self._recolor({2: CYAN, 3: CYAN}, MUTED),
                run_time=0.45,
                rate_func=EASE_OUT,
            )
            self.until("il fait forcément", lead=0.1)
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
            self.play(*self.exits(row, self.floor_line, self.loop), self._recolor({}, CYAN), run_time=0.5)
            ask = Badge("Et en maths ?", TEXT, 36).move_to(TITLE_POS)
            self.play(FadeIn(ask, scale=0.7), run_time=0.4, rate_func=EASE_OUT)
            self.until("le raisonnement", lead=0.1)
            self.play(
                LaggedStart(*(Tilt((d, 0.1, None), rate_func=there_and_back) for d in row), lag_ratio=0.2),
                run_time=self.rt_to("traduit exactement", 0.55),
            )
            self.until("traduit exactement", lead=0.6)
            self.play(FadeOut(ask, shift=0.3 * UP), run_time=0.4)
            rule1 = Badge("1. Pousser le premier", AMBER).move_to((SAFE_X, 4.45, 0))
            rule2 = Badge("2. Chacun entraîne le suivant", CYAN).move_to((SAFE_X, 3.5, 0))
            self.play(LaggedStart(*(FadeIn(r, shift=0.3 * DOWN) for r in (rule1, rule2)), lag_ratio=0.4), run_time=1.0)

            self.until("Pousser le premier", lead=0.1)
            self.play(pulse(rule1, 1.05), rule2.animate.set_opacity(0.3), self._recolor({0: AMBER}, CYAN), run_time=0.6)
            self.until("c'est l'initialisation", lead=0.35)
            words = VGroup(label("1. Initialisation", AMBER, 40, "BOLD"), label("Vérifier au 1er rang", TEXT, 32))
            box = card(words.arrange(DOWN, buff=0.22), border=AMBER, padding=0.32).move_to((SAFE_X, 4.05, 0))
            self.sfx("pop")
            self.play(ReplacementTransform(rule1, box), FadeOut(rule2), run_time=0.6)

            x = row[0].pivot[0] - row.w / 2
            seal = VGroup(
                Circle(radius=0.3, fill_color=SURFACE, fill_opacity=1, stroke_color=EMERALD, stroke_width=5),
                check_mark(size=0.32),
            ).move_to((x, row.floor + row.h + 0.6, 0))
            link = Line((x, box.get_bottom()[1], 0), seal.get_top(), stroke_color=AMBER, stroke_width=3)
            halo = glow(row[0].front, AMBER)
            self.until("tu vérifies", lead=0.1)
            self.play(Create(link), FadeIn(halo), run_time=0.6)
            self.until("au tout premier", lead=0.2)
            self.play(
                self._recolor({0: EMERALD}, CYAN),
                halo.animate.set_stroke(EMERALD),
                link.animate.set_stroke(EMERALD),
                FadeIn(seal, scale=0.3, rate_func=rate_functions.ease_out_back),
                run_time=0.5,
            )
            self.play(pulse(seal, 1.2), run_time=0.6)

    def beat_07_heredite(self) -> None:
        row = self.row
        with self.say(VOIX[7]):
            frame = self._pair_frame(2)
            self.play(
                *self.exits(row, self.floor_line, self.loop),
                self._recolor({2: CYAN, 3: CYAN}, MUTED),
                Create(frame),
                run_time=0.5,
            )
            self.until("fait tomber le suivant", lead=0.1)
            self._knock(2)

            self.until("l'hérédité", lead=0.35)
            name = label("2. Hérédité", TEXT, 40, "BOLD").set_color_by_gradient(CYAN, EMERALD)
            box = card(name, border=CYAN, padding=0.36).move_to((SAFE_X, 4.3, 0))
            self.sfx("whoosh_soft")
            self.play(FadeIn(box, shift=0.3 * DOWN), run_time=0.5, rate_func=EASE_OUT)

            # Zoom sur deux dominos voisins : n'importe lesquels.
            self.until("une chose très", lead=0.1)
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
            self.left = left = Domino(-1.95, floor, 1.2, 2.7, CYAN, MathTex("n", font_size=60))
            self.right = right = Domino(1.05, floor, 1.2, 2.7, MUTED, MathTex("n+1", font_size=52))
            left.face.set_opacity(0)
            right.face.set_opacity(0)
            self.play(
                ReplacementTransform(frame, panel),
                ReplacementTransform(row[2], left),
                ReplacementTransform(row[3], right),
                FadeOut(row[0], row[1], row[4], self.floor_line, self.loop),
                run_time=0.8,
            )
            top, below = 1.3, floor - 0.42
            self.until("si ta formule", lead=0.15)
            self.si = Badge("SI vrai", CYAN, 28).move_to((-1.95, top, 0))
            self.play(FadeIn(self.si, scale=0.6), run_time=0.4, rate_func=EASE_OUT)
            self.until("qu'on note", lead=0.25)
            name_left = with_math("Rang", "n", CYAN).move_to((-1.95, below, 0))
            self.play(left.face.animate.set_opacity(1), FadeIn(name_left, shift=0.2 * UP), run_time=0.4)

            self.until("alors elle est", lead=0.1)
            self.implies = MathTex(r"\Rightarrow", font_size=60, color=AMBER).scale_to_fit_width(1.05)
            self.implies.move_to((-0.33, STAGE_Y - 0.15, 0))
            self.play(FadeIn(self.implies, shift=0.5 * RIGHT), run_time=0.4, rate_func=EASE_OUT)
            self.alors = Badge("ALORS vrai", EMERALD, 28).move_to((1.05, top, 0))
            self.play(Tilt((right, 0, EMERALD)), FadeIn(self.alors, scale=0.6), run_time=0.5)
            self.until("au rang suivant", lead=0.1)
            name_right = with_math("Rang", "n+1", EMERALD).move_to((1.05, below, 0))
            self.play(right.face.animate.set_opacity(1), FadeIn(name_right, shift=0.2 * UP), run_time=0.4)
            self.play(pulse(self.implies, 1.25), run_time=0.7)

    def beat_08_on_triche(self) -> None:
        left, right = self.left, self.right
        slot = (SAFE_X, 2.75, 0)
        with self.say(VOIX[8]):
            self.until("on a l'impression", lead=0.2)
            doubt = Badge("On triche ?", CORAL, 38).move_to(slot)
            halo = glow(left.front.copy(), CORAL)
            self.sfx("pop")
            self.play(FadeIn(doubt, scale=0.6), FadeIn(halo), run_time=0.4, rate_func=rate_functions.ease_out_back)
            self.until("en supposant", lead=0.1)
            self.play(pulse(self.si, 1.15), pulse(doubt, 1.08), run_time=0.8)

            self.until("Pas du tout", lead=0.05)
            strike = Line(
                doubt.get_left() + 0.2 * LEFT, doubt.get_right() + 0.2 * RIGHT, stroke_color=TEXT, stroke_width=8
            )
            self.play(Create(strike), run_time=0.4, rate_func=EASE_OUT)
            self.play(VGroup(doubt, strike).animate.set_opacity(0.35), halo.animate.set_stroke(CYAN), run_time=0.4)
            self.until("Tu n'affirmes pas", lead=0.05)
            self.play(pulse(self.si, 1.2), run_time=0.8)

            # Le halo quitte le domino pour le lien : c'est lui qu'on prouve.
            self.until("Tu testes juste", lead=0.1)
            around = RoundedRectangle(width=1.35, height=0.95, corner_radius=0.3).move_to(self.implies)
            proof = Badge("On prouve le lien", AMBER, 36).move_to(slot)
            self.sfx("pop", time_offset=0.5)
            self.play(
                Transform(halo, glow(around, AMBER)),
                FadeOut(doubt, strike, shift=0.3 * UP),
                FadeIn(proof, shift=0.3 * UP),
                run_time=0.9,
            )
            self.until("si celle-là", lead=0.05)
            self.play(Tilt((left, 0.13, None), rate_func=there_and_back), pulse(self.si, 1.15), run_time=0.7)
            self.until("est-ce que la prochaine", lead=0.05)
            self.play(pulse(VGroup(halo, self.implies), 1.15), run_time=0.5)
            self.play(Tilt((right, 0.13, None), rate_func=there_and_back), pulse(self.alors, 1.1), run_time=0.7)

    # ========================= ACTE 4 : application sur l'exemple =========================

    def beat_09_init_exemple(self) -> None:
        with self.say(VOIX[9]):
            badge = Badge("Notre exemple", CYAN).move_to(TITLE_POS)
            self.play(*self.exits(), FadeIn(badge, scale=0.8, rate_func=LATE), run_time=0.6)
            grid = VGroup(*(tile(i, j, 3, CYAN, 3.24) for i in range(3) for j in range(3)))
            recall = line(("1", CYAN), ("{}+3", CYAN), ("{}+5", CYAN), ("{}=3^2", CYAN), font_size=56)

            self.play(
                LaggedStart(*(GrowFromCenter(t) for t in grid), lag_ratio=0.08),
                FadeIn(recall, shift=0.2 * UP),
                run_time=0.9,
            )

            self.until("D'abord", lead=0.1)
            head = card(with_math("Initialisation", "(n=1)", AMBER, 34), border=AMBER, padding=0.36)
            head.move_to((SAFE_X, 4.3, 0))
            self.unit = unit = tile(0, 0, 1, AMBER, 1.5)
            self.play(
                ReplacementTransform(badge, head),
                FadeOut(recall),
                FadeOut(*grid[1:]),
                ReplacementTransform(grid[0], unit),
                run_time=0.6,
            )
            self.until("pour le premier", lead=0.1)
            eq = line(("1", AMBER), ("{}=1^2", CYAN), font_size=60)
            self.sfx("pop")
            self.play(ReplacementTransform(unit.copy(), eq[0]), pulse(unit, 1.12), run_time=0.6)
            self.until("un égale", lead=0.1)
            self.play(FadeIn(eq[1], shift=0.3 * LEFT), run_time=0.4, rate_func=EASE_OUT)

            self.until("Le départ", lead=0.1)
            check = check_mark(size=0.55).next_to(eq, RIGHT, buff=0.35)
            halo = glow(unit, EMERALD)
            self.sfx("chime_warm", gain=-15)
            self.play(
                eq.animate.set_color(EMERALD),
                FadeIn(check, scale=1.8),
                FadeIn(halo),
                run_time=0.5,
            )

    # Figure des beats 10 à 12 : carré de côté n, bandes et coin d'épaisseur 1.
    SIDE, UNIT, GAP = 2.4, 0.6, 0.2
    CORNER = np.array([-1.71, -2.22, 0.0])  # coin inférieur gauche du carré, beats 11 et 12
    SUM = r"1 + 3 + \dots + (2n{-}1)"

    def _block(self, x: float, y: float, w: float, h: float, color: str, tex: str, font_size: float = 48) -> VGroup:
        """Rectangle de la figure, placé par son coin inférieur gauche et étiqueté en son centre."""
        shape = RoundedRectangle(
            width=w - 0.05, height=h - 0.05, corner_radius=0.09, stroke_width=0, fill_color=color, fill_opacity=1
        ).move_to(self.CORNER + [x + w / 2, y + h / 2, 0])
        return VGroup(shape, bold(MathTex(tex, font_size=font_size, color=BG)).move_to(shape).set_z_index(1))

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
            self.play(*self.exits(self.unit), FadeIn(name, scale=0.8, rate_func=LATE), run_time=0.6)

            tag = label("Hypothèse :", CYAN, 32, "BOLD")
            self.claim = claim = bold(MathTex(self.SUM, "{}= n^2", font_size=44, color=CYAN))
            self.banner = card(VGroup(tag, claim).arrange(DOWN, buff=0.2), border=CYAN, padding=0.26)
            self.banner.move_to((SAFE_X, 4.17, 0))
            box = self.banner[0]
            self.until("On suppose", lead=0.1)
            self.sfx("whoosh_soft")
            self.play(ReplacementTransform(name, VGroup(box, tag)), self.unit.animate.set_fill(CYAN), run_time=0.6)
            self.until("est vraie à un rang", lead=0.1)
            supposed = with_math("Vrai au rang", "n", CYAN, 40).move_to(EQUATION_POS)
            self.play(FadeIn(supposed, shift=0.2 * UP), run_time=0.5, rate_func=EASE_OUT)
            self.play(pulse(supposed, 1.08), run_time=0.7)

            # Les équerres de l'Acte 1 s'empilent : 1, puis 3, puis 5…
            count, side = 6, self.SIDE
            layers = [
                VGroup(*(tile(i, j, count, CYAN, side) for i in range(k + 1) for j in range(k + 1) if max(i, j) == k))
                for k in range(count)
            ]
            self.until("la somme des", lead=0.15)
            self.play(
                ReplacementTransform(supposed, claim[0]),
                ReplacementTransform(self.unit, layers[0]),
                LaggedStart(*(FadeIn(m, shift=0.25 * (DOWN + LEFT)) for m in layers[1:]), lag_ratio=0.35),
                run_time=self.rt_to("vaut donc", 0.9),
            )
            self.until("vaut donc", lead=0.05)
            self.play(FadeIn(claim[1], shift=0.2 * LEFT), run_time=0.4)

            self.until("elle forme un carré", lead=0.2)
            self.square = self._block(0, 0, self.SIDE, self.SIDE, CYAN, "n^2", 60)
            shift = np.array([SAFE_X, STAGE_Y, 0]) - self.square[0].get_center()
            self.square.shift(shift)
            self.play(
                FadeIn(self.square[0]),
                FadeOut(*layers),
                ReplacementTransform(claim[1].copy(), self.square[1]),
                run_time=0.7,
                rate_func=EASE_OUT,
            )
            self.until("de côté n", lead=0.15)
            self.cotes = self._sides(self.square[0], "n", CYAN)
            self.play(FadeIn(self.cotes, scale=1.1), run_time=0.4)
            self.until("l'hypothèse de", lead=0.2)
            halo = glow(box, CYAN)
            self.play(FadeIn(halo), pulse(tag, 1.12), run_time=0.7)
            self.play(FadeOut(halo), run_time=0.6)

    def beat_11_substitution(self) -> None:
        s, u, gap = self.SIDE, self.UNIT, self.GAP
        with self.say(VOIX[11]):
            goal = VGroup(label("Cible :", MUTED, 28), bold(MathTex("(n+1)^2", font_size=44, color=MUTED)))
            goal.arrange(RIGHT, buff=0.18).move_to((0, 2.98, 0)).align_to((SAFE_RIGHT - 0.2, 0, 0), RIGHT)
            self.goal = goal
            home = self.CORNER + [s / 2, s / 2, 0] - self.square[0].get_center()
            full = line((self.SUM, CYAN), ("{}+ (2n{+}1)", AMBER), font_size=44)
            self.play(VGroup(self.square, self.cotes).animate.shift(home), run_time=0.5)
            self.until("n plus un, en", lead=0.3)
            self.play(FadeIn(goal, shift=0.2 * LEFT), run_time=0.4)
            self.play(ReplacementTransform(self.claim[0].copy(), full[0]), run_time=0.6)

            self.until("en ajoutant", lead=0.1)
            self.right = self._block(s, 0, u, s, AMBER, "n").shift((gap, 0, 0))
            self.top = self._block(0, s, s, u, AMBER, "n").shift((0, gap, 0))
            self.coin = self._block(s, s, u, u, AMBER, "1").shift((gap, gap, 0))
            self.sfx("swish")
            self.play(
                FadeIn(full[1], shift=0.3 * LEFT),
                FadeIn(self.right, shift=0.7 * LEFT),
                FadeIn(self.top, shift=0.5 * DOWN),
                FadeIn(self.coin, shift=0.5 * (DOWN + LEFT)),
                FadeOut(self.cotes[2:]),  # libère la place du décompte n + n + 1
                run_time=0.8,
                rate_func=EASE_OUT,
            )
            self.until("qui vaut", lead=0.15)
            self.tally = bold(MathTex("n", "{}+n", "{}+1", "{}=2n+1", font_size=48, color=AMBER))
            self.tally.move_to((SAFE_X, -2.74, 0))
            pieces = (self.right, self.top, self.coin)
            self.play(
                LaggedStart(
                    *(
                        AnimationGroup(pulse(piece, 1.08), FadeIn(part, shift=0.15 * UP))
                        for piece, part in zip(pieces, self.tally, strict=False)
                    ),
                    FadeIn(self.tally[3], shift=0.15 * UP),
                    lag_ratio=0.35,
                ),
                run_time=1.2,
            )

            # La substitution : l'hypothèse remplace tout le début de la somme par n².
            self.until("Grâce à notre", lead=0.1)
            brace = Brace(full[0], DOWN, buff=0.08, color=CYAN, sharpness=1.2)
            down = DashedLine(
                (full[0].get_x(), self.banner.get_bottom()[1] - 0.05, 0),
                (full[0].get_x(), full.get_top()[1] + 0.12, 0),
                color=CYAN,
                stroke_width=5,
                dash_length=0.1,
            ).add_tip(tip_length=0.18, tip_width=0.18)
            halo = glow(self.banner[0], CYAN)
            self.play(FadeIn(halo), GrowFromCenter(brace), run_time=0.5)
            self.play(Create(down), FadeOut(halo), run_time=0.5)
            self.until("vaut déjà", lead=0.1)
            value = bold(MathTex("n^2", font_size=46, color=CYAN)).next_to(brace, DOWN, buff=0.06)
            self.play(pulse(self.claim[1], 1.3), FadeIn(value, shift=0.2 * DOWN), run_time=0.6)
            self.until("on le remplace", lead=0.05)
            swapped = line(("n^2", CYAN), ("{}+ (2n{+}1)", AMBER), font_size=56)
            self.sfx("pop", time_offset=0.55, gain=-7)
            self.play(
                TransformMatchingTex(full, swapped, transform_mismatches=True),
                FadeOut(brace, scale=0.3),
                FadeOut(value, target_position=swapped[0]),
                FadeOut(down),
                run_time=0.7,
            )
            self.until("Il reste donc", lead=0.05)
            self.eq = line(("n^2", CYAN), ("{}+2n", AMBER), ("{}+1", AMBER), font_size=60)
            self.play(TransformMatchingTex(swapped, self.eq, transform_mismatches=True), run_time=0.5)
            for part, words in zip(self.eq, ("n au carré, plus deux", "plus deux", "plus un"), strict=True):
                self.until(words, lead=0.05)
                self.play(pulse(part, 1.25), run_time=0.4)

    def beat_12_declic(self) -> None:
        s, u, gap = self.SIDE, self.UNIT, self.GAP
        with self.say(VOIX[12]):
            steps = (
                ("un carré de côté", (self.square,)),
                ("deux bandes", (self.right, self.top)),
                ("un petit coin", (self.coin,)),
            )
            for (words, shapes), part in zip(steps, self.eq, strict=True):
                self.until(words, lead=0.1)
                self.sfx("tick", gain=-10)
                self.play(*(pulse(m, 1.07) for m in shapes), pulse(part, 1.35), run_time=0.7)

            # Le déclic : tout s'emboîte.
            self.until("ça forme", lead=0.05)
            self.play(
                self.right.animate.shift((-gap, 0, 0)),
                self.top.animate.shift((0, -gap, 0)),
                self.coin.animate.shift((-gap, -gap, 0)),
                FadeOut(self.cotes[:2], self.tally),
                run_time=0.4,
                rate_func=rate_functions.ease_in_quad,
            )
            whole = self._block(0, 0, s + u, s + u, EMERALD, "(n+1)^2", 60)
            pieces = VGroup(self.square, self.right, self.top, self.coin)
            sides = self._sides(whole[0], "n{+}1", EMERALD)
            halo = glow(whole[0], EMERALD)
            self.sfx("chime_warm", gain=-9)
            self.play(FadeIn(whole, scale=1.06), FadeOut(pieces), FadeIn(halo), FadeIn(sides), run_time=0.5)
            self.wait(0.25)

            self.until("Et en calcul", lead=0.05)
            identity = line(("n^2", CYAN), ("{}+2n", AMBER), ("{}+1", AMBER), ("{}=(n+1)^2", EMERALD), font_size=54)
            self.play(TransformMatchingTex(self.eq, identity), FadeOut(halo), run_time=0.6)
            self.until("n plus un, le tout", lead=0.05)
            result = line(("(n+1)^2", EMERALD), font_size=60)
            check = check_mark(size=0.55).next_to(result, RIGHT, buff=0.35)
            self.play(TransformMatchingTex(identity, result, transform_mismatches=True), run_time=0.7)
            self.play(FadeIn(check, scale=1.8), self.goal.animate.set_color(EMERALD), run_time=0.4)

            # Le bandeau devient la conclusion : le lien n ⇒ n + 1 est prouvé.
            self.until("On vient donc", lead=0.1)
            here, there = with_math("Rang", "n", CYAN), with_math("Rang", "n+1", EMERALD)
            implies = MathTex(r"\Rightarrow", font_size=60, color=AMBER)
            link = card(VGroup(here, implies, there).arrange(RIGHT, buff=0.3), border=EMERALD, padding=0.36)
            link.move_to((SAFE_X, 4.2, 0))
            proved = label("Le lien est prouvé", EMERALD, 38, "BOLD").move_to(link)
            self.play(
                ReplacementTransform(self.banner[0], link[0]),
                FadeOut(self.banner[1], self.goal, rate_func=EARLY),
                FadeIn(proved, scale=0.8, rate_func=LATE),
                run_time=0.7,
            )
            self.until("si la formule", lead=0.1)
            self.play(FadeOut(proved, rate_func=EARLY), FadeIn(here, shift=0.2 * RIGHT, rate_func=LATE), run_time=0.6)
            self.until("elle est forcément", lead=0.1)
            self.play(FadeIn(implies, shift=0.3 * RIGHT), run_time=0.4)
            self.play(FadeIn(there, shift=0.3 * RIGHT), run_time=0.4)
            self.play(pulse(VGroup(*link), 1.04), run_time=0.7)

    def beat_13_reaction(self) -> None:
        count, reach = 46, 0.55
        row = DominoRow(count, first_x=-2.75, floor=STAGE_Y - 1.0, pitch=0.8, width=0.42, height=1.7)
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
            self.play(
                *self.exits(),
                FadeIn(title, scale=0.8, rate_func=LATE),
                FadeIn(floor_line, rate_func=LATE),
                FadeIn(row, shift=0.4 * UP, rate_func=LATE),
                run_time=0.8,
            )

            steps = ("1", r"\to 2", r"\to 3", r"\to 4", r"\to \cdots", r"\to \infty")

            # Les trois premières chutes suivent la voix, puis la cascade s'emballe.
            onsets += [self.time_to(w) for w in ("vrai pour un", "vrai pour deux", "pour trois", "et la réaction")]
            interval = 0.42
            while len(onsets) < count:
                onsets.append(onsets[-1] + interval)
                interval = max(interval * 0.86, 0.13)
            end = self.time_to("jusqu'à l'infini") + 1.0
            for i, t in enumerate(onsets[1:]):
                if t < end:
                    self.sfx("clack", time_offset=t, gain=-13 if i < 4 else -19)
            row.add_updater(advance)

            cues = (
                "vrai pour un",
                "vrai pour deux",
                "pour trois",
                "et la réaction",
                "prouve la formule",
                "jusqu'à l'infini",
            )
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
                *self.exits(),
                FadeIn(shut, shut_title, no_start, rate_func=LATE),
                FadeIn(lock, shift=0.4 * DOWN, rate_func=LATE),
                run_time=0.7,
            )
            self.until("rien ne démarre", lead=0.15)
            self.sfx("lock_click")
            self.play(
                lock.animate(rate_func=rate_functions.wiggle).shift(0.1 * RIGHT),
                Tilt(*((d, 0, MUTED) for d in no_start)),
                run_time=0.6,
            )

            self.until("Sans l'hérédité", lead=0.35)
            self.play(FadeIn(cut, cut_title, no_link, beyond), run_time=0.4)
            clock = ValueTracker(0)
            onsets = [0.0, 0.3, 0.52]

            def topple(row: DominoRow) -> None:
                row.chain(onsets, clock.get_value(), last_angle=PI / 2)
                for domino in row:
                    domino.paint(fall_color(row, domino, CYAN))

            no_link.add_updater(topple)
            for t in onsets[1:]:
                self.sfx("clack", time_offset=t)
            self.sfx("thud", time_offset=1.08)
            self.play(clock.animate(rate_func=rate_functions.linear).set_value(1.2), run_time=1.2)
            no_link.clear_updaters()
            hole = DashedVMobject(
                RoundedRectangle(width=0.7, height=1.55, corner_radius=0.12, stroke_color=CORAL, stroke_width=5),
                num_dashes=22,
            ).move_to((0.7, -1.55, 0))
            cross = cross_mark(size=0.5).move_to(hole)
            self.until("s'arrête net", lead=0.1)
            self.play(
                Create(hole),
                FadeIn(cross, scale=1.8),
                Tilt(*((d, 0, MUTED) for d in beyond)),
                run_time=0.4,
            )

            # Clôture : les deux vérifications forment l'infini.
            self.until("Mais ensemble", lead=0.1)
            init = Badge("Initialisation", AMBER, 40).move_to((SAFE_X, 2.6, 0))
            here = Badge("Hérédité", CYAN, 40).move_to((SAFE_X, 1.4, 0))
            self.play(
                *self.exits(scale=0.9),
                FadeIn(init, shift=0.8 * RIGHT, rate_func=LATE),
                FadeIn(here, shift=0.8 * LEFT, rate_func=LATE),
                run_time=0.8,
            )
            self.until("suffisent", lead=0.3)
            center = (SAFE_X, 0.9, 0)
            halves = [infinity(4.4, color, 26, lobe) for color, lobe in ((AMBER, "left"), (CYAN, "right"))]
            VGroup(*halves).move_to(center)
            self.play(
                FadeOut(init, target_position=center, scale=0.3, rate_func=EARLY),
                FadeOut(here, target_position=center, scale=0.3, rate_func=EARLY),
                *(Create(half, rate_func=LATE) for half in halves),
                run_time=1.1,
            )
            self.until("une infinité", lead=0.25)
            loop = infinity(4.4, EMERALD, 26).move_to(center)
            words = VGroup(
                label("2 vérifications,", TEXT, 42, "BOLD"), label("une infinité de cas", EMERALD, 42, "BOLD")
            )
            words.arrange(DOWN, buff=0.25).move_to((SAFE_X, -1.3, 0))
            self.sfx("chime_warm", gain=-7)
            self.play(
                *(h.animate.set_stroke(EMERALD) for h in halves),
                FadeIn(glow(loop, EMERALD)),
                FadeIn(words),
                run_time=0.6,
            )
            self.play(pulse(VGroup(*halves), 1.06), run_time=0.9)
        self.wait(0.4)
