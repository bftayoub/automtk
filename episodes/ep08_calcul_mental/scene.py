"""Épisode 8 : calculer vite de tête. Le script de référence est dans `script.md`.

Pendant la mise au point, `ACTES=3 manim ...` ne rend que la partie 3 (voir `ACTES`).
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from grille import (
    Countdown,
    Field,
    bold,
    pill,
    price_tag,
    side_mark,
    tex,
    top_mark,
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
    Rotate,
    Transform,
    VGroup,
    rate_functions,
    there_and_back,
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
    LATE,
    MUTED,
    SAFE_X,
    TEXT,
    TITLE_POS,
    Badge,
    card,
    check_mark,
    cross_mark,
    fit_safe,
    shade,
)

VOIX = {
    1: "Tu n'es pas nul en calcul mental, tu n'as juste pas la bonne technique.",
    2: "Par exemple, quatorze fois douze : tu as cinq secondes.",
    3: "Cent soixante-huit. L'astuce : tu fais quatorze fois dix, cent quarante, plus{plusse} deux fois quatorze, vingt-huit.",
    4: "Douze, c'est dix plus{plusse} deux. Donc au lieu de tout faire d'un coup, tu décomposes le calcul en deux calculs faciles.",
    5: "Voilà la première technique : décomposer. On coupe un des nombres en dizaines et en unités. On multiplie chaque morceau par l'autre nombre, puis on additionne.",
    6: "Deuxième technique : arrondir au-dessus, puis enlever ce qu'on a en trop. Pour trente-cinq fois dix-huit, fais trente-cinq fois vingt : sept cents.",
    7: "Mais vingt fois, c'est deux fois de trop. On enlève donc deux fois trente-cinq, soixante-dix : il reste six cent trente.",
    8: "Troisième technique : si un nombre est pair, prends sa moitié, et double l'autre. L'un est divisé par deux, l'autre multiplié par deux : le résultat ne change pas.",
    9: "La moitié de dix-huit, neuf. Le double de trente-cinq, soixante-dix. Soixante-dix fois neuf, encore six cent trente.",
    10: "Laquelle choisir ? Si un nombre finit par cinq et l'autre est pair : moitié et double. Si un nombre est juste sous un nombre rond, comme vingt-huit : arrondis. Sinon, décompose.",
    11: "À toi : vingt-cinq fois seize. Tu as cinq secondes.",
    12: "Quatre cents. Le plus rapide, c'est moitié et double : cinquante fois huit.",
    13: "Dernière astuce, pour les remises. Dix-huit pour cent de cinquante euros, c'est dix-huit fois cinquante, divisé par cent.",
    14: "Et l'ordre ne change rien : c'est aussi cinquante pour cent de dix-huit. La moitié : neuf euros de remise, quarante et un à payer.",
}

ACTES = {
    "1": ("beat_01_promesse", "beat_02_cinq_secondes"),
    "2": ("beat_03_astuce", "beat_04_pourquoi", "beat_05_decomposer"),
    "3": ("beat_06_arrondir", "beat_07_enlever"),
    "4": ("beat_08_moitie_double", "beat_09_encore_630"),
    "5": ("beat_10_choisir", "beat_11_a_toi", "beat_12_quatre_cents"),
    "6": ("beat_13_remise", "beat_14_image_finale"),
}

TIMES = "\\times"
DIV = "\\div"
ZERO = ("0", AMBER)  # le zéro d'une multiplication par dix garde sa couleur jusqu'au résultat
SMALL = {"cell": 0.28, "left": -2.0, "top": 0.55}  # 14 × 12
GAP = 0.3  # entre les dix rangées et les deux autres
BIG = {"cell": 0.145, "left": -2.42, "top": 0.55}  # 35 × 18
RING = (SAFE_X, -1.35, 0)
# Un tableau glisse à gauche pendant que le suivant arrive : l'écran n'est jamais vide.
LEAVE = rate_functions.squish_rate_func(rate_functions.smooth, 0, 0.6)
ARRIVE = rate_functions.squish_rate_func(rate_functions.smooth, 0.25, 1)


def pulse(mob: Mobject, scale: float = 1.12, **kwargs) -> Animation:
    return mob.animate(rate_func=there_and_back, **kwargs).scale(scale)


def flash(rows: Mobject, color: str, **kwargs) -> Animation:
    """Les carreaux s'allument, puis reprennent leur couleur."""
    return rows.animate(rate_func=there_and_back, **kwargs).set_fill(color)


