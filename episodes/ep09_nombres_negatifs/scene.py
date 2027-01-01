"""Épisode 9 : les nombres négatifs. Le script de référence est dans `script.md`.

Pendant la mise au point, `ACTES=3 manim ...` ne rend que la partie 3 (voir `ACTES`).
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from echelle import (
    AXIS_X,
    COLUMNS,
    MINUS,
    ROWS,
    SIDE_X,
    SLOTS,
    WAITING,
    Ladder,
    bar,
    bold,
    calendar,
    friend,
    mini_debt,
    money_card,
    person_frame,
    pill,
    signed,
    slash_over,
    subscription,
    tex,
)
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Animation,
    FadeIn,
    FadeOut,
    Flash,
    LaggedStart,
    Line,
    Mobject,
    ReplacementTransform,
    RoundedRectangle,
    Transform,
    VGroup,
    rate_functions,
    there_and_back,
    wiggle,
)

from core.short_scene import ShortScene
from core.theme import (
    AMBER,
    BORDER,
    CORAL,
    CYAN,
    EARLY,
    EASE_OUT,
    EMERALD,
    EQUATION_POS,
    LATE,
    MUTED,
    SAFE_X,
    SMOOTH,
    SURFACE,
    TEXT,
    TITLE_POS,
    Badge,
    check_mark,
    fit_safe,
    shade,
)

VOIX = {
    1: "Avec les nombres négatifs, moins par moins, ça fait plus{plusse}. Tu l'as peut-être appris par cœur. Mais pourquoi c'est vrai ?",
    2: "Pour comprendre, pense à une dette. Tu n'as rien, et tu dois deux euros à un ami : ton total est de moins deux. C'est un nombre négatif, plus petit que zéro.",
    3: "Si tu gagnes deux euros, tu rembourses, et tu reviens à zéro. Deux et moins deux s'annulent : ce sont des nombres opposés.",
    4: "Et plus la dette est grande, plus le nombre est petit : moins cinq est plus petit que moins deux.",
    5: "Commençons par l'addition : ajouter un nombre négatif, c'est ajouter une dette. Tu as trois euros, tu en dois cinq : trois plus{plusse} moins cinq, ça fait moins deux.",
    6: "Soustraire un nombre négatif, c'est l'inverse : on enlève une dette. Ton ami annule ta dette de cinq, tu gardes tes trois euros : tu passes de moins deux à trois.",
    7: "Enlever moins cinq t'a fait monter de cinq. En général, soustraire un nombre, c'est ajouter son opposé.",
    8: "Passons à la multiplication. Tu as plein de dettes de deux euros. Si on t'en ajoute trois, ton total change de moins six : c'est moins deux multiplié par trois.",
    9: "Si on t'en ajoute deux : moins quatre. Une seule : moins deux. Zéro : rien ne change. À chaque étape, le résultat monte de deux.",
    10: "Après zéro, il y a moins un : au lieu d'ajouter une dette, on t'en enlève une. Ton total monte de deux.",
    11: "Et si on t'en enlève trois, il monte de six. Moins deux multiplié par moins trois, ça fait six : voilà pourquoi moins par moins, ça fait plus{plusse}.",
    12: "C'est pareil avec tous les nombres négatifs. Et plus{plusse} par moins, ou moins par plus{plusse}, ça fait moins : là, on ajoute des dettes.",
    13: "Attention : moins deux moins trois, ce n'est pas une multiplication. Tu dois deux euros, puis encore trois : ça fait moins cinq.",
    14: "Un abonnement à dix euros, c'est moins dix chaque mois. Si tu l'arrêtes, ça fait douze paiements en moins sur un an : cent vingt euros de plus{plusse}.",
}

ACTES = {
    "1": ("beat_01_hook", "beat_02_dette", "beat_03_opposes", "beat_04_ordre"),
    "2": ("beat_05_ajouter", "beat_06_enlever", "beat_07_oppose"),
    "3": ("beat_08_multiplier", "beat_09_monter", "beat_10_moins_un", "beat_11_declic"),
    "4": ("beat_12_signes", "beat_13_attention"),
    "5": ("beat_14_image_finale",),
}

TIMES = "\\times"
FALL = rate_functions.ease_in_quad
# D'un tableau à l'autre, les sorties et les entrées se recouvrent : l'écran n'est jamais vide.
LEAVE = rate_functions.squish_rate_func(rate_functions.smooth, 0, 0.6)
ARRIVE = rate_functions.squish_rate_func(rate_functions.smooth, 0.25, 1)


def pulse(mob: Mobject, scale: float = 1.12, **kwargs) -> Animation:
    return mob.animate(rate_func=there_and_back, **kwargs).scale(scale)


class Ep09NombresNegatifs(ShortScene):
    SHOW_SAFE_ZONE = False

    def construct(self) -> None:
        self.add_ambience()
        for acte in os.getenv("ACTES", "12345"):
            for beat in ACTES[acte]:
                getattr(self, beat)()

    # --- Outils ---------------------------------------------------------------------
    def _pieces(self, *mobs: Mobject) -> list[Mobject]:
        """Les morceaux de `mobs` tels qu'ils sont vraiment dans la scène, même entrés un par un."""
        wanted = {id(m) for mob in mobs for m in mob.get_family()}

        def dig(mob: Mobject) -> list[Mobject]:
            if id(mob) in wanted:
                return [mob]
            return [part for sub in mob.submobjects for part in dig(sub)]

        return [part for mob in self.mobjects for part in dig(mob)]

    def _out(self, *mobs: Mobject, **kwargs) -> list[Animation]:
        return [FadeOut(piece, **{"rate_func": EARLY, **kwargs}) for piece in self._pieces(*mobs)]

    def _whole(self, mob: Mobject) -> Mobject:
        """Remet dans la scène un groupe dont les morceaux ont été animés séparément."""
        self.remove(*mob.get_family())
        self.add(mob)
        return mob

    def _rewrite(self, new: Mobject, links: dict[int, int] | None = None) -> list[Animation]:
        """L'équation devient `new`. `links` : quel morceau de l'ancienne devient quel morceau de la nouvelle.

        Les autres morceaux sortent, puis ceux qui n'ont pas d'origine entrent.
        """
        old, self.eq = getattr(self, "eq", None), new
        if old is None or not self._pieces(old):
            return [FadeIn(new, shift=0.2 * UP)]
        self._whole(old)
        links = links or {}
        moves = [
            ReplacementTransform(part, new[links[k]]) if k in links else FadeOut(part, shift=0.2 * UP, rate_func=EARLY)
            for k, part in enumerate(old)
        ]
        reached = set(links.values())
        enter = [p for k, p in enumerate(new.submobjects) if k not in reached]
        return moves + [FadeIn(part, shift=0.2 * UP, rate_func=LATE) for part in enter]

    def _write(self, new: Mobject, links=None, *others: Animation, run_time: float = 0.5) -> None:
        """Joue `_rewrite`, puis remet l'équation d'un seul tenant."""
        self.play(*self._rewrite(new, links), *others, run_time=run_time)
        self._whole(new)

    def _title(self, text: str, color: str = CYAN) -> list[Animation]:
        return self.swap_title(Badge(text, color, 40))

    def _burst(self, mob: Mobject, color: str = EMERALD, radius: float = 0.8) -> Flash:
        return Flash(mob, color=color, flash_radius=radius, line_length=0.28, num_lines=14, line_stroke_width=6)

    def _spare(self, words: str, *anims: Animation, run_time: float = 0.5) -> None:
        """Joue ces animations seulement s'il reste assez de temps avant `words`."""
        if self.time_to(words) > run_time + 0.1:
            self.play(*anims, run_time=run_time)

    def _ticks(self, count: int, run_time: float) -> None:
        """Un « tick » à chaque graduation franchie par le curseur."""
        for k in range(count):
            self.sfx("tick", time_offset=run_time * (0.2 + 0.6 * k / max(count - 1, 1)))

    def _resume(self, total: int = 0) -> None:
        """L'échelle et le cadre que la partie précédente aurait laissés."""
        if not hasattr(self, "ladder"):
            self.ladder, self.frame = Ladder(-5, 3), person_frame()
            self.ladder.place(total)
            self.title = Badge("Les nombres négatifs", CYAN, 40).move_to(TITLE_POS)
            self.add(self.frame, self.ladder, self.title)

    # ========================= ACTE 1 : l'accroche =========================

    def beat_01_hook(self) -> None:
        y = 0.4
        self.title = Badge("Les nombres négatifs", CYAN, 44).move_to(TITLE_POS)
        # Des nombres négatifs flottent ; deux d'entre eux ne gardent que leur signe.
        spots = [
            (-2.2, 0.55),
            (1.35, 0.75),
            (-0.55, 1.75),
            (-1.95, -1.2),
            (1.5, -1.0),
            (-0.45, -0.45),
            (0.1, -2.35),
            (-2.3, 2.3),
            (1.6, 2.45),
        ]
        numbers = VGroup(
            *(
                VGroup(bar(CORAL, 0.42 * k, 0.11 * k), bold(digits, 66 * k))
                .arrange(RIGHT, buff=0.12)
                .move_to((*spot, 0))
                for spot, digits, k in zip(
                    spots,
                    ("3", "7", "12", "0,5", "40", "1", "8", "25", "6"),
                    (1.2, 1.2, 0.9, 0.9, 1, 1.1, 0.9, 0.7, 0.8),
                    strict=True,
                )
            )
        )
        self.add(self.title, numbers)
        with self.say(VOIX[1]):
            for k in range(3):
                self.sfx("pop", time_offset=0.25 * k, gain=-18)
            self.play(
                *(
                    n.animate(rate_func=wiggle).shift(
                        (0.25 if k % 2 else -0.25) * UP + (0.12 if k % 3 else -0.12) * RIGHT
                    )
                    for k, n in enumerate(numbers)
                ),
                run_time=max(self.time_to("moins par") - 0.6, 0.6),
            )
            left, right = bar().move_to((-2.35, y, 0)), bar().move_to((1.55, y, 0))
            VGroup(left, right).set_z_index(3)
            times = bold("×", 84, MUTED).move_to((SAFE_X, y, 0))
            self.play(
                ReplacementTransform(numbers[0][0], left),
                ReplacementTransform(numbers[1][0], right),
                *(FadeOut(m, scale=0.6, rate_func=EARLY) for m in (numbers[0][1], numbers[1][1], *numbers[2:])),
                run_time=0.5,
            )
            self.until("moins par", lead=0.1)
            words = fit_safe(bold("moins par moins", 62, CORAL), 5.8).move_to(EQUATION_POS)
            words[5:8].set_color(MUTED)
            self.sfx("pop")
            self.play(pulse(left, 1.25), FadeIn(words[:5], shift=0.2 * UP), run_time=0.4)
            self.play(FadeIn(times, scale=0.5), FadeIn(words[5:], shift=0.2 * UP), pulse(right, 1.25), run_time=0.45)
            self.until("ça fait", lead=0.05)
            plus = VGroup(bar(EMERALD, 2.6, 0.56), bar(EMERALD, 2.6, 0.56, upright=True)).move_to((SAFE_X, y, 0))
            self.sfx("whoosh_soft")
            self.play(
                FadeOut(times, scale=0.3, rate_func=EARLY),
                Transform(left, plus[0], rate_func=FALL),
                Transform(right, plus[1], path_arc=-PI / 2, rate_func=FALL),
                run_time=0.45,
            )
            self.sfx("clack")
            sign = VGroup(left, right)
            says = bold("ça fait plus", 62, EMERALD).move_to(EQUATION_POS)
            self.play(
                self._burst(sign, radius=1.6),
                pulse(sign, 1.18),
                FadeOut(words, shift=0.2 * UP, rate_func=EARLY),
                FadeIn(says, shift=0.2 * UP, rate_func=LATE),
                run_time=0.6,
            )
            self._spare("Tu l'as", sign.animate(rate_func=there_and_back).rotate(PI / 14), run_time=0.6)
            self.until("Tu l'as", lead=0.2)
            page, lines = self._notebook()
            self.sfx("swish")
            self.play(
                FadeOut(says, shift=0.2 * UP, rate_func=EARLY),
                FadeIn(page, shift=1.2 * UP),
                Transform(sign, lines[0][4]),
                FadeIn(lines[0][:4], shift=0.2 * RIGHT, rate_func=LATE),
                run_time=0.55,
            )
            rest = [part for line in lines[1:] for part in line]
            self.play(
                LaggedStart(*(FadeIn(p, shift=0.15 * RIGHT) for p in rest), lag_ratio=0.35),
                run_time=self.rt_to("Mais pourquoi", 0.8, high=1.6),
            )
            self.until("Mais pourquoi", lead=0.15)
            ask = bold("?", 330, AMBER).move_to((SAFE_X, -0.75, 0)).set_z_index(6)
            why = bold("Pourquoi ?", 62, AMBER).move_to(EQUATION_POS)
            self.sfx("pop")
            self.play(
                *(FadeOut(m, shift=0.3 * DOWN, rate_func=EARLY) for m in (sign, lines[0][:4], *rest)),
                FadeIn(ask, scale=0.3),
                FadeIn(why, shift=0.2 * UP),
                run_time=0.5,
            )
            self.play(ask.animate(rate_func=there_and_back).rotate(-PI / 18).scale(1.1), run_time=0.7)
            self.play(pulse(why, 1.1), ask.animate(rate_func=there_and_back).rotate(PI / 24), run_time=0.8)
        self.ask = ask

    def _notebook(self) -> tuple[VGroup, list[VGroup]]:
        """Page de cahier où la règle est recopiée quatre fois. Le dernier morceau d'une ligne est son « + »."""
        sheet = RoundedRectangle(
            width=5.2,
            height=4.5,
            corner_radius=0.3,
            fill_color=SURFACE,
            fill_opacity=1,
            stroke_color=BORDER,
            stroke_width=5,
        ).move_to((SAFE_X, -0.8, 0))
        rows = [0.72 - k * 1.02 for k in range(4)]
        rules = VGroup(*(Line((-2.75, y - 0.44, 0), (1.95, y - 0.44, 0)).set_stroke(BORDER, 3) for y in rows))
        lines = []
        for y in rows:
            plus = VGroup(bar(EMERALD, 0.5, 0.12), bar(EMERALD, 0.5, 0.12, upright=True))
            line = VGroup(
                bar(CORAL, 0.5, 0.12), bold("×", 40, MUTED), bar(CORAL, 0.5, 0.12), bold("=", 46), plus
            ).arrange(RIGHT, buff=0.38)
            lines.append(line.move_to((SAFE_X, y, 0)))
        return VGroup(sheet, rules), lines

    # ========================= ACTE 2 : l'idée =========================

    def beat_02_dette(self) -> None:
        ladder, frame = self.ladder, self.frame = Ladder(-5, 3), person_frame()
        unknown = money_card(None, 3.6, 1.3).move_to((SAFE_X, -0.6, 0))
        with self.say(VOIX[2]):
            self.play(*self.exits(self.title, self.ask), pulse(self.ask, 0.88), run_time=0.5)
            self.until("pense à", lead=0.3)
            self.sfx("pop")
            self.play(
                FadeOut(self.ask, scale=0.4, rate_func=LEAVE),
                FadeIn(unknown, scale=0.5, rate_func=ARRIVE),
                *self._title("Une dette", CORAL),
                run_time=0.6,
            )
            self.play(pulse(unknown, 1.1), run_time=self.rt_to("Tu n'as", 0.6, high=0.8))
            self.until("Tu n'as", lead=0.3)
            debt = money_card(None).move_to(WAITING)
            total = self._total("0 €", TEXT)
            self.sfx("swish")
            self.play(
                Transform(unknown, debt),
                FadeIn(frame, shift=0.5 * UP, rate_func=ARRIVE),
                FadeIn(ladder, shift=0.7 * RIGHT, rate_func=ARRIVE),
                FadeIn(total, shift=0.2 * UP, rate_func=LATE),
                run_time=0.7,
            )
            if self.time_to("tu dois") > 0.65:
                self.play(pulse(total[1], 1.3), run_time=0.5)
            self.until("tu dois", lead=0.1)
            debt = money_card(-2).move_to(WAITING)
            pal = friend().move_to((SIDE_X + 1.1, 0.8, 0))
            self.sfx("tick")
            self.play(FadeOut(unknown[2], rate_func=EARLY), FadeIn(debt[2], scale=1.6, rate_func=LATE), run_time=0.4)
            self.remove(*unknown.get_family())
            self._whole(debt)
            self.until("à un ami", lead=0.25)
            self.sfx("pop")
            self.play(
                debt.animate(rate_func=FALL).move_to(SLOTS[0]),
                FadeIn(pal, shift=0.5 * LEFT, rate_func=LATE),
                run_time=0.55,
            )
            self.until("ton total", lead=0.2)
            self._ticks(2, 0.8)
            minus = self._total(f"{MINUS}2 €", CORAL)
            self.play(
                ladder.go(-2),
                Transform(total[0], minus[0]),
                FadeOut(total[1], shift=0.2 * DOWN, rate_func=EARLY),
                FadeIn(minus[1], shift=0.2 * DOWN, rate_func=LATE),
                run_time=0.8,
            )
            total = VGroup(total[0], minus[1])
            self.play(pulse(total[1], 1.25), pulse(debt, 1.06), run_time=self.rt_to("C'est un", 0.7, high=0.8))
            self.until("C'est un", lead=0.2)
            below = self._zone(ladder)
            self.play(FadeIn(below, scale=0.95), *self._title("Un nombre négatif", CORAL), run_time=0.6)
            self.until("plus petit", lead=0.2)
            self.sfx("clack")
            self.eq = tex(("-2", CORAL), "<", "0")
            self.play(*self._out(total), FadeIn(self.eq, shift=0.2 * UP, rate_func=LATE), run_time=0.5)
            self.play(pulse(self.eq[1], 1.35), run_time=0.5)
            self.play(ladder.nod(), run_time=0.8)
        self.debt, self.pal, self.below = debt, pal, below

    def _total(self, amount: str, color: str) -> VGroup:
        """« ton total : 0 € », à la place de l'équation."""
        return (
            VGroup(bold("ton total :", 44, MUTED), bold(amount, 60, color))
            .arrange(RIGHT, buff=0.28)
            .move_to(EQUATION_POS)
        )

    def _zone(self, ladder: Ladder) -> VGroup:
        """Tout ce qui est sous zéro."""
        top, bottom = ladder.zero - 0.27, ladder.y(ladder.low) - 0.26
        box = RoundedRectangle(
            width=2.66, height=top - bottom, corner_radius=0.2, fill_color=CORAL, fill_opacity=0.17, stroke_width=0
        ).move_to((-2.12, (top + bottom) / 2, 0))
        return VGroup(box, bold("négatifs", 25, CORAL).move_to((-1.47, ladder.y(-3.6), 0))).set_z_index(-4)

    def beat_03_opposes(self) -> None:
        ladder, debt = self.ladder, self.debt
        with self.say(VOIX[3]):
            gain = money_card(2).move_to(WAITING)
            self.sfx("pop")
            self._write(
                tex(("-2", CORAL), "+", ("2", CYAN)),
                {0: 0},
                *self._out(self.pal, self.below),
                FadeIn(gain, shift=0.4 * DOWN, rate_func=LATE),
                *self._title("Tu gagnes 2 €"),
                run_time=0.55,
            )
            self.until("tu rembourses", lead=0.35)
            self._ticks(2, 0.7)
            self.play(gain.animate(rate_func=FALL).move_to(SLOTS[1]), ladder.go(0), run_time=0.7)
            zero = money_card(2).move_to((SIDE_X, -1.6, 0))
            zero[0].set_stroke(TEXT).set_fill(shade(MUTED, 0.7))
            zero[1].become(bold("total", 25, MUTED).move_to(zero[1], aligned_edge=LEFT))
            zero[2].become(bold("0 €", 44).move_to(zero[2], aligned_edge=RIGHT))
            self.until("tu reviens", lead=0.1)
            self.sfx("clack")
            self._write(
                tex(("-2", CORAL), "+", ("2", CYAN), "=", "0"),
                {0: 0, 1: 1, 2: 2},
                debt.animate(rate_func=FALL).move_to(zero).set_opacity(0),
                gain.animate(rate_func=FALL).move_to(zero).set_opacity(0),
                FadeIn(zero, scale=1.1, rate_func=LATE),
                run_time=0.5,
            )
            self.remove(*debt.get_family(), *gain.get_family())
            self.play(pulse(zero, 1.08), pulse(self.eq[4], 1.3), run_time=self.rt_to("Deux et", 0.7, high=0.9))
            self.until("Deux et", lead=0.15)
            self.sfx("swish")
            # Les deux nombres échangent leur place, l'un par-dessus le « + », l'autre par-dessous.
            swapped = tex(("2", CYAN), "+", ("(", CORAL), ("-2", CORAL), (")", CORAL), "=", "0")
            old, self.eq = self.eq, swapped
            self.play(
                *(ReplacementTransform(old[a], swapped[b], path_arc=-PI) for a, b in ((0, 3), (2, 0))),
                *(ReplacementTransform(old[a], swapped[b]) for a, b in ((1, 1), (3, 5), (4, 6))),
                *(FadeIn(swapped[k], rate_func=LATE) for k in (2, 4)),
                run_time=0.7,
            )
            self._whole(swapped)
            self.until("s'annulent", lead=0.1)
            self.play(pulse(swapped[0], 1.25), pulse(VGroup(*swapped[2:5]), 1.25), pulse(zero, 1.06), run_time=0.6)
            self.until("ce sont", lead=0.2)
            arrows = VGroup(self._reach(ladder, 2), self._reach(ladder, -2))
            self.sfx("swish")
            self.play(
                FadeIn(arrows[0], shift=0.3 * UP),
                FadeIn(arrows[1], shift=0.3 * DOWN),
                *self._title("Opposés"),
                run_time=0.5,
            )
            self.play(
                pulse(ladder.labels[2 - ladder.low], 1.5), pulse(ladder.labels[-2 - ladder.low], 1.5), run_time=0.6
            )
            self.play(LaggedStart(*(pulse(a[2], 1.3) for a in arrows), lag_ratio=0.3), run_time=0.6)
        self.arrows, self.zero = arrows, zero

    def _reach(self, ladder: Ladder, value: int) -> VGroup:
        """Flèche de zéro à `value`, au bord du curseur, avec sa longueur."""
        sign, color = (1, CYAN) if value > 0 else (-1, CORAL)
        x, start, end = -1.75, ladder.zero + sign * 0.32, ladder.y(value)
        shaft = Line((x, start, 0), (x, end - sign * 0.1, 0)).set_stroke(color, 7)
        tip = VGroup(*(Line((x, end, 0), (x + s * 0.15, end - sign * 0.17, 0)) for s in (-1, 1))).set_stroke(color, 7)
        return VGroup(shaft, tip, bold("2", 34, color).move_to((x + 0.36, (start + end) / 2, 0)))

    def beat_04_ordre(self) -> None:
        ladder = self.ladder
        with self.say(VOIX[4]):
            debt = money_card(-2).scale(0.8).move_to((SIDE_X, -1.6, 0))
            self.sfx("pop")
            self.play(
                *self._out(self.arrows, self.eq),
                FadeOut(self.zero, rate_func=LEAVE),
                FadeIn(debt, scale=0.7, rate_func=ARRIVE),
                ladder.go(-2),
                *self._title("Dette plus grande", CORAL),
                run_time=0.55,
            )
            self.remove(*self.zero.get_family())
            self.eq = None
            for k, value in enumerate((-3, -4, -5)):
                bigger = money_card(value).scale(debt.width / 3).move_to(debt)
                self.remove(debt)
                self.add(bigger)
                debt = bigger
                self.sfx("tick")
                below = tex((f"{value}", CORAL), "<", ("-2", CORAL))
                self._write(
                    below,
                    {1: 1, 2: 2},
                    debt.animate.scale_to_fit_width(2.6 + 0.25 * k),
                    ladder.go(value),
                    run_time=0.45,
                )
            self.until("moins cinq", lead=0.1)
            mark = ladder.mark(-2, TEXT)
            self.sfx("clack")
            self.play(pulse(self.eq[0], 1.3), pulse(ladder.labels[0], 1.4), run_time=0.45)
            self.until("plus petit", lead=0.1)
            self.play(pulse(self.eq[1], 1.4), pulse(debt, 1.05), run_time=0.6)
            self.play(
                pulse(self.eq[2], 1.3), pulse(ladder.labels[-2 - ladder.low], 1.4), FadeIn(mark, scale=3), run_time=0.5
            )
            self.play(ladder.nod(0.2), run_time=0.7)
        self.debt, self.marks = debt, [mark]

    # ========================= ACTE 3 : la règle générale =========================

    def beat_05_ajouter(self) -> None:
        if not hasattr(self, "debt"):
            self._resume(-5)
            self.debt, self.marks = money_card(-5).move_to((SIDE_X, -1.6, 0)), []
            self.add(self.debt)
        ladder = self.ladder
        with self.say(VOIX[5]):
            debt = money_card(-5).move_to(WAITING)
            self.sfx("whoosh_soft")
            self.play(
                *self._out(*self.marks, *([self.eq] if getattr(self, "eq", None) else [])),
                Transform(self.debt, debt),
                ladder.go(0),
                *self._title("Additionner", AMBER),
                run_time=0.8,
            )
            self.remove(*self.debt.get_family())
            self._whole(debt)
            self.eq = None
            self.until("ajouter un", lead=0.25)
            more = pill("ajouter", AMBER, 28).move_to(debt.get_corner(UP + RIGHT) + np.array([-0.75, 0.13, 0]))
            self.sfx("pop")
            self._write(tex(("+", AMBER), ("(-5)", CORAL)), None, FadeIn(more, scale=0.5), run_time=0.45)
            self.play(
                VGroup(debt, more).animate(rate_func=there_and_back).shift(0.3 * DOWN),
                run_time=self.rt_to("c'est ajouter", 0.8),
            )
            self.until("c'est ajouter", lead=0.05)
            self.play(pulse(debt[1], 1.25), pulse(more, 1.1), run_time=0.6)
            self.play(pulse(self.eq, 1.1), run_time=self.rt_to("Tu as trois", 0.7, high=0.8))
            self.until("Tu as trois", lead=0.15)
            gain = money_card(3).move_to(SLOTS[0])
            self.sfx("pop")
            debt.set_z_index(3)  # elle passera devant l'argent
            whole = tex(("3", CYAN), ("+", AMBER), ("(-5)", CORAL))
            self._write(whole, {0: 1, 1: 2}, FadeIn(gain, shift=0.4 * RIGHT), ladder.go(3), run_time=0.6)
            self.until("tu en dois", lead=0.1)
            span = self.rt_to("trois plus", 0.75, low=0.8)
            self._ticks(5, span)
            self.play(
                FadeOut(more, rate_func=rate_functions.squish_rate_func(SMOOTH, 0, 0.2)),
                debt.animate(rate_func=EASE_OUT).move_to(SLOTS[1]),
                ladder.go(-2),
                run_time=span,
            )
            self.until("trois plus", lead=0.1)
            self.play(pulse(self.eq[0], 1.3), pulse(gain, 1.06), run_time=0.45)
            self.play(pulse(self.eq[2], 1.2), pulse(debt, 1.06), run_time=0.45)
            self.until("ça fait", lead=0.15)
            self.sfx("clack")
            full = tex(("3", CYAN), ("+", AMBER), ("(-5)", CORAL), "=", ("-2", CORAL))
            self._write(full, {0: 0, 1: 1, 2: 2}, run_time=0.45)
            self.play(pulse(self.eq[4], 1.3), ladder.nod(0.2), run_time=0.8)
        self.gain, self.debt = gain, debt

    def beat_06_enlever(self) -> None:
        ladder, gain, debt = self.ladder, self.gain, self.debt
        with self.say(VOIX[6]):
            less = pill("enlever", AMBER, 28).move_to(debt.get_corner(UP + RIGHT) + np.array([-0.75, 0.13, 0]))
            self.play(
                *self._out(self.eq),
                FadeIn(less, scale=0.5, rate_func=LATE),
                *self._title("Soustraire", AMBER),
                run_time=0.6,
            )
            self.eq = None
            self.sfx("pop")
            parts = [("-2", CORAL), ("-", AMBER), "(", ("-", CORAL), ("5", CORAL), ")"]
            self._write(tex(*parts), run_time=0.45)
            self._spare("on enlève", pulse(VGroup(*self.eq[2:]), 1.15), run_time=0.7)
            self.until("on enlève", lead=0.1)
            pair = VGroup(debt, less)
            self.play(pair.animate(rate_func=there_and_back).shift(0.14 * UP).scale(1.05), run_time=0.7)
            self._spare("Ton ami", pulse(self.eq[1], 1.6), pulse(less, 1.12), run_time=0.7)
            self.until("Ton ami", lead=0.25)
            pal = friend().move_to((SIDE_X + 0.2, 0.78, 0))
            self.play(FadeIn(pal, shift=0.5 * DOWN), run_time=0.45)
            self.until("annule", lead=0.1)
            strike = slash_over(debt)
            self.sfx("thud")
            self.play(FadeIn(strike, scale=1.6), pulse(pal, 1.15), run_time=0.4)
            self.play(debt.animate.set_opacity(0.45), run_time=0.4)
            self.until("tu gardes", lead=0.05)
            self.play(pulse(gain, 1.09), run_time=0.7)
            self.until("tu passes", lead=0.25)
            self.sfx("swish")
            gone = VGroup(debt, strike, less)
            self.play(gone.animate(rate_func=FALL).shift(3.4 * RIGHT).set_opacity(0), run_time=0.4)
            self.remove(*gone.get_family())
            span = self.rt_to("à trois", 1, low=0.7)
            self._ticks(5, span)
            self.play(ladder.go(3), pulse(pal, 1.1), run_time=span)
            self.sfx("lock_click")
            self._write(tex(*parts, "=", ("3", CYAN)), {k: k for k in range(6)}, run_time=0.45)
            self.play(pulse(self.eq[7], 1.3), run_time=0.6)
        self.pal = pal

    def beat_07_oppose(self) -> None:
        ladder = self.ladder
        with self.say(VOIX[7]):
            climb = ladder.jump(-2, 3, "+5")
            rows = self._same("enlever", f"{MINUS}5", "ajouter", "5")
            self.play(
                *self._out(self.pal, self.gain, shift=0.3 * UP),
                FadeIn(rows[0], scale=0.8, rate_func=LATE),
                *self._title("Enlever une dette = monter", AMBER),
                run_time=0.55,
            )
            self.until("t'a fait", lead=0.2)
            self.sfx("whoosh_soft")
            self.play(FadeIn(climb, shift=0.6 * UP), run_time=0.5)
            self.until("monter de", lead=0.15)
            self.sfx("clack")
            new = tex(("-2", CORAL), ("+", AMBER), ("5", CYAN), "=", ("3", CYAN))
            self._write(new, {0: 0, 1: 1, 3: 1, 4: 2, 6: 3, 7: 4}, FadeIn(rows[1:], scale=0.8), run_time=0.6)
            self._spare("En général", pulse(new[1], 1.4), pulse(climb[2], 1.25), run_time=0.6)
            self.until("En général", lead=0.2)
            general = self._same("soustraire", "b", "ajouter", f"{MINUS}b")
            self.play(
                FadeOut(climb, rate_func=EARLY),
                *(Transform(rows[k][0], general[k][0]) for k in (0, 2)),
                *(FadeOut(rows[k][1], shift=0.2 * UP, rate_func=EARLY) for k in (0, 2)),
                *(FadeIn(general[k][1], shift=0.2 * UP, rate_func=LATE) for k in (0, 2)),
                *self._title("La règle", EMERALD),
                run_time=0.6,
            )
            self.remove(*rows.get_family())
            rows = VGroup(VGroup(rows[0][0], general[0][1]), rows[1], VGroup(rows[2][0], general[2][1]))
            self._whole(rows)
            self.eq, old = None, self.eq
            self.eq = tex("a", ("-", AMBER), "b")
            self.play(
                FadeOut(old, shift=0.2 * UP, rate_func=EARLY),
                FadeIn(self.eq, shift=0.2 * UP, rate_func=LATE),
                run_time=0.5,
            )
            self.play(pulse(rows[0], 1.06), run_time=self.rt_to("c'est ajouter", 0.7, high=0.9))
            self.until("c'est ajouter", lead=0.2)
            self.sfx("lock_click")
            goal = tex("a", ("-", AMBER), "b", "=", "a", ("+", AMBER), "(-b)")
            self._write(goal, {0: 0, 1: 1, 2: 2}, pulse(rows[2], 1.08), run_time=0.5)
            self.play(pulse(goal[6], 1.25), self._burst(goal[5], radius=0.6), run_time=0.7)
        self.rows = rows

    def _same(self, verb: str, value: str, other: str, result: str) -> VGroup:
        """« enlever −5 » = « ajouter 5 », l'un sous l'autre dans le cadre."""

        def row(word: str, number: str, y: float, color: str) -> VGroup:
            box = RoundedRectangle(
                width=2.95,
                height=0.92,
                corner_radius=0.2,
                fill_color=SURFACE,
                fill_opacity=1,
                stroke_color=color,
                stroke_width=4,
            ).move_to((SIDE_X, y, 0))
            words = VGroup(bold(word, 30, AMBER), bold(number, 46)).arrange(RIGHT, buff=0.22)
            return VGroup(box, words.move_to(box))

        return VGroup(
            row(verb, value, -0.85, MUTED),
            bold("=", 48).move_to((SIDE_X, -1.62, 0)),
            row(other, result, -2.37, EMERALD),
        )

    # --- La multiplication ------------------------------------------------------------

    def _product(self, factor: int, result: str | None = "") -> Mobject:
        """(−2) × factor = −2 × factor. `result` à None : sans résultat."""
        value = -2 * factor
        parts = [("(-2)", CORAL), TIMES, (f"({factor})" if factor < 0 else f"{factor}", AMBER)]
        if result is None:
            return tex(*parts)
        return tex(*parts, "=", (f"{value}", CORAL if value < 0 else EMERALD if value > 0 else TEXT))

    def _count(self, number: int) -> Mobject:
        """Nombre de dettes ajoutées (ou enlevées, s'il est négatif)."""
        return pill(f"{signed(number, plus=True)} dette{'s' if abs(number) > 1 else ''}", AMBER, 44).move_to(WAITING)

    def _swap_count(self, number: int) -> list[Animation]:
        old, self.count = self.count, self._count(number)
        return [FadeOut(old, scale=0.8, rate_func=EARLY), FadeIn(self.count, scale=1.2, rate_func=LATE)]

    def _leave_mark(self, value: int) -> Animation:
        dot = self.ladder.mark(value)
        self.marks.append(dot)
        return FadeIn(dot, scale=3)

    def beat_08_multiplier(self) -> None:
        if not hasattr(self, "rows"):
            self._resume(3)
            self.rows = VGroup()
        old = self.ladder
        ladder = self.ladder = Ladder(-6, 6, step=2, top=1.12, plus=True)
        self.marks = []
        self.debts = [mini_debt().move_to((x, y, 0)) for y in ROWS[1:] for x in COLUMNS]
        with self.say(VOIX[8]):
            self.sfx("whoosh_soft")
            self.play(
                *self._out(self.rows, *([self.eq] if getattr(self, "eq", None) else [])),
                FadeOut(old, shift=0.5 * LEFT, rate_func=LEAVE),
                FadeIn(ladder, shift=0.5 * RIGHT, rate_func=ARRIVE),
                *self._title("Multiplier", AMBER),
                run_time=0.7,
            )
            big = bold("×", 210, AMBER).move_to((SIDE_X, -1.62, 0))
            self.sfx("pop")
            self.play(FadeIn(big, scale=0.4), run_time=0.4)
            self.eq = None
            self.until("Tu as plein", lead=0.35)
            self.sfx("tick")
            self.sfx("tick", time_offset=0.3)
            self._rewrite(tex(("(-2)", CORAL)))
            self.play(
                FadeOut(big, scale=0.4, rate_func=EARLY),
                FadeIn(self.eq, shift=0.2 * UP),
                LaggedStart(*(FadeIn(d, shift=0.4 * DOWN) for d in self.debts), lag_ratio=0.12),
                run_time=self.rt_to("Si on", 0.75, low=0.8, high=1.4),
            )
            for d in self.debts:
                self._whole(d)
            tag = pill("changement", TEXT, 24).move_to((-2.22, 1.53, 0))
            self.until("Si on", lead=0.3)
            self.count = self._count(3)
            self.sfx("pop")
            self.play(FadeIn(self.count, scale=0.5), FadeIn(tag, shift=0.2 * DOWN), run_time=0.45)
            added = [mini_debt().move_to((x, ROWS[0], 0)) for x in COLUMNS]
            self.until("trois", lead=0.1)
            self.sfx("clack")
            self.play(
                LaggedStart(*(FadeIn(d, shift=0.8 * DOWN, rate_func=FALL) for d in added), lag_ratio=0.25), run_time=0.6
            )
            for d in added:
                self._whole(d)
            span = self.rt_to("moins six", 1, low=0.6)
            self._ticks(3, span)
            self.play(ladder.go(-6), *(pulse(d, 1.08) for d in added), run_time=span)
            self.play(self._leave_mark(-6), pulse(ladder.labels[0], 1.5), run_time=0.45)
            self.until("c'est moins", lead=0.2)
            self._write(self._product(3, None), {0: 0}, run_time=0.45)
            self.until("trois", lead=0.05)
            self.play(pulse(self.eq[2], 1.4), pulse(self.count, 1.08), run_time=0.45)
            self.sfx("lock_click")
            self._write(self._product(3), {0: 0, 1: 1, 2: 2}, run_time=0.45)
        self.added, self.tag = added, tag

    def _step(self, factor: int, card: Mobject, run_time: float = 0.6) -> None:
        """Une dette de moins : la carte part, le total monte de deux, l'équation suit."""
        self.sfx("tick")
        self.play(
            FadeOut(card, shift=0.7 * UP, rate_func=EASE_OUT),
            self.ladder.go(-2 * factor),
            *self._swap_count(factor),
            *self._rewrite(self._product(factor), {0: 0, 1: 1, 3: 3}),
            run_time=run_time,
        )
        self._whole(self.eq)
        self.play(self._leave_mark(-2 * factor), pulse(self.eq[4], 1.3), run_time=0.4)

    def beat_09_monter(self) -> None:
        ladder = self.ladder
        with self.say(VOIX[9]):
            self.play(pulse(self.count, 1.1), *self._title("Une dette de moins…", AMBER), run_time=0.5)
            steps = ((2, "deux", "Une seule"), (1, "Une seule", "Zéro"), (0, "Zéro", "À chaque"))
            for factor, words, then in steps:
                self.until(words, lead=0.25)
                self._step(factor, self.added[factor], self.rt_to(then, 0.4, high=0.6))
                self._spare(
                    then,
                    LaggedStart(*(pulse(d, 1.08) for d in (self.added[:factor] or self.debts[:3])), lag_ratio=0.3),
                    run_time=0.5,
                )
            self.until("À chaque", lead=0.1)
            jumps = [ladder.jump(v, v + 2, "+2") for v in (-6, -4, -2)]
            for k, jump in enumerate(jumps):
                self.sfx("tick")
                title = self._title("… et ça monte de 2", AMBER) if k == 0 else []
                self.play(FadeIn(jump, shift=0.3 * UP), *title, run_time=0.45)
            self.play(LaggedStart(*(pulse(j[2], 1.3) for j in jumps), lag_ratio=0.4), run_time=0.8)
            # L'étape d'après se devine déjà.
            self.next = bold("?", 40, AMBER).move_to((AXIS_X + 0.45, ladder.y(2), 0))
            self.sfx("pop")
            self.play(FadeIn(self.next, shift=0.5 * UP), run_time=0.45)
            self.play(pulse(self.next, 1.35), run_time=0.6)
        self.jumps = jumps

    def beat_10_moins_un(self) -> None:
        ladder = self.ladder
        with self.say(VOIX[10]):
            self.play(pulse(self.eq[2], 1.3), pulse(self.count, 1.08), run_time=0.45)
            self.until("moins un", lead=0.2)
            self.sfx("pop")
            product = self._product(-1, None)
            self._write(product, {0: 0, 1: 1}, *self._title("Et après zéro ?", AMBER), run_time=0.5)
            self.until("au lieu", lead=0.1)
            chosen = self.debts[2]
            self.play(*self._swap_count(-1), pulse(chosen, 1.1), run_time=0.5)
            self.until("on t'en enlève", lead=0.25)
            self.sfx("swish")
            lifted = chosen.copy().move_to((COLUMNS[2], ROWS[0], 0)).scale(1.08)
            lifted[0].set_stroke(AMBER, 6)
            self.play(Transform(chosen, lifted), run_time=0.6)
            self.play(pulse(chosen, 1.1), run_time=0.45)
            self.until("Ton total", lead=0.1)
            self.sfx("tick")
            self.play(
                FadeOut(chosen, shift=0.8 * UP),
                FadeOut(self.next, rate_func=EARLY),
                ladder.go(2),
                *self._rewrite(self._product(-1), {0: 0, 1: 1, 2: 2}),
                run_time=0.7,
            )
            self._whole(self.eq)
            self.remove(*chosen.get_family())
            jump = ladder.jump(0, 2, "+2")
            self.jumps.append(jump)
            self.play(self._leave_mark(2), FadeIn(jump, shift=0.3 * UP), pulse(self.eq[4], 1.3), run_time=0.5)

    def beat_11_declic(self) -> None:
        ladder = self.ladder
        with self.say(VOIX[11]):
            self.play(*self._swap_count(-3), *self._title("Trois dettes enlevées", EMERALD), run_time=0.5)
            for factor, card in ((-2, self.debts[1]), (-3, self.debts[0])):
                if factor == -3:
                    self.until("il monte", lead=0.1)
                value = -2 * factor
                self.sfx("tick")
                jump = ladder.jump(value - 2, value, "+2")
                self.jumps.append(jump)
                self.play(
                    FadeOut(card, shift=1.2 * UP),
                    ladder.go(value),
                    *self._rewrite(self._product(factor), {0: 0, 1: 1, 3: 3}),
                    run_time=0.6,
                )
                self._whole(self.eq)
                self.remove(*card.get_family())
                self.play(self._leave_mark(value), FadeIn(jump, shift=0.3 * UP), run_time=0.4)
            self.until("Moins deux", lead=0.05)
            self.play(pulse(self.eq[0], 1.25), run_time=0.6)
            self.until("moins trois", lead=0.1)
            self.play(pulse(self.eq[2], 1.25), pulse(self.count, 1.08), run_time=0.6)
            self.until("ça fait six", lead=0.1)
            self.sfx("lock_click")
            self.play(pulse(self.eq[4], 1.6), self._burst(self.eq[4], radius=0.6), run_time=0.6)
            self.until("voilà", lead=0.15)
            y = -1.55
            left, right = (
                bar(CORAL, 1.1, 0.26).move_to((SIDE_X - 0.85, y, 0)),
                bar(CORAL, 1.1, 0.26).move_to((SIDE_X + 0.85, y, 0)),
            )
            self.play(
                *self._out(*self.debts, self.count),
                FadeIn(left, shift=0.4 * RIGHT, rate_func=LATE),
                FadeIn(right, shift=0.4 * LEFT, rate_func=LATE),
                *self._title("Moins par moins : plus", EMERALD),
                run_time=0.6,
            )
            self.until("ça fait", lead=0.05)
            plus = VGroup(bar(EMERALD, 2.0, 0.44), bar(EMERALD, 2.0, 0.44, upright=True)).move_to((SIDE_X, y, 0))
            self.play(
                Transform(left, plus[0], rate_func=FALL),
                Transform(right, plus[1], path_arc=-PI / 2, rate_func=FALL),
                run_time=0.4,
            )
            self.sfx("chime_warm")
            self.plus = VGroup(left, right)
            self.play(self._burst(self.plus, radius=1.3), pulse(self.plus, 1.18), run_time=0.6)
            self.play(self.plus.animate(rate_func=there_and_back).rotate(PI / 14), run_time=0.7)

    # ========================= ACTE 4 : application =========================

    def _sign_row(self, y: float, first: int, second: int, note: str) -> VGroup:
        """Une règle des signes : carte, signes, et ce qu'elle veut dire avec des dettes."""
        result = first * second
        color = EMERALD if result > 0 else CORAL

        def sign(value: int) -> VGroup:
            shade_ = CYAN if value > 0 else CORAL
            parts = [bar(shade_, 0.5, 0.13)] + ([bar(shade_, 0.5, 0.13, upright=True)] if value > 0 else [])
            return VGroup(*parts)

        box = RoundedRectangle(
            width=6.0,
            height=1.12,
            corner_radius=0.24,
            fill_color=SURFACE,
            fill_opacity=1,
            stroke_color=color,
            stroke_width=4,
        ).move_to((SAFE_X, y, 0))
        answer = sign(result).set_fill(color).scale(1.25)
        xs = (-2.85, -2.2, -1.55, -0.92, -0.2)
        parts = (sign(first), bold("×", 38, MUTED), sign(second), bold("=", 44), answer)
        signs = VGroup(*(p.move_to((x, y, 0)) for p, x in zip(parts, xs, strict=True)))
        words = VGroup(bold("dettes", 30, color), bold(note, 30, color)).arrange(DOWN, buff=0.1).move_to((1.5, y, 0))
        return VGroup(box, signs, words)

    def beat_12_signes(self) -> None:
        if not hasattr(self, "plus"):
            self._resume(3)
            self.plus = VGroup(bar(EMERALD, 2.0, 0.44), bar(EMERALD, 2.0, 0.44, upright=True)).move_to(
                (SIDE_X, -1.55, 0)
            )
            self.add(self.plus)
        rows = [
            self._sign_row(0.75, -1, -1, "enlevées"),
            self._sign_row(-0.52, 1, -1, "ajoutées"),
            self._sign_row(-1.79, -1, 1, "ajoutées"),
        ]
        with self.say(VOIX[12]):
            first = rows[0]
            self.plus.set_z_index(3)
            self.sfx("whoosh_soft")
            self.play(
                *self.exits(self.title, self.plus, rate_func=LEAVE),
                Transform(self.plus, first[1][4]),
                FadeIn(first[0], shift=0.4 * UP, rate_func=LATE),
                FadeIn(first[1][:4], shift=0.4 * UP, rate_func=LATE),
                FadeIn(first[2], shift=0.4 * UP, rate_func=LATE),
                *self._title("La règle des signes", TEXT),
                run_time=0.8,
            )
            self.remove(*self.plus.get_family())
            self._whole(first)
            self.eq = None
            self.until("tous les", lead=0.2)
            self._write(tex(("(-a)", CORAL), TIMES, ("(-b)", CORAL), "=", ("a \\times b", EMERALD)), run_time=0.5)
            self.play(pulse(first, 1.03), run_time=self.rt_to("Et plus", 0.7, high=0.8))
            self.until("Et plus", lead=0.1)
            self.sfx("pop")
            self.play(FadeIn(VGroup(rows[1][0], rows[1][1][:4]), shift=0.4 * UP), run_time=0.45)
            self.until("ou moins", lead=0.1)
            self.sfx("pop")
            self.play(FadeIn(VGroup(rows[2][0], rows[2][1][:4]), shift=0.4 * UP), run_time=0.45)
            self.until("ça fait", lead=0.1)
            self.sfx("tick")
            self.play(*(FadeIn(r[1][4], scale=2) for r in rows[1:]), run_time=0.4)
            self.until("on ajoute", lead=0.2)
            self.play(*(FadeIn(r[2], shift=0.2 * LEFT) for r in rows[1:]), run_time=0.4)
            for r in rows[1:]:
                self._whole(r)
            also = pill("pour diviser aussi", TEXT, 32).move_to((SAFE_X, -2.86, 0))
            share = tex(("(-6)", CORAL), "\\div", ("(-2)", CORAL), "=", ("3", EMERALD))
            self._write(share, {3: 3}, FadeIn(also, shift=0.3 * UP), run_time=0.45)
            self.play(
                LaggedStart(*(pulse(r[2], 1.1) for r in rows[1:]), pulse(also, 1.04), lag_ratio=0.3), run_time=0.8
            )

    def beat_13_attention(self) -> None:
        ladder, frame = self.ladder, self.frame = Ladder(-5, 3), person_frame()
        with self.say(VOIX[13]):
            self.eq = None
            self.sfx("whoosh_soft")
            self.play(
                *self.exits(self.title, rate_func=SMOOTH, shift=8 * LEFT),
                FadeIn(ladder, shift=8 * LEFT),
                FadeIn(frame, shift=8 * LEFT),
                *self._title("Attention !", CORAL),
                run_time=0.8,
            )
            self._write(tex(("-2", CORAL), ("-3", CORAL)), run_time=0.4)
            self.until("ce n'est pas", lead=0.35)
            wrong = tex(("-2", CORAL), ("-3", CORAL), "=", ("5", MUTED))
            times = bold("×", 210, MUTED).move_to((SIDE_X, -1.62, 0))
            self._write(wrong, {0: 0, 1: 1}, FadeIn(times, scale=0.5), run_time=0.45)
            strikes = VGroup(slash_over(times, CORAL), slash_over(wrong[3], CORAL))
            self.sfx("thud")
            self.play(FadeIn(strikes, scale=1.5), run_time=0.4)
            self.play(VGroup(times, strikes[0]).animate(rate_func=wiggle).shift(0.12 * RIGHT), run_time=0.6)
            self.until("Tu dois", lead=0.5)
            self._write(
                tex(("-2", CORAL), ("-3", CORAL)),
                {0: 0, 1: 1},
                *self._out(times, strikes, shift=0.6 * DOWN),
                run_time=0.4,
            )
            for value, slot, words, total in ((-2, 0, "deux euros", -2), (-3, 1, "puis encore", -5)):
                self.until(words, lead=0.3)
                debt = money_card(value)
                self.sfx("clack")
                span = self.rt_to("puis encore" if slot == 0 else "ça fait", 0.75, high=0.9)
                self._ticks(-value, span)
                self.play(
                    FadeIn(debt.move_to(SLOTS[slot]), shift=0.8 * DOWN, rate_func=EASE_OUT),
                    pulse(self.eq[slot], 1.3),
                    ladder.go(total),
                    run_time=span,
                )
            self.until("ça fait", lead=0.15)
            self.sfx("lock_click")
            self._write(tex(("-2", CORAL), ("-3", CORAL), "=", ("-5", CORAL)), {0: 0, 1: 1}, run_time=0.45)
            self.play(pulse(self.eq[3], 1.35), ladder.nod(0.2), run_time=0.8)

    def beat_14_image_finale(self) -> None:
        card, months = subscription(), calendar()
        with self.say(VOIX[14]):
            self.sfx("swish")
            self.play(
                *(self.exits(self.title, rate_func=SMOOTH, shift=8 * LEFT) if self.title else []),
                FadeIn(card, shift=8 * LEFT),
                *(FadeIn(m[:2], shift=8 * LEFT) for m in months),
                *self._title("Un abonnement"),
                run_time=0.8,
            )
            self.eq = None
            self.play(pulse(card, 1.04), run_time=self.rt_to("c'est moins", 0.7))
            self.until("c'est moins", lead=0.1)
            for k in range(4):
                self.sfx("tick", time_offset=0.25 * k)
            self.play(
                *self._rewrite(tex(("(-10)", CORAL), font_size=54)),
                LaggedStart(*(FadeIn(m[2], shift=0.4 * DOWN) for m in months), lag_ratio=0.18),
                run_time=self.rt_to("Si tu", 0.85, high=1.6),
            )
            self.until("Si tu", lead=0.1)
            strike = slash_over(card, CORAL)
            self.sfx("thud")
            self.play(
                FadeIn(strike, scale=1.3),
                card.animate.set_opacity(0.35),
                *self._title("Tu l'arrêtes", AMBER),
                run_time=0.45,
            )
            self.until("ça fait", lead=0.1)
            product = tex(("(-10)", CORAL), TIMES, ("(-12)", AMBER), font_size=54)
            count = bold("+0 €", 92, EMERALD).move_to((SAFE_X, 0.62, 0))
            appear = FadeIn(count, scale=0.7, rate_func=LATE)
            self._write(product, {0: 0}, *self._out(card, strike), appear, run_time=0.5)
            span = max(self.time_to("cent vingt") - 0.15, 1.2) / 6
            done = []
            for k in range(0, 12, 2):
                pair = months[k : k + 2]
                more = bold(f"+{10 * (k + 2)} €", 92, EMERALD).move_to((SAFE_X, 0.62, 0))
                ticks = VGroup(*(check_mark(size=0.32).move_to(m[2]) for m in pair))
                self.sfx("tick")
                self.remove(count)
                self.add(more)
                self.play(
                    *(FadeOut(m[2], shift=0.5 * UP, rate_func=EARLY) for m in pair),
                    *(m[0].animate.set_stroke(EMERALD) for m in pair),
                    FadeIn(ticks, scale=1.6, rate_func=LATE),
                    run_time=max(span, 0.2),
                )
                done += ticks
                count = more
            self.until("cent vingt", lead=0.1)
            self.sfx("chime_warm")
            full = tex(("(-10)", CORAL), TIMES, ("(-12)", AMBER), "=", ("+120", EMERALD), font_size=54)
            self._write(
                full,
                {0: 0, 1: 1, 2: 2},
                pulse(count, 1.15),
                *self._title("Moins par moins : plus", EMERALD),
                run_time=0.6,
            )
            self.play(self._burst(count, radius=1.7), pulse(self.eq[4], 1.25), run_time=0.7)
            self.play(pulse(count, 1.1), LaggedStart(*(pulse(m, 1.5) for m in done), lag_ratio=0.08), run_time=0.9)
