"""Épisode 7 : fission et fusion nucléaires. Le script de référence est dans `script.md`.

Pendant la mise au point, `ACTES=3 manim ...` ne rend que la partie 3 (voir `ACTES`).
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Animation,
    AnnularSector,
    Circle,
    Create,
    Ellipse,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    Mobject,
    ReplacementTransform,
    RoundedRectangle,
    Sector,
    ShowPassingFlash,
    UpdateFromAlphaFunc,
    VGroup,
    always_redraw,
    linear,
    rate_functions,
    there_and_back,
)
from noyaux import (
    FISSION,
    SMALL,
    Flow,
    Gauge,
    Nucleus,
    Plasma,
    Rays,
    Scales,
    Steam,
    Sun,
    Thermometer,
    Valley,
    ball,
    bold,
    bulb,
    burst,
    chain,
    chip,
    dots_in_disc,
    earth,
    number,
    one_small,
    pack,
    pill,
    pointer,
    tex,
    tower,
    train,
    two_small,
)

from core.short_scene import ShortScene
from core.theme import (
    AMBER,
    BG,
    BORDER,
    CORAL,
    CYAN,
    EARLY,
    EMERALD,
    EQUATION_POS,
    LATE,
    MUTED,
    SAFE_X,
    SMOOTH,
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
    1: "Chaque seconde, le Soleil perd quatre millions de tonnes, à cause de la fusion nucléaire. Cette masse devient l'énergie qui nous éclaire.",
    2: "Au centre de chaque atome, il y a un noyau : des protons et des neutrons. La fusion, c'est quand de petits noyaux s'assemblent en un seul.",
    3: "La fission, c'est l'inverse : un très gros noyau se casse en deux, comme dans les centrales nucléaires.",
    4: "Pourtant, les deux libèrent de l'énergie. Comment est-ce possible ?",
    5: "Dans les deux cas, le nombre total de protons et de neutrons ne change pas. Mais ils pèsent un peu moins qu'avant : la masse perdue devient de l'énergie.",
    6: "Combien d'énergie ? La masse perdue, multipliée par le carré de la vitesse de la lumière : c'est la formule d'Einstein.",
    7: "Et la lumière va si vite qu'un peu de masse donne une énergie énorme.",
    8: "Mais d'où vient cette perte ? De près, les protons et les neutrons s'attirent : en s'attachant, ils libèrent de l'énergie, donc ils s'allègent.",
    9: "Plus le noyau est solide, plus ils sont légers. Et les plus solides sont de taille moyenne, comme le noyau du fer.",
    10: "Assembler des petits ou casser un très gros, ça donne des noyaux plus solides, et un total plus léger : voilà d'où vient l'énergie. Pour revenir en arrière, il faudrait la rendre.",
    11: "Dans une centrale, un neutron casse un noyau d'uranium. Deux ou trois neutrons en sortent, et certains cassent d'autres noyaux : c'est la réaction en chaîne.",
    12: "Quand tous ses noyaux sont cassés, un kilo d'uranium perd environ un gramme : autant d'énergie qu'en brûlant trois mille tonnes de charbon.",
    13: "La fusion est plus dure à lancer : de loin, les noyaux se repoussent. À des millions de degrés, ils vont assez vite pour se toucher. Et aucune centrale n'utilise encore la fusion.",
    14: "Dans le Soleil, quand un kilo d'hydrogène devient de l'hélium, il perd sept grammes : sept fois plus{plusse} que l'uranium.",
    15: "Le Soleil brille depuis quatre milliards et demi d'années. Et la fusion ne lui a même pas pris un millième de sa masse.",
}

ACTES = {
    "1": ("beat_01_soleil", "beat_02_fusion", "beat_03_fission"),
    "2": ("beat_04_question", "beat_05_masse", "beat_06_formule", "beat_07_enorme"),
    "3": ("beat_08_perte", "beat_09_vallee", "beat_10_declic"),
    "4": ("beat_11_chaine", "beat_12_uranium"),
    "5": ("beat_13_difficile", "beat_14_hydrogene", "beat_15_image_finale"),
}

LOSS = 4.2592e6  # tonnes perdues par le Soleil chaque seconde
SUN_AT, SUN_R = np.array([SAFE_X, -0.72, 0]), 1.6
FALL = rate_functions.ease_in_quad
# Entrée qui commence avant la fin des sorties : l'écran n'est jamais vide.
SOON = rate_functions.squish_rate_func(SMOOTH, 0.25, 0.9)
LAND = rate_functions.ease_out_cubic


def pulse(mob: Mobject, scale: float = 1.12, **kwargs) -> Animation:
    return mob.animate(rate_func=there_and_back, **kwargs).scale(scale)


def at(x: float, y: float) -> np.ndarray:
    return np.array([x, y, 0.0])


class Ep07FissionFusion(ShortScene):
    SHOW_SAFE_ZONE = False

    def construct(self) -> None:
        self.eq: Mobject | None = None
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

    def _title(self, text: str, color: str = CYAN) -> list[Animation]:
        return self.swap_title(Badge(text, color, 40))

    def _say_eq(self, new: Mobject) -> list[Animation]:
        """La ligne du haut devient `new` : l'ancienne sort, puis la nouvelle entre."""
        old, self.eq = self.eq, fit_safe(new, 5.7).move_to(EQUATION_POS)
        gone = self._out(old, shift=0.2 * UP) if old else []
        return [*gone, FadeIn(new, shift=0.2 * UP, rate_func=LATE if gone else SMOOTH)]

    def _clear(self, *keep: Mobject) -> list[Animation]:
        """Sort tout, sauf le titre (remplacé par `_title`), la ligne du haut et `keep`."""
        kept = [m for m in (self.title, self.eq, *keep) if m is not None]
        for mob in self.stage(*kept):
            for part in mob.get_family():
                if isinstance(part, Flow):
                    part.clear_updaters()
        return self.exits(*kept)

    def _flight(self, mob: Mobject, *stops, **kwargs) -> Animation:
        """Déplace `mob` d'un point à l'autre sans le regrouper avec autre chose."""
        path = np.array([mob.get_center(), *stops])

        def move(m: Mobject, alpha: float) -> None:
            spot = alpha * (len(path) - 1)
            k = min(int(spot), len(path) - 2)
            m.move_to(path[k] + (spot - k) * (path[k + 1] - path[k]))

        return UpdateFromAlphaFunc(mob, move, **{"rate_func": SMOOTH, **kwargs})

    # ========================= ACTE 1 : l'accroche =========================

    def _sky(self) -> None:
        """Le Soleil, ses rayons, et ce qu'il a perdu depuis le début de la vidéo."""
        self.sun = Sun(SUN_R, SUN_AT)
        self.rays = Rays(self.sun)
        self.since = bold("depuis le début de la vidéo", 28, MUTED).move_to(at(SAFE_X, -2.56))
        self.count = always_redraw(lambda: number(LOSS * self.renderer.time, 38).move_to(at(SAFE_X, -2.96)))

    def beat_01_soleil(self) -> None:
        self._sky()
        self.title = Badge("Chaque seconde", AMBER, 40).move_to(TITLE_POS)
        self.add(self.rays, self.sun, self.title, self.since, self.count)
        world = earth(0.36).move_to(at(2.08, 1.02))
        with self.say(VOIX[1]):
            self.sfx("whoosh_soft")
            self.play(pulse(self.sun, 1.07), pulse(self.title, 1.06), run_time=0.8)
            self.until("quatre millions", lead=0.25)
            self.sfx("pop")
            self.play(*self._say_eq(bold("− 4 000 000 tonnes", 50, AMBER)), run_time=0.4)
            self.play(pulse(self.eq, 1.1), pulse(self.sun, 0.94), run_time=0.7)
            self.until("la fusion", lead=0.25)
            self.sfx("tick")
            self.play(*self._title("La fusion nucléaire", AMBER), pulse(self.sun, 1.06), run_time=0.6)
            self.until("Cette masse", lead=0.1)
            self.play(pulse(self.eq, 1.1), FadeIn(world, scale=0.4), run_time=0.6)
            self.until("devient", lead=0.1)
            self.play(*self._say_eq(chain(("masse", AMBER), ("→", TEXT), ("énergie", AMBER), size=46)), run_time=0.5)
            self.until("qui nous", lead=0.2)
            way = (world.get_center() - SUN_AT) / np.linalg.norm(world.get_center() - SUN_AT)
            beam = Line(SUN_AT + 1.05 * SUN_R * way, world.get_center() - 0.4 * way).set_stroke(AMBER, 16)
            self.sfx("pop")
            self.play(ShowPassingFlash(beam, time_width=0.9), run_time=0.5)
            glowing = beam.copy().set_stroke(AMBER, 12, opacity=0.6)
            self.play(world[2].animate.shift(0.5 * way), FadeIn(glowing), pulse(world[0], 1.12), run_time=0.5)
            self.play(pulse(self.sun, 1.05), pulse(world, 1.2), run_time=0.7)

    # ========================= ACTE 2 : ce que c'est =========================

    def beat_02_fusion(self) -> None:
        heart = at(SAFE_X, -0.6)
        orbits = VGroup(*(Ellipse(width=4.9, height=1.5).set_stroke(BORDER, 5).rotate(k * PI / 3) for k in range(3)))
        electrons = VGroup(*(Circle(radius=0.11, fill_color=TEXT, fill_opacity=1, stroke_width=0) for _ in range(3)))
        shell = VGroup(orbits, electrons).move_to(heart)
        shell.clock = 0.0

        def run(group: VGroup, dt: float) -> None:
            group.clock += dt
            for k, dot in enumerate(group[1]):
                dot.move_to(group[0][k].point_from_proportion((0.55 * group.clock + 0.31 * k) % 1))

        run(shell, 0)
        shell.add_updater(run)
        core = Nucleus("pn" * 6, 0.1, where=heart)
        with self.say(VOIX[2]):
            self.count.clear_updaters()
            self.sfx("whoosh_soft")
            leaving = [m for m in self._clear() if m.mobject is not self.sun]
            self.play(
                FadeOut(self.sun, scale=5, rate_func=rate_functions.ease_in_sine),
                *leaving,
                *self._out(self.eq),
                *self._title("Le noyau d'un atome"),
                FadeIn(shell, scale=0.2, rate_func=LATE),
                FadeIn(core, scale=0.2, rate_func=LATE),
                run_time=0.9,
            )
            self.eq = None
            self.until("il y a un noyau", lead=0.1)
            name = pill("noyau", TEXT, 36).move_to(at(1.6, 1.3))
            arrow = pointer(name.get_corner(DOWN + LEFT) + at(0.15, -0.05), heart + at(0.42, 0.42), TEXT)
            self.sfx("pop")
            self.play(
                FadeIn(name, scale=0.6), FadeIn(arrow, shift=0.2 * (DOWN + LEFT)), core.swell(scale=1.5), run_time=0.5
            )
            self.until("des protons", lead=0.45)
            self.sfx("swish")
            shell.clear_updaters()
            self.play(
                *self._out(name, arrow),
                FadeOut(shell, scale=2.6),
                core.go(pack(12, 0.36, heart), r=0.36),
                run_time=0.55,
            )
            names = VGroup(
                pill("protons", CYAN, 38).move_to(at(-1.85, -2.9)), pill("neutrons", MUTED, 38).move_to(at(1.1, -2.9))
            )
            words = chain(("noyau", TEXT), ("=", TEXT), ("protons", CYAN), ("+", TEXT), ("neutrons", MUTED), size=38)
            self.play(FadeIn(names[0], scale=0.6), *self._say_eq(words), core.swell("p", 1.35), run_time=0.45)
            self.until("neutrons", lead=0.2)
            self.play(FadeIn(names[1], scale=0.6), core.swell("n", 1.35), run_time=0.5)
            self.until("La fusion", lead=0.35)
            pair = Nucleus(SMALL, 0.36, two_small(0.36, at(-3.2, -0.6), at(2.4, -0.6)))
            self.sfx("whoosh_soft")
            self.play(
                *self._out(core, scale=0.4),
                *self._out(names),
                *self._out(self.eq),
                FadeIn(pair, rate_func=LATE),
                *self._title("La fusion"),
                run_time=0.7,
            )
            self.eq = None
            self.play(
                pair.go(
                    two_small(0.36, at(-2.75, -0.5), at(1.95, -0.7)), two_small(0.36, at(-2.6, -0.6), at(1.8, -0.6))
                ),
                run_time=self.rt_to("de petits noyaux", 0.85),
            )
            self.until("de petits noyaux", lead=0.1)
            words = chain(("petit", CYAN), ("+", TEXT), ("petit", CYAN), ("→", TEXT), ("un seul", CYAN), size=42)
            self.play(
                *self._say_eq(words),
                pair.go(two_small(0.36, at(-2.2, -0.6), at(1.4, -0.6))),
                run_time=self.rt_to("s'assemblent", 0.9),
            )
            self.until("s'assemblent", lead=0.05)
            self.play(pair.go(one_small(0.36, heart), rate_func=FALL), run_time=0.4)
            self.sfx("clack")
            self.play(*burst(heart, 1.7), pair.swell(scale=1.15), run_time=0.5)
            self.play(pair.go(one_small(0.5, heart), r=0.5), pulse(words[4], 1.07), run_time=0.5)
        self.pair = pair

    def beat_03_fission(self) -> None:
        heart, r = at(SAFE_X, -0.6), 0.2
        big = FISSION.nucleus(r, heart, at(-4.6, -0.6))
        words = chain(("très gros", CYAN), ("→", TEXT), ("deux morceaux", CYAN), size=42)
        with self.say(VOIX[3]):
            self.sfx("whoosh_soft")
            self.play(
                *self._out(self.pair, shift=1.5 * UP, scale=0.3),
                FadeIn(big, scale=0.4, rate_func=SOON),
                *self._say_eq(words),
                *self._title("La fission"),
                run_time=0.8,
            )
            self.keep_alive("un très gros", self.title, scale=1.05)
            self.until("un très gros", lead=0.1)
            self.play(pulse(words[0], 1.12), big.swell(scale=1.12), run_time=0.6)
            self.until("se casse", lead=0.45)
            self.sfx("swish")
            self.play(big.go(FISSION.before(r, heart), rate_func=FALL), run_time=0.4)
            self.sfx("thud")
            apart = FISSION.after(r, heart, at(-1.55, 0), at(1.3, 0), [at(-0.2, 1.75), at(0.35, -1.9), at(-0.9, -1.7)])
            self.play(big.go(FISSION.stretched(r, heart), apart), *burst(heart, 1.8), run_time=0.85)
            self.until("comme dans", lead=0.15)
            towers = VGroup(tower(2.1).move_to(at(-1.75, -2.2)), tower(2.1).move_to(at(0.95, -2.2)))
            small = FISSION.after(
                0.105, at(SAFE_X, 0.85), at(-0.95, 0), at(0.9, 0), [at(0, 0.6), at(-2.2, 0.3), at(2.3, 0.2)]
            )
            steam = VGroup(*(Steam(t.get_top() + 0.1 * DOWN) for t in towers))
            self.sfx("clack")
            self.play(big.go(small, r=0.105), FadeIn(towers, shift=1.2 * UP, rate_func=LATE), run_time=0.8)
            self.add(steam)
            self.play(*(s.shine(1) for s in steam), run_time=0.4)
            self.play(big.swell(scale=1.15), pulse(self.title, 1.06), run_time=0.8)
        self.big = big

    def _rows(self) -> None:
        """Les deux réactions l'une sous l'autre : « avant » à gauche, « après » à droite."""
        r, y = 0.23, 0.85
        s, z = 0.1, -1.75
        out = FISSION.after(
            s, at(1.3, z), at(-0.62, -0.25), at(0.58, -0.16), [at(-0.02, 0.4), at(-0.16, 0.63), at(0.12, 0.65)]
        )
        self.before = (
            Nucleus(SMALL, r, two_small(r, at(-2.65, y), at(-1.55, y))),
            FISSION.nucleus(s, at(-2.0, z)),
        )
        self.after = (Nucleus(SMALL, r, one_small(r, at(1.3, y))), Nucleus(FISSION.kinds, s, out))
        self.arrows = VGroup(*(pointer(at(-0.98, h), at(0.02, h), TEXT, 9) for h in (y, z)))
        self.names = VGroup(
            bold("fusion", 30).move_to(at(-0.48, y + 0.42)), bold("fission", 30).move_to(at(-0.48, z + 0.42))
        )

    def beat_04_question(self) -> None:
        self._rows()
        moving = []
        if hasattr(self, "big"):  # le noyau cassé du beat précédent prend sa place dans la rangée
            goal = np.array([m.get_center() for m in self.after[1]])
            moving = [self.big.go(goal, r=self.after[1].r)]
            self.after = (self.after[0], self.big)
        lines = [VGroup(*parts) for parts in zip(self.arrows, self.names, strict=True)]
        with self.say(VOIX[4]):
            self.sfx("whoosh_soft")
            self.play(
                *self._clear(*(self.after[1:] if moving else ())),
                *self._out(self.eq) if self.eq else (),
                *moving,
                *(
                    FadeIn(m, scale=0.6, rate_func=SOON)
                    for m in (*self.before, *self.after[: 1 if moving else 2], *lines)
                ),
                *self._title("Pourquoi les deux ?", AMBER),
                run_time=0.7,
            )
            self.eq = None
            self.until("libèrent", lead=0.1)
            self.sfx("pop")
            self.play(
                *self._say_eq(bold("de l'énergie, deux fois", 42, AMBER)),
                *burst(self.after[0].get_center(), 1.0),
                *burst(self.after[1].get_center(), 1.2),
                *(m.swell(scale=1.15) for m in self.after),
                run_time=0.6,
            )
            self.until("Comment", lead=0.15)
            self.play(
                self.after[0].swell(scale=1.15),
                self.before[1].swell(scale=1.15),
                pulse(self.title, 1.1),
                run_time=0.8,
            )
            self.play(self.before[0].swell(scale=1.15), self.after[1].swell(scale=1.15), run_time=0.7)

    # ========================= ACTE 3 : la règle générale =========================

    def beat_05_masse(self) -> None:
        heads = VGroup(
            bold("avant", 32, MUTED).move_to(at(-2.1, 1.62)), bold("après", 32, MUTED).move_to(at(1.3, 1.62))
        )
        counts = [
            VGroup(
                *(
                    bold(c, 44, col).move_to(at(x, h))
                    for c, col, x in ((n, TEXT, -2.1), ("=", EMERALD, -0.48), (n, TEXT, 1.3))
                )
            )
            for n, h in (("4", 0.05), ("236", -0.62))
        ]
        fused, broken = Scales(at(-0.4, 0.3)), Scales(at(-0.4, -2.63))
        with self.say(VOIX[5]):
            self.play(
                *self._say_eq(bold("protons + neutrons", 42, CYAN)),
                FadeIn(heads, shift=0.2 * DOWN),
                *self._title("Même nombre de billes", EMERALD),
                run_time=0.6,
            )
            self.until("le nombre", lead=0.1)
            for k, words in enumerate(("de protons", "ne change")):
                self.sfx("tick")
                self.play(
                    FadeIn(counts[k][0], scale=0.5),
                    self.before[k].swell(scale=1.2),
                    run_time=self.rt_to(words, 0.35, high=0.6),
                )
                self.sfx("tick")
                self.play(
                    FadeIn(counts[k][1:], scale=0.5),
                    self.after[k].swell(scale=1.2),
                    run_time=self.rt_to(words, 0.6, high=0.6),
                )
            self.play(*(pulse(c[1], 1.5) for c in counts), run_time=0.5)
            self.until("Mais ils", lead=0.3)
            self.sfx("clack")
            self.play(
                *self._out(*counts, self.arrows, self.names),
                *(FadeIn(m, shift=0.4 * UP, rate_func=LATE) for m in (fused, broken)),
                *self._title("Un peu plus léger", AMBER),
                run_time=0.55,
            )
            self.until("un peu moins", lead=0.25)
            self.sfx("thud", gain=-16)
            self.play(
                *(m.tilt(0.115, [self.before[k]], [self.after[k]]) for k, m in enumerate((fused, broken))),
                *self._out(heads),
                *self._say_eq(chain(("avant", TEXT), (">", AMBER), ("après", TEXT), size=46)),
                run_time=self.rt_to("la masse perdue", 0.75),
            )
            self.until("la masse perdue", lead=0.2)
            chips = [chip(0.44).move_to(m.get_center()) for m in self.after]
            goals = (at(-0.4, 1.05), at(-0.4, -1.5))
            self.sfx("pop")
            words = chain(("masse perdue", AMBER), ("→", TEXT), ("énergie", AMBER), size=42)
            self.play(
                *(FadeIn(c, scale=0.3) for c in chips),
                *(self._flight(c, g) for c, g in zip(chips, goals, strict=True)),
                *self._say_eq(words),
                run_time=0.5,
            )
            self.until("devient", lead=0.05)
            self.sfx("chime_warm", gain=-16)
            self.play(*burst(goals[0], 0.9), *burst(goals[1], 0.9), *(pulse(c, 1.35) for c in chips), run_time=0.6)
            self.play(*(m.swell(scale=1.12) for m in self.after), *(pulse(c, 1.2) for c in chips), run_time=0.7)
        self.chips = chips

    def beat_06_formule(self) -> None:
        eq = tex(("E", AMBER), ("=", TEXT), ("m", AMBER), (r"\times", TEXT), ("c^2", TEXT), font_size=104)
        sheets = VGroup()
        for letter, words, color, y in (
            ("E", "énergie libérée", AMBER, 0.75),
            ("m", "masse perdue", AMBER, -0.6),
            ("c", "vitesse de la lumière", TEXT, -1.95),
        ):
            box = card(width=5.9, height=1.15)
            sign = tex((letter, color), font_size=76).move_to(box.get_left() + 0.65 * RIGHT)
            text = fit_safe(bold(words, 38, color), 4.3)
            sheet = VGroup(box, sign, text.next_to(box.get_left() + 1.25 * RIGHT, RIGHT, buff=0))
            sheets.add(sheet.move_to(at(SAFE_X, y)))
        speed = bold("300 000 000 m/s", 34, MUTED).move_to(at(0, -2.18)).align_to(sheets[2][2], LEFT)
        sheets[2][2].shift(0.24 * UP)
        chips = self.chips
        with self.say(VOIX[6]):
            self.sfx("whoosh_soft")
            self.play(
                *self._clear(*chips),
                *self._out(self.eq),
                *(self._flight(c, at(SAFE_X, -0.6)) for c in chips),
                FadeIn(sheets[0], shift=0.3 * UP, rate_func=LATE),
                *self._title("Combien d'énergie ?", AMBER),
                run_time=0.7,
            )
            self.eq = eq
            self.sfx("pop")
            self.play(FadeIn(eq[0], scale=0.4), pulse(sheets[0][1], 1.25), run_time=0.4)
            self.play(FadeIn(eq[1], scale=0.4), *(pulse(c, 1.3) for c in chips), run_time=0.45)
            self.until("La masse perdue", lead=0.15)
            self.sfx("pop")
            self.remove(chips[1])
            self.play(
                ReplacementTransform(chips[0], eq[2]), FadeIn(sheets[1], shift=0.3 * UP, rate_func=LATE), run_time=0.6
            )
            self.until("multipliée", lead=0.1)
            self.sfx("tick")
            self.play(FadeIn(eq[3], scale=0.3), pulse(sheets[1][1], 1.2), run_time=0.45)
            self.until("le carré", lead=0.15)
            self.sfx("pop")
            self.play(FadeIn(eq[4][0], scale=0.4), FadeIn(eq[4][1], scale=3.5), run_time=0.5)
            self.until("la vitesse", lead=0.1)
            streak = Line(at(-3.2, -2.46), at(2.4, -2.46)).set_stroke(TEXT, 9)
            self.sfx("swish")
            self.play(FadeIn(sheets[2], shift=0.3 * UP), FadeIn(speed, shift=0.3 * UP), run_time=0.4)
            self.play(ShowPassingFlash(streak, time_width=0.35), pulse(eq[4][0], 1.2), run_time=0.4)
            self.play(ShowPassingFlash(streak.copy(), time_width=0.35), run_time=0.4)
            self.until("c'est la formule", lead=0.2)
            self.sfx("lock_click")
            self.play(*self._title("La formule d'Einstein", AMBER), pulse(eq, 1.1), run_time=0.7)
            self.play(LaggedStart(*(pulse(s[1], 1.25) for s in sheets), lag_ratio=0.3), run_time=0.9)
        self.sheets, self.speed = sheets, speed

    def beat_07_enorme(self) -> None:
        eq, spot = self.eq, at(SAFE_X, -2.15)
        square = VGroup(tex(("c^2 =", TEXT), font_size=64), fit_safe(bold("90 000 000 000 000 000", 43), 5.8)).arrange(
            DOWN, buff=0.3
        )
        square.move_to(at(SAFE_X, -0.75))
        with self.say(VOIX[7]):
            self.sfx("swish")
            speed_card = VGroup(self.sheets[2], self.speed)
            self.play(
                *self._out(self.sheets[0], self.sheets[1]),
                speed_card.animate.shift(2.7 * UP),
                *self._title("Un nombre gigantesque", TEXT),
                run_time=0.6,
            )
            self.sfx("tick")
            self.play(
                FadeIn(square[0]),
                LaggedStart(*(FadeIn(d, scale=0.4) for d in square[1]), lag_ratio=0.12),
                run_time=self.rt_to("un peu de masse", 0.85, low=0.5),
            )
            grain = chip(0.24).move_to(spot)
            self.until("un peu de masse", lead=0.1)
            self.sfx("pop")
            self.play(FadeIn(grain, scale=0.2), pulse(eq[2], 1.3), run_time=0.4)
            self.until("une énergie", lead=0.15)
            self.sfx("whoosh_soft", gain=-8)
            light = (
                Circle(radius=0.2, fill_color=AMBER, fill_opacity=0.55, stroke_width=0).move_to(spot).set_z_index(-1)
            )
            self.add(light)
            self.play(light.animate(rate_func=FALL).scale(48), pulse(eq[0], 1.3), run_time=0.6)
            self.play(light.animate.set_opacity(0.25), *burst(spot, 2.6), run_time=0.6)
            self.play(light.animate.set_opacity(0.1), pulse(eq[0], 1.25), run_time=0.6)

    def beat_08_perte(self) -> None:
        r, heart = 0.52, at(-0.95, -0.75)
        far = np.array([at(-2.75, 0.75), at(0.75, 0.85), at(0.7, -2.4), at(-2.7, -2.35)])
        near = np.array([at(-1.9, 0.1), at(-0.15, 0.2), far[2], far[3]])
        first = np.array([at(-1.47, -0.1), at(-0.47, 0.0), far[2], far[3]])
        close = np.array([at(-1.47, 0.0), at(-0.47, 0.05), at(-0.2, -1.6), at(-1.75, -1.6)])
        bond = one_small(r, heart)[[0, 1, 2, 3]]
        four = Nucleus(SMALL, r, far)
        gauge = Gauge(at(2.08, -2.35), height=3.4, width=0.6)
        name = bold("masse", 28, CYAN).move_to(at(2.0, -2.85))
        with self.say(VOIX[8]):
            self.sfx("whoosh_soft")
            self.play(
                *self._clear(),
                *self._out(self.eq) if self.eq else (),
                FadeIn(four, scale=0.5, rate_func=SOON),
                FadeIn(gauge, shift=0.4 * LEFT, rate_func=SOON),
                FadeIn(name, rate_func=LATE),
                *self._title("D'où vient la perte ?"),
                run_time=0.7,
            )
            self.eq = None
            self.play(
                four.go(far + 0.18 * np.array([UP, DOWN, LEFT, RIGHT]), far), run_time=self.rt_to("De près", 0.85)
            )
            self.until("De près", lead=0.1)
            self.sfx("swish")
            self.play(four.go(near), run_time=self.rt_to("les protons", 0.9))
            pulls = VGroup(
                pointer(near[0] + 0.8 * UP + 0.1 * LEFT, near[0] + 0.8 * UP + 0.72 * RIGHT, TEXT, 11),
                pointer(near[1] + 0.7 * UP + 0.1 * RIGHT, near[1] + 0.7 * UP + 0.72 * LEFT, TEXT, 11),
            )
            self.play(four.swell("p", 1.18), run_time=0.45)
            self.until("neutrons", lead=0.1)
            self.play(four.swell("n", 1.18), run_time=0.45)
            self.until("s'attirent", lead=0.25)
            self.play(FadeIn(pulls, scale=0.5), *self._say_eq(bold("de près, ils s'attirent", 42)), run_time=0.4)
            self.until("en s'attachant", lead=0.05)
            self.play(four.go(first, rate_func=FALL), FadeOut(pulls, rate_func=EARLY), run_time=0.4)
            self.sfx("clack")
            self.play(*burst((first[0] + first[1]) / 2, 1.3), gauge.drop(0.87), four.swell(scale=1.06), run_time=0.4)
            self.until("ils libèrent", lead=0.1)
            self.play(
                four.go(close, bond, rate_func=FALL),
                *self._say_eq(chain(("moins d'énergie", AMBER), ("→", TEXT), ("moins lourd", CYAN), size=38)),
                run_time=0.5,
            )
            self.sfx("clack")
            self.play(*burst(heart, 2.0), gauge.drop(0.72), run_time=0.55)
            self.until("donc ils", lead=0.1)
            self.sfx("tick")
            self.play(four.go(bond + 0.35 * UP, bond), pulse(gauge, 1.05), pulse(name, 1.06), run_time=1.0)
        self.four, self.gauge, self.gauge_name = four, gauge, name

    def beat_09_vallee(self) -> None:
        self._landscape()
        valley = self.valley
        weight = ball("p", 0.3).move_to(at(-3.15, 1.15))
        ends = VGroup(
            bold("lourd", 30, CORAL).move_to(at(-2.42, 1.42)), bold("léger", 30, EMERALD).move_to(at(-2.42, -2.12))
        )
        four, heart = self.four, at(0.25, -0.75)
        ring = Circle(radius=1.12).set_stroke(EMERALD, 7).move_to(heart)
        with self.say(VOIX[9]):
            self.sfx("swish")
            self.play(
                *self._clear(four),
                four.go(one_small(0.44, heart), r=0.44),
                FadeIn(ring, scale=1.5, rate_func=LATE),
                Create(valley.axes[0], rate_func=LATE),
                FadeIn(weight, scale=0.5, rate_func=LATE),
                FadeIn(ends[0], rate_func=LATE),
                *self._title("Le plus solide ?", EMERALD),
                run_time=0.7,
            )
            self.play(
                *self._say_eq(chain(("plus solide", EMERALD), ("→", TEXT), ("plus léger", CYAN), size=42)),
                weight.animate.scale(0.5).move_to(at(-3.15, -2.1)),
                FadeIn(ends[1], rate_func=LATE),
                ring.animate(rate_func=there_and_back).scale(0.88),
                run_time=self.rt_to("légers", 0.95),
            )
            self.until("Et les plus", lead=0.45)
            self.sfx("tick")
            self.play(
                *self._out(four, ring, scale=0.3),
                Create(valley.axes[1], rate_func=EARLY),
                FadeIn(self.size, shift=0.2 * LEFT),
                Create(valley.curve, rate_func=LATE),
                LaggedStart(*(FadeIn(m, scale=0.3) for m in (self.light, self.iron, self.heavy)), lag_ratio=0.45),
                run_time=1.0,
            )
            self.play(FadeIn(self.tags[0], shift=0.2 * DOWN), FadeIn(self.tags[2], shift=0.2 * DOWN), run_time=0.4)
            self.until("de taille moyenne", lead=0.1)
            self.play(self.iron.swell(scale=1.4), FadeIn(self.halo, scale=0.4), run_time=0.6)
            self.until("comme le noyau", lead=0.1)
            self.sfx("lock_click")
            self.play(
                FadeIn(self.tags[1], scale=0.5),
                *self._title("Le plus solide : le fer", EMERALD),
                pulse(self.halo, 1.25),
                run_time=0.6,
            )
            self.play(self.iron.swell(scale=1.3), pulse(self.tags[1], 1.12), run_time=0.8)
        self.ends = VGroup(weight, ends)

    def _landscape(self) -> None:
        """La vallée et ses trois noyaux repères."""
        r = 0.065
        valley = self.valley = Valley()
        self.light = Nucleus("p", 0.11, where=valley.at(1, 0.15))
        self.iron = Nucleus("pn" * 7, r, where=valley.at(56, 0.33))
        self.heavy_at = valley.at(236, 0.55)
        self.heavy = FISSION.nucleus(r, self.heavy_at, at(4.6, 0.6))
        self.halo = Circle(radius=0.37).set_stroke(EMERALD, 6).move_to(valley.at(56, 0.33))
        self.tags = VGroup(
            bold("hydrogène", 30).move_to(at(-1.45, 0.72)),
            pill("fer", EMERALD, 34).move_to(at(valley.at(56)[0], -0.95)),
            bold("uranium", 30).move_to(at(1.85, 0.05)),
        )
        self.size = bold("taille du noyau", 28, MUTED).move_to(at(1.2, -2.85))

    def beat_10_declic(self) -> None:
        r, valley = 0.065, self.valley
        s = 0.11
        start = two_small(s, valley.at(2, 0.2) + 0.2 * LEFT, valley.at(2, 0.2) + 0.28 * RIGHT + 0.05 * UP)
        way = two_small(s, valley.at(3, 0.22) + 0.14 * LEFT, valley.at(3, 0.22) + 0.2 * RIGHT)
        home = one_small(s, valley.at(4, 0.26))
        pair = Nucleus(SMALL, s, start)
        pieces = (valley.at(100, 0.38), valley.at(165, 0.44))
        heart = self.heavy_at
        split = FISSION.after(
            r,
            heart,
            pieces[0] - heart,
            pieces[1] - heart,
            [at(2.8, 0.9) - heart + 2 * RIGHT, at(4.6, 1.5) - heart, at(4.6, -0.6) - heart],
        )
        with self.say(VOIX[10]):
            self.play(
                *self._out(self.light, scale=0.5),
                FadeIn(pair, scale=0.4),
                *self._title("Les deux y descendent", EMERALD),
                run_time=0.4,
            )
            self.sfx("swish")
            self.play(pair.go(way, home, rate_func=FALL), run_time=self.rt_to("ou casser", 0.95, high=0.7))
            self.sfx("clack")
            self.play(
                *burst(home.mean(axis=0), 0.95),
                pair.swell(scale=1.25),
                self.heavy.go(FISSION.before(r, heart, heart + 0.56 * RIGHT), rate_func=FALL),
                run_time=0.45,
            )
            self.until("un très gros", lead=0.1)
            self.sfx("thud", gain=-16)
            self.play(
                self.heavy.go(FISSION.stretched(r, heart), split, rate_func=SMOOTH), *burst(heart, 1.1), run_time=0.7
            )
            self.until("ça donne", lead=0.1)
            rings = VGroup(
                check_mark(size=0.34).move_to(home.mean(axis=0) + at(0.48, 0.12)),
                check_mark(size=0.34).move_to(valley.at(100) + at(0.17, -0.3)),
                check_mark(size=0.34).move_to(valley.at(165) + at(0.17, -0.38)),
            )
            self.sfx("tick")
            self.play(LaggedStart(*(FadeIn(c, scale=2) for c in rings), lag_ratio=0.25), run_time=0.7)
            self.play(pair.swell(scale=1.25), self.heavy.swell(scale=1.15), pulse(self.halo, 1.15), run_time=0.7)
            self.until("et un total", lead=0.15)
            self.play(
                *self._say_eq(chain(("plus solides", EMERALD), ("→", TEXT), ("total plus léger", CYAN), size=38)),
                *(pulse(c, 1.35) for c in rings),
                run_time=0.6,
            )
            self.until("voilà d'où", lead=0.2)
            slopes = VGroup(
                pointer(at(-1.5, 0.35), at(-0.62, -0.72), AMBER, 12),
                pointer(at(1.35, 0.35), at(0.47, -0.72), AMBER, 12),
            )
            self.sfx("chime_warm")
            self.play(
                *self._say_eq(
                    chain(("fusion", AMBER), ("→", TEXT), ("fer", EMERALD), ("←", TEXT), ("fission", AMBER), size=46)
                ),
                *(FadeIn(a, shift=0.5 * w) for a, w in zip(slopes, (DOWN + RIGHT, DOWN + LEFT), strict=True)),
                *self._out(self.tags[0], self.tags[2], rings),
                *burst(self.halo.get_center(), 1.2),
                run_time=0.6,
            )
            self.play(LaggedStart(*(pulse(a, 1.2) for a in slopes), lag_ratio=0.2), pulse(self.eq, 1.06), run_time=0.7)
            self.until("Pour revenir", lead=0.2)
            self.play(*self._out(slopes), *self._title("Et dans l'autre sens ?", CORAL), run_time=0.45)
            up = pointer(at(-1.65, -0.75), at(-1.95, 0.35), CORAL, 11)
            self.sfx("swish")
            self.play(pair.go(one_small(s, valley.at(3, 0.26)), home), FadeIn(up, shift=0.3 * UP), run_time=0.7)
            self.sfx("thud")
            self.until("il faudrait", lead=0.15)
            chips = [chip(0.26).move_to(at(x, y)) for x, y in ((-0.3, 0.9), (-0.7, 0.2), (0.2, 0.3))]
            goal = home.mean(axis=0)
            self.sfx("tick")
            self.play(
                *(FadeIn(c, scale=0.3) for c in chips),
                *self._say_eq(bold("énergie à rendre", 46, CORAL)),
                run_time=0.4,
            )
            self.play(*(self._flight(c, goal, rate_func=FALL) for c in chips), run_time=0.45)
            self.remove(*chips)
            self.play(pair.go(way, start), *burst(goal, 0.7, CORAL), pulse(up, 1.15), run_time=0.8)

    # ========================= ACTE 4 : application =========================

    def beat_11_chaine(self) -> None:
        r = 0.075
        top, low = at(SAFE_X, 0.9), (at(-2.3, -1.15), at(1.5, -1.15))
        rod_at = at(SAFE_X, -1.2)
        first = FISSION.nucleus(r, top, at(-4.5, 0.9), lone=1.55)
        hits = (low[0] + at(0.42, 0.52), low[1] + at(-0.42, 0.52))
        others = [FISSION.nucleus(r, spot, hit, lone=1.55) for spot, hit in zip(low, hits, strict=True)]
        for other in others:
            other[-1].set_opacity(0)
        rod = (
            RoundedRectangle(width=0.36, height=1.5, corner_radius=0.12)
            .set_fill(BORDER, 1)
            .set_stroke(MUTED, 4)
            .move_to(rod_at)
        )
        rod_name = bold("absorbé", 28, MUTED).move_to(at(SAFE_X, -2.2))
        with self.say(VOIX[11]):
            self.sfx("whoosh_soft")
            self.play(
                *self._clear(),
                *self._out(self.eq) if self.eq else (),
                FadeIn(first, scale=0.4, rate_func=SOON),
                *self._title("Dans une centrale", TEXT),
                run_time=0.7,
            )
            self.eq = None
            self.until("un neutron casse", lead=0.1)
            self.sfx("swish")
            self.play(first.go(FISSION.before(r, top), rate_func=FALL), run_time=self.rt_to("casse", 0.9))
            self.sfx("clack")
            gap = [at(-0.24, -0.3), at(0.24, -0.3), at(0, -0.5)]
            self.play(
                first.go(FISSION.stretched(r, top), FISSION.after(r, top, at(-1.0, 0.1), at(1.0, 0.1), gap)),
                *burst(top, 1.3),
                run_time=0.6,
            )
            self.play(
                FadeIn(others[0], scale=0.5), FadeIn(others[1], scale=0.5), FadeIn(rod, shift=0.4 * UP), run_time=0.5
            )
            self.until("Deux ou trois", lead=0.15)
            self.play(
                *self._say_eq(chain(("1 neutron", TEXT), ("→", TEXT), ("2 ou 3 neutrons", TEXT), size=40)),
                first.swell("n", 1.25),
                run_time=0.5,
            )
            self.until("en sortent", lead=0.1)
            spread = [at(-0.55, -0.75), at(0.55, -0.75), at(0, -0.95)]
            self.play(
                first.go(FISSION.after(r, top, at(-1.05, 0.12), at(1.05, 0.12), spread)),
                run_time=self.rt_to("et certains", 0.8),
            )
            self.until("cassent", lead=0.45)
            ends = [hits[0] - top, hits[1] - top, rod_at + 0.55 * UP - top]
            self.play(
                first.go(FISSION.after(r, top, at(-1.05, 0.12), at(1.05, 0.12), ends), rate_func=FALL), run_time=0.45
            )
            self.sfx("clack")
            for k, other in enumerate(others):
                first[FISSION.free[k]].set_opacity(0)
                other[-1].set_opacity(1)
            self.sfx("tick", time_offset=0.1)
            aways = (
                [at(-2.2, -0.9), at(-0.3, -1.05), at(0.75, -0.75)],
                [at(3.0, -0.9), at(0.3, -1.05), at(-0.75, -0.75)],
            )
            self.play(
                *(
                    other.go(FISSION.stretched(r, spot), FISSION.after(r, spot, at(-0.6, 0.05), at(0.55, 0), away))
                    for other, spot, away in zip(others, low, aways, strict=True)
                ),
                *burst(low[0], 1.2),
                *burst(low[1], 1.2),
                FadeIn(rod_name, shift=0.1 * UP),
                pulse(rod, 1.08),
                run_time=0.7,
            )
            self.until("c'est la réaction", lead=0.2)
            strip = chain(
                ("chaleur", AMBER), ("→", TEXT), ("vapeur", TEXT), ("→", TEXT), ("électricité", CYAN), size=36
            )
            strip.move_to(at(SAFE_X, -2.88))
            self.play(
                *self._title("La réaction en chaîne", AMBER),
                LaggedStart(*(FadeIn(w, shift=0.2 * RIGHT) for w in strip), lag_ratio=0.3),
                first.swell(scale=1.1),
                run_time=0.9,
            )
            self.play(*(o.swell(scale=1.15) for o in others), pulse(strip[4], 1.06), run_time=0.8)

    def beat_12_uranium(self) -> None:
        middle, side = at(-1.55, 0.05), 2.35
        box = card(width=side, height=side, border=CYAN).move_to(middle)
        cells = [middle + 0.43 * at(i - 2, j - 2) for j in range(4, -1, -1) for i in range(5)]
        atoms = VGroup(
            *(
                VGroup(
                    *(
                        Circle(radius=0.15, fill_color=shade(CYAN, 0.1), fill_opacity=1).set_stroke(BG, 2).move_to(c)
                        for _ in range(2)
                    )
                )
                for c in cells
            )
        )
        name = bold("1 kg d'uranium", 34, CYAN).move_to(at(-1.55, -1.5))

        def split(atom: VGroup, center: np.ndarray) -> Animation:
            def move(pair: VGroup, alpha: float) -> None:
                for half, sign in zip(pair, (-1, 1), strict=True):
                    half.scale(2 * (0.15 - 0.055 * alpha) / half.width).move_to(
                        center + sign * 0.105 * alpha * at(1, 0.35)
                    )

            return UpdateFromAlphaFunc(atom, move)

        gram = chip(0.62).move_to(middle)
        gram_name = bold("1 g", 46, AMBER).move_to(at(1.45, -0.7))
        with self.say(VOIX[12]):
            self.sfx("whoosh_soft")
            self.play(
                *self._clear(),
                *self._out(self.eq) if self.eq else (),
                *(FadeIn(m, scale=0.7, rate_func=SOON) for m in (box, atoms, name)),
                *self._title("Un kilo d'uranium"),
                run_time=0.6,
            )
            self.eq = None
            self.sfx("tick")
            self.sfx("tick", time_offset=0.5)
            self.play(
                LaggedStart(*(split(a, c) for a, c in zip(atoms, cells, strict=True)), lag_ratio=0.09),
                run_time=self.rt_to("un kilo", 0.95),
            )
            self.until("un kilo", lead=0.05)
            self.play(pulse(name, 1.12), pulse(box, 1.04), run_time=0.5)
            self.until("perd environ", lead=0.1)
            self.sfx("pop")
            self.play(FadeIn(gram, scale=0.2), self._flight(gram, at(1.45, 0.1)), run_time=0.5)
            self.play(
                FadeIn(gram_name, shift=0.2 * UP),
                *self._say_eq(
                    tex(("1\\ \\text{g}", AMBER), ("=", TEXT), ("0{,}001\\ \\text{kg}", AMBER), font_size=66)
                ),
                run_time=0.45,
            )
            self.until("autant d'énergie", lead=0.15)
            full = tex(
                ("0{,}001", AMBER),
                (r"\times c^2", TEXT),
                ("=", TEXT),
                (r"9 \times 10^{13}\ \text{J}", AMBER),
                font_size=66,
            )
            self.play(*self._say_eq(full), *burst(at(1.45, 0.1), 1.2), pulse(gram, 1.2), run_time=0.6)
            coal = train().scale(0.92).move_to(at(0, -2.72))
            coal.shift((4.2 - coal.get_left()[0]) * RIGHT)
            label = bold("= 3 000 t de charbon", 38).move_to(at(SAFE_X, -2.02))
            self.until("en brûlant", lead=0.35)
            self.sfx("whoosh_soft")
            self.add(coal)
            speed = 4.6
            coal.add_updater(lambda m, dt: m.shift(speed * dt * LEFT))
            self.play(FadeIn(label, shift=0.2 * UP, rate_func=LATE), run_time=0.7)
            self.play(pulse(label, 1.05), run_time=0.8)
            self.play(pulse(gram, 1.25), pulse(gram_name, 1.15), run_time=0.8)
        self.coal = coal

    def beat_13_difficile(self) -> None:
        r, middle = 0.28, at(-0.95, -0.7)
        far = two_small(r, middle + 1.95 * LEFT, middle + 1.95 * RIGHT)
        near = two_small(r, middle + 0.78 * LEFT, middle + 0.78 * RIGHT)
        pair = Nucleus(SMALL, r, far)
        signs = VGroup(*(bold("+", 60, CORAL) for _ in range(2)))

        def follow(group: VGroup) -> None:
            for k, sign in enumerate(group):
                sign.move_to((pair[2 * k].get_center() + pair[2 * k + 1].get_center()) / 2 + 0.85 * UP)

        follow(signs)
        signs.add_updater(follow)
        heat = Thermometer(at(2.2, -2.5), 2.9)

        def shields() -> VGroup:
            arcs = VGroup(
                *(
                    AnnularSector(
                        inner_radius=0.62, outer_radius=0.72, angle=1.5, start_angle=a - 0.75, fill_color=CORAL
                    )
                    .shift(c)
                    .set_opacity(0.95)
                    for a, c in ((0, middle + 0.85 * LEFT), (PI, middle + 0.85 * RIGHT))
                )
            )
            return arcs

        with self.say(VOIX[13]):
            if hasattr(self, "coal"):
                self.coal.clear_updaters()
            self.sfx("whoosh_soft")
            self.play(
                *self._clear(),
                *self._out(self.eq) if self.eq else (),
                *(FadeIn(m, rate_func=SOON) for m in (pair, signs, heat)),
                *self._title("La fusion, plus dure"),
                run_time=0.7,
            )
            self.eq = None
            for words in ("de loin", "se repoussent"):
                self.play(pair.go(near, rate_func=SMOOTH), run_time=self.rt_to(words, 0.75, high=0.9))
                arcs = shields()
                self.sfx("thud", gain=-15)
                extra = self._say_eq(bold("+ et + se repoussent", 44, CORAL)) if words == "de loin" else []
                self.play(
                    FadeIn(arcs, scale=0.8, rate_func=there_and_back),
                    pair.go(far, rate_func=LAND),
                    *extra,
                    run_time=0.55,
                )
                self.remove(arcs)
            self.until("À des millions", lead=0.25)
            self.sfx("swish")
            self.play(
                *self._say_eq(bold("des millions de degrés", 44, CORAL)),
                heat.rise(1),
                pair.go(far + 0.2 * UP, far + 0.2 * DOWN, far + 0.15 * UP, far),
                run_time=1.0,
            )
            self.until("ils vont assez", lead=0.1)
            shake = [far + 0.22 * np.array([np.cos(a), np.sin(a), 0]) for a in np.linspace(0, 6 * PI, 14)]
            self.play(
                pair.go(*shake, far, rate_func=linear), pulse(heat, 1.05), run_time=self.rt_to("se toucher", 0.75)
            )
            self.until("se toucher", lead=0.3)
            signs.clear_updaters()
            self.play(pair.go(one_small(r, middle), rate_func=FALL), *self._out(signs), run_time=0.4)
            self.sfx("clack")
            self.play(*burst(middle, 2.0), pair.swell(scale=1.2), run_time=0.5)
            self.until("Et aucune", lead=0.25)
            ring = Plasma(at(SAFE_X, 0.2), 3.3)
            lamp = bulb(1.1).move_to(at(SAFE_X, -2.42))
            wire = Line(at(SAFE_X, -0.95), lamp.get_top()).set_stroke(MUTED, 7)
            cut = cross_mark(size=0.55).move_to(wire)
            self.sfx("whoosh_soft")
            self.play(
                *self._clear(pair),
                pair.go(one_small(0.1, at(SAFE_X, 0.2)), r=0.1),  # le noyau obtenu reste au cœur de l'anneau
                FadeIn(ring, scale=0.6, rate_func=SOON),
                *self._say_eq(bold("en laboratoire, oui", 42, AMBER)),
                *self._title("Pas encore de centrale", CORAL),
                run_time=0.7,
            )
            self.play(Create(wire), FadeIn(lamp, shift=0.3 * UP), run_time=0.45)
            self.sfx("thud", gain=-16)
            self.play(FadeIn(cut, scale=1.8), run_time=0.4)
            self.play(pulse(cut, 1.2), pulse(lamp, 1.08), run_time=0.7)

    def beat_14_hydrogene(self) -> None:
        middle, r = at(-2.2, 0.2), 0.13
        ground = Sun(5.2, at(SAFE_X, -7.95))
        box = card(width=2.35, height=2.35, border=CYAN).move_to(middle)
        grid = np.array([middle + at(0.37 * (i - 2.5), 0.5 * (j - 1.5)) for j in range(3, -1, -1) for i in range(6)])
        homes = [middle + at(0.74 * (i - 1), 0.52 * (1 - 2 * j)) for j in range(2) for i in range(3)]
        spots = np.zeros_like(grid)
        for row in range(4):
            for col in range(6):
                k = 6 * row + col
                spots[k] = one_small(r, homes[3 * (row // 2) + col // 2])[[1, 2, 0, 3][2 * (row % 2) + col % 2]]
        gas = Nucleus("p" * 24, r, grid)
        # Dans chaque groupe de quatre, deux protons deviennent des neutrons.
        helium = Nucleus("".join("pn"[(row + col) % 2] for row in range(4) for col in range(6)), r, spots)
        names = [bold(w, 34, CYAN).move_to(at(-2.2, -1.32)) for w in ("hydrogène", "hélium")]
        foot, step = -1.35, 0.4
        stack = [chip(0.36).move_to(at(1.95, foot + step * k)) for k in range(7)]
        lone = chip(0.36).move_to(at(-0.2, foot))
        columns = VGroup(bold("hydrogène", 26).move_to(at(1.74, -1.8)), bold("uranium", 26).move_to(at(-0.2, -1.8)))
        grams = VGroup(bold("7 g", 40, AMBER).move_to(at(1.95, 1.47)), bold("1 g", 40, AMBER).move_to(at(-0.2, -0.9)))
        with self.say(VOIX[14]):
            self.sfx("whoosh_soft")
            self.play(
                *self._clear(),
                *self._out(self.eq) if self.eq else (),
                FadeIn(ground, shift=1.5 * UP),
                *(FadeIn(m, scale=0.7, rate_func=SOON) for m in (box, gas, names[0])),
                *self._title("Un kilo d'hydrogène"),
                run_time=0.7,
            )
            self.eq = None
            self.until("devient", lead=0.2)
            self.sfx("swish")
            self.play(
                gas.go(spots),
                *self._out(names[0]),
                FadeIn(names[1], rate_func=LATE),
                run_time=self.rt_to("il perd", 0.7),
            )
            self.play(*burst(middle, 1.7), FadeOut(gas), FadeIn(helium), run_time=0.45)
            self.until("il perd", lead=0.1)
            for k in range(3):
                self.sfx("tick", time_offset=0.12 * k)
            for c in stack:
                c.save_state()
                c.move_to(middle).scale(0.4)
            full = tex(
                ("0{,}007", AMBER),
                (r"\times c^2", TEXT),
                ("=", TEXT),
                (r"6{,}3 \times 10^{14}\ \text{J}", AMBER),
                font_size=66,
            )
            self.play(
                LaggedStart(*(c.animate.restore() for c in stack), lag_ratio=0.15),
                FadeIn(columns[0], rate_func=LATE),
                FadeIn(grams[0], rate_func=LATE),
                *self._say_eq(full),
                run_time=0.9,
            )
            self.until("sept fois", lead=0.1)
            self.sfx("pop")
            self.play(FadeIn(lone, scale=0.3), FadeIn(columns[1]), FadeIn(grams[1], scale=0.5), run_time=0.45)
            self.play(LaggedStart(*(pulse(c, 1.2) for c in stack), lag_ratio=0.12), run_time=0.9)
            self.play(pulse(grams[0], 1.25), pulse(lone, 1.2), run_time=0.7)

    def beat_15_image_finale(self) -> None:
        self._sky()
        radius = 1.55
        cloud, spots = dots_in_disc(1000, radius, SUN_AT, 0.032)
        cloud.set_fill(AMBER, 1)
        chosen = min(spots, key=lambda p: np.linalg.norm(p - (SUN_AT + at(0.95, 0.85))))
        lens_at, big = at(1.85, 1.02), 0.5
        lens = VGroup(
            Circle(radius=big, fill_color=AMBER, fill_opacity=1).set_stroke(TEXT, 5),
            Sector(radius=big, angle=0.62 * PI, start_angle=0.2 * PI, fill_color=BG, fill_opacity=0.92, stroke_width=0),
        )
        lens[1].shift(-lens[1].get_arc_center())
        lens.move_to(lens_at)
        lens[1].shift(lens_at - lens[1].get_arc_center())
        ring = Circle(radius=0.1).set_stroke(TEXT, 5).move_to(chosen)
        link = Line(chosen, lens_at).set_stroke(TEXT, 4)
        with self.say(VOIX[15]):
            self.sfx("whoosh_soft")
            self.play(
                *self._clear(),
                *self._out(self.eq) if self.eq else (),
                FadeIn(self.sun, scale=1.6, rate_func=SOON),
                FadeIn(self.since, rate_func=LATE),
                *self._title("4,5 milliards d'années", AMBER),
                run_time=0.7,
            )
            self.eq = None
            self.rays.strength = 0
            self.add(self.count, self.rays)
            self.bring_to_front(self.sun)
            self.play(self.rays.shine(1), pulse(self.sun, 1.07), run_time=self.rt_to("Et la fusion", 0.45))
            self.until("Et la fusion", lead=0.25)
            self.sfx("tick")
            self.play(self.rays.shine(0), FadeOut(self.sun), FadeIn(cloud), run_time=0.5)
            self.play(pulse(cloud, 1.05), run_time=0.5)
            self.until("même pas", lead=0.2)
            self.sfx("pop")
            self.play(*self._say_eq(bold("moins de 1 sur 1 000", 46, TEXT)), FadeIn(ring, scale=3), run_time=0.4)
            self.play(Create(link), FadeIn(lens, scale=0.3), cloud.animate.set_fill(shade(AMBER, 0.4)), run_time=0.45)
            if (left := self.time_to("de sa masse")) > 0.55:
                self.play(pulse(lens, 1.15), run_time=min(left - 0.1, 0.8))
            self.until("de sa masse", lead=0.1)
            self.sfx("chime_warm")
            back = Sun(SUN_R, SUN_AT)
            rays = self.rays
            self.play(
                *self._out(self.eq, lens, ring, link),
                FadeOut(cloud, scale=0.9),
                rays.shine(1, rate_func=LATE),
                FadeIn(back, rate_func=SOON),
                *self._title("Chaque seconde", AMBER),
                run_time=0.7,
            )
            self.play(pulse(back, 1.07), run_time=0.7)
