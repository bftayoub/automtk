"""Épisode 4 : c'est quoi, un réseau de neurones ? Le script de référence est dans `script.md`.

Pendant la mise au point, `ACTES=3 manim ...` ne rend que la partie 3 (voir `ACTES`).
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import itertools

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Animation,
    Create,
    FadeIn,
    FadeOut,
    Flash,
    Group,
    GrowArrow,
    LaggedStart,
    Mobject,
    MoveToTarget,
    ReplacementTransform,
    RoundedRectangle,
    ShowPassingFlash,
    Transform,
    ValueTracker,
    VGroup,
    always_redraw,
    there_and_back,
)
from reseau import (
    Net,
    Neuron,
    Plot,
    Slope,
    bold,
    chain,
    error_bar,
    gauge,
    nudge,
    photo,
    pill,
    probe,
    symbol,
    tagged,
    task,
    tex,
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
    SMOOTH,
    SURFACE,
    TEXT,
    Badge,
    check_mark,
    cross_mark,
    fit_safe,
)

VOIX = {
    1: "Reconnaître un visage, traduire un texte, répondre à une question : derrière, il y a un réseau de neurones. Voici comment il est construit.",
    2: "C'est un grand calcul : des nombres entrent d'un côté, une réponse sort de l'autre. Entre les deux, des neurones, rangés en couches.",
    3: "La couche d'entrée reçoit les données, comme les pixels d'une photo. La couche de sortie donne la réponse. Au milieu, ce sont les couches cachées.",
    4: "Que fait un neurone ? Il reçoit les nombres de la couche précédente. Chacun arrive par un lien, et chaque lien a un poids : son importance.",
    5: "Le neurone multiplie chaque nombre par son poids, puis additionne tout. Il ajoute un nombre à lui, le biais, qui relève ou abaisse le total.",
    6: "Enfin, la fonction d'activation décide ce qu'il transmet. Dans le perceptron, l'ancêtre de ces réseaux, c'est un si le total est positif, zéro sinon.",
    7: "Aujourd'hui, on transmet souvent le total lui-même s'il est positif, et zéro sinon. Sans cette étape, toutes les couches se réduiraient à une seule.",
    8: "Dans le modèle classique, chaque neurone envoie son résultat à toute la couche suivante. Et ainsi de suite, jusqu'à la sortie.",
    9: "Mais au départ, les poids sont tirés au hasard, donc la réponse est fausse. Il faut entraîner le réseau.",
    10: "On lui donne un exemple dont on connaît la réponse, et on mesure son erreur. Puis on remonte les couches, de la sortie vers l'entrée.",
    11: "Pour chaque poids et chaque biais, on calcule dans quel sens{sanse} le bouger pour que l'erreur baisse : c'est la rétropropagation.",
    12: "On les bouge tous{tousse} d'un petit pas dans ce sens{sanse} : c'est la descente de gradient. Et on recommence, sur des millions d'exemples.",
    13: "Le nombre de couches et de neurones change selon la tâche. Les plus grands réseaux ont des centaines de milliards de poids.",
    14: "Mais le principe reste le même : multiplier, additionner, activer. Et tout ce que le réseau a appris est dans ses poids et ses biais.",
}

ACTES = {
    "1": ("beat_01_hook", "beat_02_calcul", "beat_03_couches"),
    "2": ("beat_04_poids", "beat_05_total"),
    "3": ("beat_06_perceptron", "beat_07_activation"),
    "4": ("beat_08_trajet", "beat_09_hasard", "beat_10_erreur"),
    "5": ("beat_11_retropropagation", "beat_12_gradient"),
    "6": ("beat_13_tailles", "beat_14_image_finale"),
}

PHOTO_POS = np.array([-2.6, 2.3, 0])
ANSWER_POS = np.array([1.6, 1.95, 0])
WANTED_POS = np.array([1.6, 2.75, 0])
RANDOM, TRAINED = 21, 8  # tirages des poids : au départ, puis une fois le réseau entraîné


def pulse(mob: Mobject, scale: float = 1.12, **kwargs) -> Animation:
    return mob.animate(rate_func=there_and_back, **kwargs).scale(scale)


class Ep04ReseauNeurones(ShortScene):
    SHOW_SAFE_ZONE = False

    def construct(self) -> None:
        self.add_ambience()
        for acte in os.getenv("ACTES", "123456"):
            for beat in ACTES[acte]:
                getattr(self, beat)()

    # --- Sorties propres -----------------------------------------------------------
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

    def _grow(self, eq: VGroup, since: int, upto: int, **kwargs) -> list[Animation]:
        """Ajoute les morceaux `since` à `upto`, en gardant centré ce qui est visible."""
        shift = (SAFE_X - eq[:upto].get_x()) * RIGHT
        new, old = eq[since:upto].shift(shift), [part.animate(rate_func=EARLY).shift(shift) for part in eq[:since]]
        eq[upto:].shift(shift)
        late = {"rate_func": LATE} if since else {}
        return [*old, *(FadeIn(part, shift=0.2 * UP, **late, **kwargs) for part in new)]

    # --- Reprise d'une partie seule --------------------------------------------------
    def _resume_net(self, weighed: bool = True) -> Net:
        """Le réseau que la partie précédente aurait laissé."""
        if not hasattr(self, "net"):
            self.net = Net()
            if weighed:
                self.net.weigh(self.net.weights(RANDOM))
            self.add(self.net)
        return self.net

    def _wave(self, layer: int, color: str = CYAN, back: bool = False, run_time: float = 0.5, seed: int = 0) -> None:
        """Une couche en alimente une autre : l'impulsion parcourt les liens, puis les neurones s'allument."""
        goal = layer if back else layer + 1
        self.play(
            *self.net.flashes(layer, color, back),
            *(a for a in self.net.lit(goal, color, seed)),
            run_time=run_time,
        )

    # ========================= ACTE 1 : l'accroche =========================

    def beat_01_hook(self) -> None:
        cards = Group(*(task(kind) for kind in ("visage", "texte", "question")))
        models = cards.copy()

        def row(count: int, scale: float) -> Group:
            """Les `count` premières cartes, centrées à l'écran."""
            return models[:count].copy().arrange(RIGHT, buff=0.14).scale(scale).move_to((SAFE_X, 0.4, 0))

        self.net = net = Net()
        self.title = Badge("Réseau de neurones", CYAN, 40).move_to((SAFE_X, 4.5, 0))
        place(cards[0], row(1, 1.9)[0])
        self.add(self.title, cards[0])
        with self.say(VOIX[1]):
            self.sfx("pop")
            self.play(pulse(cards[0], 1.08), pulse(self.title, 1.05), run_time=0.8)
            for k, words, scale in ((1, "traduire", 1.5), (2, "répondre", 1.0)):
                self.until(words, lead=0.15)
                self.sfx("pop")
                places = row(k + 1, scale)
                place(cards[k], places[k])
                self.play(
                    *(place(cards[m].animate, places[m]) for m in range(k)), FadeIn(cards[k], scale=0.5), run_time=0.45
                )
                self.play(pulse(cards[k][1], 1.12), run_time=0.45)
            self.until("derrière", lead=0.25)
            self.sfx("whoosh_soft")
            small = row(3, 0.8).move_to((SAFE_X, 2.75, 0))
            columns = [VGroup(net.cols[k], net.gaps[k]) for k in range(4)]
            self.play(
                Transform(cards, small),
                LaggedStart(*(FadeIn(c, shift=0.5 * UP) for c in columns), lag_ratio=0.25),
                run_time=1.0,
            )
            self.sfx("swish")
            self.play(LaggedStart(*(Create(layer, lag_ratio=0.02) for layer in net.links), lag_ratio=0.4), run_time=0.8)
            self._whole(net)
            for k in range(3):
                self.sfx("tick", time_offset=0.18 * k, gain=-18)
                self.play(*net.flashes(k), run_time=0.22)
            self.until("Voici comment", lead=0.05)
            self.play(LaggedStart(*(pulse(c, 1.1) for c in columns), lag_ratio=0.3), run_time=1.0)
            self.play(*(pulse(c[1], 1.12) for c in cards), run_time=0.6)
        self.cards = cards

    # ========================= ACTE 2 : l'architecture =========================

    def beat_02_calcul(self) -> None:
        net = self._resume_net(weighed=False)
        cards = getattr(self, "cards", Group())
        center = np.array([-0.65, -0.95, 0])
        box = (
            RoundedRectangle(
                width=3.2,
                height=2.9,
                corner_radius=0.35,
                fill_color=SURFACE,
                fill_opacity=1,
                stroke_color=TEXT,
                stroke_width=4,
            )
            .move_to(center)
            .set_z_index(7)
        )
        word = bold("calcul", 48).move_to(center).set_z_index(8)
        mini = net.copy().scale(0.48).move_to(center)
        big = net.copy()
        eq = chain(("nombres", CYAN), ("calcul", TEXT), ("réponse", EMERALD), size=36)
        with self.say(VOIX[2]):
            self.sfx("clack", time_offset=0.5)
            self.play(
                *self._out(cards, shift=0.5 * UP),
                Transform(net, mini),
                FadeIn(box, scale=1.6, rate_func=LATE),
                FadeIn(word, rate_func=LATE),
                *self.swap_title(Badge("Un grand calcul", CYAN, 40)),
                run_time=0.9,
            )
            self.until("des nombres", lead=0.2)
            numbers = [
                bold(t, 34, CYAN).move_to((-2.95, y, 0))
                for t, y in (("0,2", 0.1), ("0,9", -0.6), ("0,5", -1.3), ("0,7", -2.0))
            ]
            self.sfx("swish")
            self.play(
                *self._grow(eq, 0, 1),
                LaggedStart(*(FadeIn(n, shift=0.8 * RIGHT) for n in numbers), lag_ratio=0.2),
                run_time=0.7,
            )
            for n in numbers:
                n.generate_target().move_to((-1.6, n.get_y(), 0)).set_opacity(0)
            self.play(
                LaggedStart(*(MoveToTarget(n) for n in numbers), lag_ratio=0.15),
                *self._grow(eq, 1, 3),
                pulse(word, 1.15),
                run_time=0.7,
            )
            self.remove(*numbers)
            self.until("une réponse", lead=0.15)
            answer = bold("réponse", 28, EMERALD).move_to((1.88, -0.95, 0))
            self.sfx("pop")
            self.play(FadeIn(answer, shift=0.9 * RIGHT), *self._grow(eq, 3, 5), pulse(box, 1.04), run_time=0.6)
            self.keep_alive("Entre les deux", answer, scale=1.12)
            self.until("Entre les deux", lead=0.2)
            self.sfx("whoosh_soft")
            self.play(
                FadeOut(box, scale=1.7),
                FadeOut(word),
                FadeOut(answer, shift=0.4 * RIGHT),
                Transform(net, big),
                run_time=0.8,
            )
            self.play(LaggedStart(*(pulse(n, 1.25) for col in net.cols for n in col), lag_ratio=0.05), run_time=0.8)
            self.until("rangés en couches", lead=0.2)
            frames = [net.frame(k, color=TEXT) for k in range(4)]
            for k in range(4):
                self.sfx("tick", time_offset=0.18 * k, gain=-16)
            self.play(
                LaggedStart(*(FadeIn(f, scale=1.12) for f in frames), lag_ratio=0.35),
                *self.swap_title(Badge("Rangés en couches", CYAN, 40)),
                run_time=0.9,
            )
            self.play(LaggedStart(*(pulse(f, 1.05) for f in frames), lag_ratio=0.3), run_time=0.7)
        self.frames, self.eq = frames, eq

    def beat_03_couches(self) -> None:
        net, frames = self._resume_net(weighed=False), getattr(self, "frames", [])
        picture = photo(1.45).move_to(PHOTO_POS)
        answer = pill("visage", EMERALD, 34).move_to(ANSWER_POS + 0.35 * UP)
        names = [
            bold(t, 30, c).move_to((x, -3.0, 0))
            for t, c, x in (("entrée", CYAN, -2.8), ("sortie", EMERALD, 2.0), ("cachées", TEXT, SAFE_X))
        ]
        with self.say(VOIX[3]):
            first = net.frame(0, color=CYAN)
            self.sfx("pop")
            self.play(
                *self._out(getattr(self, "eq", VGroup())),
                *(FadeOut(f) for f in frames[1:]),
                *([ReplacementTransform(frames[0], first)] if frames else [FadeIn(first)]),
                FadeIn(names[0], shift=0.2 * UP),
                *self.swap_title(Badge("Couche d'entrée", CYAN, 40)),
                run_time=0.6,
            )
            self.until("reçoit", lead=0.1)
            self.sfx("pop")
            self.play(FadeIn(picture, scale=0.6), pulse(net.cols[0], 1.08), run_time=0.5)
            self.until("comme les pixels", lead=0.1)
            drops = VGroup(*(picture[1][k].copy().scale(2.4).set_z_index(6) for k in (28, 42, 75, 91)))
            for k in range(4):
                self.sfx("tick", time_offset=0.15 * k + 0.2, gain=-17)
            self.play(
                LaggedStart(
                    *(d.animate.move_to(n).set_opacity(0.4) for d, n in zip(drops, net.cols[0], strict=True)),
                    lag_ratio=0.25,
                ),
                *net.lit(0),
                run_time=0.9,
            )
            self.remove(*drops)
            if (left := self.time_to("La couche de sortie") - 0.45) > 0.3:
                self.play(pulse(picture, 1.07), run_time=min(left, 1.2))
            self.until("La couche de sortie", lead=0.4)
            for k in range(3):
                self.play(*net.flashes(k), *(net.lit(k + 1) if k < 2 else []), run_time=0.2, rate_func=EASE_OUT)
            self.sfx("pop")
            self.play(
                FadeIn(net_frame := net.frame(3, color=EMERALD), scale=1.15),
                FadeIn(names[1], shift=0.2 * UP),
                *self.swap_title(Badge("Couche de sortie", EMERALD, 40)),
                *net.lit(3, EMERALD),
                run_time=0.5,
            )
            self.until("donne la réponse", lead=0.0)
            self.play(FadeIn(answer, shift=0.7 * UP), run_time=0.4)
            self.keep_alive("Au milieu", answer, scale=1.12)
            self.until("Au milieu", lead=0.2)
            self.sfx("swish")
            middle = net.frame(1, 2, TEXT)
            self.play(FadeIn(middle, scale=1.1), *self.swap_title(Badge("Couches cachées", TEXT, 40)), run_time=0.6)
            self.until("cachées", lead=0.45)
            self.sfx("clack")
            self.play(
                FadeIn(names[2], shift=0.2 * UP), pulse(net.cols[1], 1.08), pulse(net.cols[2], 1.08), run_time=0.6
            )
            self.play(LaggedStart(*(pulse(n, 1.2) for c in net.cols[1:3] for n in c), lag_ratio=0.1), run_time=0.8)
        self.extras = VGroup(first, net_frame, middle, picture, answer, *names)

    # ========================= ACTE 3 : le neurone =========================

    def beat_04_poids(self) -> None:
        net = self._resume_net(weighed=False)
        extras = getattr(self, "extras", VGroup())
        self.neuron = big = Neuron()
        hero, into = net.cols[1][1], [k * 5 + 1 for k in range(4)]
        with self.say(VOIX[4]):
            self.sfx("tick")
            self.play(
                *self._out(extras),
                *(a for k, col in enumerate(net.cols) for n, a in zip(col, net.calm(k), strict=True) if n is not hero),
                hero.animate.set_fill(SURFACE).set_stroke(TEXT, 7),
                *self.swap_title(Badge("Que fait un neurone ?", TEXT, 40)),
                run_time=0.6,
            )
            self.play(pulse(hero, 1.7), Flash(hero, color=TEXT, flash_radius=0.45, line_length=0.18), run_time=0.7)
            self.until("Il reçoit", lead=0.45)
            self.sfx("whoosh_soft")
            taken = [net.cols[0][k] for k in (0, 1, 3)]
            lines = [net.links[0][into[k]] for k in (0, 1, 3)]
            rest = [m for m in (*net.cols, *net.gaps) for m in m if m is not hero and m not in taken]
            rest += [m for layer in net.links for m in layer if m not in lines]
            self.remove(*net.get_family())
            self.add(*rest, *taken, *lines, hero)
            self.play(
                *(FadeOut(m, rate_func=EARLY) for m in rest),
                *(ReplacementTransform(a, b) for a, b in zip(taken, big.inputs, strict=True)),
                *(ReplacementTransform(a, b.set_stroke(MUTED, 4)) for a, b in zip(lines, big.links, strict=True)),
                ReplacementTransform(hero, big.body),
                FadeIn(big.gap, rate_func=LATE),
                run_time=0.9,
            )
            eq = tex(("x_1", CYAN), (r"\,,\;", MUTED), ("x_2", CYAN), (r"\,,\;\dots\;,\;", MUTED), ("x_n", CYAN))
            self.until("de la couche précédente", lead=0.2)
            self.play(
                LaggedStart(*(FadeIn(p, shift=0.2 * UP) for p in eq), lag_ratio=0.15),
                LaggedStart(*(pulse(e, 1.18) for e in big.inputs), lag_ratio=0.3),
                run_time=0.8,
            )
            self.until("Chacun arrive", lead=0.1)
            self.sfx("swish")
            balls = VGroup(*(big.ball(k) for k in range(3)))
            self.play(
                LaggedStart(
                    *(b.animate.move_to(big.spot(k, 1.0)).set_opacity(0.3) for k, b in enumerate(balls)), lag_ratio=0.2
                ),
                *(ShowPassingFlash(l.copy().set_stroke(CYAN, 9), time_width=0.6) for l in big.links),
                run_time=0.9,
            )
            self.remove(*balls)
            self.until("chaque lien", lead=0.1)
            self.play(
                *(ShowPassingFlash(link.copy().set_stroke(TEXT, 9), time_width=0.6) for link in big.links),
                run_time=self.rt_to("a un poids", 0.6, high=0.6),
            )
            self.until("a un poids", lead=0.3)
            self.tags = VGroup(*(tagged(f"w_{n}", AMBER).move_to(big.spot(k, 0.34)) for k, n in enumerate(big.NAMES)))
            self.sfx("pop")
            self.play(
                LaggedStart(*(FadeIn(t, scale=0.4) for t in self.tags), lag_ratio=0.25),
                *(l.animate.set_stroke(AMBER, 5, 0.85) for l in big.links),
                *self.swap_title(Badge("Chaque lien a un poids", AMBER, 40)),
                run_time=0.6,
            )
            self.until("son importance", lead=0.15)
            for widths in ((15, 2.5, 7), (4, 13, 2.5), (13, 3, 8)):
                self.sfx("tick", gain=-16)
                self.play(
                    *(l.animate.set_stroke(width=w) for l, w in zip(big.links, widths, strict=True)), run_time=0.42
                )
        self.eq = eq

    def _resume_neuron(self) -> Neuron:
        if not hasattr(self, "neuron"):
            self.neuron = Neuron()
            for link, w in zip(self.neuron.links, (13, 3, 8), strict=True):
                link.set_stroke(width=w)
            self.tags = VGroup(
                *(tagged(f"w_{n}", AMBER).move_to(self.neuron.spot(k, 0.34)) for k, n in enumerate(self.neuron.NAMES))
            )
            self.add(self.neuron, self.tags)
            self.remove(self.neuron.out)
        return self.neuron

    def _show_gauge(self, level: float) -> None:
        """La jauge du total, dans le neurone. Elle suit `self.level`."""
        self.level = ValueTracker(level)
        self.gauge = always_redraw(lambda: gauge(self.neuron.body_at, self.level.get_value()))

    def beat_05_total(self) -> None:
        big = self._resume_neuron()
        eq = tex(
            ("w_1", AMBER),
            ("x_1", CYAN),
            ("+", TEXT),
            (r"\dots", TEXT),
            ("+", TEXT),
            ("w_n", AMBER),
            ("x_n", CYAN),
            ("+", TEXT),
            ("b", AMBER),
        )
        head = eq[:7]
        slide = (SAFE_X - head.get_x()) * RIGHT
        eq.shift(slide)
        with self.say(VOIX[5]):
            balls = VGroup(*(big.ball(k) for k in range(3)))
            self.sfx("swish")
            self.play(
                *self.swap_title(Badge("Multiplier…", AMBER, 40)),
                LaggedStart(*(b.animate.move_to(big.spot(k, 0.06)) for k, b in enumerate(balls)), lag_ratio=0.2),
                run_time=0.6,
            )
            self.until("chaque nombre", lead=0.1)
            products = VGroup(*(tagged(rf"w_{n}\,x_{n}", TEXT).move_to(self.tags[k]) for k, n in enumerate(big.NAMES)))
            for p, n in zip(products, big.NAMES, strict=True):
                self._tint(p)
            for k in range(3):
                self.sfx("clack", time_offset=0.2 * k + 0.2, gain=-15)
            self.play(
                *self._out(getattr(self, "eq", VGroup())),
                LaggedStart(
                    *(
                        AnimationPair(b.animate.move_to(t).set_opacity(0), ReplacementTransform(t, p))
                        for b, t, p in zip(balls, self.tags, products, strict=True)
                    ),
                    lag_ratio=0.25,
                ),
                run_time=1.0,
            )
            self.remove(*balls)
            self.play(
                LaggedStart(*(FadeIn(p, shift=0.2 * UP) for p in (eq[0:2], eq[5:7])), lag_ratio=0.4), run_time=0.5
            )
            self.until("puis additionne", lead=0.25)
            self._show_gauge(0.02)
            self.play(FadeIn(self.gauge), *self.swap_title(Badge("… additionner", TEXT, 40)), run_time=0.45)
            for k in range(3):
                self.sfx("tick", time_offset=0.22 * k + 0.3, gain=-15)
            self.play(
                LaggedStart(
                    *(p.animate.move_to(big.body_at).scale(0.3).set_opacity(0) for p in products), lag_ratio=0.25
                ),
                self.level.animate(rate_func=SMOOTH).set_value(0.55),
                *(FadeIn(p, shift=0.2 * UP) for p in (eq[2], eq[3], eq[4])),
                run_time=1.1,
            )
            self.remove(*products)
            self.keep_alive("le biais", big.body, scale=1.04)
            self.until("le biais", lead=0.35)
            bias = tagged("b", AMBER, 56).move_to(big.body_at + 1.6 * UP)
            self.sfx("pop")
            whole = eq.copy().move_to(EQUATION_POS)
            shift = whole[0].get_center() - eq[0].get_center()
            eq[7:].shift(shift)
            self.play(
                FadeIn(bias, shift=0.5 * DOWN),
                *(p.animate.shift(shift) for p in eq[:7]),
                *(FadeIn(p, shift=0.2 * UP, rate_func=LATE) for p in eq[7:]),
                *self.swap_title(Badge("Le biais", AMBER, 40)),
                run_time=0.6,
            )
            self.until("relève", lead=0.1)
            self.sfx("tick")
            self.play(self.level.animate.set_value(0.95), bias.animate.shift(0.25 * UP), run_time=0.5)
            self.until("abaisse", lead=0.1)
            self.sfx("tick")
            self.play(self.level.animate.set_value(-0.5), bias.animate.shift(0.4 * DOWN), run_time=0.6)
            self.play(self.level.animate.set_value(0.6), bias.animate.shift(0.15 * UP), run_time=0.6)
        self.eq, self.bias = eq, bias

    @staticmethod
    def _tint(product: VGroup) -> None:
        """Dans « wx », le poids est AMBER et le nombre CYAN, comme partout ailleurs."""
        glyphs = product[1][0]
        half = len(glyphs) // 2
        glyphs[:half].set_color(AMBER)
        glyphs[half:].set_color(CYAN)

    # ========================= ACTE 3 (suite) : l'activation =========================

    def _rule(self, positive: bool, sent: str) -> VGroup:
        """« total > 0 → 1 », à la place de l'équation."""
        color = EMERALD if positive else CORAL
        return chain(("total > 0" if positive else "total ≤ 0", TEXT), (sent, color), size=44, buff=0.25)

    def _read(self, plot: Plot, law) -> VGroup:
        """Le point qui lit la courbe, et le nombre transmis. Il suit `self.total`."""

        def draw() -> VGroup:
            total = self.total.get_value()
            sent = law(total)
            group = probe(plot, total, sent)
            digits = f"{sent:.1f}".replace(".", ",") if sent not in (0, 1) else str(int(sent))
            number = bold(digits, 44, EMERALD if sent > 0 else CORAL)
            place = plot.at(-0.62, sent) if sent else plot.at(-0.3, 0.42)
            return group.add(number.move_to(place).set_z_index(6))

        return always_redraw(draw)

    def beat_06_perceptron(self) -> None:
        big = self._resume_neuron()
        if not hasattr(self, "gauge"):
            self._show_gauge(0.6)
            self.eq, self.bias = VGroup(), VGroup()
            self.add(self.gauge)
        plot = Plot()
        step = plot.step()
        path = chain(("total", TEXT), ("f", CYAN), ("transmis", TEXT), size=42, buff=0.25)
        with self.say(VOIX[6]):
            self.sfx("swish")
            self.play(
                GrowArrow(big.out),
                *self._out(self.eq, self.bias),
                *self.swap_title(Badge("Fonction d'activation", TEXT, 40)),
                pulse(big.body, 1.06),
                run_time=0.6,
            )
            f = tagged("f", CYAN, 60).move_to(big.out.get_center() + 0.05 * LEFT)
            self.play(FadeIn(f, scale=0.4), *self._grow(path, 0, 3), run_time=0.5)
            self.play(
                pulse(f, 1.25),
                ShowPassingFlash(big.out.copy().set_stroke(TEXT, 14), time_width=0.6),
                *self._grow(path, 3, 5),
                run_time=0.6,
            )
            self.until("décide", lead=0.0)
            self.sfx("whoosh_soft")
            self.gauge.clear_updaters()
            self.play(
                *self._out(big, self.gauge, getattr(self, "tags", VGroup())),
                ReplacementTransform(f[0], plot.box),
                FadeOut(f[1], rate_func=EARLY),
                FadeIn(plot.axes, rate_func=LATE),
                FadeIn(plot.names, rate_func=LATE),
                run_time=0.8,
            )
            self.until("Dans le perceptron", lead=0.2)
            self.sfx("clack")
            self.play(Create(step), *self.swap_title(Badge("Le perceptron", TEXT, 40)), run_time=0.9)
            self.play(
                pulse(self.title, 1.04),
                ShowPassingFlash(step.copy().set_stroke(CYAN, 12), time_width=0.4),
                run_time=0.8,
            )
            self.total = ValueTracker(0.6)
            self.until("c'est un", lead=0.35)
            reader = self._read(plot, lambda t: float(t > 0))
            rule = self._rule(True, "1")
            self.sfx("pop")
            self.play(FadeIn(reader), *self._out(path), FadeIn(rule, shift=0.2 * UP, rate_func=LATE), run_time=0.5)
            self.sfx("tick")
            self.play(self.total.animate.set_value(2.0), run_time=self.rt_to("zéro", 0.7))
            self.until("zéro", lead=0.35)
            self.sfx("thud", time_offset=0.25, gain=-16)
            other = self._rule(False, "0")
            self.play(
                self.total.animate.set_value(-1.6),
                FadeOut(rule, rate_func=EARLY),
                FadeIn(other, rate_func=LATE),
                run_time=0.7,
            )
            self.play(self.total.animate.set_value(-0.7), pulse(other[2], 1.25), run_time=0.7)
        self.plot, self.step, self.reader, self.rule = plot, step, reader, other

    def beat_07_activation(self) -> None:
        plot, step = self.plot, self.step
        net = getattr(self, "net", None)
        self.net = net = Net()
        net.weigh(net.weights(RANDOM))
        with self.say(VOIX[7]):
            self.reader.clear_updaters()
            self.sfx("swish")
            self.play(
                *self._out(self.reader, self.rule),
                Transform(step, plot.ramp()),
                *self.swap_title(Badge("Aujourd'hui", TEXT, 40)),
                run_time=0.8,
            )
            self.play(ShowPassingFlash(step.copy().set_stroke(CYAN, 12), time_width=0.4), run_time=0.7)
            self.total.set_value(0.5)
            reader = self._read(plot, lambda t: max(t, 0.0))
            rule = self._rule(True, "total")
            self.until("le total lui-même", lead=0.3)
            self.sfx("tick")
            self.play(FadeIn(reader), FadeIn(rule, shift=0.2 * UP), run_time=0.4)
            self.play(self.total.animate.set_value(1.7), run_time=self.rt_to("et zéro sinon", 0.7))
            self.until("et zéro sinon", lead=0.25)
            other = self._rule(False, "0")
            self.sfx("thud", time_offset=0.3, gain=-16)
            self.play(
                self.total.animate.set_value(-1.4),
                FadeOut(rule, rate_func=EARLY),
                FadeIn(other, rate_func=LATE),
                run_time=0.8,
            )
            self.keep_alive("Sans cette étape", other[2], scale=1.2)
            self.until("Sans cette étape", lead=0.25)
            reader.clear_updaters()
            card = VGroup(plot, step)
            cross = cross_mark(CORAL, 1.5).move_to(plot.box).set_z_index(9)
            self.sfx("thud")
            self.play(*self._out(reader, other), FadeIn(cross, scale=1.8), run_time=0.45)
            self.play(
                *(FadeOut(p, scale=0.3) for p in self._pieces(card, cross)),
                FadeIn(net, rate_func=LATE),
                *self.swap_title(Badge("Sans activation", CORAL, 40)),
                run_time=0.6,
            )
            eq = tex(
                ("w_2", AMBER),
                ("(", TEXT),
                ("w_1", AMBER),
                ("x", CYAN),
                (")", TEXT),
                ("=", TEXT),
                ("(", TEXT),
                ("w_2", AMBER),
                ("w_1", AMBER),
                (")", TEXT),
                ("x", CYAN),
            )
            self.play(*net.flashes(0), *self._grow(eq, 0, 5), run_time=0.4)
            self.until("se réduiraient", lead=0.3)
            self._whole(net)
            self.full = net.copy()
            self.sfx("swish")
            self.sfx("clack", time_offset=0.6)
            self.play(Transform(net, net.squashed()), *self._grow(eq, 5, 11), run_time=0.9)
            frame = net.frame(3, color=CORAL)
            one = bold("une seule couche", 34, CORAL).move_to((SAFE_X, -3.0, 0))
            self.play(FadeIn(frame, scale=1.2), FadeIn(one, shift=0.2 * UP), run_time=0.45)
            self.play(pulse(frame, 1.08), pulse(eq[6:], 1.06), run_time=0.7)
        self.extras = VGroup(frame, one, eq)

    # ========================= ACTE 4 : le réseau entier =========================

    def beat_08_trajet(self) -> None:
        net = self._resume_net()
        full = getattr(self, "full", net.copy())
        eq = chain(("entrée", CYAN), ("…", TEXT), ("sortie", EMERALD), size=42, buff=0.22)
        with self.say(VOIX[8]):
            self.sfx("whoosh_soft")
            self.play(
                *self._out(getattr(self, "extras", VGroup())),
                Transform(net, full),
                *self.swap_title(Badge("Le trajet complet", CYAN, 40)),
                run_time=0.7,
            )
            self._whole(net)
            self.play(*net.lit(0), *self._grow(eq, 0, 1), run_time=0.3)
            self.play(*net.flashes(0), *net.lit(1), run_time=0.4)
            self.until("chaque neurone", lead=0.1)
            hero = net.cols[1][1]
            self.sfx("pop")
            self.play(pulse(hero, 1.5), Flash(hero, color=CYAN, flash_radius=0.4, line_length=0.16), run_time=0.4)
            self.until("envoie", lead=0.05)
            self.sfx("swish")
            fan = range(5, 10)
            self.play(*net.flashes(1, only=fan, width=9), *net.lit(2), *self._grow(eq, 1, 3), run_time=0.7)
            self.until("à toute la couche", lead=0.0)
            self.play(LaggedStart(*(pulse(n, 1.3) for n in net.cols[2]), lag_ratio=0.15), run_time=0.6)
            self.play(*net.flashes(1), run_time=0.6)
            self.until("Et ainsi de suite", lead=0.1)
            self.sfx("tick")
            self.play(*net.flashes(2), *net.lit(3, EMERALD), run_time=0.7)
            self.until("la sortie", lead=0.25)
            self.sfx("tick")
            self.play(
                *self._grow(eq, 3, 5), LaggedStart(*(pulse(n, 1.35) for n in net.cols[3]), lag_ratio=0.2), run_time=0.7
            )
        self.extras = eq

    def beat_09_hasard(self) -> None:
        net = self._resume_net()
        self.picture = photo(1.45).move_to(PHOTO_POS)
        self.wrong = pill("chat", CORAL, 36).move_to(ANSWER_POS)
        with self.say(VOIX[9]):
            self.play(
                *self._out(getattr(self, "extras", VGroup())),
                *net.calm(),
                *self.swap_title(Badge("Des poids au hasard", AMBER, 40)),
                run_time=0.5,
            )
            self.until("les poids", lead=0.2)
            values = VGroup()
            for seed in (31, 32, RANDOM):
                self.sfx("tick", gain=-15)
                old, values = values, self._draw_weights(seed)
                self.play(
                    net.retune(net.weights(seed)),
                    *(FadeOut(v, shift=0.25 * DOWN, rate_func=EARLY) for v in old),
                    *(FadeIn(v, shift=0.25 * DOWN, rate_func=LATE if len(old) else SMOOTH) for v in values),
                    run_time=self.rt_to("donc la réponse", 0.3, high=0.6),
                )
            self.until("donc la réponse", lead=0.5)
            self.sfx("pop")
            self.play(*self._out(values), FadeIn(self.picture, scale=0.6, rate_func=LATE), *net.lit(0), run_time=0.4)
            for k in range(3):
                self.play(*net.flashes(k), *(net.lit(k + 1, CYAN if k < 2 else CORAL)), run_time=0.25)
            self.sfx("thud")
            cross = cross_mark(CORAL, 0.5).next_to(self.wrong, UP, buff=0.18)
            self.play(FadeIn(self.wrong, shift=0.6 * UP), FadeIn(cross, scale=2), run_time=0.4)
            self.until("Il faut entraîner", lead=0.15)
            self.play(*self.swap_title(Badge("L'entraînement", EMERALD, 40)), pulse(self.wrong, 1.12), run_time=0.6)
            self.play(LaggedStart(*(pulse(c, 1.07) for c in net.cols), lag_ratio=0.25), run_time=0.8)
        self.cross = cross

    @staticmethod
    def _draw_weights(seed: int) -> VGroup:
        """Quelques poids tirés au hasard, à la place de l'équation."""
        draws = np.random.default_rng(seed).uniform(-1.9, 1.9, 3)
        texts = [bold(f"{v:+.1f}".replace(".", ",").replace("-", "−"), 42, AMBER) for v in draws]
        return VGroup(
            *(t.move_to((x, 2.2, 0)) for t, x in zip(texts, (-2.35, -0.75, 0.85), strict=True)),
            bold("…", 42, AMBER).move_to((2.0, 2.05, 0)),
        )

    def beat_10_erreur(self) -> None:
        net = self._resume_net()
        if not hasattr(self, "picture"):
            self.picture, self.wrong = photo(1.45).move_to(PHOTO_POS), pill("chat", CORAL, 36).move_to(ANSWER_POS)
            self.cross = VGroup()
            self.add(self.picture, self.wrong)
        wanted = pill("visage", EMERALD, 36).move_to(WANTED_POS)
        name = bold("erreur", 32, CORAL).move_to((-0.5, 2.55, 0))
        self.error = ValueTracker(0.02)
        with self.say(VOIX[10]):
            self.sfx("pop")
            self.play(pulse(self.picture, 1.15), run_time=0.6)
            self.until("dont on connaît", lead=0.1)
            self.sfx("pop")
            self.play(*self._out(self.cross), FadeIn(wanted, shift=0.3 * DOWN, rate_func=LATE), run_time=0.6)
            self.play(pulse(wanted, 1.1), run_time=0.5)
            self.until("on mesure", lead=0.1)
            bar = always_redraw(lambda: error_bar(self.error.get_value()))
            self.sfx("tick")
            self.play(
                FadeIn(bar),
                FadeIn(name, shift=0.2 * UP),
                *self.swap_title(Badge("Mesurer l'erreur", CORAL, 40)),
                run_time=0.4,
            )
            self.play(self.error.animate.set_value(0.92), pulse(self.wrong, 1.12), pulse(wanted, 1.12), run_time=0.8)
            self.keep_alive("Puis on remonte", name, scale=1.12)
            self.until("Puis on remonte", lead=0.15)
            self.play(*net.calm(0, 1, 2), *self.swap_title(Badge("Remonter les couches", CORAL, 40)), run_time=0.5)
            self.sfx("whoosh_soft")
            for k in (2, 1, 0):
                self.sfx("tick", gain=-16)
                self._wave(k, CORAL, back=True, run_time=0.62)
        self.error_name, self.bar, self.wanted = name, bar, wanted

    def beat_11_retropropagation(self) -> None:
        net = self._resume_net()
        if not hasattr(self, "bar"):
            self.picture, self.wrong = photo(1.45).move_to(PHOTO_POS), pill("chat", CORAL, 36).move_to(ANSWER_POS)
            self.wanted, self.error = pill("visage", EMERALD, 36).move_to(WANTED_POS), ValueTracker(0.92)
            self.error_name = bold("erreur", 32, CORAL).move_to((-0.5, 2.55, 0))
            self.bar = always_redraw(lambda: error_bar(self.error.get_value()))
            self.add(self.picture, self.wrong, self.wanted, self.error_name, self.bar)
        signs = {2: (1, 0, 1), 1: (0, 1, 1, 0, 1), 0: (1, 0, 0, 1)}
        marks = {
            k: VGroup(*(nudge(p, bool(s)) for p, s in zip(self._middles(k, len(ups)), ups, strict=True)))
            for k, ups in signs.items()
        }
        with self.say(VOIX[11]):
            self.sfx("tick")
            self.play(
                *net.calm(),
                *self.swap_title(Badge("Dans quel sens bouger ?", AMBER, 40)),
                *net.flashes(2, CORAL, back=True),
                run_time=0.6,
            )
            self.until("et chaque biais", lead=0.05)
            self.play(
                LaggedStart(
                    *(
                        n.animate(rate_func=there_and_back).set_stroke(AMBER, 8)
                        for c in reversed(net.cols[1:])
                        for n in c
                    ),
                    lag_ratio=0.05,
                ),
                run_time=0.7,
            )
            self.until("on calcule", lead=0.2)
            for k in (2, 1, 0):
                self.sfx("pop", gain=-15)
                self.play(
                    *net.flashes(k, CORAL, back=True),
                    LaggedStart(*(FadeIn(m, scale=0.3) for m in marks[k]), lag_ratio=0.12),
                    run_time=0.6,
                )
            self.until("l'erreur baisse", lead=0.1)
            self.play(
                pulse(self.error_name, 1.2), self.error.animate(rate_func=there_and_back).set_value(0.5), run_time=0.8
            )
            self.until("c'est la", lead=0.3)
            self.sfx("clack")
            self.play(*self.swap_title(Badge("La rétropropagation", CORAL, 40)), run_time=0.5)
            self.play(LaggedStart(*(pulse(m, 1.25) for k in (2, 1, 0) for m in marks[k]), lag_ratio=0.06), run_time=1.0)
        self.marks = VGroup(*marks.values())

    def _middles(self, layer: int, count: int) -> list[np.ndarray]:
        """Milieux de `count` liens d'une couche, régulièrement espacés de haut en bas."""
        middles = sorted((link.point_from_proportion(0.5) for link in self.net.links[layer]), key=lambda p: -p[1])
        wanted = np.linspace(middles[0][1], middles[-1][1], count)
        return [min(middles, key=lambda p: abs(p[1] - y)) for y in wanted]

    def beat_12_gradient(self) -> None:
        net, slope = self._resume_net(), Slope()
        goal = net.weights(TRAINED)
        top = VGroup(self.picture, self.wrong, self.wanted, self.error_name, self.bar)
        count = lambda text: bold(text, 32, TEXT).move_to((SAFE_X, -3.0, 0))
        with self.say(VOIX[12]):
            self.sfx("clack")
            self.play(
                LaggedStart(*(FadeOut(m, scale=0.4) for g in self.marks for m in g), lag_ratio=0.04),
                net.retune(goal, 0.3),
                self.error.animate.set_value(0.8),
                run_time=0.8,
            )
            self.until("dans ce", lead=0.25)
            self.sfx("swish")
            self.bar.clear_updaters()
            self.play(
                *self._out(top),
                *(FadeIn(m, rate_func=LATE) for m in (slope.base, slope.path, slope.name)),
                FadeIn(slope.ball, shift=0.4 * DOWN, rate_func=LATE),
                run_time=0.7,
            )
            height = always_redraw(slope.height)
            self.add(height)
            self.until("c'est la descente", lead=0.3)
            self.sfx("tick")
            self.play(
                slope.roll(-0.93, -0.62),
                net.retune(goal, 0.3),
                *self.swap_title(Badge("La descente de gradient", AMBER, 40)),
                run_time=0.6,
            )
            stops = [-0.62, -0.38, -0.18, 0.0]
            for a, b in itertools.pairwise(stops):
                if self.time_to("Et on recommence") < 0.45:
                    break
                self.sfx("tick", gain=-15)
                self.play(slope.roll(a, b), net.retune(goal, 0.3), run_time=0.42)
                here = b
            self.until("Et on recommence", lead=0.1)
            number, path = count("1 exemple"), [here, 0.14, 0.26, 0.36, 0.42]
            self.play(FadeIn(number, shift=0.2 * UP), *net.flashes(0), run_time=0.4)
            texts = ("100 exemples", "10 000 exemples", "1 000 000 d'exemples")
            for k, (a, b) in enumerate(itertools.pairwise(path)):
                self.sfx("tick", gain=-15)
                moves = [slope.roll(a, b, EMERALD if k == 3 else CORAL), net.retune(goal, 0.5)]
                if k < 3:
                    new = count(texts[k])
                    moves += [FadeOut(number, rate_func=EARLY), FadeIn(new, rate_func=LATE)]
                    number = new
                self.play(*moves, *(net.flashes(k) if k < 3 else net.lit(3, EMERALD)), run_time=0.5)
            self.sfx("lock_click")
            tick = check_mark(EMERALD, 0.7).move_to(slope.ball.get_center() + 0.7 * UP)
            self.play(FadeIn(tick, scale=0.3), pulse(slope.ball, 1.3), run_time=0.4)
        height.clear_updaters()
        self.extras = VGroup(slope, height, number, tick)

    # ========================= ACTE 4 (suite) : généralisation =========================

    def beat_13_tailles(self) -> None:
        net = self._resume_net()
        shapes = [
            Net((3, 4, 2), width=3.6, step=0.75, radius=0.3),
            Net((5, 6, 6, 6, 4), width=5.1, step=0.48, radius=0.18),
        ]
        huge = Net((13, 15, 15, 15, 15, 13), center=(0, -2.0, 0), width=8.6, step=0.42, radius=0.13)
        for k, shape in enumerate((*shapes, huge)):
            shape.weigh(
                [w * (0.8 if k < 2 else 0.35) for w in shape.weights(TRAINED + k)], opacity=0.7 if k < 2 else 0.5
            )
        with self.say(VOIX[13]):
            self.sfx("whoosh_soft")
            old, words = self._whole(net), VGroup()
            for k, shape in enumerate(shapes):
                self.play(
                    *(self._out(getattr(self, "extras", VGroup())) if k == 0 else []),
                    *(self.swap_title(Badge("Toutes les tailles", CYAN, 40)) if k == 0 else []),
                    FadeOut(old, scale=0.8),
                    FadeIn(shape, scale=0.8),
                    run_time=0.6,
                )
                self.sfx("clack", gain=-15)
                last, words = words, bold(f"{len(shape.cols)} couches", 46, CYAN).move_to(EQUATION_POS)
                frames = [shape.frame(j, color=CYAN) for j in range(len(shape.cols))]
                self.play(
                    *self._out(last),
                    FadeIn(words, shift=0.2 * UP, rate_func=LATE),
                    LaggedStart(*(FadeIn(f, rate_func=there_and_back) for f in frames), lag_ratio=0.2),
                    run_time=0.6,
                )
                self.remove(*frames)
                old = shape
                if k == 0:
                    self.play(
                        LaggedStart(*(pulse(c, 1.08) for c in shape.cols), lag_ratio=0.2),
                        run_time=self.rt_to("selon", 0.5, high=0.6),
                    )
            self.until("Les plus grands", lead=0.2)
            self.sfx("whoosh_soft")
            self.power = ValueTracker(2.0)
            counter = always_redraw(lambda: self._counter(self.power.get_value()))
            self.play(
                *self._out(words),
                FadeOut(old, scale=1.5),
                FadeIn(huge, scale=0.6),
                FadeIn(counter, rate_func=LATE),
                *self.swap_title(Badge("Les plus grands réseaux", AMBER, 40)),
                run_time=0.9,
            )
            left = max(self.time_to("poids") + 0.2, 0.8)
            for k in range(6):
                self.sfx("tick", time_offset=left * k / 6, gain=-18)
            self.play(
                self.power.animate(rate_func=SMOOTH).set_value(np.log10(405e9)),
                huge.animate.scale(1.12),
                run_time=min(left, 1.2),
            )
            self.play(pulse(counter, 1.05), *huge.flashes(2, AMBER, only=range(0, 225, 4), width=3), run_time=0.8)
            self.play(*huge.flashes(3, AMBER, only=range(0, 225, 4), width=3), run_time=0.6)
        counter.clear_updaters()
        self.huge, self.extras = huge, counter

    @staticmethod
    def _counter(power: float) -> VGroup:
        """Nombre de poids, espacé par milliers."""
        value = round(10**power, -max(int(power) - 2, 0))
        digits = bold(f"{int(value):,}".replace(",", " "), 46, AMBER)
        return (
            fit_safe(VGroup(digits, bold("poids", 34, TEXT)).arrange(DOWN, buff=0.16))
            .move_to((SAFE_X, 2.95, 0))
            .set_z_index(8)
        )

    def beat_14_image_finale(self) -> None:
        self.neuron = big = Neuron()
        for link, w in zip(big.links, (13, 3, 8), strict=True):
            link.set_stroke(width=w)
        steps = chain(("multiplier", AMBER), ("additionner", TEXT), ("activer", CYAN), size=30, buff=0.12)
        times = VGroup(*(tagged(r"\times", AMBER, 60).move_to(big.spot(k, 0.34)) for k in range(3)))
        plus = symbol("+", TEXT, 130).move_to(big.body_at)
        f = tagged("f", CYAN, 60).move_to(big.out.get_center() + 0.05 * LEFT)
        with self.say(VOIX[14]):
            self.sfx("swish")
            hero = self.huge.cols[3][5]
            crowd = VGroup(*self.huge.links, *self.huge.gaps, *(n for c in self.huge.cols for n in c if n is not hero))
            self.remove(*self.huge.get_family())
            self.add(crowd, hero)
            self.play(
                FadeOut(crowd),
                *self._out(self.extras),
                ReplacementTransform(hero, big.body),
                *(FadeIn(m, rate_func=LATE) for m in (big.links, big.gap, big.inputs, big.out)),
                *self.swap_title(Badge("Toujours le même calcul", CYAN, 40)),
                run_time=0.9,
            )
            self.play(
                *(ShowPassingFlash(link.copy().set_stroke(CYAN, 9), time_width=0.6) for link in big.links),
                run_time=self.rt_to("multiplier", 0.6, high=0.9),
            )
            for words, part, mark in (
                ("multiplier", (0, 1), times),
                ("additionner", (1, 3), VGroup(plus)),
                ("activer", (3, 5), VGroup(f)),
            ):
                self.until(words, lead=0.2)
                self.sfx("clack")
                self.play(
                    *self._grow(steps, *part),
                    LaggedStart(*(FadeIn(m, scale=0.4) for m in mark), lag_ratio=0.15),
                    run_time=0.45,
                )
            self.play(
                ShowPassingFlash(big.out.copy().set_stroke(CYAN, 14), time_width=0.6), pulse(f, 1.2), run_time=0.5
            )
            self.until("Et tout ce que", lead=0.2)
            net = Net().weigh(Net().weights(TRAINED))
            self.sfx("whoosh_soft")
            home = [net.cols[0][k] for k in (0, 1, 3)]
            arrivals = [
                m
                for m in (*net.links, *net.gaps, *(n for c in net.cols for n in c))
                if m not in (net.cols[1][1], *home)
            ]
            self.play(
                *self._out(times, plus, f, steps, big.links, big.gap, big.out),
                ReplacementTransform(big.body, net.cols[1][1]),
                *(ReplacementTransform(a, b) for a, b in zip(big.inputs, home, strict=True)),
                *(FadeIn(m) for m in arrivals),
                *self.swap_title(Badge("Réseau de neurones", CYAN, 40)),
                run_time=0.6,
            )
            self._whole(net)
            self.net = net
            cards = Group(*(task(kind) for kind in ("visage", "texte", "question")))
            cards.arrange(RIGHT, buff=0.14).scale(0.8).move_to((SAFE_X, 2.75, 0))
            pace = max(0.95 * self.time_to("dans ses poids") - 0.2, 0.6) / 3
            for k in range(3):
                self.play(*net.flashes(k), *net.lit(k + 1), FadeIn(cards[k], shift=0.4 * UP), run_time=min(pace, 0.5))
            self.until("dans ses poids", lead=0.2)
            self.sfx("chime_warm")
            self.play(
                *(
                    link.animate.set_stroke(opacity=1).set_stroke(width=1.35 * link.get_stroke_width() + 0.8)
                    for l in net.links
                    for link in l
                ),
                run_time=0.4,
            )
            self.until("ses biais", lead=0.15)
            self.play(*(n.animate.set_stroke(AMBER, 7) for c in net.cols[1:] for n in c), run_time=0.4)
            self.play(
                *(pulse(c, 1.06) for c in cards),
                *(f for k in range(3) for f in net.flashes(k, AMBER, width=9)),
                run_time=1.0,
            )


def place(mob, spot: Mobject):
    """Met `mob` (ou `mob.animate`) à la taille et à la place de `spot`. Une image ne supporte pas `become`."""
    return mob.scale_to_fit_width(spot.width).move_to(spot)


def AnimationPair(first: Animation, second: Animation) -> Animation:
    """Deux animations lancées ensemble, à glisser dans un `LaggedStart`."""
    return LaggedStart(first, second, lag_ratio=0)


if __name__ == "__main__":
    sys.exit("Lancer avec : manim -c config/manim_dev.cfg episodes/ep04_reseau_neurones/scene.py Ep04ReseauNeurones")
