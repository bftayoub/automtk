"""Épisode 5 : résoudre une équation. Le script de référence est dans `script.md`.

Pendant la mise au point, `ACTES=3 manim ...` ne rend que la partie 3 (voir `ACTES`).
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from balance import (
    GAP,
    LEFT_PAN,
    RIGHT_PAN,
    Balance,
    ball,
    block,
    bold,
    euro,
    pile,
    pill,
    price_tag,
    racket,
    symbol,
    tex,
    tile,
    x_block,
)
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Animation,
    Brace,
    FadeIn,
    FadeOut,
    Flash,
    LaggedStart,
    Line,
    Mobject,
    ReplacementTransform,
    Transform,
    UpdateFromAlphaFunc,
    VGroup,
    linear,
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
    LATE,
    MUTED,
    SAFE_X,
    TEXT,
    Badge,
    card,
    check_mark,
    cross_mark,
)

VOIX = {
    1: "Une raquette et une balle coûtent onze euros en tout. La raquette coûte dix euros de plus{plusse} que la balle. Combien coûte la balle ?",
    2: "Derrière cette question, il y a une équation : une égalité, avec un nombre à trouver.",
    3: "Tu as dit un euro ? Alors la raquette coûte onze euros, et le total fait douze.",
    4: "Pour trouver le bon prix, imagine une balance : la raquette et la balle à gauche, onze euros à droite. Fais la même chose des deux côtés, elle reste en équilibre.",
    5: "En maths, le nombre à trouver s'appelle l'inconnue, souvent notée x{ixe}. Les solutions, ce sont toutes les valeurs de x{ixe} qui rendent l'égalité vraie.",
    6: "Pour les trouver, on isole x{ixe} : on le laisse seul d'un côté. Et chaque opération faite à gauche, on la fait aussi à droite.",
    7: "Si un nombre est ajouté à x{ixe}, on le soustrait des deux côtés. On dit souvent qu'il change de côté et de signe : en fait, c'est cette soustraction.",
    8: "Si un nombre multiplie x{ixe}, on divise les deux côtés par ce nombre. À chaque fois, on fait l'opération contraire.",
    9: "Revenons à la balle : elle coûte x{ixe}. La raquette, x{ixe} plus{plusse} dix. En tout, deux fois x{ixe}, plus{plusse} dix : c'est égal à onze.",
    10: "On commence par le dix : il est ajouté, donc on le soustrait des deux côtés. Il reste deux fois x{ixe} à gauche, un euro à droite.",
    11: "Le deux multiplie x{ixe}, donc on divise les deux côtés par deux. La balle coûte cinquante centimes !",
    12: "On vérifie, en remplaçant x{ixe} : une balle à cinquante centimes, une raquette à dix euros cinquante. Ça fait bien onze.",
    13: "Et s'il y a trois x{ixe} à gauche, et un x{ixe} à droite ? On retire un x{ixe} de chaque côté : il reste deux x{ixe} à gauche.",
    14: "Ces équations sont du premier degré : x{ixe} n'est pas au carré. Avec un carré, il faut d'autres outils, et il y a parfois deux solutions.",
    15: "Quand un nombre te manque, comme un prix avant une remise, appelle-le x{ixe}, écris une égalité, et isole-le.",
}

ACTES = {
    "1": ("beat_01_hook", "beat_02_equation", "beat_03_test", "beat_04_balance"),
    "2": ("beat_05_inconnue", "beat_06_isoler"),
    "3": ("beat_07_signe", "beat_08_contraire"),
    "4": ("beat_09_ecrire", "beat_10_soustraire", "beat_11_diviser"),
    "5": ("beat_12_verifier", "beat_13_x_partout"),
    "6": ("beat_14_premier_degre", "beat_15_image_finale"),
}

LEAN = 0.2  # inclinaison franche de la balance, en radians
X_SIDE, A_HEIGHT, WIDE = 1.0, 0.85, 1.35  # blocs de l'acte 3
FALL = rate_functions.ease_in_quad
PLUS, MINUS, EQUALS = ("+", TEXT), ("-", AMBER), ("=", TEXT)
X, TEN = ("x", CYAN), ("10", AMBER)


def pulse(mob: Mobject, scale: float = 1.12, **kwargs) -> Animation:
    return mob.animate(rate_func=there_and_back, **kwargs).scale(scale)


def stacked(*mobs: Mobject) -> list[float]:
    """Hauteur du bas de chaque bloc, posés les uns sur les autres."""
    heights = [0.0]
    for mob in mobs:
        heights.append(heights[-1] + mob.height + GAP)
    return heights[:-1]


class Ep05Equations(ShortScene):
    SHOW_SAFE_ZONE = True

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

    def _rewrite(self, new: Mobject, links: dict[int, int | tuple[int, ...]] | None = None) -> list[Animation]:
        """L'équation devient `new`. `links` : quel morceau de l'ancienne devient quel(s) morceau(x) de la nouvelle.

        Les autres morceaux sortent, puis ceux qui n'ont pas d'origine entrent.
        """
        old, self.eq = getattr(self, "eq", None), new
        if old is None or not self._pieces(old):
            return [FadeIn(new, shift=0.2 * UP)]
        self._whole(old)
        links = links or {}
        moves, reached = [], set()
        for k, part in enumerate(old):
            goals = links.get(k, ())
            goals = (goals,) if isinstance(goals, int) else goals
            for n, goal in enumerate(goals):
                source = part if n == 0 else part.copy()
                moves.append(ReplacementTransform(source, new[goal]))
                reached.add(goal)
            if not goals:
                moves.append(FadeOut(part, shift=0.2 * UP, rate_func=EARLY))
        moves += [
            FadeIn(part, shift=0.2 * UP, rate_func=LATE) for k, part in enumerate(new.submobjects) if k not in reached
        ]
        return moves

    def _write(self, new: Mobject, links=None, *others: Animation, run_time: float = 0.6) -> None:
        """Joue `_rewrite`, puis remet l'équation d'un seul tenant."""
        self.play(*self._rewrite(new, links), *others, run_time=run_time)
        self._whole(new)

    def _title(self, text: str, color: str = CYAN) -> list[Animation]:
        return self.swap_title(Badge(text, color, 40))

    def _burst(self, mob: Mobject, color: str = EMERALD, radius: float = 0.8) -> Flash:
        return Flash(mob, color=color, flash_radius=radius, line_length=0.28, num_lines=14, line_stroke_width=6)

    def _equal(self, color: str) -> list[Animation]:
        """Le « = » du pivot change de couleur : vrai ou faux."""
        return [
            self.bal.disc.animate.set_stroke(color),
            self.bal.equal.animate.set_color(color),
        ]

    def _become(self, old: VGroup, new: VGroup) -> list[Animation]:
        """La balle devient un bloc x, ou l'inverse : le contour se transforme, l'intérieur change en fondu."""
        self._whole(old)
        return [
            ReplacementTransform(old[0], new[0]),
            *(FadeOut(part, rate_func=EARLY) for part in old[1:] if part.family_members_with_points()),
            *(FadeIn(part, rate_func=LATE) for part in new[1:] if part.family_members_with_points()),
        ]

    def _resume(self) -> Balance:
        """La balance que la partie précédente aurait laissée."""
        if not hasattr(self, "bal"):
            self.bal = Balance()
            self.add(self.bal)
        return self.bal

    # ========================= ACTE 1 : l'accroche =========================

    def beat_01_hook(self) -> None:
        floor = -0.55
        self.title = Badge("Combien coûte la balle ?", CYAN, 40).move_to((SAFE_X, 4.5, 0))
        small = ball(0.72).move_to((1.25, floor + 0.72, 0))
        bat = racket(4.0).move_to((-1.75, floor + 2.0, 0))

        def bounce(height: float, **kwargs) -> Animation:
            low = small.get_y()

            def move(mob: Mobject, alpha: float) -> None:
                mob.set_y(low + height * 4 * alpha * (1 - alpha))

            return UpdateFromAlphaFunc(small, move, rate_func=linear, **kwargs)

        self.add(self.title, small, bat)
        bat.shift(0.9 * LEFT).rotate(0.35)
        with self.say(VOIX[1]):
            self.sfx("swish")
            self.play(
                bounce(2.2),
                bat.animate(rate_func=EASE_OUT).shift(0.9 * RIGHT).rotate(-0.35),
                run_time=0.8,
            )
            self.until("coûtent onze", lead=0.15)
            brace = Brace(Line((-2.9, floor - 0.1, 0), (2.1, floor - 0.1, 0)), DOWN, color=TEXT)
            total = bold("11 €", 84).move_to((SAFE_X, floor - 1.35, 0))
            self.sfx("pop")
            self.play(FadeIn(brace, shift=0.2 * UP), FadeIn(total, scale=0.5), run_time=0.45)
            self.play(pulse(total, 1.15), bounce(0.7), run_time=self.rt_to("La raquette", 0.6, high=0.8))
            self.until("La raquette", lead=0.1)
            self.play(pulse(bat, 1.07), run_time=0.5)
            more = self._more(40).move_to((-1.75, floor + 0.62, 0))
            self.until("dix euros", lead=0.2)
            self.sfx("pop")
            self.play(FadeIn(more, scale=0.5), run_time=0.45)
            self.play(pulse(more, 1.12), run_time=self.rt_to("que la balle", 0.8, high=0.9))
            self.until("que la balle", lead=0.05)
            self.play(pulse(more[1][0], 1.5), bounce(0.8), run_time=0.55)
            self.until("Combien", lead=0.15)
            asked = ball(0.72, "?").move_to(small)
            self.sfx("tick")
            self.play(FadeIn(asked[2], scale=2), pulse(small, 1.1), run_time=0.4)
            self.remove(small, asked[2])
            small = asked
            self.add(small)
            for height in (0.9, 0.6, 0.4):
                self.play(bounce(height), run_time=0.45)
        self.hook = VGroup(bat, small, total, more)
        self.brace = brace

    def _more(self, size: float) -> VGroup:
        """« balle + 10 € » : le prix de la raquette."""
        words = VGroup(ball(0.0062 * size), bold("+ 10 €", size, AMBER)).arrange(RIGHT, buff=0.14)
        return pill(words, AMBER, size)

    # ========================= ACTE 2 : l'idée =========================

    def _row(self) -> VGroup:
        """Raquette + balle = 11 €."""
        parts = VGroup(racket(3.0), bold("+", 64), ball(0.55, "?"), bold("=", 72), bold("11 €", 62))
        return parts.arrange(RIGHT, buff=0.22).move_to((SAFE_X, 0.75, 0))

    def beat_02_equation(self) -> None:
        bat, small, total, more = self.hook
        row = self._row()
        price = self._more(30).move_to((row[0].get_x() + 0.1, -1.25, 0))
        with self.say(VOIX[2]):
            self.sfx("whoosh_soft")
            self.play(
                FadeOut(self.brace, rate_func=EARLY),
                Transform(bat, row[0]),
                Transform(small, row[2]),
                Transform(total, row[4]),
                Transform(more, price),
                *self._title("Une équation"),
                run_time=0.9,
            )
            self.play(FadeIn(row[1], scale=0.4), run_time=0.4)
            self.keep_alive("une égalité", bat, small, total, scale=1.06)
            self.until("une égalité", lead=0.2)
            self.sfx("clack")
            self.play(FadeIn(row[3], scale=2.2), run_time=0.4)
            same = bold("égalité", 34).next_to(row[3], UP, buff=0.55)
            self.play(FadeIn(same, shift=0.2 * DOWN), pulse(row[3], 1.35), run_time=0.45)
            self.until("avec un nombre", lead=0.1)
            find = bold("à trouver", 34, CYAN).move_to((small.get_x() + 0.25, -0.35, 0))
            self.sfx("pop")
            self.play(FadeIn(find, shift=0.2 * UP), pulse(small, 1.25), run_time=0.6)
            self.play(pulse(small, 1.15), pulse(find, 1.08), run_time=0.7)
        self.row = VGroup(bat, row[1], small, row[3], total)
        self.price, self.notes = more, VGroup(same, find)

    def beat_03_test(self) -> None:
        bat, _, small, equal, total = self.row
        low = -1.25
        with self.say(VOIX[3]):
            one = pill("1 €", CORAL, 40).move_to((small.get_x(), low, 0))
            self.sfx("pop")
            self.play(
                *self._out(self.notes),
                FadeIn(one, shift=0.3 * UP, rate_func=LATE),
                pulse(small, 1.15),
                *self._title("Et si c'était 1 € ?", CORAL),
                run_time=0.6,
            )
            self.play(pulse(one, 1.15), run_time=0.5)
            self.until("Alors la raquette", lead=0.1)
            eleven = pill("11 €", CORAL, 40).move_to((bat.get_x(), low, 0))
            flying = one.copy()
            self.sfx("tick")
            self.play(flying.animate.move_to(self.price).set_opacity(0), pulse(self.price, 1.12), run_time=0.5)
            self.remove(flying)
            self.play(FadeOut(self.price, rate_func=EARLY), FadeIn(eleven, scale=0.7, rate_func=LATE), run_time=0.45)
            self.play(pulse(eleven, 1.12), run_time=0.4)
            self.until("et le total", lead=0.15)
            signs = VGroup(
                bold("+", 44, CORAL).move_to(((eleven.get_right()[0] + one.get_left()[0]) / 2, low, 0)),
                bold("=", 44, CORAL).move_to((equal.get_x(), low, 0)),
            )
            twelve = pill("12 €", CORAL, 44).move_to((total.get_x(), low, 0))
            self.play(FadeIn(signs, scale=0.6), run_time=0.4)
            self.sfx("thud")
            slash = Line(0.32 * (DOWN + 0.6 * LEFT), 0.32 * (UP + 0.6 * RIGHT)).set_stroke(CORAL, 9).move_to(equal)
            self.play(
                FadeIn(twelve, shift=0.6 * DOWN),
                FadeIn(slash, scale=1.6),
                equal.animate.set_color(CORAL),
                run_time=0.4,
            )
            self.play(pulse(twelve, 1.2), pulse(total, 1.1), run_time=0.6)
        self.notes = VGroup(one, eleven, signs, twelve, slash)

    def beat_04_balance(self) -> None:
        bal = self.bal = Balance()
        bat, plus, small, equal, total = self.row
        icons = VGroup(racket(1.35), bold("+", 50), ball(0.32, "?"), bold("=", 54), bold("11 €", 54))
        icons.arrange(RIGHT, buff=0.24).move_to(EQUATION_POS)
        going = equal.copy().set_z_index(5)
        frame = VGroup(*bal.submobjects[:-1])
        with self.say(VOIX[4]):
            self.sfx("whoosh_soft")
            self.add(going)
            self.play(
                *self._out(self.notes),
                going.animate.set_color(TEXT).scale_to_fit_width(bal.equal.width).move_to(bal.equal),
                *(Transform(old, new) for old, new in zip(self.row, icons, strict=True)),
                *self._title("Une balance", TEXT),
                run_time=0.9,
            )
            self.sfx("clack", time_offset=0.2)
            self.play(
                FadeIn(bal.disc, scale=0.3),
                FadeIn(frame, shift=0.5 * UP),
                run_time=self.rt_to("la raquette", 0.45, low=0.5, high=0.8),
            )
            self.remove(going)
            self._whole(bal)
            if self.time_to("la raquette") > 0.7:
                self.play(bal.sway(0.09), run_time=min(self.time_to("la raquette") - 0.15, 1.2))
            heavy = bal.put(LEFT_PAN, racket(2.5), -0.5)
            light = bal.put(LEFT_PAN, ball(0.4, "?"), 0.08)
            bal.free(heavy, light)
            self.until("la raquette", lead=0.15)
            self.sfx("pop")
            self.play(ReplacementTransform(bat.copy(), heavy), run_time=0.5)
            self.play(ReplacementTransform(small.copy(), light), run_time=0.45)
            bal.loads[LEFT_PAN] += [heavy, light]
            self.sfx("thud", gain=-18)
            self.play(bal.tilt(LEAN), run_time=0.4)
            self.until("onze euros", lead=0.2)
            money = self._eleven()
            bal.free(*money)
            self.sfx("tick")
            self.play(
                LaggedStart(*(FadeIn(c, shift=0.5 * DOWN) for c in [*money[0][0], money[0][1], money[1]]), lag_ratio=0.08),
                pulse(total, 1.12),
                run_time=0.7,
            )
            for mob in money:
                self._whole(mob)
            bal.loads[RIGHT_PAN] += money
            self.sfx("clack")
            self.play(bal.tilt(0, spring=True), run_time=self.rt_to("Fais la même", 0.8, high=0.9))
            self.until("Fais la même", lead=0.3)
            extra = [
                bal.put(LEFT_PAN, euro("+1", AMBER, 0.32), 0.88),
                bal.put(RIGHT_PAN, euro("+1", AMBER, 0.32), money[0].get_x() - bal.spot(RIGHT_PAN)[0], 2.2),
            ]
            bal.free(*extra)
            self.play(
                FadeIn(extra[0], shift=0.9 * DOWN, rate_func=FALL),
                *self._title("La même chose des deux côtés", AMBER),
                run_time=0.4,
            )
            bal.loads[LEFT_PAN].append(extra[0])
            self.sfx("thud", gain=-16)
            self.play(bal.tilt(0.7 * LEAN), run_time=0.4)
            self.until("des deux côtés", lead=0.1)
            extra[1].shift(bal.drop(RIGHT_PAN) * UP)
            self.play(FadeIn(extra[1], shift=0.7 * DOWN, rate_func=FALL), run_time=0.4)
            bal.loads[RIGHT_PAN].append(extra[1])
            self.sfx("lock_click")
            self.play(bal.tilt(0, spring=True), *self._equal(EMERALD), run_time=1.1)
            self.play(pulse(bal.pivot, 1.2), run_time=0.6)
        self.icons = VGroup(bat, plus, small, equal, total)
        self.things = (heavy, light, money, extra)

    def _eleven(self) -> list[Mobject]:
        """Onze euros sur le plateau de droite : une pile de dix, et une pièce."""
        return [self.bal.put(RIGHT_PAN, pile(), -0.55), self.bal.put(RIGHT_PAN, euro(), 0.6)]

    # ========================= ACTE 3 : la règle générale =========================

    def _general(self, *names: str) -> list[Mobject]:
        """x et un nombre à gauche, un nombre à droite, de même hauteur."""
        a, b = names or ("", "")
        x, more = x_block(X_SIDE), block(a, AMBER if a else MUTED, WIDE, A_HEIGHT)
        whole = block(b, TEXT if b else MUTED, WIDE, X_SIDE + GAP + A_HEIGHT)
        return [x, more, whole]

    def _resize(self, x: VGroup, more: VGroup, sizes: list[float], **kwargs) -> Animation:
        """x prend plusieurs valeurs à la suite : la balance suit."""
        bal, full = self.bal, x_block(X_SIDE)

        def move(_: Mobject, alpha: float) -> None:
            size = float(np.interp(alpha * (len(sizes) - 1), range(len(sizes)), sizes))
            bal.lean(0.55 * (size - 1))
            spot = bal.spot(LEFT_PAN)
            x.become(full.copy().scale(size)).move_to(spot + 0.5 * size * X_SIDE * UP)
            more.move_to(spot + (size * X_SIDE + GAP + more.height / 2) * UP)

        return UpdateFromAlphaFunc(bal, move, **{"rate_func": rate_functions.smooth, **kwargs})

    def beat_05_inconnue(self) -> None:
        bal = self._resume()
        heavy, light, money, extra = getattr(self, "things", (Mobject(), ball(0.4, "?"), [], []))
        icons = getattr(self, "icons", VGroup())
        x, more, whole = self._general()
        bal.empty()
        bal.put(LEFT_PAN, x)
        bal.put(LEFT_PAN, more, 0, stacked(x, more)[1])
        bal.put(RIGHT_PAN, whole)
        eq = VGroup(symbol("x", CYAN, 72), bold("+", 50), tile(), bold("=", 54), tile())
        eq.arrange(RIGHT, buff=0.26).move_to(EQUATION_POS)
        with self.say(VOIX[5]):
            self.sfx("pop")
            self.play(
                *self._out(*extra),
                pulse(light, 1.3),
                *self._equal(TEXT),
                *self._title("L'inconnue"),
                run_time=0.7,
            )
            self.keep_alive("l'inconnue", light, scale=1.15)
            self.until("l'inconnue", lead=0.15)
            self.play(pulse(light, 1.25), pulse(self.title, 1.08), run_time=0.6)
            self.until("souvent notée", lead=0.1)
            self.sfx("swish")
            self.play(
                *self._out(heavy, *money),
                *self._out(icons),
                *self._become(light, x),
                FadeIn(more, shift=0.3 * DOWN, rate_func=LATE),
                FadeIn(whole, shift=0.3 * DOWN, rate_func=LATE),
                FadeIn(eq, shift=0.2 * UP, rate_func=LATE),
                run_time=0.8,
            )
            self.eq = eq
            self._whole(x)
            self.play(pulse(x, 1.12), pulse(eq[0], 1.3), run_time=0.5)
            self.until("Les solutions", lead=0.2)
            self.play(*self._title("Les solutions", EMERALD), pulse(x, 1.08), run_time=0.5)
            self.until("toutes les valeurs", lead=0.15)
            self.sfx("swish")
            self.play(self._resize(x, more, [1, 0.6]), pulse(eq[0], 0.7), run_time=0.6)
            self.sfx("swish")
            self.play(
                self._resize(x, more, [0.6, 1.35]),
                pulse(eq[0], 1.4),
                run_time=self.rt_to("qui rendent", 0.8, low=0.6),
            )
            self.until("qui rendent", lead=0.05)
            self.play(self._resize(x, more, [1.35, 0.9, 1.05, 1]), run_time=self.rt_to("vraie", 0.9, low=0.6))
            done = check_mark(EMERALD, 0.55).move_to((SAFE_X, -1.35, 0))
            self.sfx("lock_click")
            self.play(*self._equal(EMERALD), FadeIn(done, scale=1.8), pulse(x, 1.1), run_time=0.45)
            self.play(pulse(bal.pivot, 1.15), pulse(done, 1.2), run_time=0.6)
        self.done, self.trio = done, (x, more, whole)

    def _resume_general(self) -> tuple[Mobject, Mobject, Mobject]:
        bal = self._resume()
        if not hasattr(self, "trio"):
            x, more, whole = self._general()
            bal.put(LEFT_PAN, x)
            bal.put(LEFT_PAN, more, 0, stacked(x, more)[1])
            bal.put(RIGHT_PAN, whole)
            self.trio, self.done = (x, more, whole), VGroup()
            self.eq = VGroup(symbol("x", CYAN, 72), bold("+", 50), tile(), bold("=", 54), tile())
            self.eq.arrange(RIGHT, buff=0.26).move_to(EQUATION_POS)
            self.add(x, more, whole, self.eq)
        return self.trio

    def _cut(self, whole: Mobject, color: str, name: str = "") -> tuple[Mobject, Mobject]:
        """Le bloc de droite, coupé en deux : ce qui reste (haut comme x), et ce qu'on retire."""
        rest, part = block(name, color, WIDE, X_SIDE, 48), block("", AMBER, WIDE, A_HEIGHT)
        rest.move_to(whole.get_bottom() + X_SIDE / 2 * UP)
        part.move_to(whole.get_top() + A_HEIGHT / 2 * DOWN)
        self.bal.free(whole)
        self.bal.loads[RIGHT_PAN] += [rest]
        self.remove(whole)
        self.add(rest, part)
        return rest, part

    def beat_06_isoler(self) -> None:
        x, more, whole = self._resume_general()
        bal = self.bal
        with self.say(VOIX[6]):
            self.play(*self._out(self.done), *self._equal(TEXT), *self._title("Isoler x"), pulse(x, 1.1), run_time=0.6)
            self.until("on isole", lead=0.1)
            self.play(pulse(x, 1.15), pulse(self.eq[0], 1.3), run_time=0.6)
            self.until("on le laisse seul", lead=0.2)
            bal.free(more)
            self.sfx("swish")
            alone = VGroup(symbol("x", CYAN, 72), bold("=", 54), tile())
            alone.arrange(RIGHT, buff=0.26).move_to(EQUATION_POS)
            self.play(Transform(more, block("", AMBER, WIDE, A_HEIGHT).move_to(more)), run_time=0.4)
            self.play(FadeOut(more, shift=1.5 * UP + 0.8 * LEFT), run_time=0.5)
            self.sfx("thud", gain=-16)
            self.play(bal.tilt(-LEAN), run_time=0.5)
            self.keep_alive("Et chaque", x, scale=1.12)
            self.until("Et chaque", lead=0.1)
            self.play(*self._title("Pareil à gauche et à droite", AMBER), *self._equal(CORAL), run_time=0.5)
            self.keep_alive("on la fait aussi", bal.pivot, scale=1.15)
            self.until("on la fait aussi", lead=0.2)
            rest, part = self._cut(whole, MUTED)
            self.sfx("swish")
            self.play(FadeOut(part, shift=1.5 * UP + 0.8 * RIGHT), run_time=0.5)
            self.sfx("clack")
            self.play(
                bal.tilt(0, spring=True),
                *self._equal(EMERALD),
                *self._rewrite(alone, {0: 0, 3: 1, 4: 2}),
                run_time=0.9,
            )
            self._whole(alone)
            self.play(pulse(x, 1.1), pulse(alone[0], 1.25), run_time=0.6)
        self.trio = (x, more, rest)

    def beat_07_signe(self) -> None:
        x, before, rest = self._resume_general()
        bal = self.bal
        if before in self.mobjects:  # partie rendue seule : le beat précédent aurait retiré ce bloc
            self.remove(before)
        a, b = ("a", AMBER), ("b", TEXT)

        def added() -> Mobject:
            return tex(X, PLUS, a, EQUALS, b)

        def both() -> Mobject:
            return tex(X, PLUS, a, MINUS, a, EQUALS, b, MINUS, a)

        def loaded() -> tuple[Mobject, Mobject]:
            """Les blocs a et b, posés sur la balance."""
            _, more, whole = self._general("a", "b")
            return bal.put(LEFT_PAN, more, 0, X_SIDE + GAP), bal.put(RIGHT_PAN, whole)

        def fly(more: Mobject, part: Mobject) -> list[Animation]:
            return [FadeOut(more, shift=1.2 * UP + 0.5 * LEFT), FadeOut(part, shift=1.2 * UP + 0.5 * RIGHT)]

        solved = tex(X, EQUALS, b, MINUS, a)
        bal.empty()
        bal.put(LEFT_PAN, x)
        more, whole = loaded()
        eq = added()
        with self.say(VOIX[7]):
            self.sfx("pop")
            self.play(
                *self._out(self.eq),
                FadeIn(eq, shift=0.2 * UP, rate_func=LATE),
                ReplacementTransform(rest, whole),
                FadeIn(more, shift=0.7 * DOWN),
                *self._equal(TEXT),
                *self._title("Un nombre ajouté", AMBER),
                run_time=0.6,
            )
            self.eq = eq
            self.until("ajouté", lead=0.1)
            self.play(pulse(eq[1:3], 1.3), pulse(more, 1.1), run_time=0.5)
            self.until("on le soustrait", lead=0.2)
            self.sfx("clack")
            eq = both()
            self._write(eq, {0: 0, 1: 1, 2: 2, 3: 5, 4: 6}, run_time=0.6)
            bal.free(more)
            rest, part = self._cut(whole, TEXT, "b-a")
            self.sfx("swish")
            self.play(*fly(more, part), bal.sway(0.04), run_time=0.6)
            self.play(*self._equal(EMERALD), pulse(eq[3:5], 1.2), pulse(eq[7:9], 1.2), run_time=0.5)
            self.until("On dit souvent", lead=0.15)
            # L'astuce entendue en classe : « + a » saute le « = » et devient « − a ».
            bal.free(rest)
            more, whole = loaded()
            eq = added()
            self._write(
                eq,
                {0: 0, 1: 1, 2: 2, 5: 3, 6: 4},
                *self._title("« Il change de côté » ?", CORAL),
                ReplacementTransform(rest, whole),
                FadeIn(more, shift=0.3 * DOWN, rate_func=LATE),
                *self._equal(TEXT),
                run_time=0.6,
            )
            top = np.array([eq[3].get_x(), EQUATION_POS[1], 0])
            wall = Line(top + 0.35 * UP, top + 1.6 * UP).set_stroke(CORAL, 7)
            minus = symbol("-", CORAL).move_to(eq[1])
            ghost = VGroup(eq[1].copy(), minus, eq[2].copy()).set_color(CORAL).set_z_index(8)
            home = ghost.get_center().copy()
            reach = np.array([wall.get_x() - 0.12 - ghost.get_right()[0], 0.95, 0])

            def show(far: float, fade: float = 1.0) -> None:
                """Le fantôme, de sa place (0) au mur (1) ; son signe change en route."""
                ghost.move_to(home + reach * np.array([far, np.sin(PI / 2 * far), 0]))
                ghost[0].set_opacity(fade * (far < 0.6))
                ghost[1].set_opacity(fade * (far >= 0.6))
                ghost[2].set_opacity(fade)

            self.until("change de côté", lead=0.3)
            show(0)
            self.add(ghost)
            self.sfx("swish")
            self.sfx("thud", time_offset=0.42)
            self.play(
                UpdateFromAlphaFunc(ghost, lambda _, t: show(t), rate_func=FALL),
                FadeIn(wall, rate_func=LATE),
                eq[1:3].animate.set_opacity(0.3),
                run_time=0.5,
            )
            no = cross_mark(CORAL, 0.6).move_to(wall.get_top() + 0.75 * RIGHT + 0.35 * DOWN)
            shake = wall.animate(rate_func=there_and_back).shift(0.1 * RIGHT)
            self.play(FadeIn(no, scale=1.8), pulse(ghost, 1.15), shake, run_time=0.4)
            self.play(
                UpdateFromAlphaFunc(ghost, lambda _, t: show(1 - t, 1 - t)),
                eq[1:3].animate.set_opacity(1),
                run_time=0.4,
            )
            self.remove(ghost)
            self.until("en fait", lead=0.2)
            self.sfx("clack")
            eq = both()
            self._write(
                eq,
                {0: 0, 1: 1, 2: 2, 3: 5, 4: 6},
                *(FadeOut(m, rate_func=EARLY) for m in (no, wall)),
                *self._title("On soustrait des deux côtés", AMBER),
                run_time=0.5,
            )
            bal.free(more)
            rest, part = self._cut(whole, TEXT, "b-a")
            self.sfx("swish")
            self.play(*fly(more, part), pulse(eq[3:5], 1.2), pulse(eq[7:9], 1.2), run_time=0.45)
            self.sfx("lock_click")
            self._write(solved, {0: 0, 5: 1, 6: 2, 7: 3, 8: 4}, *self._equal(EMERALD), run_time=0.5)
            self.play(pulse(solved[3:], 1.25), pulse(x, 1.1), pulse(rest, 1.1), run_time=0.6)
        self.trio = (x, more, rest)

    def beat_08_contraire(self) -> None:
        bal = self._resume()
        old = [m for loads in bal.loads.values() for m in loads]
        bal.empty()
        side = 0.72
        times = [x_block(side), block("\\vdots", CYAN, side, side, 40), x_block(side)]
        parts = [block("", TEXT, WIDE, side) for _ in range(3)]
        for mobs, pan, dx in ((times, LEFT_PAN, 0.25), (parts, RIGHT_PAN, 0)):
            for mob, y in zip(mobs, stacked(*mobs), strict=True):
                bal.put(pan, mob, dx, y)
        whole = block("b", TEXT, WIDE, 3 * side + 2 * GAP).move_to(VGroup(*parts))
        brace = Brace(VGroup(*times), LEFT, buff=0.12, color=AMBER)
        count = symbol("a", AMBER, 64).next_to(brace, LEFT, buff=0.12)
        product = tex(("a", AMBER), X, EQUALS, ("b", TEXT))
        split = tex(("{a x \\over a}", CYAN), EQUALS, ("{b \\over a}", TEXT))
        split[0][0].set_color(AMBER)
        split[0][2].set_color(TEXT)
        split[0][3].set_color(AMBER)
        split[2][2].set_color(AMBER)
        solved = tex(X, EQUALS, ("{b \\over a}", TEXT), ("\\quad (a \\neq 0)", MUTED))
        solved[2][2].set_color(AMBER)
        with self.say(VOIX[8]):
            self.sfx("tick")
            self.play(
                *self._out(getattr(self, "eq", VGroup()), *old),
                FadeIn(product, shift=0.2 * UP, rate_func=LATE),
                LaggedStart(*(FadeIn(m, shift=0.4 * DOWN) for m in times), lag_ratio=0.25),
                FadeIn(whole, rate_func=LATE),
                *self._equal(TEXT),
                *self._title("Un nombre qui multiplie", AMBER),
                run_time=0.7,
            )
            self.eq = product
            self.until("multiplie", lead=0.1)
            self.play(FadeIn(brace, shift=0.2 * RIGHT), FadeIn(count, scale=0.5), pulse(product[0], 1.35), run_time=0.45)
            self.until("on divise", lead=0.2)
            self.sfx("clack")
            self.remove(whole)
            self.add(*parts)
            self.play(
                *self._rewrite(split, {1: 0, 2: 1, 3: 2}),
                *(pulse(m, 1.06) for m in parts),
                run_time=0.6,
            )
            self._whole(split)
            self.until("les deux côtés", lead=0.0)
            for pair, dx in ((times, -0.9), (parts, 0.9)):
                bal.free(*pair[1:])
                self.play(
                    LaggedStart(*(FadeOut(m, shift=0.9 * UP + dx * RIGHT) for m in reversed(pair[1:])), lag_ratio=0.2),
                    *(self._out(brace, count) if pair is times else []),
                    run_time=0.4,
                )
            self.sfx("swish")
            share = symbol("b/a", TEXT, 52).move_to(parts[0])
            share[0][2].set_color(AMBER)
            self._write(solved, {0: 0, 1: 1, 2: 2}, *self._equal(EMERALD), FadeIn(share, scale=0.5), run_time=0.5)
            self.until("À chaque fois", lead=0.15)
            pairs = [
                card(tex(("+", TEXT), ("\\rightleftarrows", AMBER), ("-", TEXT)), padding=0.3, border=AMBER),
                card(tex(("\\times", TEXT), ("\\rightleftarrows", AMBER), ("\\div", TEXT)), padding=0.3, border=AMBER),
            ]
            for pair, pan in zip(pairs, (LEFT_PAN, RIGHT_PAN), strict=True):
                pair.move_to(bal.spot(pan, 0, 2.15))
            self.sfx("pop")
            self.play(FadeIn(pairs[0], scale=0.6), *self._title("L'opération contraire", AMBER), run_time=0.5)
            self.sfx("pop")
            self.play(FadeIn(pairs[1], scale=0.6), run_time=0.4)
            self.until("l'opération contraire", lead=0.2)
            self.play(*(p[1][1].animate.rotate(PI) for p in pairs), *(pulse(p, 1.07) for p in ()), run_time=0.8)
            self.play(*(pulse(p, 1.08) for p in pairs), run_time=0.6)
        self.leftovers = [*pairs, times[0], parts[0], share]

    # ========================= ACTE 4 : l'application =========================

    def beat_09_ecrire(self) -> None:
        bal = self._resume()
        bal.empty()
        light = bal.put(LEFT_PAN, ball(0.42, "?"), -0.75)
        heavy = bal.put(LEFT_PAN, racket(2.5), 0.4)
        money = self._eleven()
        first, second = x_block(), x_block()
        ten = pile(AMBER)
        with self.say(VOIX[9]):
            self.sfx("swish")
            self.play(
                *self._out(getattr(self, "eq", VGroup()), *getattr(self, "leftovers", [])),
                *(FadeIn(m, shift=0.6 * DOWN, rate_func=LATE) for m in (light, heavy, *money)),
                *self._equal(TEXT),
                *self._title("On écrit l'équation"),
                run_time=0.8,
            )
            self.eq = None
            self.until("elle coûte", lead=0.2)
            bal.free(light, heavy)
            bal.put(LEFT_PAN, first, -0.7)
            self.sfx("pop")
            one = tex(X)
            self.play(*self._become(light, first), *self._rewrite(one), run_time=0.5)
            self._whole(first)
            self.play(pulse(first, 1.12), pulse(one, 1.3), run_time=self.rt_to("La raquette", 0.7, high=0.8))
            self.until("La raquette", lead=0.05)
            bal.put(LEFT_PAN, second, -0.7, X_SIDE + GAP)
            bal.put(LEFT_PAN, ten, 0.45)
            second.save_state()
            second.move_to(ten.get_top() + (GAP + X_SIDE / 2) * UP)
            self.sfx("pop")
            self.play(
                FadeOut(heavy, rate_func=EARLY),
                FadeIn(second, scale=0.6, rate_func=LATE),
                LaggedStart(*(FadeIn(c, shift=0.15 * UP) for c in [*ten[0], ten[1]]), lag_ratio=0.12, rate_func=LATE),
                run_time=0.6,
            )
            self._whole(ten)
            three = tex(X, PLUS, X, PLUS, TEN)
            self._write(three, {0: 0}, run_time=0.5)
            self.until("En tout", lead=0.1)
            self.sfx("clack")
            self.play(second.animate.restore(), run_time=0.5)
            four = tex(("2", TEXT), X, PLUS, TEN)
            self._write(four, {0: 1, 2: 1, 3: 2, 4: 3}, pulse(first, 1.06), run_time=0.6)
            self.until("dix", lead=0.1)
            self.play(pulse(four[2:], 1.25), pulse(ten, 1.06), run_time=0.5)
            self.until("égal à onze", lead=0.25)
            full = tex(("2", TEXT), X, PLUS, TEN, EQUALS, ("11", TEXT))
            self.sfx("clack")
            self._write(full, {0: 0, 1: 1, 2: 2, 3: 3}, *(pulse(m, 1.08) for m in money), run_time=0.6)
            self.play(pulse(full, 1.06), bal.sway(0.04), run_time=0.7)
        self.solving = (first, second, ten, money)

    def beat_10_soustraire(self) -> None:
        bal, (first, second, ten, money) = self.bal, self.solving
        both = tex(("2", TEXT), X, PLUS, TEN, MINUS, TEN, EQUALS, ("11", TEXT), MINUS, TEN)
        less = tex(("2", TEXT), X, EQUALS, ("1", TEXT))
        with self.say(VOIX[10]):
            self.play(*self._title("On soustrait 10", AMBER), pulse(self.eq[3], 1.4), pulse(ten, 1.08), run_time=0.6)
            self.until("il est ajouté", lead=0.1)
            self.play(pulse(self.eq[2:4], 1.3), pulse(ten, 1.06), run_time=0.6)
            self.until("on le soustrait", lead=0.2)
            self.sfx("clack")
            links = {0: 0, 1: 1, 2: 2, 3: 3, 4: 6, 5: 7}
            self._write(both, links, Transform(money[0], pile(AMBER).move_to(money[0])), run_time=0.5)
            if (left := self.time_to("des deux côtés")) > 0.45:
                self.play(pulse(both[4:6], 1.2), pulse(both[8:10], 1.2), run_time=min(left - 0.1, 0.7))
            self.until("des deux côtés", lead=0.1)
            bal.free(ten, money[0])
            for k in range(5):
                self.sfx("tick", time_offset=0.16 * k, gain=-17)
            self.play(
                *(
                    LaggedStart(
                        *(FadeOut(c, shift=1.0 * UP + dx * RIGHT) for c in (stack[1], *reversed(stack[0]))), lag_ratio=0.18
                    )
                    for stack, dx in ((ten, -0.4), (money[0], 0.4))
                ),
                bal.sway(0.03),
                run_time=0.8,
            )
            self.remove(ten, money[0])
            self.sfx("swish")
            self._write(less, {0: 0, 1: 1, 6: 2, 7: 3}, *self._equal(EMERALD), run_time=0.45)
            self.until("deux fois", lead=0.15)
            self.play(
                pulse(less[:2], 1.25), *(m.animate.set_x(bal.spot(LEFT_PAN)[0]) for m in (first, second)), run_time=0.6
            )
            self.keep_alive("un euro", first, second, scale=1.06)
            self.until("un euro", lead=0.15)
            self.play(pulse(less[3], 1.4), money[1].animate.set_x(bal.spot(RIGHT_PAN)[0]), run_time=0.6)
            self.play(pulse(money[1], 1.15), run_time=0.5)

    def beat_11_diviser(self) -> None:
        bal, (first, second, _, money) = self.bal, self.solving
        one = money[1]
        split = tex(("{2 x \\over 2}", CYAN), EQUALS, ("{1 \\over 2}", TEXT))
        for k in (0, 3):
            split[0][k].set_color(AMBER)
        split[0][2].set_color(TEXT)
        split[2][2].set_color(AMBER)
        half = tex(X, EQUALS, ("{1 \\over 2}", TEXT))
        half[2][2].set_color(AMBER)
        found = tex(X, EQUALS, ("0{,}50", EMERALD))
        with self.say(VOIX[11]):
            self.play(
                *self._title("On divise par 2", AMBER),
                self.eq[0].animate.set_color(AMBER),
                *self._equal(TEXT),
                pulse(first, 1.1),
                run_time=0.5,
            )
            self.play(pulse(self.eq[0], 1.5), pulse(second, 1.1), run_time=self.rt_to("donc on divise", 0.7, high=0.7))
            self.until("on divise", lead=0.2)
            bal.free(one)
            cents = [
                bal.put(RIGHT_PAN, euro("50 c", radius=0.48), 0, y + 0.02) for y in (0, X_SIDE + GAP)
            ]
            self.sfx("clack")
            self.play(
                ReplacementTransform(one, cents[0]),
                ReplacementTransform(one.copy(), cents[1]),
                *(m.animate.set_x(bal.spot(LEFT_PAN)[0]) for m in (first, second)),
                *self._rewrite(split, {0: 0, 1: 0, 2: 1, 3: 2}),
                run_time=0.7,
            )
            self._whole(split)
            self.until("par deux", lead=0.1)
            bal.free(second, cents[1])
            self.sfx("swish")
            self._write(
                half,
                {0: 0, 1: 1, 2: 2},
                FadeOut(second, shift=0.9 * UP + 0.5 * LEFT),
                FadeOut(cents[1], shift=0.9 * UP + 0.5 * RIGHT),
                run_time=0.5,
            )
            self.until("La balle", lead=0.15)
            light = ball(0.5)
            light.move_to(bal.spot(LEFT_PAN) + 0.5 * UP)
            bal.free(first)
            bal.loads[LEFT_PAN].append(light)
            self.play(*self._become(first, light), *self._title("La solution", EMERALD), run_time=0.4)
            self._whole(light)
            price = pill("0,50 €", EMERALD, 48).move_to(bal.spot(LEFT_PAN, 0, 1.6))
            self.until("cinquante", lead=0.2)
            self.sfx("chime_warm")
            self.play(
                *self._rewrite(found, {0: 0, 1: 1, 2: 2}),
                FadeIn(price, scale=0.5),
                *self._equal(EMERALD),
                self._burst(light, radius=0.85),
                run_time=0.6,
            )
            self._whole(found)
            self.play(pulse(price, 1.15), pulse(found[2], 1.2), run_time=0.6)
        self.found = (light, price, cents[0])

    def beat_12_verifier(self) -> None:
        bal = self._resume()
        if hasattr(self, "found"):
            light, price, cents = self.found
        else:
            light, price, cents = ball(0.5), pill("0,50 €", EMERALD, 48), euro("50 c", radius=0.48)
            self.eq = tex(X, EQUALS, ("0{,}50", EMERALD))
            light.move_to(bal.spot(LEFT_PAN) + 0.5 * UP)
            self.add(light, price.move_to(bal.spot(LEFT_PAN, 0, 1.6)), cents, self.eq)
        bal.empty()
        letters = tex(X, PLUS, X, PLUS, TEN, EQUALS, ("11", TEXT))
        money = self._eleven()
        bal.free(*money)
        with self.say(VOIX[12]):
            self.sfx("clack")
            self.play(
                *self._out(cents),
                *(FadeIn(m, shift=0.6 * DOWN, rate_func=LATE) for m in money),
                *self._rewrite(letters, {0: (0, 2), 1: 5}),
                *self._equal(TEXT),
                *self._title("On vérifie", EMERALD),
                run_time=0.6,
            )
            self._whole(letters)
            bal.loads[RIGHT_PAN] += money
            bal.loads[LEFT_PAN] += [light, price]
            self.play(bal.tilt(-LEAN), *self._equal(CORAL), run_time=0.5)
            self.until("une balle", lead=0.3)
            values = tex(
                ("0{,}50", EMERALD), PLUS, ("0{,}50", EMERALD), PLUS, TEN, EQUALS, ("11", TEXT), font_size=56
            )
            tag = pill("0,50 €", EMERALD, 28).move_to(bal.spot(LEFT_PAN, 0, 1.1)).align_to((-3.45, 0, 0), LEFT)
            small = ball(0.4).move_to(bal.spot(LEFT_PAN, -0.75, 0.4))
            self.sfx("tick")
            self.play(
                *self._rewrite(values, {k: k for k in range(7)}),
                Transform(light, small),
                Transform(price, tag),
                run_time=0.6,
            )
            self._whole(values)
            self.keep_alive("une raquette", price, scale=1.12)
            self.until("une raquette", lead=0.35)
            heavy = bal.put(LEFT_PAN, racket(2.5), 0.64)
            bal.free(heavy)
            self.play(FadeIn(heavy, shift=0.9 * DOWN, rate_func=FALL), run_time=0.4)
            bal.loads[LEFT_PAN] += [heavy]
            total = tex(("0{,}50", EMERALD), PLUS, ("10{,}50", EMERALD), EQUALS, ("11", TEXT))
            self.sfx("thud", gain=-18)
            self.play(bal.tilt(0, spring=True), *self._equal(TEXT), run_time=0.8)
            cost = pill("10,50 €", EMERALD, 34).move_to(bal.spot(LEFT_PAN, 0.45, 2.85))
            self.sfx("tick")
            self._write(total, {0: 0, 1: 1, 2: 2, 3: 2, 4: 2, 5: 3, 6: 4}, FadeIn(cost, scale=0.5), run_time=0.6)
            self.keep_alive("Ça fait", cost, scale=1.12)
            self.until("Ça fait", lead=0.2)
            done = check_mark(EMERALD, 0.6).move_to((SAFE_X, -1.35, 0))
            self.sfx("lock_click")
            self.play(*self._equal(EMERALD), FadeIn(done, scale=1.8), pulse(total[4], 1.35), run_time=0.45)
            self.play(pulse(done, 1.2), pulse(total, 1.06), bal.sway(0.03), run_time=0.7)
        self.leftovers = [light, price, heavy, cost, done, *money]

    def beat_13_x_partout(self) -> None:
        bal = self._resume()
        bal.empty()
        blocks = [
            bal.put(LEFT_PAN, x_block(), -0.55),
            bal.put(LEFT_PAN, x_block(), 0.55),
            bal.put(LEFT_PAN, x_block(), 0, X_SIDE + GAP),
        ]
        other, one = bal.put(RIGHT_PAN, x_block(), -0.55), bal.put(RIGHT_PAN, euro(), 0.55)
        three = tex(("3", TEXT), X, EQUALS, X, PLUS, ("1", TEXT))
        both = tex(("3", TEXT), X, MINUS, X, EQUALS, X, PLUS, ("1", TEXT), MINUS, X)
        two = tex(("2", TEXT), X, EQUALS, ("1", TEXT))
        for eq, ks in ((both, (3, 9)),):
            for k in ks:
                eq[k].set_color(AMBER)
        with self.say(VOIX[13]):
            self.sfx("pop")
            self.play(
                *self._out(getattr(self, "eq", VGroup()), *getattr(self, "leftovers", [])),
                LaggedStart(*(FadeIn(b, shift=0.5 * DOWN) for b in blocks), lag_ratio=0.3, rate_func=LATE),
                *self._equal(TEXT),
                *self._title("Des x des deux côtés"),
                run_time=0.8,
            )
            self.eq = None
            left = tex(("3", TEXT), X)
            bal.free(other, one)
            self.play(*self._rewrite(left), bal.tilt(LEAN), run_time=0.5)
            for mob in (other, one):
                mob.shift(bal.drop(RIGHT_PAN) * UP)
            self.until("et un", lead=0.2)
            self.sfx("pop")
            self.play(
                *(FadeIn(m, shift=0.5 * DOWN) for m in (other, one)),
                *self._rewrite(three, {0: 0, 1: 1}),
                run_time=0.45,
            )
            self._whole(three)
            bal.loads[RIGHT_PAN] += [other, one]
            self.play(bal.tilt(0, spring=True), pulse(three[3], 1.4), run_time=0.8)
            self.keep_alive("On retire", other, one, scale=1.08)
            self.until("On retire", lead=0.15)
            self.sfx("clack")
            self._write(both, {0: 0, 1: 1, 2: 4, 3: 5, 4: 6, 5: 7}, *self._title("On retire un x", AMBER), run_time=0.6)
            self.until("de chaque", lead=0.1)
            bal.free(blocks[2], other)
            self.sfx("swish")
            self.play(
                FadeOut(blocks[2], shift=1.1 * UP + 0.4 * LEFT),
                FadeOut(other, shift=1.1 * UP + 0.4 * RIGHT),
                bal.sway(0.04),
                run_time=0.6,
            )
            self.until("il reste", lead=0.1)
            self.sfx("tick")
            self._write(two, {0: 0, 1: 1, 4: 2, 7: 3}, *self._equal(EMERALD), run_time=0.6)
            self.play(*(pulse(b, 1.12) for b in blocks[:2]), pulse(two[:2], 1.2), run_time=0.7)
        self.pair = (blocks[0], blocks[1], one)

    def beat_14_premier_degre(self) -> None:
        bal = self._resume()
        if not hasattr(self, "pair"):
            self.pair = (
                bal.put(LEFT_PAN, x_block(), -0.55),
                bal.put(LEFT_PAN, x_block(), 0.55),
                bal.put(RIGHT_PAN, euro(), 0.55),
            )
            self.eq = tex(("2", TEXT), X, EQUALS, ("1", TEXT))
            self.add(*self.pair, self.eq)
        left, right, one = self.pair
        bal.empty()
        side = 2.1
        square = bal.put(LEFT_PAN, block("x^2", CYAN, side, side, 84))
        coins = VGroup(*(euro("1", radius=0.33) for _ in range(9))).arrange_in_grid(3, 3, buff=0.05)
        bal.put(RIGHT_PAN, coins)
        with self.say(VOIX[14]):
            self.play(*self._title("Premier degré"), pulse(self.eq, 1.12), *self._equal(TEXT), run_time=0.6)
            self.keep_alive("n'est pas", left, right, scale=1.08)
            self.until("n'est pas", lead=0.25)
            powered = tex(("2", TEXT), X, ("{}^{2}", CORAL), EQUALS, ("1", TEXT))
            plain = tex(("2", TEXT), X, EQUALS, ("1", TEXT))
            self.sfx("pop")
            self._write(powered, {0: 0, 1: 1, 2: 3, 3: 4}, run_time=0.45)
            self.play(pulse(powered[2], 1.7), run_time=0.45)
            self.sfx("thud")
            self._write(plain, {0: 0, 1: 1, 3: 2, 4: 3}, run_time=0.5)
            self.until("Avec un carré", lead=0.2)
            squared = tex(("x^2", CYAN), EQUALS, ("9", TEXT))
            self.sfx("whoosh_soft")
            bal.free(coins)
            self.play(
                ReplacementTransform(VGroup(left, right), square),
                ReplacementTransform(one, coins[0]),
                LaggedStart(*(FadeIn(c, scale=0.4) for c in coins[1:]), lag_ratio=0.1),
                *self._rewrite(squared, {1: 0, 2: 1, 3: 2}),
                *self._title("Avec un carré", AMBER),
                run_time=0.9,
            )
            self._whole(squared)
            self._whole(coins)
            bal.loads[RIGHT_PAN] += [coins]
            self.keep_alive("il y a parfois", square, coins, scale=1.05)
            self.until("il y a parfois", lead=0.1)
            answers = []
            for value, pan in (("x = 3", LEFT_PAN), ("x = -3", RIGHT_PAN)):
                answers.append(pill(symbol(value, EMERALD, 56), EMERALD, 44).move_to(bal.spot(pan, 0, 2.85)))
                self.sfx("pop")
                self.play(FadeIn(answers[-1], scale=0.5), run_time=0.4)
            self.play(*(pulse(a, 1.12) for a in answers), *self._equal(EMERALD), run_time=0.7)
        self.leftovers = [square, coins, *answers]

    def beat_15_image_finale(self) -> None:
        tag = price_tag()
        body, before, off, left, now = tag
        VGroup(before, off, left).set_z_index(9)
        hidden = pill("?", CYAN, 50).move_to((0.75, before.get_y(), 0)).set_z_index(9)
        story = VGroup(
            bold("?", 54, CYAN), bold("→", 44, MUTED), bold("−20 %", 48, AMBER), bold("→", 44, MUTED), bold("40 €", 48)
        )
        story.arrange(RIGHT, buff=0.22).move_to(EQUATION_POS)
        asked = story[0].copy().set_x(SAFE_X)
        first = tex(("0{,}8", AMBER), X, font_size=60)
        whole = tex(("0{,}8", AMBER), X, EQUALS, ("40", TEXT))
        split = tex(X, EQUALS, ("{40 \\over 0{,}8}", TEXT))
        split[2][3:].set_color(AMBER)
        solved = tex(X, EQUALS, ("50", EMERALD))
        with self.say(VOIX[15]):
            self.sfx("swish")
            self.play(
                *self._out(getattr(self, "eq", VGroup()), *getattr(self, "leftovers", []), self._resume()),
                FadeIn(VGroup(body, now).set_z_index(8), shift=2.0 * UP, rate_func=EASE_OUT),
                *self._title("Un nombre te manque ?"),
                run_time=0.8,
            )
            self.eq = None
            self.play(
                FadeIn(hidden, scale=0.5), FadeIn(asked, scale=0.5), FadeIn(before, shift=0.2 * RIGHT), run_time=0.4
            )
            self.until("comme un prix", lead=0.0)
            self.play(pulse(hidden, 1.25), pulse(asked, 1.3), pulse(before, 1.1), run_time=0.5)
            self.until("une remise", lead=0.3)
            self.sfx("pop")
            self.play(
                FadeIn(off, scale=0.5),
                FadeIn(left, shift=0.2 * RIGHT, rate_func=LATE),
                ReplacementTransform(asked, story[0]),
                LaggedStart(*(FadeIn(m, shift=0.2 * RIGHT) for m in story[1:]), lag_ratio=0.25),
                run_time=0.6,
            )
            self.until("appelle-le", lead=0.1)
            named = pill(symbol("x", CYAN, 60), CYAN, 50).move_to(hidden).set_z_index(9)
            self.sfx("pop")
            self.play(
                ReplacementTransform(hidden, named),
                *self._out(story),
                FadeIn(first, shift=0.2 * UP, rate_func=LATE),
                pulse(left, 1.12),
                run_time=0.5,
            )
            self.eq = first
            self.until("écris", lead=0.15)
            self.sfx("tick")
            self._write(whole, {0: 0, 1: 1}, pulse(now, 1.1), run_time=0.6)
            self.until("et isole", lead=0.1)
            self.sfx("tick")
            self._write(split, {1: 0, 2: 1, 3: 2, 0: 2}, run_time=0.45)
            known = pill("50 €", EMERALD, 50).move_to(named).set_z_index(9)
            self.sfx("chime_warm")
            self._write(
                solved,
                {0: 0, 1: 1, 2: 2},
                ReplacementTransform(named, known),
                *self._title("Prix d'avant : 50 €", EMERALD),
                run_time=0.5,
            )
            self.play(self._burst(known, radius=0.95), pulse(known, 1.15), pulse(solved, 1.12), run_time=0.8)
        self.wait(0.3)
