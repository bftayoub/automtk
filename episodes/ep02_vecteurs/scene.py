"""Épisode 2 : c'est quoi vraiment un vecteur ? Le script de référence est dans `script.md`.

Pendant la mise au point, `ACTES=3 manim ...` ne rend que la partie 3 (voir `ACTES`).
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from fleches import (
    ROW_GAP,
    Grow,
    Reach,
    U,
    Vec,
    at,
    bar,
    board,
    bold,
    box_edges,
    column,
    floor,
    legs,
    letter,
    lit,
    number,
    paren,
    pin,
    point,
    project,
    slot,
    wall,
)
from manim import (
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Animation,
    Arc,
    BraceBetweenPoints,
    Circle,
    Create,
    DashedLine,
    FadeIn,
    FadeOut,
    Flash,
    LaggedStart,
    Line,
    MathTex,
    MoveAlongPath,
    ReplacementTransform,
    RoundedRectangle,
    Text,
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
    CORAL,
    CYAN,
    EARLY,
    EASE_OUT,
    EMERALD,
    EQUATION_POS,
    FONT,
    LATE,
    MUTED,
    SAFE_X,
    TEXT,
    TITLE_POS,
    Badge,
    cross_mark,
    fit_safe,
    label,
)

VOIX = {
    1: "Combien de vecteurs vois-tu ? Deux ? Eh non, un seul !",
    2: "Parce qu'un vecteur, ce n'est pas une flèche collée à un endroit. C'est un déplacement.",
    3: "Celui-ci dit : trois cases à droite, une vers le haut. Pars d'ici ou de là, c'est le même déplacement, donc le même vecteur.",
    4: "En maths, trois choses le définissent. Sa direction : l'inclinaison de la flèche. Son sens{sanse} : le côté où elle pointe. Et sa longueur.",
    5: "Mais le vecteur AB{a-bé}, il est bien collé au point A ? Non ! Fais-le partir d'un autre point, M{emme} : il t'emmène à N{ènne}. AB{a-bé} et MN{emme-ènne}, c'est le même vecteur.",
    6: "Sur un plan, deux nombres suffisent pour l'écrire : combien à droite, et combien vers le haut. Ici, trois et un : ce sont ses coordonnées.",
    7: "Et si la flèche va vers la gauche, ou vers le bas ? On met un signe moins.",
    8: "Maintenant, additionnons deux vecteurs. On fait le premier déplacement, puis le deuxième : les flèches se mettent bout à bout, et les coordonnées s'ajoutent.",
    9: "Reprends notre vecteur, et ajoutes-en un deuxième : un à droite, deux vers le haut. Il est dessiné ailleurs ? Aucun problème, on le glisse au bout du premier.",
    10: "On ajoute. À droite : trois plus un, quatre. Vers le haut : un plus deux, trois. C'est pile la flèche du départ à l'arrivée !",
    11: "De A à B, puis de B à C : au final, tu vas de A à C. On écrit AB{a-bé} plus{plusse} BC{bé-cé} égale AC{a-cé} : c'est la relation de Chasles.",
    12: "Et en trois dimensions ? Tout marche pareil, avec un nombre de plus{plusse}, ici la profondeur.",
    13: "On peut même continuer : quatre nombres, cent, mille... La flèche devient impossible à dessiner, mais les calculs restent les mêmes.",
    14: "Alors, combien de vecteurs vois-tu ? Un seul, que tu poses où tu veux.",
}

ACTES = {
    "1": ("beat_01_hook", "beat_02_deplacement", "beat_03_meme_vecteur"),
    "2": ("beat_04_trois_choses", "beat_05_blocage"),
    "3": ("beat_06_coordonnees", "beat_07_signe_moins", "beat_08_additionner"),
    "4": ("beat_09_deuxieme", "beat_10_declic", "beat_11_chasles"),
    "5": ("beat_12_trois_dimensions", "beat_13_mille_nombres", "beat_14_image_finale"),
}

# Les deux places de la flèche dans l'accroche, reprises dans la dernière image : la vidéo boucle.
LOW, HIGH = (0, 0), (3, 3)
MOVE = np.array([3 * U, U, 0])  # le vecteur de l'épisode : trois cases à droite, une vers le haut


# --- Petits composants ---------------------------------------------------------


def line(*parts: tuple[str, str], font_size: float = 56) -> MathTex:
    """Équation active. Chaque morceau (TeX, couleur) est un repère pour `TransformMatchingTex`."""
    tex = MathTex(*(t for t, _ in parts), font_size=font_size)
    for sub, (_, color) in zip(tex, parts, strict=True):
        sub.set_color(color)
    return fit_safe(bold(tex)).move_to(EQUATION_POS)


def arrowed(name: str) -> str:
    return rf"\overrightarrow{{{name}}}"


def pulse(mob: VMobject, scale: float = 1.15, **kwargs) -> Animation:
    return mob.animate(rate_func=there_and_back, **kwargs).scale(scale)


def big(text: str, color: str) -> Text:
    return Text(text, font=FONT, weight="BOLD", font_size=110, color=color).move_to((SAFE_X, 2.5, 0))


class Ep02Vecteurs(ShortScene):
    SHOW_SAFE_ZONE = False

    def construct(self) -> None:
        self.add_ambience()
        self.title = None
        for acte in os.getenv("ACTES", "12345"):
            for beat in ACTES[acte]:
                getattr(self, beat)()

    # --- Outils de l'épisode -----------------------------------------------------
    def _title(self, new: VMobject) -> list[Animation]:
        """Remplace le titre : l'ancien sort, puis le nouveau entre."""
        old, self.title = self.title, new.move_to(TITLE_POS)
        fade_in = FadeIn(new, shift=0.3 * UP, rate_func=LATE)
        return [FadeOut(old, shift=0.3 * UP, rate_func=EARLY), fade_in] if old else [fade_in]

    def _burst(self, mob, color: str, radius: float) -> Flash:
        return Flash(mob, color=color, flash_radius=radius, line_length=0.3, num_lines=14, line_stroke_width=6)

    def _resume(self) -> None:
        """Rend une partie seule : pose le quadrillage et la flèche que la précédente aurait laissés."""
        if not hasattr(self, "u"):
            self.board, self.u = board(), Vec(at(3, 3), at(6, 4))
            self.add(self.board, self.u)

    def _alive(self, words: str, *mobs, scale: float = 1.07) -> None:
        """Fait battre ces objets l'un après l'autre jusqu'à ce que la voix approche de `words`."""
        while (left := self.time_to(words)) > 0.75:
            beats = (pulse(m, scale) for m in mobs)
            self.play(LaggedStart(*beats, lag_ratio=0.35), run_time=min(left - 0.1, 1.2))

    # ========================= ACTE 1 : l'accroche =========================

    def beat_01_hook(self) -> None:
        self.u = Vec(at(*LOW), at(*LOW) + 0.35 * MOVE)
        twin = Vec(at(*HIGH), at(*HIGH) + 0.35 * MOVE)
        self.title = label("C'est quoi, un vecteur ?", font_size=40, weight="BOLD").move_to(TITLE_POS)
        self.add(self.u, twin, self.title)
        with self.say(VOIX[1]):
            self.sfx("whoosh_soft")
            self.play(
                Reach(self.u, at(*LOW), at(*LOW) + MOVE),
                Reach(twin, at(*HIGH), at(*HIGH) + MOVE),
                pulse(self.title, 1.02),
                run_time=0.6,
                rate_func=EASE_OUT,
            )
            self.play(pulse(self.u, 1.12), run_time=0.45)
            self.play(pulse(twin, 1.12), run_time=0.45)
            two = big("2 ?", TEXT)
            self.until("Deux", lead=0.15)
            self.sfx("pop")
            self.play(FadeIn(two, scale=0.4, rate_func=rate_functions.ease_out_back), run_time=0.4)
            self.play(pulse(two, 1.12), pulse(self.u, 1.06), pulse(twin, 1.06), run_time=0.45)
            self.until("Eh non", lead=0.1)
            strike = Line(two.get_corner(DOWN + LEFT) + 0.15 * LEFT, two.get_corner(UP + RIGHT) + 0.15 * RIGHT)
            strike.set_stroke(CORAL, 14)
            self.sfx("thud", gain=-14)
            self.play(Create(strike), two.animate.set_color(MUTED), run_time=0.4, rate_func=EASE_OUT)
            self.until("un seul", lead=0.25)
            one = big("1", EMERALD)
            self.sfx("clack", time_offset=0.4)
            self.play(
                Reach(twin, at(*LOW), at(*LOW) + MOVE),
                FadeOut(two, strike, rate_func=EARLY),
                FadeIn(one, scale=0.5, rate_func=LATE),
                run_time=0.5,
            )
            self.remove(twin)
            self.play(pulse(self.u, 1.15), pulse(one, 1.15), self._burst(self.u, EMERALD, 1.5), run_time=0.6)
        self.one = one

    def beat_02_deplacement(self) -> None:
        nail = pin(at(*LOW))
        with self.say(VOIX[2]):
            self.play(FadeOut(self.one, shift=0.3 * UP), pulse(self.u, 1.08), run_time=0.5)
            self.until("ce n'est pas", lead=0.1)
            self.sfx("thud", time_offset=0.3, gain=-10)
            self.play(FadeIn(nail, shift=1.4 * DOWN, rate_func=rate_functions.ease_in_quad), run_time=0.4)
            # La flèche tire sur la punaise sans pouvoir partir.
            for angle in (16, -13):
                self.play(
                    self.u.animate(rate_func=there_and_back).rotate(angle * DEGREES, about_point=at(*LOW)),
                    run_time=self.rt_to("C'est un déplacement", 0.4, high=0.9),
                )
            self.until("C'est un déplacement", lead=0.35)
            self.sfx("pop")
            self.play(
                FadeOut(nail, shift=1.2 * UP + 0.8 * LEFT, rate_func=EASE_OUT),
                self.u.animate(rate_func=there_and_back).shift(0.12 * DOWN),
                run_time=0.4,
            )
            self.sfx("swish")
            ghosts = VGroup(
                *(self.u.copy().shift(at(0.5 * k, 0.75 * k) - at(0, 0)).set_opacity(0.22) for k in range(4))
            )
            self.play(
                Reach(self.u, at(2, 3), at(2, 3) + MOVE, rate_func=EASE_OUT),
                LaggedStart(*(FadeIn(g) for g in ghosts), lag_ratio=0.25),
                *self._title(Badge("Un déplacement", CYAN, 38)),
                run_time=0.8,
            )
            self.play(FadeOut(ghosts), pulse(self.title, 1.08), run_time=0.5)

    def beat_03_meme_vecteur(self) -> None:
        self.board = board()
        with self.say(VOIX[3]):
            self.play(
                LaggedStart(*(FadeIn(c, scale=0.7) for c in self.board), lag_ratio=0.02),
                Reach(self.u, at(*LOW), at(*LOW) + MOVE),
                run_time=0.7,
            )
            # Les cases se comptent : ce sont les futures coordonnées.
            order = VGroup(label("3 à droite,", CYAN, 34, "BOLD"), label("1 vers le haut", CYAN, 34, "BOLD"))
            order.arrange(RIGHT, buff=0.22, aligned_edge=UP).move_to(EQUATION_POS)
            self.until("trois cases", lead=0.15)
            self.walker = Circle(radius=0.34, stroke_color=TEXT, stroke_width=6).move_to(at(*LOW)).set_z_index(5)
            steps = VGroup(
                *(
                    VGroup(lit(i, j), number(str(k), TEXT, 40).move_to(at(i, j)))
                    for i, j, k in ((1, 0, 1), (2, 0, 2), (3, 0, 3), (3, 1, 1))
                )
            )
            run = self.rt_to("une vers", 0.85)
            for k in range(3):
                self.sfx("tick", time_offset=run * (k + 0.8) / 3)
            self.add(self.walker)
            self.play(
                self.u.animate(rate_func=EASE_OUT).set_opacity(0.18),
                self.walker.animate(rate_func=rate_functions.linear).move_to(at(3, 0)),
                LaggedStart(*(FadeIn(s) for s in steps[:3]), lag_ratio=0.9),
                FadeIn(order[0], shift=0.2 * RIGHT),
                run_time=run,
            )
            self.until("une vers le haut", lead=0.05)
            self.sfx("tick", time_offset=0.3)
            self.play(
                self.walker.animate.move_to(at(3, 1)),
                FadeIn(steps[3], rate_func=LATE),
                FadeIn(order[1], shift=0.2 * UP),
                run_time=0.4,
            )
            self.play(self.u.animate.set_opacity(1), *(FadeOut(s[1]) for s in steps), run_time=0.4)
            self.play(FadeOut(self.walker, steps), pulse(self.u, 1.1), run_time=0.5)

            # D'autres départs, le même déplacement.
            copies = [self.u.copy() for _ in range(3)]
            places = [at(*corner) for corner in ((3, 3), (0, 3), (3, 0))]
            self.until("Pars d'ici", lead=0.15)
            self.sfx("pop", gain=-15)
            self.play(Reach(copies[0], places[0], places[0] + MOVE, rate_func=EASE_OUT), run_time=0.4)
            self.until("ou de là", lead=0.15)
            self.sfx("pop", gain=-15)
            self.sfx("pop", time_offset=0.25, gain=-15)
            self.play(
                LaggedStart(
                    *(Reach(v, p, p + MOVE, rate_func=EASE_OUT) for v, p in zip(copies[1:], places[1:], strict=True)),
                    lag_ratio=0.5,
                ),
                run_time=0.6,
            )
            self.until("le même déplacement", lead=0.1)
            everyone = [self.u, *copies]
            dots = VGroup(*(point(v.start) for v in everyone))
            self.play(
                pulse(order, 1.08),
                *(
                    MoveAlongPath(d, Line(v.start, v.end), rate_func=rate_functions.smooth)
                    for d, v in zip(dots, everyone, strict=True)
                ),
                run_time=self.rt_to("donc le même", 0.9),
            )
            self.until("donc le même", lead=0.1)
            home = at(2, 2)
            self.sfx("clack", time_offset=0.55)
            self.play(
                *(Reach(v, home, home + MOVE) for v in everyone),
                FadeOut(dots, order, rate_func=EARLY),
                *self._title(Badge("Un seul vecteur", EMERALD, 38)),
                run_time=0.7,
            )
            self.remove(*copies)
            self.play(pulse(self.u, 1.15), self._burst(self.u, EMERALD, 1.5), run_time=0.6)

    # ========================= ACTE 3 : la règle générale =========================

    def beat_04_trois_choses(self) -> None:
        self._resume()
        start, end = np.array([-2.75, -0.45, 0]), np.array([1.75, 1.05, 0])
        along = (end - start) / np.linalg.norm(end - start)
        normal = np.array([-along[1], along[0], 0])

        def row(k: int, name: str, meaning: str, color: str) -> VGroup:
            words = VGroup(Badge(name, color, 26), label(meaning, TEXT, 27)).arrange(RIGHT, buff=0.25)
            return words.move_to((0, -1.35 - 0.73 * k, 0)).align_to((-3.3, 0, 0), LEFT)

        rows = [
            row(0, "Direction", "l'inclinaison", CYAN),
            row(1, "Sens", "le côté où elle pointe", AMBER),
            row(2, "Longueur", "la distance", EMERALD),
        ]
        name = line((r"\vec{u}", CYAN), font_size=60).move_to((SAFE_X, 2.4, 0))
        with self.say(VOIX[4]):
            self.sfx("whoosh_soft")
            self.play(
                FadeOut(self.board),
                Reach(self.u, start, end),
                *self._title(Badge("3 choses le définissent", CYAN)),
                run_time=0.7,
            )
            self.play(FadeIn(name, shift=0.2 * DOWN), pulse(self.u, 1.05), run_time=0.5)
            # Trois places vides, une par caractéristique.
            empty = [r[0][0].copy().set_stroke(MUTED).set_fill(opacity=0) for r in rows]
            self.play(LaggedStart(*(FadeIn(e, scale=0.5) for e in empty), lag_ratio=0.35), run_time=0.8)
            self.until("Sa direction", lead=0.15)
            ray = DashedLine(
                start - 0.75 * along, end + 0.85 * along, dash_length=0.16, stroke_color=TEXT, stroke_width=4
            )
            flat = DashedLine(start, start + 1.7 * RIGHT, dash_length=0.12, stroke_color=MUTED, stroke_width=4)
            slope = float(np.arctan2(along[1], along[0]))
            angle = Arc(radius=1.35, start_angle=0, angle=slope, arc_center=start, stroke_color=AMBER, stroke_width=7)
            self.sfx("pop")
            self.play(Create(ray), FadeOut(empty[0]), FadeIn(rows[0], shift=0.3 * RIGHT), run_time=0.6)
            self.until("l'inclinaison", lead=0.1)
            self.play(Create(flat), Create(angle), run_time=0.4)
            whole = VGroup(self.u, ray)
            for k in range(2):
                self.play(
                    whole.animate(rate_func=there_and_back).rotate((9 if k == 0 else -7) * DEGREES, about_point=start),
                    run_time=self.rt_to("Son sens{sanse}", 0.45, high=0.9) if k == 0 else 0.5,
                )

            self.until("Son sens{sanse}", lead=0.15)
            self.sfx("pop")
            self.play(
                FadeOut(flat, angle),
                ray.animate.set_stroke(opacity=0.3),
                FadeOut(empty[1]),
                FadeIn(rows[1], shift=0.3 * RIGHT),
                self.u[1].animate.set_color(AMBER),
                run_time=0.5,
            )
            self.until("le côté", lead=0.05)
            chevrons = VGroup(
                *(self.u[1].copy().scale(0.6).move_to(start + t * (end - start)) for t in (0.2, 0.42, 0.64))
            )
            self.play(
                LaggedStart(*(FadeIn(c, shift=0.4 * along, rate_func=there_and_back) for c in chevrons), lag_ratio=0.3),
                pulse(self.u[1], 1.5),
                self._burst(self.u[1], AMBER, 0.5),
                run_time=0.8,
            )
            self.remove(chevrons)
            self._alive("Et sa longueur", rows[1])
            self.until("Et sa longueur", lead=0.1)
            brace = BraceBetweenPoints(start + 0.12 * normal, end + 0.12 * normal, direction=normal, color=EMERALD)
            self.sfx("pop")
            self.play(
                FadeOut(ray),
                Create(brace),
                self.u[1].animate.set_color(CYAN),
                FadeOut(empty[2]),
                FadeIn(rows[2], shift=0.3 * RIGHT),
                run_time=0.5,
            )
            self.play(LaggedStart(*(pulse(r, 1.05) for r in rows), lag_ratio=0.25), pulse(brace, 1.05), run_time=0.8)

    def beat_05_blocage(self) -> None:
        self._resume()
        a, m = at(*LOW), at(*HIGH)
        dots = {n: point(p) for n, p in (("A", a), ("B", a + MOVE), ("M", m), ("N", m + MOVE))}
        names = {
            "A": letter("A", a, (0.66, -0.13)),
            "B": letter("B", a + MOVE, (0.55, 0.05)),
            "M": letter("M", m, (-0.55, 0.05)),
            "N": letter("N", m + MOVE, (0, 0.55)),
        }
        with self.say(VOIX[5]):
            ab = line((arrowed("AB"), CYAN), font_size=60)
            self.board = board()
            self.play(
                *self.exits(self.u, self.title),
                *self._title(Badge("Le vecteur AB", CYAN)),
                FadeIn(self.board),
                Reach(self.u, a, a + MOVE),
                FadeIn(ab, shift=0.2 * DOWN, rate_func=LATE),
                *(FadeIn(mob, scale=0.5, rate_func=LATE) for n in "AB" for mob in (dots[n], names[n])),
                run_time=0.6,
            )
            self.play(pulse(names["A"], 1.2), pulse(names["B"], 1.2), run_time=0.5)
            self.until("il est bien collé", lead=0.1)
            nail = pin(a)
            self.sfx("thud", time_offset=0.3, gain=-10)
            self.play(
                FadeIn(nail, shift=1.4 * DOWN, rate_func=rate_functions.ease_in_quad),
                *self._title(Badge("Collé au point A ?", CORAL)),
                run_time=0.5,
            )
            self.play(self.u.animate(rate_func=there_and_back).rotate(12 * DEGREES, about_point=a), run_time=0.7)
            self.until("Non", lead=0.12)
            self.sfx("pop")
            self.play(
                FadeOut(nail, shift=1.2 * UP + 0.8 * RIGHT, rate_func=EASE_OUT),
                *self._title(Badge("Non : il est libre", EMERALD)),
                run_time=0.5,
            )

            self.until("Fais-le partir", lead=0.05)
            free = self.u.copy()
            self.add(free)
            self.play(free.animate(rate_func=there_and_back).shift(0.3 * UP), pulse(self.title, 1.06), run_time=0.6)
            self.until("d'un autre point", lead=0.05)
            self.play(FadeIn(dots["M"], names["M"], scale=0.4), run_time=0.4)
            self.until("M{emme}", lead=0.2)
            self.sfx("swish")
            self.play(Reach(free, m, m + MOVE), run_time=0.6)
            self.until("il t'emmène", lead=0.1)
            self.walker = point(m)
            self.sfx("clack", time_offset=0.5, gain=-16)
            self.play(
                self.walker.animate.move_to(m + MOVE),
                FadeIn(names["N"], scale=0.4, rate_func=LATE),
                run_time=self.rt_to("N{ènne}", 1.0, high=0.8),
            )
            self.remove(self.walker)
            self.add(dots["N"])
            self.until("AB{a-bé} et", lead=0.15)
            both = line((arrowed("AB"), CYAN), ("=", TEXT), (arrowed("MN"), CYAN), font_size=60)
            self.play(ReplacementTransform(ab[0], both[0]), pulse(self.u, 1.1), run_time=0.4)
            self.until("MN{emme-ènne}", lead=0.15)
            self.play(FadeIn(both[2], shift=0.2 * LEFT), pulse(free, 1.1), run_time=0.4)
            self.until("c'est le même", lead=0.1)
            self.play(FadeIn(both[1], scale=1.6), run_time=0.4)
            self.play(pulse(self.u, 1.1), pulse(free, 1.1), pulse(both, 1.12), run_time=0.7)
        self.remove(self.u)
        self.u = free

    def beat_06_coordonnees(self) -> None:
        self._resume()
        start = at(3, 2)
        end = start + MOVE
        corner = np.array([end[0], start[1], 0])
        with self.say(VOIX[6]):
            name = bold(MathTex(r"\vec{u}", font_size=60, color=CYAN))
            pair = column([3, 1])
            VGroup(name, pair).arrange(RIGHT, buff=0.25).move_to(EQUATION_POS)
            slots = VGroup(*(slot().move_to(n) for n in pair[1]))
            self.sfx("whoosh_soft")
            self.play(
                *self.exits(self.u, self.board, self.title),
                *self._title(Badge("Sur un plan : 2 nombres", CYAN)),
                Reach(self.u, start, end),
                FadeIn(name, rate_func=LATE),
                run_time=0.7,
            )
            self.until("deux nombres", lead=0.1)
            self.play(
                FadeIn(pair[0], shift=0.2 * RIGHT),
                FadeIn(pair[2], shift=0.2 * LEFT),
                LaggedStart(*(FadeIn(s, scale=0.4) for s in slots), lag_ratio=0.4),
                run_time=0.6,
            )
            self._alive("combien à droite", *slots, scale=1.2)
            self.walker = point(start)
            self.until("combien à droite", lead=0.1)
            sides = legs(start, end)
            self.play(Create(sides[0]), self.walker.animate.move_to(corner), pulse(slots[0], 1.35), run_time=0.7)
            self.until("combien vers", lead=0.1)
            self.play(Create(sides[1]), self.walker.animate.move_to(end), pulse(slots[1], 1.35), run_time=0.6)
            self.play(FadeOut(self.walker), pulse(self.u, 1.06), run_time=0.4)

            # Les nombres quittent le dessin et montent dans la colonne.
            self.until("Ici, trois", lead=0.1)
            # Pastille unie derrière chaque nombre : il reste lisible sur le quadrillage.
            three = letter("3", (start + corner) / 2, (0, -0.42), CYAN)
            one = letter("1", (corner + end) / 2, (0.3, 0), CYAN)
            tiles = VGroup(*(lit(i, 2) for i in (4, 5, 6)), lit(6, 3))
            self.sfx("tick")
            self.play(
                FadeIn(three, scale=0.4), LaggedStart(*(FadeIn(t) for t in tiles[:3]), lag_ratio=0.3), run_time=0.4
            )
            self.until("et un", lead=0.1)
            self.sfx("tick")
            self.play(FadeIn(one, scale=0.4), FadeIn(tiles[3]), run_time=0.4)
            self.until("ce sont", lead=0.1)
            self.sfx("pop", time_offset=0.4)
            self.play(
                FadeOut(three[0], one[0], rate_func=EARLY),
                ReplacementTransform(three[1], pair[1][0], path_arc=0.6),
                ReplacementTransform(one[1], pair[1][1], path_arc=-0.6),
                FadeOut(slots, rate_func=LATE),
                *self._title(Badge("Ses coordonnées", CYAN, 36)),
                run_time=0.6,
            )
            self.play(pulse(pair, 1.18), FadeOut(tiles), run_time=0.6)
            self.play(pulse(self.title, 1.06), pulse(self.u, 1.06), run_time=0.6)
        self.name, self.pair, self.sides = name, pair, sides

    def beat_07_signe_moins(self) -> None:
        self._resume()
        start = at(3, 2)
        dx, dy = ValueTracker(3), ValueTracker(1)
        spot = getattr(self, "pair", column([3, 1]).move_to(EQUATION_POS)).get_center()
        cache: dict[tuple[int, int], VGroup] = {}

        def pair_now() -> VGroup:
            key = round(dx.get_value()), round(dy.get_value())
            if key not in cache:
                cache[key] = column(key).move_to(spot)
            return cache[key].copy()

        def end() -> np.ndarray:
            return start + np.array([dx.get_value() * U, dy.get_value() * U, 0])

        live = always_redraw(pair_now)
        sides = always_redraw(lambda: legs(start, end()))
        if hasattr(self, "pair"):
            self.remove(self.pair, *self.sides)
        self.u.put(start, start + MOVE)
        self.add(live, sides)
        self.u.add_updater(lambda v: v.put(start, end()))
        with self.say(VOIX[7]):
            self.play(dy.animate(rate_func=there_and_back).set_value(1.35), run_time=0.5)
            self.until("vers la gauche", lead=0.25)
            self.sfx("swish")
            self.play(dx.animate.set_value(-3), run_time=self.rt_to("ou vers le bas", 0.95, low=0.7))
            self.until("ou vers le bas", lead=0.15)
            self.sfx("swish")
            self.play(dy.animate.set_value(-1), run_time=0.8)
            self.until("On met un signe", lead=0.15)
            live.clear_updaters()
            minus = Badge("Signe moins", CORAL, 36)
            self.sfx("pop")
            self.play(*self._title(minus), pulse(live, 1.25), run_time=0.5)
            signs = VGroup(*(n[0] for n in live[1]))
            self.play(pulse(signs, 2.0), pulse(self.u, 1.08), run_time=0.7)
        self.u.clear_updaters()
        sides.clear_updaters()

    def beat_08_additionner(self) -> None:
        self._resume()
        # Deux vecteurs quelconques, sans quadrillage : c'est la règle générale.
        a = np.array([-2.75, -1.75, 0])
        du, dv = np.array([2.3, 1.45, 0]), np.array([1.9, 0.65, 0])
        b, c = a + du, a + du + dv
        apart = np.array([-0.2, 0.55, 0])
        with self.say(VOIX[8]):
            v = Vec(apart, apart + dv, AMBER)
            total = line((r"\vec{u}", CYAN), ("+", TEXT), (r"\vec{v}", AMBER), font_size=64)
            self.sfx("whoosh_soft")
            self.play(
                *self.exits(self.u, self.title),
                *self._title(Badge("Additionner 2 vecteurs", AMBER)),
                Reach(self.u, a, b),
                Grow(v, rate_func=LATE),
                FadeIn(total, rate_func=LATE),
                run_time=0.8,
            )
            self.play(LaggedStart(pulse(self.u, 1.08), pulse(v, 1.08), lag_ratio=0.4), pulse(total, 1.1), run_time=0.8)

            self._alive("On fait le premier", self.u, v)
            self.until("On fait le premier", lead=0.1)
            self.walker = point(a)
            self.add(self.walker)
            self.play(self.walker.animate.move_to(b), pulse(total[0], 1.3), run_time=self.rt_to("puis le", 0.85))
            self.until("puis le deuxième", lead=0.15)
            self.sfx("swish")
            self.play(Reach(v, b, c), run_time=0.45)
            self.play(self.walker.animate.move_to(c), pulse(total[2], 1.3), run_time=0.6)
            self._alive("bout à bout", self.u, v)
            self.until("bout à bout", lead=0.1)
            ring = Circle(radius=0.32, stroke_color=TEXT, stroke_width=6).move_to(b).set_z_index(5)
            self.sfx("clack")
            self.play(FadeIn(ring, scale=2.2), FadeOut(self.walker), run_time=0.4)
            self.play(FadeOut(ring, scale=1.5), pulse(self.u, 1.05), pulse(v, 1.05), run_time=0.4)

            # Les côtés aussi se mettent bout à bout : à l'horizontale, puis à la verticale.
            self.until("et les coordonnées", lead=0.15)
            low, right = a[1] - 0.75, c[0] + 0.5
            h = [bar((a[0], low, 0), (b[0] - 0.07, low, 0), CYAN), bar((b[0] + 0.07, low, 0), (c[0], low, 0), AMBER)]
            w = [
                bar((right, a[1], 0), (right, b[1] - 0.07, 0), CYAN),
                bar((right, b[1] + 0.07, 0), (right, c[1], 0), AMBER),
            ]
            faint = {"dash_length": 0.1, "stroke_color": MUTED, "stroke_width": 3}
            down = [DashedLine(q, (q[0], low, 0), **faint) for q in (a, b, c)]
            side = [DashedLine(q, (right, q[1], 0), **faint) for q in (a, b, c)]
            self.sfx("tick")
            self.play(*(Create(m) for m in (*down, *h)), run_time=0.45)
            self.sfx("tick")
            self.play(*(Create(m) for m in (*side, *w)), run_time=0.45)
            self.play(*(pulse(m, 1.06) for m in (VGroup(*h), VGroup(*w))), pulse(total, 1.12), run_time=0.7)
        self.v = v

    # ========================= ACTE 4 : application =========================

    def _sum_line(self) -> None:
        """(3 ; 1) + (1 ; 2) = (3+1 ; 1+2), colonnes alignées."""
        self.first, self.second = column([3, 1]), column([1, 2], AMBER)
        self.plus = bold(MathTex("+", font_size=52, color=TEXT))
        self.equal = bold(MathTex("=", font_size=52, color=TEXT))
        rows = VGroup()
        for k, (x, y) in enumerate(((3, 1), (1, 2))):
            text = bold(MathTex(str(x), "+", str(y), font_size=50))
            for part, color in zip(text, (CYAN, TEXT, AMBER), strict=True):
                part.set_color(color)
            rows.add(text.move_to((0, (0.5 - k) * ROW_GAP, 0)))
        height = 2 * ROW_GAP + 0.1
        self.work = VGroup(
            paren(height, -1, TEXT).move_to((-0.78, 0, 0)), rows, paren(height, 1, TEXT).move_to((0.78, 0, 0))
        )
        VGroup(self.first, self.plus, self.second, self.equal, self.work).arrange(RIGHT, buff=0.22).move_to(
            EQUATION_POS
        )
        self.offset = (SAFE_X - VGroup(self.first, self.plus, self.second).get_x()) * RIGHT
        VGroup(self.first, self.plus, self.second).shift(self.offset)

    def beat_09_deuxieme(self) -> None:
        self._resume()
        a, b = at(1, 1), at(4, 2)
        away = at(0, 2)
        step = np.array([U, 2 * U, 0])
        self._sum_line()
        start_pair = self.first.get_center()
        with self.say(VOIX[9]):
            self.board = board()
            self.first.move_to(EQUATION_POS)
            self.sfx("whoosh_soft")
            self.play(
                *self.exits(self.u, self.title),
                *self._title(Badge("Notre vecteur", CYAN)),
                FadeIn(self.board),
                Reach(self.u, a, b),
                FadeIn(self.first, rate_func=LATE),
                run_time=0.7,
            )
            self.play(pulse(self.u, 1.1), pulse(self.first, 1.12), run_time=0.6)

            self.until("ajoutes-en un", lead=0.1)
            self.v = Vec(away, away + step, AMBER)
            dot = point(away)
            self.play(
                *self._title(Badge("+ un deuxième", AMBER)),
                self.first.animate.move_to(start_pair),
                FadeIn(self.plus, rate_func=LATE),
                FadeIn(self.second[0], self.second[2], rate_func=LATE),
                FadeIn(dot, scale=0.4),
                run_time=0.6,
            )
            self.until("un à droite", lead=0.1)
            self.sfx("tick")
            tiles = VGroup(lit(1, 2, AMBER), lit(1, 3, AMBER), lit(1, 4, AMBER))
            self.play(
                dot.animate.move_to(at(1, 2)),
                FadeIn(tiles[0], rate_func=LATE),
                FadeIn(self.second[1][0], shift=0.2 * UP),
                run_time=0.4,
            )
            self.until("deux vers le haut", lead=0.05)
            self.sfx("tick")
            self.sfx("tick", time_offset=0.25)
            self.play(
                dot.animate.move_to(at(1, 4)),
                LaggedStart(FadeIn(tiles[1]), FadeIn(tiles[2]), lag_ratio=0.5),
                FadeIn(self.second[1][1], shift=0.2 * UP),
                run_time=0.6,
            )
            self.play(Grow(self.v), FadeOut(dot, tiles), run_time=0.5)

            self.until("Il est dessiné ailleurs", lead=0.0)
            gap = DashedLine(away, b, dash_length=0.14, stroke_color=CORAL, stroke_width=5).set_z_index(1)
            self.play(Create(gap), self.v.animate(rate_func=rate_functions.wiggle).shift(0.12 * UP), run_time=0.8)
            self.play(pulse(self.v, 1.1), run_time=0.6)
            self.until("Aucun problème", lead=0.05)
            self.play(FadeOut(gap), *self._title(Badge("Il est libre", EMERALD)), run_time=0.5)
            self.until("on le glisse", lead=0.05)
            self.sfx("swish")
            self.sfx("clack", time_offset=0.75)
            self.play(Reach(self.v, b, b + step), run_time=0.8)
            ring = Circle(radius=0.32, stroke_color=TEXT, stroke_width=6).move_to(b).set_z_index(5)
            self.play(FadeIn(ring, scale=2), run_time=0.4)
            self.play(FadeOut(ring, scale=1.4), pulse(self.u, 1.05), pulse(self.v, 1.05), run_time=0.5)

    def beat_10_declic(self) -> None:
        a, c = at(1, 1), at(5, 4)
        foot = np.array([c[0], a[1], 0])
        gap = 0.07
        across = [bar(a, at(4, 1) + gap * LEFT, CYAN), bar(at(4, 1) + gap * RIGHT, foot, AMBER)]
        upward = [bar(foot, at(5, 2) + gap * DOWN, CYAN), bar(at(5, 2) + gap * UP, c, AMBER)]
        result = column([4, 3], EMERALD)
        with self.say(VOIX[10]):
            self.play(
                *self._title(Badge("On ajoute", AMBER, 36)),
                VGroup(self.first, self.plus, self.second).animate.shift(-self.offset),
                FadeIn(self.equal, self.work[0], self.work[2], rate_func=LATE),
                run_time=0.5,
            )
            result.move_to(self.work).align_to(self.work, LEFT)
            values = []
            for (words, answer), k, bars in (
                (("À droite", "quatre"), 0, across),
                (("Vers le haut", "trois. C'est"), 1, upward),
            ):
                text = self.work[1][k]
                self.until(words, lead=0.1)
                self.play(pulse(self.first[1][k], 1.35), pulse(self.second[1][k], 1.35), run_time=0.45)
                self.sfx("tick")
                self.play(
                    ReplacementTransform(self.first[1][k].copy(), text[0]),
                    FadeIn(text[1], rate_func=LATE),
                    Create(bars[0]),
                    run_time=0.4,
                )
                self.sfx("tick")
                self.play(ReplacementTransform(self.second[1][k].copy(), text[2]), Create(bars[1]), run_time=0.4)
                self.until(answer, lead=0.15)
                value = number(str((4, 3)[k]), EMERALD).move_to(text)
                self.sfx("pop")
                self.play(
                    FadeOut(text, scale=0.6, rate_func=EARLY),
                    FadeIn(value, scale=1.5, rate_func=LATE),
                    *(m.animate.set_stroke(EMERALD) for m in bars),
                    run_time=0.4,
                )
                values.append(value)
            self.until("C'est pile", lead=0.05)
            self.w = Vec(a, c, EMERALD)
            self.sfx("chime_warm", time_offset=0.35, gain=-9)
            self.play(
                Grow(self.w, rate_func=EASE_OUT),
                self.u.animate.set_opacity(0.5),
                self.v.animate.set_opacity(0.5),
                *(ReplacementTransform(self.work[k], result[k]) for k in (0, 2)),
                *(ReplacementTransform(value, result[1][k]) for k, value in enumerate(values)),
                run_time=0.5,
            )
            self._alive("départ", result, scale=1.2)
            self.until("départ", lead=0.3)
            ends = [Circle(radius=0.3, stroke_color=TEXT, stroke_width=6).move_to(p).set_z_index(5) for p in (a, c)]
            self.play(FadeIn(ends[0], scale=2), self._burst(self.w[1], EMERALD, 0.6), run_time=0.4)
            self.until("arrivée", lead=0.2)
            whole = VGroup(self.first, self.plus, self.second, self.equal, result)
            self.play(FadeIn(ends[1], scale=2), whole.animate.set_x(SAFE_X), run_time=0.4)
            self.play(pulse(self.w, 1.05), pulse(result, 1.2), run_time=0.5)

    def beat_11_chasles(self) -> None:
        a, b, c = at(1, 1), at(4, 2), at(5, 4)
        dots = [point(p) for p in (a, b, c)]
        names = [letter("A", a, (-0.5, -0.3)), letter("B", b, (0.55, -0.25)), letter("C", c, (0.6, 0.0))]
        parts = ((arrowed("AB"), CYAN), ("+", TEXT), (arrowed("BC"), AMBER), ("=", TEXT), (arrowed("AC"), EMERALD))
        with self.say(VOIX[11]):
            old = self.stage(self.board, self.u, self.v, self.w, self.title)
            self.play(
                *(FadeOut(m, rate_func=EARLY) for m in old),
                *self._title(Badge("De A à C", EMERALD, 36)),
                self.u.animate.set_opacity(1),
                self.v.animate.set_opacity(1),
                self.w.animate.set_opacity(0.15),
                FadeIn(dots[0], names[0], scale=0.4),
                run_time=0.4,
            )
            self.walker = Circle(radius=0.27, stroke_color=TEXT, stroke_width=7).move_to(a).set_z_index(5)
            self.add(self.walker)
            trip = line(("A", TEXT), (r"\to B", CYAN), (r"\to C", AMBER), font_size=60)
            self.add(trip[0])
            for k, words, stop, vec in ((1, "à B", "puis de", self.u), (2, "à C", "au final", self.v)):
                self.sfx("swish", gain=-16)
                self.play(
                    self.walker.animate.move_to((a, b, c)[k]),
                    FadeIn(dots[k], names[k], scale=0.4, rate_func=LATE),
                    FadeIn(trip[k], shift=0.3 * RIGHT, rate_func=LATE),
                    run_time=self.rt_to(words, 1.0, high=0.8),
                )
                self.play(pulse(vec, 1.05), run_time=0.4)
                self.until(stop, lead=0.0)
            self.play(FadeOut(self.walker, rate_func=EARLY), self.w.animate.set_opacity(1), run_time=0.4)
            self.until("tu vas de", lead=0.1)
            direct = line(("A", TEXT), (r"\to C", EMERALD), font_size=60)
            self.play(
                ReplacementTransform(trip[0], direct[0]),
                ReplacementTransform(trip[2], direct[1]),
                FadeOut(trip[1], scale=0.5),
                pulse(self.w, 1.06),
                run_time=0.6,
            )
            self._alive("On écrit", names[0], names[2], scale=1.2)
            self.until("On écrit", lead=0.0)
            self.play(FadeOut(direct, shift=0.3 * UP), pulse(self.w, 1.04), run_time=0.4)
            eq = line(*parts, font_size=54)
            for k, words, vec in ((0, "AB{a-bé}", self.u), (2, "BC{bé-cé}", self.v), (4, "AC{a-cé}", self.w)):
                self.until(words, lead=0.25)
                self.sfx("pop", gain=-15)
                self.play(FadeIn(eq[max(k - 1, 0) : k + 1], shift=0.2 * UP), pulse(vec, 1.08), run_time=0.4)
            self.until("c'est la relation", lead=0.2)
            self.sfx("lock_click", time_offset=0.3)
            self.play(*self._title(Badge("Relation de Chasles", EMERALD, 36)), pulse(eq, 1.08), run_time=0.5)
            # Les deux B : l'arrivée du premier est le départ du deuxième.
            twins = [
                max(eq[k].family_members_with_points(), key=key) for k, key in ((0, _right_letter), (2, _left_letter))
            ]
            self.play(
                *(b.animate(rate_func=there_and_back).set_color(TEXT).scale(1.2) for b in twins),
                pulse(names[1], 1.3),
                run_time=0.9,
            )

    # ========================= Généralisation et image finale =========================

    def beat_12_trois_dimensions(self) -> None:
        self._resume()
        tilt, depth = ValueTracker(0), ValueTracker(0)
        corner = (1, 0)

        def tip() -> np.ndarray:
            return project(corner[0] + 3, corner[1] + 1, depth.get_value(), tilt.get_value())

        def start() -> np.ndarray:
            return project(*corner, 0, tilt.get_value())

        def leg(p, q, color: str) -> VMobject:
            p, q = (project(corner[0] + x, corner[1] + y, z, tilt.get_value()) for x, y, z in (p, q))
            if np.linalg.norm(q - p) < 0.05:
                return VGroup()
            return bar(p, q, color).set_stroke(width=8)

        def sides() -> VGroup:
            return VGroup(
                leg((0, 0, 0), (3, 0, 0), CYAN),
                leg((3, 0, 0), (3, 1, 0), CYAN),
                leg((3, 1, 0), (3, 1, depth.get_value()), AMBER),
            )

        grid = always_redraw(lambda: VGroup(wall(tilt.get_value()), floor(tilt.get_value())))
        flat, solid = column([3, 1]), column([3, 1, 2], [CYAN, CYAN, AMBER], color=CYAN)
        name = bold(MathTex(r"\vec{u}", font_size=60, color=CYAN))
        VGroup(name, solid).arrange(RIGHT, buff=0.25).move_to(EQUATION_POS)
        flat.move_to(solid)
        with self.say(VOIX[12]):
            self.sfx("whoosh_soft")
            self.play(
                *self.exits(self.u, self.title, self.board),
                *self._title(Badge("En 3 dimensions", CYAN, 36)),
                Reach(self.u, at(1, 0), at(4, 1)),
                run_time=0.5,
            )
            self.remove(self.board)
            self.add(grid)
            self.u.add_updater(lambda v: v.put(start(), tip()))
            self.play(tilt.animate.set_value(1), FadeIn(name, flat), run_time=1.1)
            self.until("Tout marche", lead=0.15)
            path = always_redraw(sides)
            self.play(FadeIn(path), pulse(flat, 1.1), run_time=0.5)
            self.until("avec un nombre", lead=0.1)
            hole = slot(AMBER).move_to(solid[1][2])
            self.sfx("pop")
            self.play(
                ReplacementTransform(flat[0], solid[0]),
                ReplacementTransform(flat[2], solid[2]),
                ReplacementTransform(flat[1][0], solid[1][0]),
                ReplacementTransform(flat[1][1], solid[1][1]),
                FadeIn(hole, scale=0.4, rate_func=LATE),
                run_time=0.5,
            )
            self.until("la profondeur", lead=0.3)
            edges = always_redraw(lambda: box_edges(tilt.get_value(), depth.get_value(), *corner))
            self.add(edges)
            self.sfx("swish")
            self.play(
                depth.animate.set_value(2),
                FadeIn(solid[1][2], scale=1.6, rate_func=LATE),
                FadeOut(hole, rate_func=LATE),
                run_time=0.9,
            )
            self.play(tilt.animate(rate_func=there_and_back).set_value(1.15), pulse(solid[1][2], 1.4), run_time=1.0)
        for mob in (self.u, grid, path, edges):
            mob.clear_updaters()
        self.grid3d, self.shape3d = grid, VGroup(path, edges)
        self.name, self.solid = name, solid

    # Les deux longues colonnes et leur somme. Les deux premières lignes sont celles du beat 10.
    ONE, TWO = (3, 1, 2, 5, 0, 7), (1, 2, 2, 1, 4, 1)

    LOOP = (*ONE, 4, 6, 1, 8)  # chiffres de la colonne qui défile

    def _tall(self, values, color: str, x: float) -> VGroup:
        """Longue colonne, qui continue en bas."""
        col = column([*values, "0"], color).move_to((x, -0.75, 0))
        last = col[1][-1]
        col[1].remove(last)
        return VGroup(col, bold(MathTex(r"\vdots", font_size=44, color=color)).move_to(last))

    def beat_13_mille_nombres(self) -> None:
        left = -2.5
        scroll = ValueTracker(0)
        window = 7

        def reel() -> VGroup:
            """Colonne qui défile derrière une fenêtre."""
            shift = scroll.get_value()
            rows = VGroup()
            for k in range(int(shift), int(shift) + window + 1):
                y = ((window - 1) / 2 - (k - shift)) * ROW_GAP
                fade = float(np.clip((window / 2 * ROW_GAP - abs(y)) / 0.35, 0, 1))
                if fade > 0.03:
                    rows.add(
                        number(self.LOOP[k % len(self.LOOP)], CYAN).set_opacity(fade).move_to((left, -0.75 + y, 0))
                    )
            height = window * ROW_GAP + 0.1
            sides = [paren(height, s, CYAN).move_to((left + s * 0.41, -0.75, 0)) for s in (-1, 1)]
            return VGroup(sides[0], rows, sides[1])

        with self.say(VOIX[13]):
            four = column([3, 1, 2, 5]).move_to((left, -0.75, 0))
            self.play(
                FadeOut(self.grid3d, self.name, rate_func=EARLY),
                VGroup(self.u, self.shape3d).animate.scale(0.8).move_to((0.85, -0.75, 0)),
                ReplacementTransform(self.solid[0], four[0]),
                ReplacementTransform(self.solid[2], four[2]),
                *(ReplacementTransform(self.solid[1][k], four[1][k]) for k in range(3)),
                run_time=0.7,
            )
            self.until("quatre nombres", lead=0.2)
            self.sfx("pop")
            self.play(FadeIn(four[1][3], scale=1.6), *self._title(Badge("4 nombres", CYAN, 36)), run_time=0.45)

            self.until("cent", lead=0.3)
            tape = reel()
            self.play(
                ReplacementTransform(four, tape),
                *self._title(Badge("100 nombres", CYAN, 36)),
                run_time=0.4,
            )
            self.remove(tape)
            tape = always_redraw(reel)
            self.add(tape)
            for k in range(5):
                self.sfx("tick", time_offset=0.09 * k, gain=-18)
            self.until("mille", lead=0.25)
            self.play(
                scroll.animate(rate_func=rate_functions.linear).increment_value(9),
                *self._title(Badge("1 000 nombres", CYAN, 36)),
                run_time=0.6,
            )
            scroll.add_updater(lambda m, dt: m.increment_value(9 * dt))
            self.add(scroll)

            figure = VGroup(self.u, self.shape3d)
            self.until("La flèche", lead=0.1)
            self.play(pulse(figure, 1.08), run_time=0.5)
            self.until("impossible", lead=0.15)
            cross = cross_mark(size=1.3).move_to(figure).set_z_index(6)
            self.sfx("thud", gain=-13)
            self.play(FadeIn(cross, scale=1.5), figure.animate.set_opacity(0.25), run_time=0.4)
            self.until("à dessiner", lead=0.0)
            self.play(FadeOut(figure, cross, scale=0.8), run_time=0.5)

            # Même calcul qu'avec deux nombres : ligne par ligne.
            self.until("mais les calculs", lead=0.25)
            scroll.clear_updaters()
            turn = len(self.LOOP)
            stop = turn * np.ceil((scroll.get_value() + 2) / turn)
            one, two = self._tall(self.ONE, CYAN, -2.5), self._tall(self.TWO, AMBER, SAFE_X)
            total = self._tall([x + y for x, y in zip(self.ONE, self.TWO, strict=True)], EMERALD, 1.7)
            signs = VGroup(
                *(
                    bold(MathTex(s, font_size=52, color=TEXT)).move_to((x, -0.75, 0))
                    for s, x in (("+", -1.45), ("=", 0.65))
                )
            )
            self.play(
                scroll.animate(rate_func=EASE_OUT).set_value(stop),
                FadeIn(two, shift=0.5 * LEFT, rate_func=LATE),
                FadeIn(signs, total[0][0], total[0][2], rate_func=LATE),
                *self._title(Badge("Mêmes calculs", EMERALD, 36)),
                run_time=0.5,
            )
            tape.clear_updaters()
            self.remove(tape)
            self.add(one)
            count = len(self.ONE)
            band = RoundedRectangle(
                width=5.6, height=0.56, corner_radius=0.16, stroke_color=TEXT, stroke_width=3
            ).move_to((SAFE_X, one[0][1][0].get_y(), 0))
            run = 1.1
            for k in range(count):
                self.sfx("tick", time_offset=run * k / count, gain=-15)
            self._sweep(band, one, total, run)
            self.play(pulse(total, 1.06), FadeOut(band), run_time=0.5)

    def _sweep(self, band: RoundedRectangle, one: VGroup, total: VGroup, run_time: float) -> None:
        """Le cadre descend et chaque ligne s'additionne sur son passage."""
        self.add(band)
        bottom = one[0][1][-1].get_y()
        self.play(
            band.animate(rate_func=rate_functions.linear).set_y(bottom),
            LaggedStart(*(FadeIn(n, scale=1.7) for n in [*total[0][1], total[1]]), lag_ratio=0.7),
            run_time=run_time,
        )

    def beat_14_image_finale(self) -> None:
        starts = [np.array([x + 0.18 * (r % 2), -2.85 + 1.08 * r, 0]) for r in range(6) for x in (-3.35, -0.2)]
        crowd = [Vec(p, p + MOVE) for p in starts]
        center = np.array([SAFE_X, -0.6, 0]) - MOVE / 2
        with self.say(VOIX[14]):
            self.sfx("whoosh_soft")
            order = np.random.default_rng(4).permutation(len(crowd))
            self.play(
                *self.exits(),
                LaggedStart(*(Grow(crowd[k]) for k in order), lag_ratio=0.1),
                FadeIn(title := Badge("Combien de vecteurs ?", CYAN, 36).move_to(TITLE_POS), rate_func=LATE),
                run_time=self.rt_to("vois-tu", 1.0, low=0.9),
            )
            self.title = title
            self.play(LaggedStart(*(pulse(v, 1.1) for v in crowd), lag_ratio=0.06), run_time=1.0)
            self.until("Un seul", lead=0.3)
            self.sfx("chime_warm", time_offset=0.25, gain=-9)
            self.play(
                *(Reach(v, center, center + MOVE) for v in crowd),
                *self._title(Badge("Un seul vecteur", EMERALD, 38)),
                run_time=0.5,
            )
            self.remove(*crowd[1:])
            hero = crowd[0]
            self.play(pulse(hero, 1.2), self._burst(hero, EMERALD, 1.6), run_time=0.4)
            # Il se repose aux deux places de la première image.
            self.until("que tu poses", lead=0.05)
            twin = hero.copy()
            self.sfx("swish")
            self.play(Reach(hero, at(*LOW), at(*LOW) + MOVE), run_time=0.6)
            self.sfx("swish")
            self.play(Reach(twin, at(*HIGH), at(*HIGH) + MOVE), run_time=0.6)
            self.play(pulse(hero, 1.08), pulse(twin, 1.08), run_time=0.6)
        self.wait(0.25)


def _right_letter(glyph: VMobject) -> float:
    """Rang d'un signe dans une notation : la lettre de droite d'abord (la flèche du dessus est écartée)."""
    return glyph.get_x() - 100 * (glyph.height < 0.2)


def _left_letter(glyph: VMobject) -> float:
    return -glyph.get_x() - 100 * (glyph.height < 0.2)