class Ep08CalculMental(ShortScene):
    SHOW_SAFE_ZONE = False

    def construct(self) -> None:
        self.add_ambience()
        for acte in os.getenv("ACTES", "123456"):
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

    def _rewrite(self, new: Mobject, links: dict[int, int] | None = None, arc: float = 0) -> list[Animation]:
        """L'équation devient `new`. `links` : quel morceau de l'ancienne devient quel morceau de la nouvelle.

        Les autres morceaux sortent, puis ceux qui n'ont pas d'origine entrent.
        """
        old, self.eq = getattr(self, "eq", None), new
        if old is None or not self._pieces(old):
            return [FadeIn(new, shift=0.2 * UP, rate_func=LATE)]
        self._whole(old)
        links = links or {}
        moves = [
            ReplacementTransform(part, new[links[k]], path_arc=arc)
            if k in links
            else FadeOut(part, shift=0.2 * UP, rate_func=EARLY)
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

    def _slide(self, old: list[Mobject], *new: Mobject) -> list[Animation]:
        """`old` sort par la gauche, `new` arrive par la droite."""
        return [
            *self._out(*old, shift=2.5 * LEFT, rate_func=LEAVE),
            *(FadeIn(m, shift=2.5 * LEFT, rate_func=ARRIVE) for m in new),
        ]

    def _into_title(self, asked: VGroup, content: str) -> list[Animation]:
        """Le grand calcul et sa réponse montent se ranger dans le titre."""
        goal = asked.copy().scale(0.35).move_to(TITLE_POS).set_opacity(0)
        return [Transform(asked, goal, rate_func=LEAVE), *self._title(content, EMERALD)]

    def _burst(self, mob: Mobject, color: str = EMERALD, radius: float = 0.8) -> Flash:
        return Flash(mob, color=color, flash_radius=radius, line_length=0.28, num_lines=14, line_stroke_width=6)

    def _count_down(self, tracker, *asked: Mobject) -> VGroup:
        """Anneau de cinq secondes. Il démarre quand la voix se tait."""
        ring = Countdown(RING)
        self.sfx("pop")
        self.play(FadeIn(ring.track, scale=0.7), FadeIn(ring.arc, scale=0.7), FadeIn(ring.number, scale=0.5), run_time=0.45)
        while (left := tracker.get_remaining_duration() - 0.45) > 0.3:
            self.play(pulse(VGroup(*asked), 1.06), run_time=min(left, 0.8))
        for second in range(ring.seconds, 0, -1):
            self.remove(ring.number)
            ring.number = ring._digit(second)
            self.sfx("tick")
            self.play(*ring.second(second))
        return VGroup(ring.track, ring.arc, ring.number)

    # ========================= ACTE 1 : l'accroche =========================

    def beat_01_promesse(self) -> None:
        self.title = Badge("Calcul mental", CYAN, 44).move_to(TITLE_POS)
        nul, rest = bold("nul", 84, CORAL), bold("en calcul mental ?", 44)
        words = VGroup(nul, rest).arrange(DOWN, buff=0.28).move_to((SAFE_X, 2.35, 0))
        spots = [(-2.15, 0.35), (1.0, 0.5), (-2.1, -1.1), (1.05, -0.95), (-1.9, -2.5), (1.05, -2.4)]
        sums = ["17 × 6", "35 × 18", "14 × 12", "9 × 28", "25 × 16", "23 × 14"]
        cards = VGroup()
        for spot, content, lean in zip(spots, sums, (0.1, -0.08, -0.07, 0.09, 0.08, -0.1), strict=True):
            cards.add(card(bold(content, 46), padding=0.24, border=MUTED).move_to((*spot, 0)).rotate(lean))
            cards[-1][1].set_z_index(7)
        self.add(self.title, words)
        with self.say(VOIX[1]):
            self.sfx("whoosh_soft")
            self.play(
                LaggedStart(*(FadeIn(c, shift=1.6 * UP, rate_func=EASE_OUT) for c in cards), lag_ratio=0.12),
                run_time=0.9,
            )
            for c in cards:
                self._whole(c)
            slash = Line(nul.get_corner(DOWN + LEFT) + 0.1 * LEFT, nul.get_corner(UP + RIGHT) + 0.1 * RIGHT)
            self.sfx("thud")
            self.play(FadeIn(slash.set_stroke(CORAL, 12), scale=1.8), run_time=0.4)
            self.play(LaggedStart(*(pulse(c, 1.06) for c in cards), lag_ratio=0.15), run_time=self.rt_to("tu n'as", 0.9))
            self.until("tu n'as", lead=0.1)
            good = VGroup(bold("la bonne", 58, EMERALD), bold("technique", 76, EMERALD))
            good.arrange(DOWN, buff=0.2).move_to(words)
            self.sfx("pop")
            self.play(
                *self._out(words, slash), FadeIn(good, shift=0.3 * UP, rate_func=LATE), run_time=self.rt_to("la bonne", 0.9)
            )
            ticks = VGroup(*(check_mark(size=0.42).move_to(c.get_corner(UP + RIGHT) + 0.12 * LEFT).set_z_index(8) for c in cards))
            self.sfx("tick")
            self.play(
                LaggedStart(*(FadeIn(t, scale=2) for t in ticks), lag_ratio=0.18),
                LaggedStart(*(c[0].animate.set_stroke(EMERALD) for c in cards), lag_ratio=0.18),
                run_time=0.9,
            )
            self.play(pulse(good, 1.08), run_time=0.5)
        self.cards, self.ticks = cards, ticks

    def _ask(self, content: str) -> VGroup:
        """Le calcul à faire, en très grand, et son point d'interrogation."""
        parts = VGroup(bold(content, 104, CYAN), bold("= ?", 84)).arrange(DOWN, buff=0.35)
        return parts.move_to((SAFE_X, 1.75, 0))

    def beat_02_cinq_secondes(self) -> None:
        asked = self._ask("14 × 12")
        with self.say(VOIX[2]) as tracker:
            chosen = self.cards[2]
            others = self.stage(chosen, self.title)
            self.sfx("whoosh_soft")
            self.play(
                *(FadeOut(m, rate_func=EARLY) for m in others),
                chosen.animate.move_to((SAFE_X, -0.2, 0)).scale(1.25).rotate(0.07),
                run_time=0.5,
            )
            self.until("quatorze", lead=0.25)
            self.play(
                FadeOut(chosen[0], scale=1.4, rate_func=EARLY),
                ReplacementTransform(chosen[1], asked[0]),
                *self._title("En 5 secondes", AMBER),
                run_time=0.6,
            )
            self.play(FadeIn(asked[1], scale=0.5), run_time=0.4)
            self.until("tu as cinq", lead=0.1)
            self.ring = self._count_down(tracker, *asked)
        self.asked = asked

    # ========================= ACTE 2 : l'idée =========================

    def _small(self) -> Field:
        """14 × 12 : dix rangées, puis deux, un peu plus bas."""
        field = Field(14, 12, **SMALL)
        VGroup(*field[10:]).set_fill(shade(AMBER, 0.2)).shift(GAP * DOWN)
        return field

    def _resume_small(self) -> None:
        """Ce que la partie 1 aurait laissé."""
        if not hasattr(self, "asked"):
            self.asked, self.ring = self._ask("14 × 12"), VGroup(*Countdown(RING))
            self.title = Badge("En 5 secondes", AMBER, 40).move_to(TITLE_POS)
            self.add(self.title, self.asked, self.ring)

    def beat_03_astuce(self) -> None:
        self._resume_small()
        field = self.field = self._small()
        ten, two = VGroup(*field[:10]), VGroup(*field[10:])
        eq = tex(("14", TEXT), TIMES, ("10", CYAN), "+", ("2", AMBER), TIMES, "14")
        answer = bold("= 168", 92, EMERALD).move_to(self.asked[1])
        with self.say(VOIX[3]):
            self.sfx("clack")
            self.play(
                *self._out(self.ring),
                FadeOut(self.asked[1], rate_func=EARLY),
                FadeIn(answer, scale=1.6, rate_func=LATE),
                run_time=0.45,
            )
            self.play(self._burst(answer, radius=1.5), pulse(answer, 1.12), run_time=0.6)
            self.until("L'astuce", lead=0.25)
            top = self.top = top_mark(ten, "14")
            self.play(
                *self._into_title(VGroup(self.asked[0], answer), "14 × 12 = 168"),
                LaggedStart(*(FadeIn(r, shift=0.3 * UP) for r in ten), lag_ratio=0.08),
                FadeIn(top, shift=0.2 * DOWN, rate_func=LATE),
                run_time=max(0.8, self.rt_to("quatorze fois dix", 0.9)),
            )
            self.remove(*self.asked.get_family(), *answer.get_family())
            self._whole(ten)
            self.until("quatorze fois dix", lead=0.15)
            left = side_mark(ten, "10", CYAN)
            self.sfx("tick")
            self.eq = None
            self._write(tex("14", TIMES, ("10", CYAN)), None, FadeIn(left, shift=0.2 * RIGHT), run_time=0.5)
            self.until("cent quarante", lead=0.1)
            many = pill("140", CYAN, 56).move_to(ten)
            self.sfx("pop")
            self.play(FadeIn(many, scale=0.5), flash(ten, CYAN), run_time=0.55)
            self.until("plus", lead=0.1)
            low = side_mark(two, "2", AMBER)
            self.sfx("clack")
            self.play(
                LaggedStart(*(FadeIn(r, shift=0.4 * UP) for r in two), lag_ratio=0.2),
                *self._rewrite(eq, {0: 0, 1: 1, 2: 2}),
                FadeIn(low, shift=0.2 * RIGHT),
                run_time=0.6,
            )
            self._whole(two)
            self._whole(eq)
            self.until("vingt-huit", lead=0.1)
            few = pill("28", AMBER, 34).move_to(two)
            self.sfx("pop")
            self.play(FadeIn(few, scale=0.5), flash(two, AMBER), run_time=0.5)
            self.play(pulse(many, 1.12), pulse(few, 1.12), run_time=0.6)
        self.marks, self.pills = VGroup(left, low), VGroup(many, few)

    def beat_04_pourquoi(self) -> None:
        field = self.field
        ten, two = VGroup(*field[:10]), VGroup(*field[10:])
        whole = Field(14, 12, **SMALL)
        split = field.copy()
        full = side_mark(whole, "12")
        parts = tex("12", "=", ("10", CYAN), "+", ("2", AMBER))
        alone = tex("14", TIMES, "12")
        both = tex("14", TIMES, ("10", CYAN), "+", ("2", AMBER), TIMES, "14")
        with self.say(VOIX[4]):
            # Les deux morceaux se recollent : 12 redevient entier avant de se couper.
            self.sfx("swish")
            self.play(
                *self._out(self.pills, self.marks),
                Transform(field, whole),
                FadeIn(full, rate_func=LATE),
                *self._rewrite(parts, {2: 2, 3: 3, 4: 4}),
                run_time=0.6,
            )
            self._whole(parts)
            self.until("dix plus", lead=0.15)
            self.play(pulse(parts[2], 1.3), flash(ten, CYAN), run_time=0.45)
            self.until("deux", lead=0.1)
            self.play(pulse(parts[4], 1.3), flash(two, AMBER), run_time=0.45)
            self.until("Donc au lieu", lead=0.05)
            self._write(alone, {0: 2}, pulse(full, 1.08), run_time=0.5)
            self.play(
                LaggedStart(*(flash(row, CYAN) for row in field), lag_ratio=0.12),
                pulse(alone, 1.12),
                run_time=self.rt_to("tu décomposes", 0.85),
            )
            self.until("tu décomposes", lead=0.15)
            marks = VGroup(side_mark(VGroup(*split[:10]), "10", CYAN), side_mark(VGroup(*split[10:]), "2", AMBER))
            self.sfx("swish")
            self.play(
                Transform(field, split),
                FadeOut(full, rate_func=EARLY),
                FadeIn(marks, rate_func=LATE),
                *self._title("Décomposer", CYAN),
                run_time=0.6,
            )
            self.until("en deux calculs", lead=0.15)
            self.sfx("pop")
            self._write(both, {0: 0, 1: 1, 2: 2}, flash(ten, CYAN), run_time=0.6)
            self.play(flash(two, AMBER), pulse(both, 1.06), run_time=0.6)
        self.marks = marks

    def beat_05_decomposer(self) -> None:
        field = self.field
        ten, two = VGroup(*field[:10]), VGroup(*field[10:])
        names = VGroup(pill("dizaines", CYAN, 46).move_to(ten), pill("unités", AMBER, 34).move_to(two))
        asks = VGroup(pill("14 × 10", CYAN, 50).move_to(ten), pill("2 × 14", AMBER, 34).move_to(two))
        found = VGroup(pill("140", CYAN, 56).move_to(ten), pill("28", AMBER, 34).move_to(two))
        cut = tex("12", "=", ("10", CYAN), "+", ("2", AMBER))
        total = tex(("140", CYAN), "+", ("28", AMBER), "=", ("168", EMERALD))
        with self.say(VOIX[5]):
            self.play(pulse(self.title, 1.12), pulse(field, 1.03), run_time=0.6)
            self.until("décomposer", lead=0.3)
            self.sfx("pop")
            self.play(*self._title("1. Décomposer", CYAN), pulse(self.marks, 1.1), run_time=0.5)
            self.until("On coupe", lead=0.05)
            self._write(cut, {2: 2, 3: 3, 4: 4}, run_time=0.6)
            self.until("en dizaines", lead=0.1)
            self.sfx("pop")
            self.play(FadeIn(names[0], scale=0.5), pulse(cut[2], 1.25), run_time=0.45)
            self.until("en unités", lead=0.1)
            self.sfx("pop")
            self.play(FadeIn(names[1], scale=0.5), pulse(cut[4], 1.25), run_time=0.45)
            self.until("On multiplie", lead=0.0)
            self.play(pulse(self.top, 1.12), run_time=self.rt_to("chaque morceau", 0.9, high=0.8))
            self.until("chaque morceau", lead=0.1)
            self.sfx("tick")
            self.play(
                *self._out(names),
                *(FadeIn(m, scale=0.7, rate_func=LATE) for m in asks),
                run_time=0.6,
            )
            self.until("l'autre nombre", lead=0.0)
            self.sfx("tick")
            self.play(
                *self._out(asks),
                *(FadeIn(m, scale=0.7, rate_func=LATE) for m in found),
                flash(ten, CYAN),
                flash(two, AMBER),
                run_time=0.6,
            )
            self.until("puis on additionne", lead=0.15)
            self.sfx("lock_click")
            self._write(
                total,
                None,
                pulse(found[0], 1.15),
                pulse(found[1], 1.15),
                run_time=0.7,
            )
            self.play(pulse(total[4], 1.25), field.animate.set_fill(shade(EMERALD, 0.25)), run_time=0.6)
        self.leftovers = [field, self.top, self.marks, found]

    # ========================= ACTE 3 : arrondir =========================

    def beat_06_arrondir(self) -> None:
        field = self.field = Field(35, 18, **BIG)
        extra = self.extra = Field(35, 2, BIG["cell"], BIG["left"], BIG["top"] - 18 * BIG["cell"], CORAL)
        extra.shift(0.08 * DOWN)
        top, left = top_mark(field, "35"), side_mark(field, "18")
        first = tex("35", TIMES, "18")
        rounded = tex("35", TIMES, "2", ZERO)
        opened = tex("35", TIMES, "2", TIMES, ("1", AMBER), ZERO)
        seventy = tex("70", TIMES, ("1", AMBER), ZERO)
        found = tex("35", TIMES, "2", ZERO, "=", "70", ZERO)
        with self.say(VOIX[6]):
            self.sfx("whoosh_soft")
            self.play(
                *self._slide(getattr(self, "leftovers", []), field, top, left),
                *self._rewrite(first),
                *self._title("2. Arrondir", CYAN),
                run_time=0.8,
            )
            self._whole(field)
            self._whole(first)
            self.until("arrondir", lead=0.15)
            self.sfx("clack")
            self.play(LaggedStart(*(FadeIn(r, shift=0.6 * UP) for r in extra), lag_ratio=0.25), run_time=0.5)
            self._whole(extra)
            self.until("puis enlever", lead=0.1)
            much = pill("en trop", CORAL, 36).next_to(extra, DOWN, buff=0.2).set_x(SAFE_X)
            self.sfx("pop")
            self.play(FadeIn(much, shift=0.2 * UP), flash(extra, CORAL), run_time=0.6)
            self.until("en trop", lead=0.15)
            self.sfx("swish")
            self.play(FadeOut(extra, shift=1.0 * DOWN), FadeOut(much, shift=0.5 * DOWN), run_time=0.5)
            self.until("Pour trente-cinq", lead=0.05)
            self.play(pulse(first[0], 1.2), pulse(top, 1.08), run_time=0.45)
            self.until("fois dix-huit", lead=0.0)
            self.play(pulse(first[2], 1.2), pulse(left[1], 1.2), run_time=0.45)
            self.until("fais trente-cinq", lead=0.25)
            extra = self.extra = Field(35, 2, BIG["cell"], BIG["left"], BIG["top"] - 18 * BIG["cell"], CORAL)
            longer = side_mark(VGroup(field, extra), "20")
            longer[1][1].set_color(AMBER)
            self.sfx("clack")
            self.play(
                LaggedStart(*(FadeIn(r, shift=0.6 * UP) for r in extra), lag_ratio=0.25),
                *self._out(left),
                FadeIn(longer, rate_func=LATE),
                *self._rewrite(rounded, {0: 0, 1: 1}),
                run_time=0.6,
            )
            self._whole(extra)
            self._whole(rounded)
            # 35 × 20 = 35 × 2 × 10 : le zéro attend, puis revient derrière 70.
            self._write(opened, {0: 0, 1: 1, 2: 2, 3: 5}, run_time=0.6)
            pair = VGroup(*field[:2])
            two_rows = pill("35 × 2 = 70", CYAN, 38).move_to(pair).shift(0.24 * DOWN)
            self.sfx("tick")
            self.play(
                pulse(VGroup(*opened[:3]), 1.12),
                pair.animate.set_fill(CYAN),
                FadeIn(two_rows, scale=0.7),
                run_time=0.6,
            )
            self.play(pulse(VGroup(*opened[3:]), 1.2), pulse(two_rows, 1.06), run_time=0.7)
            self._write(seventy, {3: 1, 4: 2, 5: 3}, run_time=0.5)
            rows = [*field, *extra]
            pairs = [VGroup(*rows[k : k + 2]) for k in range(0, 20, 2)]
            self.sfx("tick")
            self.play(
                LaggedStart(*(flash(p, CORAL if k == 9 else CYAN) for k, p in enumerate(pairs)), lag_ratio=0.25),
                pulse(VGroup(*seventy[2:]), 1.2),
                run_time=0.7,
            )
            self.play(FadeOut(two_rows, scale=0.8), run_time=0.01)
            pair.set_fill(shade(CYAN, 0.28))
            self.sfx("clack")
            self._write(found, {0: 5, 3: 6}, run_time=0.6)
            self.play(pulse(VGroup(*found[5:]), 1.2), pulse(found[3], 1.3), run_time=0.7)
        self.top, self.left = top, longer

    def beat_07_enlever(self) -> None:
        if not hasattr(self, "extra"):
            return
        field, extra, left = self.field, self.extra, self.left
        wrong = tex("70", ZERO, "-", ("2", CORAL))
        right = tex("70", ZERO, "-", ("2", CORAL), (TIMES, CORAL), ("35", CORAL))
        less = tex("70", ZERO, "-", ("70", CORAL))
        solved = tex("35", TIMES, "18", "=", ("630", EMERALD))
        with self.say(VOIX[7]):
            self._write(wrong, {5: 0, 6: 1}, flash(extra, CORAL), run_time=0.6)
            self.until("deux fois de trop", lead=0.1)
            much = pill("2 en trop", CORAL, 36).next_to(extra, DOWN, buff=0.2).set_x(SAFE_X)
            self.sfx("pop")
            self.play(FadeIn(much, shift=0.2 * UP), flash(extra, CORAL), run_time=0.5)
            cross = cross_mark(size=0.5).next_to(wrong, RIGHT, buff=0.3)
            self.sfx("thud")
            self.play(FadeIn(cross, scale=2), run_time=0.4)
            self.until("On enlève donc", lead=0.0)
            self.sfx("tick")
            ones = pill("2 × 35", CORAL, 36).move_to(much)
            self.play(
                *self._out(cross, much),
                FadeIn(ones, scale=0.8, rate_func=LATE),
                *self._rewrite(right, {0: 0, 1: 1, 2: 2, 3: 3}),
                run_time=0.6,
            )
            self._whole(right)
            self.play(pulse(VGroup(*right[3:]), 1.15), flash(extra, CORAL), run_time=0.6)
            self.until("soixante-dix", lead=0.15)
            shorter = side_mark(field, "18")
            self.sfx("swish")
            self.play(
                *self._rewrite(less, {0: 0, 1: 1, 2: 2}),
                FadeOut(extra, shift=1.2 * DOWN),
                FadeOut(ones, shift=1.2 * DOWN),
                *self._out(left),
                FadeIn(shorter, rate_func=LATE),
                run_time=0.6,
            )
            self._whole(less)
            self.until("il reste", lead=0.1)
            self.play(pulse(less, 1.08), flash(field, CYAN), run_time=0.45)
            self.until("six cent", lead=0.2)
            self.sfx("lock_click")
            self._write(solved, None, run_time=0.5)
            self.play(pulse(solved[4], 1.25), self._burst(solved[4], radius=0.9), run_time=0.7)
        self.left = shorter

    # ========================= ACTE 3, suite : moitié et double =========================

    def _resume_big(self) -> None:
        """Le rectangle 35 × 18 que la partie précédente aurait laissé."""
        if not hasattr(self, "field"):
            self.field = Field(35, 18, **BIG)
            self.top, self.left = top_mark(self.field, "35"), side_mark(self.field, "18")
            self.eq = tex("35", TIMES, "18", "=", ("630", EMERALD))
            self.add(self.field, self.top, self.left, self.eq)

    def beat_08_moitie_double(self) -> None:
        self._resume_big()
        field, top, left = self.field, self.top, self.left
        high, low = VGroup(*field[:9]), VGroup(*field[9:])
        start = tex("35", TIMES, "18")
        cell, spot = 0.073, (-2.42, 0.4)
        wide = Field(70, 9, cell, *spot)
        goal_high = Field(35, 9, cell, *spot)
        goal_low = Field(35, 9, cell, spot[0] + 35 * cell, spot[1]).set_fill(shade(AMBER, 0.2))
        with self.say(VOIX[8]):
            self._write(start, {0: 0, 1: 1, 2: 2}, *self._title("3. Moitié et double", CYAN), run_time=0.6)
            self.until("si un nombre", lead=0.0)
            self.play(pulse(start[2], 1.3), pulse(left[1], 1.2), run_time=self.rt_to("prends sa moitié", 0.6, high=0.8))
            self.until("prends sa moitié", lead=0.1)
            cut = Line(low.get_corner(UP + LEFT) + 0.2 * LEFT, low.get_corner(UP + RIGHT)).set_stroke(TEXT, 7)
            self.sfx("tick")
            self.play(FadeIn(cut, scale=0.2), run_time=0.4)
            self.sfx("swish")
            self.play(
                low.animate.shift(0.35 * DOWN).set_fill(shade(AMBER, 0.2)),
                *self._out(cut, left),
                run_time=self.rt_to("et double", 0.9, high=0.7),
            )
            self.until("et double", lead=0.05)
            self.play(
                Transform(high, goal_high),
                Transform(low, goal_low.copy().shift(1.0 * DOWN)),
                *self._out(top),
                run_time=0.6,
            )
            self.sfx("clack")
            self.play(low.animate.shift(1.0 * UP), run_time=0.4)
            left = side_mark(wide, "÷ 2", AMBER, 32)
            top = top_mark(wide, "× 2", AMBER, 40)
            half, double = self._step(1, ("18", DIV)), self._step(-1, ("35", TIMES))
            self.until("L'un est divisé", lead=0.0)
            self.sfx("pop")
            self.play(FadeIn(left, shift=0.2 * RIGHT), FadeIn(half, shift=0.4 * UP), pulse(start[2], 1.2), run_time=0.6)
            self.play(pulse(half[1], 1.12), pulse(left, 1.05), run_time=0.6)
            self.until("l'autre multiplié", lead=0.1)
            self.sfx("pop")
            self.play(FadeIn(top, shift=0.2 * DOWN), FadeIn(double, shift=0.4 * UP), pulse(start[0], 1.2), run_time=0.6)
            self.play(pulse(double[1], 1.12), pulse(top, 1.03), run_time=0.6)
            self.until("le résultat", lead=0.15)
            self.play(LaggedStart(flash(high, CYAN), flash(low, AMBER), lag_ratio=0.35), run_time=0.8)
            self.sfx("lock_click")
            self.play(low.animate.set_fill(shade(CYAN, 0.28)), pulse(start, 1.12), run_time=0.7)
        self.top, self.left, self.steps = top, left, VGroup(double, half)

    def _step(self, side: int, parts: tuple[str, str], result: str = "") -> VGroup:
        """Carte d'une étape, sous le rectangle : `35 × 2`, puis `35 × 2 = 70`."""
        number, sign = parts
        end = ["=", (result, CYAN)] if result else []
        inside = tex(number, (sign, AMBER), ("2", AMBER), *end, font_size=48)
        box = card(width=2.92, height=1.3, border=AMBER)
        return VGroup(box, inside.move_to(box)).move_to((SAFE_X + 1.54 * side, -1.75, 0))

    def beat_09_encore_630(self) -> None:
        field = self.field
        double, half = self.steps
        easy = tex("7", ZERO, TIMES, "9")
        whole = tex("7", ZERO, TIMES, "9", "=", "63", ZERO)
        with self.say(VOIX[9]):
            self.play(pulse(half, 1.06), run_time=self.rt_to("neuf", 0.8, high=0.7))
            self.until("neuf", lead=0.2)
            left, half = self._solve(half, self._step(1, ("18", DIV), "9"), side_mark(field, "9", CYAN), self.left)
            self.until("Le double", lead=0.0)
            self.play(pulse(double, 1.06), run_time=self.rt_to("soixante-dix", 0.7, high=0.7))
            self.until("soixante-dix", lead=0.2)
            top, double = self._solve(double, self._step(-1, ("35", TIMES), "70"), top_mark(field, "70", CYAN), self.top)
            self.until("Soixante-dix fois", lead=0.25)
            self._write(easy, {1: 2}, run_time=0.5)
            self.play(
                LaggedStart(*(flash(r, CYAN) for r in field), lag_ratio=0.12),
                pulse(easy, 1.12),
                run_time=self.rt_to("encore", 0.75),
            )
            self.until("encore", lead=0.25)
            # 7 × 9 = 63, et le zéro revient derrière.
            self._write(whole, {0: 0, 1: 1, 2: 2, 3: 3}, run_time=0.6)
            self.sfx("chime_warm")
            self.play(
                *self._title("Encore 630 !", EMERALD),
                field.animate.set_fill(shade(EMERALD, 0.2)),
                pulse(VGroup(*whole[5:]), 1.2),
                run_time=0.7,
            )
        self.leftovers = [field, top, left, double, half]

    def _solve(self, old: VGroup, new: VGroup, mark: VGroup, before: VGroup) -> tuple[VGroup, VGroup]:
        """Le résultat s'écrit dans la carte de l'étape, et sur le côté du rectangle."""
        self.sfx("tick")
        self.play(
            *(ReplacementTransform(a, b) for a, b in zip(old[1], new[1], strict=False)),
            *(FadeIn(m, shift=0.2 * LEFT, rate_func=LATE) for m in new[1][3:]),
            *self._out(before),
            FadeIn(mark, scale=1.15, rate_func=LATE),
            run_time=0.6,
        )
        self.remove(*old.get_family())
        self._whole(new)
        self.play(pulse(new[1][4], 1.25), run_time=0.4)
        return mark, new

    # ========================= ACTE 4 : application =========================

    def _choice(self, y: float, asked: str, name: str, becomes: str, color: str) -> VGroup:
        """Une technique : le calcul à gauche, son nom et le calcul facile à droite."""
        box = card(width=6.0, height=1.62, border=BORDER)
        box.move_to((SAFE_X, y, 0))
        left = bold(asked, 42).move_to((-2.18, y, 0)).set_z_index(7)
        title, result = fit_safe(bold(name, 36, color), 3.0), fit_safe(bold(becomes, 38), 3.0)
        right = VGroup(title, result).arrange(DOWN, buff=0.24).move_to((0.92, y, 0)).set_z_index(7)
        return VGroup(box, left, right)

    def beat_10_choisir(self) -> None:
        rows = [
            self._choice(2.1, "45 × 16", "Moitié et double", "90 × 8", AMBER),
            self._choice(0.2, "23 × 28", "Arrondir", "23 × 30 − 46", CORAL),
            self._choice(-1.7, "14 × 13", "Décomposer", "140 + 42", CYAN),
        ]
        with self.say(VOIX[10]):
            self.sfx("whoosh_soft")
            self.play(
                *self._slide([getattr(self, "eq", VGroup()), *getattr(self, "leftovers", [])], *(r[0] for r in rows)),
                *self._title("Laquelle choisir ?", TEXT),
                run_time=0.8,
            )
            self.eq = None
            first, second, third = rows
            self.play(LaggedStart(*(FadeIn(r[1], shift=0.2 * RIGHT) for r in rows), lag_ratio=0.25), run_time=0.7)
            self.until("finit par cinq", lead=0.1)
            self.sfx("tick")
            five, even = first[1][1], VGroup(*first[1][3:])
            self.play(five.animate.set_color(AMBER).scale(1.2), run_time=0.45)
            self.until("est pair", lead=0.1)
            self.sfx("tick")
            self.play(even.animate.set_color(AMBER).scale(1.08), run_time=0.45)
            self.until("moitié et double", lead=0.15)
            self.sfx("pop")
            self._answer(first, AMBER)
            self.play(pulse(first[2][1], 1.12), run_time=0.6)
            self.until("Si un nombre est juste", lead=0.05)
            self.play(first.animate.set_opacity(0.45), pulse(second[1], 1.08), run_time=0.6)
            near = VGroup(*second[1][3:])
            self.sfx("tick")
            self.play(near.animate.set_color(CORAL), run_time=0.45)
            self.play(pulse(near, 1.15), run_time=0.7)
            self.until("vingt-huit", lead=0.15)
            self.play(pulse(near, 1.2), run_time=0.5)
            self.until("arrondis", lead=0.15)
            self.sfx("pop")
            self._answer(second, CORAL)
            self.until("Sinon", lead=0.05)
            self.play(second.animate.set_opacity(0.45), pulse(third[1], 1.1), run_time=0.45)
            self.until("décompose", lead=0.15)
            self.sfx("pop")
            self._answer(third, CYAN)
            self.play(*(m.animate.set_opacity(1) for m in (first, second)), run_time=0.5)
        self.rows = rows

    def _answer(self, row: VGroup, color: str) -> None:
        box, _, right = row
        self.play(
            box[0].animate.set_stroke(color),
            FadeIn(right, shift=0.3 * LEFT),
            run_time=0.45,
        )
        self._whole(row)

    def beat_11_a_toi(self) -> None:
        asked = self._ask("25 × 16")
        with self.say(VOIX[11]) as tracker:
            self.sfx("whoosh_soft")
            self.play(
                *self.exits(self.title, shift=2.5 * LEFT, rate_func=LEAVE),
                *self._title("À toi !", AMBER),
                FadeIn(asked[0], shift=2.5 * LEFT, rate_func=ARRIVE),
                run_time=0.6,
            )
            self.play(FadeIn(asked[1], scale=0.5), pulse(asked[0], 1.06), run_time=0.5)
            self.until("Tu as cinq", lead=0.1)
            self.ring = self._count_down(tracker, *asked)
        self.asked = asked

    def beat_12_quatre_cents(self) -> None:
        cell = 0.2
        field = Field(25, 16, cell, -2.35, 0.55)
        high, low = VGroup(*field[:8]), VGroup(*field[8:])
        flat = 0.1
        goal = Field(50, 8, flat, -2.35, 0.1)
        halves = [Field(25, 8, flat, -2.35 + k * 25 * flat, 0.1) for k in (0, 1)]
        answer = bold("= 400", 92, EMERALD).move_to(self.asked[1])
        first = tex("25", TIMES, "16")
        second = tex("5", ZERO, TIMES, "8")
        solved = tex("5", ZERO, TIMES, "8", "=", "40", ZERO)
        with self.say(VOIX[12]):
            self.sfx("clack")
            self.play(
                *self._out(self.ring),
                FadeOut(self.asked[1], rate_func=EARLY),
                FadeIn(answer, scale=1.6, rate_func=LATE),
                run_time=0.45,
            )
            self.play(self._burst(answer, radius=1.5), pulse(answer, 1.1), run_time=self.rt_to("Le plus rapide", 0.7, high=0.7))
            self.until("Le plus rapide", lead=0.2)
            top, left = top_mark(field, "25"), side_mark(field, "16")
            self.play(
                *self._into_title(VGroup(self.asked[0], answer), "25 × 16 = 400"),
                LaggedStart(*(FadeIn(r, shift=0.3 * UP) for r in field), lag_ratio=0.05),
                FadeIn(top, rate_func=LATE),
                FadeIn(left, rate_func=LATE),
                *self._rewrite(first),
                run_time=0.7,
            )
            self.remove(*self.asked.get_family(), *answer.get_family())
            self._whole(field)
            self._whole(first)
            self.until("moitié et", lead=0.15)
            self.sfx("swish")
            self.play(
                low.animate.shift(0.3 * DOWN).set_fill(shade(AMBER, 0.2)),
                *self._out(left, top),
                run_time=0.4,
            )
            self.play(
                Transform(high, halves[0]),
                Transform(low, halves[1].copy().set_fill(shade(AMBER, 0.2))),
                run_time=0.6,
            )
            self.until("cinquante", lead=0.15)
            self.sfx("clack")
            top, left = top_mark(goal, "50", CYAN), side_mark(goal, "8", CYAN)
            self.play(
                low.animate.set_fill(shade(CYAN, 0.28)),
                FadeIn(top, shift=0.2 * DOWN),
                FadeIn(left, shift=0.2 * RIGHT),
                *self._rewrite(second, {1: 2}),
                run_time=0.6,
            )
            self._whole(second)
            self.sfx("chime_warm")
            self._write(solved, {0: 0, 1: 1, 2: 2, 3: 3}, run_time=0.5)
            self.play(
                pulse(VGroup(*solved[5:]), 1.2),
                field.animate.set_fill(shade(EMERALD, 0.2)),
                run_time=0.6,
            )
        self.leftovers = [field, top, left]

    def beat_13_remise(self) -> None:
        tag = price_tag()
        price = bold("50 €", 84).move_to(tag[1].get_center() + 0.12 * UP)
        off = pill("−18 %", AMBER, 48).move_to(tag[1].get_corner(DOWN + RIGHT) + 0.95 * LEFT + 0.1 * UP)
        percent = tex(("18", AMBER), ("\\,\\%", AMBER), "\\ \\text{de}\\ ", "50")
        product = tex(("18", AMBER), TIMES, "50", DIV, "100")
        with self.say(VOIX[13]):
            self.sfx("swish")
            self.play(
                *self._slide([getattr(self, "eq", None) or VGroup(), *getattr(self, "leftovers", [])], VGroup(tag, price)),
                *self._title("Les remises", CYAN),
                run_time=0.8,
            )
            self.eq = None
            self.until("pour les remises", lead=0.0)
            self.sfx("pop")
            self.play(FadeIn(off, scale=1.8), run_time=0.4)
            hung = VGroup(tag, price, off)
            self.play(pulse(hung, 1.05), run_time=self.rt_to("Dix-huit pour cent", 0.8, high=0.9))
            self.until("Dix-huit pour cent", lead=0.2)
            self._write(percent, None, pulse(off, 1.15), run_time=0.6)
            self.until("de cinquante", lead=0.1)
            self.play(pulse(percent[3], 1.2), pulse(price, 1.12), run_time=0.6)
            self.until("c'est dix-huit", lead=0.15)
            field = Field(50, 18, 0.072, -1.9, 0.45)
            top, left = top_mark(field, "50"), side_mark(field, "18", AMBER)
            self.sfx("whoosh_soft")
            self.play(
                *self._slide([hung], field, top, left),
                *self._rewrite(tex(("18", AMBER), TIMES, "50"), {0: 0, 3: 2}),
                run_time=0.7,
            )
            self._whole(self.eq)
            self.play(LaggedStart(*(flash(r, CYAN) for r in field), lag_ratio=0.1), run_time=0.7)
            self.until("divisé par cent", lead=0.15)
            self.sfx("tick")
            self._write(product, {0: 0, 1: 1, 2: 2}, flash(field, CYAN), run_time=0.6)
            self.play(pulse(VGroup(*product[3:]), 1.15), run_time=0.6)
        self.tag, self.price, self.off, self.field = tag, price, off, field
        self.top, self.left = top, left

    def beat_14_image_finale(self) -> None:
        field = self.field
        swapped = tex("50", TIMES, ("18", AMBER), DIV, "100")
        percent = tex("50", "\\,\\%", "\\ \\text{de}\\ ", ("18", AMBER))
        half = tex(("18", AMBER), DIV, "2", "=", ("9", EMERALD))
        paid = tex("50", "-", ("9", EMERALD), "=", ("41", EMERALD))
        hung = VGroup(self.tag, self.price, self.off)
        with self.say(VOIX[14]):
            self.sfx("whoosh_soft")
            self.play(
                *self._out(self.top, self.left),
                Rotate(field, angle=-PI / 2, about_point=(-0.675, -0.675, 0)),
                *self._title("L'ordre ne change rien", CYAN),
                run_time=0.8,
            )
            top, left = top_mark(field, "18", AMBER), side_mark(field, "50")
            self.sfx("tick")
            self.play(
                FadeIn(top, shift=0.1 * DOWN),
                FadeIn(left, shift=0.1 * RIGHT),
                *self._rewrite(swapped, {0: 2, 1: 1, 2: 0, 3: 3, 4: 4}, arc=-PI / 1.5),
                run_time=0.6,
            )
            self._whole(swapped)
            self.until("c'est aussi", lead=0.1)
            self.play(flash(field, CYAN), pulse(swapped, 1.06), run_time=self.rt_to("cinquante pour cent", 0.8, high=0.7))
            self.until("cinquante pour cent", lead=0.15)
            self.sfx("pop")
            self._write(percent, {0: 0, 2: 3}, run_time=0.6)
            self.play(pulse(percent, 1.1), run_time=0.6)
            self.until("La moitié", lead=0.2)
            self.sfx("swish")
            self.play(
                *self._slide([field, top, left], hung),
                *self._rewrite(half, {3: 0}),
                run_time=0.6,
            )
            self._whole(half)
            self.until("neuf euros", lead=0.2)
            less = pill("−9 €", EMERALD, 48).move_to(self.off)
            self.sfx("lock_click")
            self.play(
                FadeOut(self.off, scale=0.7, rate_func=EARLY),
                FadeIn(less, scale=1.6, rate_func=LATE),
                pulse(half[4], 1.35),
                run_time=0.6,
            )
            self.play(pulse(less, 1.12), run_time=self.rt_to("quarante et un", 0.6, high=0.7))
            self.until("quarante et un", lead=0.2)
            final = bold("41 €", 100, EMERALD).move_to(self.price)
            self.sfx("chime_warm")
            self.play(
                FadeOut(self.price, shift=0.4 * UP, rate_func=EARLY),
                FadeIn(final, scale=1.5, rate_func=LATE),
                *self._rewrite(paid, {4: 2, 3: 3}),
                *self._title("À payer : 41 €", EMERALD),
                self.tag[1].animate.set_stroke(EMERALD),
                run_time=0.6,
            )
            self._whole(paid)
            self.play(self._burst(final, radius=1.6), pulse(final, 1.1), run_time=0.8)
        self.wait(0.3)
