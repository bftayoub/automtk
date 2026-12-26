"""Épisode 3 : comment fonctionne vraiment un LLM ? Le script de référence est dans `script.md`.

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
    RIGHT,
    UP,
    Animation,
    Create,
    CubicBezier,
    FadeIn,
    FadeOut,
    Flash,
    GrowFromEdge,
    LaggedStart,
    Line,
    ReplacementTransform,
    RoundedRectangle,
    Transform,
    UpdateFromAlphaFunc,
    VGroup,
    VMobject,
    rate_functions,
    there_and_back,
)
from phrase import (
    BIG,
    CANDIDATES,
    POINT_COLORS,
    SMALL,
    Panel,
    Slot,
    Word,
    block,
    bubble,
    chain,
    halo,
    lay,
    morph,
    needle,
    numbers,
    tex,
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
    fit_safe,
    label,
    shade,
)

VOIX = {
    1: "Complète cette phrase : le chat boit du… quoi ? Du lait ! Tu viens de deviner le mot suivant, comme ChatGPT{tchatte-gé-pé-té}.",
    2: "Derrière ChatGPT{tchatte-gé-pé-té}, Claude ou Gemini{gémini}, il y a un LLM{elle-elle-emme}, un grand modèle de langage. Il devine un mot, l'ajoute, et recommence.",
    3: "Tu poses une question ? Le LLM{elle-elle-emme} devine le premier mot de la réponse, puis le suivant, jusqu'à la fin.",
    4: "Mais comment fait-il pour deviner ? Il regarde tous les mots déjà écrits, puis donne des points à chaque mot qui pourrait suivre.",
    5: "Ensuite, il tire un mot au sort. Plus un mot a de points, plus il a de chances de sortir. Cette chance s'appelle sa probabilité : ses points, divisés par le total des points.",
    6: "Ces points viennent d'un calcul : chaque mot déjà écrit devient une liste de nombres, combinée à des milliards de réglages internes.",
    7: "Ces réglages se font pendant l'entraînement. Le LLM{elle-elle-emme} lit le début de milliards de phrases, et devine le mot suivant. À chaque erreur, on corrige un peu les réglages.",
    8: "Reprends notre phrase. Disons que lait a sept points, café deux, et jus un seul. Sept points sur un total de dix : lait a soixante-dix pour cent de chances.",
    9: "Au tirage, lait sort souvent, mais pas toujours : c'est pour ça que la même question peut donner deux réponses différentes.",
    10: "Maintenant, change un seul mot : le prof boit du… Les points bougent, et café passe en tête ! Chaque mot déjà écrit compte.",
    11: "Ici, on compare trois mots. Un vrai LLM{elle-elle-emme} en compare des dizaines de milliers, à chaque étape. Recette, traduction, poème : tout s'écrit comme ça.",
    12: "Mais attention : probable ne veut pas dire vrai. Un chat qui boit du lait, on lit ça partout. Pourtant, beaucoup de chats adultes le digèrent mal ! Un LLM{elle-elle-emme} peut donc se tromper.",
    13: "Alors, le chat boit du… quoi ? Du lait, c'est probable. Vrai ? À toi de vérifier.",
}

ACTES = {
    "1": ("beat_01_hook", "beat_02_llm", "beat_03_reponse"),
    "2": ("beat_04_points", "beat_05_tirage"),
    "3": ("beat_06_nombres", "beat_07_entrainement"),
    "4": ("beat_08_calcul", "beat_09_deux_reponses", "beat_10_un_mot"),
    "5": ("beat_11_vrai_llm", "beat_12_pas_vrai", "beat_13_image_finale"),
}

PHRASE = ("Le", "chat", "boit", "du")
PHRASE_Y = 1.0
HOOK_Y = [2.0, 0.25]  # la phrase en grand, sur deux lignes : première et dernière image
ANSWER_Y = [0.05, -1.65]

# Les dix points, en trois barres (hauteur de la première, écart) ou bout à bout en une bande.
HIGH, LOW = (-0.6, 0.9), (-1.5, 0.7)
ROW_X, STEP = -1.75, 0.46
BAND_Y, BAND_STEP, BAND_GAP = -1.7, 0.56, 0.14
CHAT, PROF = (7, 2, 1), (1, 8, 1)


def pulse(mob: VMobject, scale: float = 1.12, **kwargs) -> Animation:
    return mob.animate(rate_func=there_and_back, **kwargs).scale(scale)


def hop(mob: VMobject, height: float = 0.28) -> Animation:
    return mob.animate(rate_func=there_and_back).shift(height * UP)


def row_spot(row: int, k: int, geometry: tuple[float, float]) -> np.ndarray:
    top, gap = geometry
    return np.array([ROW_X + STEP * k, top - gap * row, 0])


def band_spot(k: float, part: float = 0) -> np.ndarray:
    """Case `k` de la bande de dix ; `part` est le rang du mot, séparé des autres par un petit jour."""
    return np.array([SAFE_X + BAND_STEP * (k - 4.5) + BAND_GAP * (part - 1), BAND_Y, 0])


class Ep03Llm(ShortScene):
    SHOW_SAFE_ZONE = True

    def construct(self) -> None:
        self.add_ambience()
        for acte in os.getenv("ACTES", "12345"):
            for beat in ACTES[acte]:
                getattr(self, beat)()

    # --- La phrase -----------------------------------------------------------------
    def _phrase(self, *words: str, size: float = SMALL) -> None:
        """Crée la phrase à sa place habituelle, sans l'afficher."""
        big = size == BIG
        mobs = [*(Word(w, size=size) for w in words), Slot(size)]
        rows = [mobs[:3], mobs[3:]] if big else [mobs]
        *self.words, self.slot = lay(rows, size, HOOK_Y if big else [PHRASE_Y]).values()
        self.guess: Word | None = None

    def _resume(self, counts: tuple[int, ...] | None = None, geometry=HIGH, words=PHRASE) -> None:
        """Rend une partie seule : pose la phrase et les points que la précédente aurait laissés."""
        if not hasattr(self, "words"):
            self._phrase(*words)
            self.add(*self.words, self.slot)
            if counts:
                self._new_rows(counts, geometry)
                self.add(*self._blocks(), *self.tags)

    def _to_line(self) -> list[Animation]:
        """La phrase sur une ligne, en petit, à sa place habituelle."""
        places = lay([[*self.words, self.slot]], SMALL, [PHRASE_Y])
        moves = [morph(m, places[id(m)]) for m in (*self.words, self.slot)]
        if self.guess:
            moves.append(morph(self.guess, self.guess.fresh(SMALL).move_to(places[id(self.slot)])))
        return moves

    def _drop(self, word: str, tint: str = AMBER, **kwargs) -> Animation:
        """Un mot tombe dans la case vide."""
        self.guess = Word(word, tint, self.slot.size).move_to(self.slot[0])
        return FadeIn(self.guess, shift=0.9 * DOWN, **{"rate_func": rate_functions.ease_in_quad, **kwargs})

    def _lift(self, **kwargs) -> list[Animation]:
        """Le mot quitte la case."""
        guess, self.guess = self.guess, None
        return [FadeOut(guess, shift=0.7 * UP, **{"rate_func": EARLY, **kwargs})] if guess else []

    # --- Les points ----------------------------------------------------------------
    def _blocks(self) -> list[VMobject]:
        return [b for row in self.rows for b in row]

    def _new_rows(self, counts, geometry) -> None:
        self.rows = [
            [block(row_spot(r, k, geometry), POINT_COLORS[r]) for k in range(count)] for r, count in enumerate(counts)
        ]
        self.tags = [self._tag(r, geometry) for r in range(3)]
        self.nums: list[VMobject] = []

    def _tag(self, r: int, geometry) -> VMobject:
        """Nom du candidat, à gauche de sa barre."""
        return Word(CANDIDATES[r], AMBER, 36).move_to(row_spot(r, 0, geometry))[1].align_to((-3.35, 0, 0), LEFT)

    def _numbers(self, counts, geometry=HIGH, color: str = AMBER) -> list[VMobject]:
        """Le nombre de points, au bout de chaque barre."""
        return [
            label(str(n), color, 42, "BOLD").move_to(row_spot(r, n - 1, geometry) + 0.55 * RIGHT)
            for r, n in enumerate(counts)
        ]

    def _to_rows(self, counts, geometry, **kwargs) -> list[Animation]:
        """Les mêmes dix blocs, rangés en trois barres. Les blocs en trop changent de barre."""
        spare = [row.pop() for row, n in zip(self.rows, counts, strict=True) for _ in range(len(row) - n)]
        for row, n in zip(self.rows, counts, strict=True):
            row.extend(spare.pop() for _ in range(n - len(row)))
        return [
            Transform(b, block(row_spot(r, k, geometry), POINT_COLORS[r]), **kwargs)
            for r, row in enumerate(self.rows)
            for k, b in enumerate(row)
        ] + [Transform(tag, self._tag(r, geometry)) for r, tag in enumerate(self.tags)]

    def _to_band(self) -> list[Animation]:
        """Les dix blocs bout à bout : le total des points."""
        moves, first = [], 0
        for r, row in enumerate(self.rows):
            for k, b in enumerate(row):
                target = block(band_spot(first + k, r), POINT_COLORS[r], BAND_STEP - 0.05, 0.8)
                moves.append(Transform(b, target, path_arc=0.4))
            tag = Word(CANDIDATES[r], AMBER, 32).move_to(band_spot(first + (len(row) - 1) / 2, r) + 0.75 * DOWN)[1]
            moves.append(Transform(self.tags[r], tag))
            first += len(row)
        return moves

    def _run(self, cell: float, laps: int = 1, **kwargs) -> Animation:
        """Le curseur du tirage court sur la bande, ralentit et s'arrête sur la case `cell`."""
        left, right = band_spot(0)[0], band_spot(9, 2)[0]
        here = np.clip((self.arrow.get_x() - left) / (right - left), 0, 1)
        stop = 2 * laps + cell / 9
        y = self.arrow.get_y()

        def move(mob: VMobject, alpha: float) -> None:
            phase = here + (stop - here) * alpha
            across = 1 - abs(1 - phase % 2)
            mob.move_to((left + (right - left) * across, y, 0))

        return UpdateFromAlphaFunc(self.arrow, move, rate_func=EASE_OUT, **kwargs)

    def _write(self, eq: VGroup, upto: int, since: int, **kwargs) -> list[Animation]:
        """Ajoute les morceaux `since` à `upto` de l'équation, en gardant centré ce qui est visible."""
        shift = (SAFE_X - eq[:upto].get_x()) * RIGHT
        new = eq[since:upto].shift(shift)
        old = [part.animate.shift(shift) for part in eq[:since]]
        eq[upto:].shift(shift)
        return [*old, *(FadeIn(part, shift=0.2 * UP, **kwargs) for part in new)]

    def _burst(self, mob, color: str, radius: float) -> Flash:
        return Flash(mob, color=color, flash_radius=radius, line_length=0.3, num_lines=14, line_stroke_width=6)

    def _invite(self) -> VMobject:
        return label("Complète la phrase", font_size=44, weight="BOLD").move_to(TITLE_POS)

    # ========================= ACTE 1 : l'accroche =========================

    def beat_01_hook(self) -> None:
        self._phrase(*PHRASE, size=BIG)
        self.title = self._invite()
        tiles = [*self.words, self.slot]
        self.add(*tiles, self.title)
        with self.say(VOIX[1]):
            self.sfx("pop")
            self.play(LaggedStart(*(hop(m) for m in tiles), lag_ratio=0.2), pulse(self.title, 1.04), run_time=1.0)
            self.until("le chat boit", lead=0.1)
            read = self.rt_to("quoi", 0.95)
            for k in range(4):
                self.sfx("tick", time_offset=read * k / 4, gain=-18)
            self.play(LaggedStart(*(pulse(w, 1.08) for w in self.words), lag_ratio=0.45), run_time=read)
            self.until("quoi", lead=0.1)
            others = [
                Word(w, MUTED, 44).move_to((x, -1.6, 0)) for w, x in (("café", SAFE_X - 1.35), ("jus", SAFE_X + 1.35))
            ]
            self.sfx("pop", gain=-16)
            self.sfx("pop", time_offset=0.25, gain=-16)
            self.play(
                pulse(self.slot, 1.12),
                LaggedStart(*(FadeIn(o, scale=0.5) for o in others), lag_ratio=0.5),
                run_time=0.6,
            )
            self.play(LaggedStart(*(hop(o, 0.2) for o in others), lag_ratio=0.4), run_time=0.4)
            self.until("Du lait", lead=0.2)
            self.sfx("clack", time_offset=0.35)
            self.play(self._drop("lait"), *(FadeOut(o, shift=0.4 * DOWN) for o in others), run_time=0.4)
            self.play(pulse(self.guess, 1.15), self._burst(self.guess, AMBER, 1.35), run_time=0.4)
            self.until("Tu viens", lead=0.0)
            self.play(
                *self.swap_title(Badge("Deviner le mot suivant", AMBER, 36)), pulse(self.guess, 1.08), run_time=0.5
            )
            self.keep_alive("comme", *self.words, self.guess)
            self.until("comme", lead=0.05)
            self.brand = Word("ChatGPT", TEXT, 48).move_to((SAFE_X, -1.6, 0))
            self.sfx("pop")
            self.play(FadeIn(self.brand, shift=0.4 * UP), run_time=0.4)
            self.play(pulse(self.brand, 1.1), pulse(self.guess, 1.1), run_time=0.7)

    # ========================= ACTE 2 : l'idée =========================

    def beat_02_llm(self) -> None:
        brands = VGroup(*(Word(n, TEXT, 33) for n in ("ChatGPT", "Claude", "Gemini"))).arrange(RIGHT, buff=0.12)
        brands.scale_to_fit_width(5.35).move_to((SAFE_X, -1.3, 0)).set_z_index(3)
        inner = self._frame(5.8, 1.95, (SAFE_X, -1.78, 0), TEXT)
        outer = self._frame(6.15, 3.0, (SAFE_X, -1.5, 0), MUTED).set_z_index(-1)
        llm = label("LLM", TEXT, 46, "BOLD").move_to((SAFE_X, -1.25, 0)).set_z_index(3)
        ia = label("IA", MUTED, 38, "BOLD").move_to((-2.95, -0.4, 0)).set_z_index(3)
        meaning = label("grand modèle de langage", TEXT, 38, "BOLD").move_to(EQUATION_POS)
        with self.say(VOIX[2]):
            self.sfx("swish", gain=-15)
            self.play(*self._to_line(), ReplacementTransform(self.brand, brands[0]), run_time=0.7)
            for k, words in ((1, "Claude"), (2, "Gemini{gémini}")):
                self.until(words, lead=0.1)
                self.sfx("pop", gain=-15)
                self.play(FadeIn(brands[k], shift=0.3 * UP), run_time=0.4)
            self.until("il y a un", lead=0.05)
            self.sfx("clack", time_offset=0.3)
            self.play(
                FadeIn(inner, scale=1.15),
                *(b.animate.shift(0.8 * DOWN) for b in brands),
                run_time=0.4,
            )
            self.until("LLM{elle-elle-emme}", lead=0.1)
            self.play(FadeIn(llm, scale=0.5), *self.swap_title(Badge("C'est quoi, un LLM ?", CYAN, 36)), run_time=0.5)
            self.until("un grand modèle", lead=0.15)
            self.play(FadeIn(meaning, shift=0.2 * UP), pulse(llm, 1.15), run_time=0.5)
            self.play(FadeIn(outer, scale=1.1), FadeIn(ia, shift=0.2 * RIGHT), run_time=0.5)
            self.keep_alive("Il devine", llm, scale=1.08)

            # La boucle : deviner, ajouter, recommencer.
            self.until("Il devine", lead=0.35)
            loop = chain("deviner", "ajouter", "recommencer", size=27, buff=0.12)
            lait, self.guess = self.guess, None
            line, lines = [*self.words, lait], [PHRASE_Y, -0.05]
            extra = [Word(w, AMBER) for w in ("dans", "la", "cuisine")]
            places = lay([line, [self.slot]], SMALL, lines, align=True)
            self.play(
                *self.exits(self.title, *line, self.slot),
                *(morph(m, places[id(m)].fresh(tint=CYAN).move_to(places[id(m)])) for m in line),
                morph(self.slot, places[id(self.slot)]),
                FadeIn(loop, rate_func=LATE),
                *self.swap_title(Badge("Et ça recommence", AMBER, 36)),
                run_time=0.5,
            )

            def fall(k: int) -> list[Animation]:
                """Le mot `k` tombe dans la case, qui avance d'un cran. Le précédent est maintenant écrit."""
                row = [*extra[: k + 1], self.slot]
                spots = lay([line, row], SMALL, lines, align=True)
                extra[k].move_to(spots[id(extra[k])])
                moves = [FadeIn(extra[k], shift=0.7 * DOWN, rate_func=EASE_OUT)]
                moves.append(morph(self.slot, spots[id(self.slot)]) if k < 2 else FadeOut(self.slot))
                if k:
                    moves.append(morph(extra[k - 1], extra[k - 1].fresh(tint=CYAN).move_to(extra[k - 1])))
                return moves

            self.sfx("clack", time_offset=0.2, gain=-16)
            self.play(*fall(0), loop[0].animate.set_color(AMBER), run_time=0.45)
            self.until("l'ajoute", lead=0.05)
            self.play(
                morph(extra[0], extra[0].fresh(tint=CYAN).move_to(extra[0])),
                loop[0].animate.set_color(TEXT),
                loop[2].animate.set_color(AMBER),
                run_time=0.4,
            )
            self.until("et recommence", lead=0.05)
            self.sfx("clack", time_offset=0.2, gain=-16)
            self.play(*fall(1), loop[2].animate.set_color(TEXT), loop[4].animate.set_color(AMBER), run_time=0.4)
            self.sfx("clack", time_offset=0.2, gain=-16)
            self.play(*fall(2), run_time=0.4)
            self.play(LaggedStart(*(hop(w, 0.14) for w in (*line, *extra)), lag_ratio=0.12), run_time=0.7)

    def _frame(self, width: float, height: float, center, color: str) -> RoundedRectangle:
        return RoundedRectangle(
            width=width,
            height=height,
            corner_radius=0.35,
            fill_color=SURFACE,
            fill_opacity=0.9,
            stroke_color=color,
            stroke_width=3,
        ).move_to(center)

    def beat_03_reponse(self) -> None:
        question = bubble("Que boit le chat ?", size=38).move_to((0, 2.55, 0)).align_to((2.6, 0, 0), RIGHT)
        words = [*(Word(w, AMBER, BIG) for w in PHRASE), Word("lait", AMBER, BIG)]
        cursor = Slot(BIG)
        author = Word("LLM", TEXT, 34).move_to((0, 1.5, 0)).align_to((-3.3, 0, 0), LEFT)

        def spots(k: int) -> dict:
            """Places quand `k` mots sont écrits et que la case attend le suivant."""
            top, bottom = words[: min(k, 3)], words[3:k]
            (top if k < 3 else bottom).append(cursor)
            rows = [top, bottom] if bottom else [top]
            places = lay(rows, BIG, ANSWER_Y[: len(rows)], align=True)
            edge = lay([words[:3]], BIG, [0])[id(words[0])].get_left()[0]
            shift = (edge - min(p.get_left()[0] for p in places.values())) * RIGHT
            return {key: p.shift(shift) for key, p in places.items()}

        with self.say(VOIX[3]):
            self.sfx("pop")
            start = spots(0)[id(cursor)]
            cursor = start
            self.play(
                *self.exits(self.title),
                *self.swap_title(Badge("Un mot après l'autre", CYAN, 36)),
                FadeIn(question, shift=0.4 * UP, rate_func=LATE),
                run_time=0.6,
            )
            self.play(FadeIn(cursor, scale=0.6), pulse(question, 1.05), run_time=0.5)
            self.until("Le LLM{elle-elle-emme}", lead=0.1)
            self.play(FadeIn(author, scale=0.5), run_time=0.4)
            self.keep_alive("premier mot", author, cursor, scale=1.08)
            cues = ("premier mot", "puis le suivant", "jusqu'à la fin", None, None)
            for k, cue in enumerate(cues):
                if cue:
                    self.until(cue, lead=0.1)
                places = spots(k + 1) if k < 4 else spots(4)
                words[k].move_to(places[id(words[k])] if k < 4 else places[id(cursor)])
                moves = [FadeIn(words[k], shift=0.6 * DOWN, rate_func=EASE_OUT)]
                if k < 4:
                    moves.append(morph(cursor, places[id(cursor)]))
                if k:
                    moves.append(morph(words[k - 1], words[k - 1].fresh(tint=CYAN).move_to(words[k - 1])))
                self.sfx("tick", gain=-13)
                self.play(*moves, run_time=0.4)
                if cue and k < 2:
                    self.keep_alive(cues[k + 1], *words[: k + 1], scale=1.06)
            *self.words, self.guess = words
            self.slot = cursor
            self.play(LaggedStart(*(hop(w, 0.16) for w in words), lag_ratio=0.12), pulse(question, 1.05), run_time=0.7)

    # ========================= ACTE 3 : la règle générale =========================

    def beat_04_points(self) -> None:
        self._resume()
        steps = chain("mots déjà écrits", "points", size=34)
        steps[2].set_color(AMBER)
        self._new_rows(CHAT, HIGH)
        waiting = [
            Word(w, MUTED, 40).move_to((SAFE_X + x, -1.4, 0)) for w, x in zip(CANDIDATES, (-2, 0, 2), strict=True)
        ]
        with self.say(VOIX[4]):
            self.sfx("swish", gain=-15)
            self.play(
                *self.exits(self.title, *self.words, self.slot, self.guess or self.slot),
                *self.swap_title(Badge("Comment il devine", CYAN, 36)),
                *self._lift(),
                *self._to_line(),
                run_time=0.7,
            )
            self.sfx("pop", gain=-17)
            self.play(LaggedStart(*(FadeIn(w, scale=0.5) for w in waiting), lag_ratio=0.3), run_time=0.6)
            self.keep_alive("Il regarde", *waiting, self.slot, scale=1.1)
            self.until("Il regarde", lead=0.1)
            beam = halo(self.words[0], CYAN, 0.06).set_fill(CYAN, 0.25).set_z_index(3)
            self.sfx("whoosh_soft")
            self.play(FadeIn(beam), *self._write(steps, 1, 0), run_time=0.4)
            sweep = self.rt_to("puis donne", 0.8, high=1.2) / 3
            for w in self.words[1:]:
                self.play(Transform(beam, halo(w, CYAN, 0.06).set_fill(CYAN, 0.25)), run_time=max(sweep, 0.4))
            self.play(FadeOut(beam), LaggedStart(*(hop(w, 0.1) for w in self.words), lag_ratio=0.1), run_time=0.4)
            self.until("puis donne", lead=0.1)
            self.play(
                *(ReplacementTransform(w[1], t) for w, t in zip(waiting, self.tags, strict=True)),
                *(FadeOut(w[0], rate_func=EARLY) for w in waiting),
                *self._write(steps, 3, 1),
                run_time=0.5,
            )
            pour = self.rt_to("qui pourrait", 1.0, low=0.8)
            for k in range(7):
                self.sfx("tick", time_offset=pour * k / 7, gain=-18)
            columns = [VGroup(*(row[k] for row in self.rows if k < len(row))) for k in range(7)]
            self.play(LaggedStart(*(FadeIn(c, shift=0.35 * LEFT) for c in columns), lag_ratio=0.3), run_time=pour)
            self.play(*self.swap_title(Badge("Des points", AMBER, 36)), pulse(steps[2], 1.12), run_time=0.5)
            self.keep_alive("suivre", *(VGroup(*row) for row in self.rows), scale=1.05)
            self.play(LaggedStart(*(pulse(t, 1.15) for t in self.tags), lag_ratio=0.3), run_time=0.8)
        self.steps = steps

    def beat_05_tirage(self) -> None:
        self.arrow = needle().move_to(band_spot(0) + 0.72 * UP)
        name = label("probabilité =", EMERALD, 34, "BOLD")
        top, bottom = label("points du mot", AMBER, 31, "BOLD"), label("total des points", TEXT, 31, "BOLD")
        bar = Line(LEFT, RIGHT, stroke_color=TEXT, stroke_width=5).set_width(bottom.width + 0.15)
        ratio = VGroup(top, bar, bottom).arrange(DOWN, buff=0.17)
        fit_safe(VGroup(name, ratio).arrange(RIGHT, buff=0.22)).move_to(EQUATION_POS)
        with self.say(VOIX[5]):
            self.sfx("swish")
            self.play(
                *self._to_band(),
                *self.swap_title(Badge("Un tirage au sort", AMBER, 36)),
                FadeOut(self.steps, rate_func=EARLY),
                FadeIn(self.arrow, shift=0.3 * DOWN, rate_func=LATE),
                run_time=0.7,
            )
            self.sfx("tick", time_offset=0.2, gain=-16)
            self.sfx("tick", time_offset=0.5, gain=-16)
            self.play(self._run(4), run_time=1.0)
            self.sfx("pop")
            self.play(self._drop("lait"), pulse(VGroup(*self.rows[0]), 1.05), run_time=0.4)
            self.until("Plus un mot", lead=0.1)
            parts = [VGroup(*row) for row in self.rows]
            around = halo(parts[0], TEXT).set_z_index(5)
            rule = chain("+ de points", "+ de chances", size=35)
            rule[0].set_color(AMBER)
            self.play(Create(around), pulse(self.tags[0], 1.3), *self._write(rule, 1, 0), run_time=0.5)
            self.keep_alive("plus il a", parts[0], scale=1.05)
            self.until("plus il a", lead=0.1)
            self.play(FadeOut(around), *self._lift(), *self._write(rule, 3, 1), run_time=0.4)
            self.sfx("tick", time_offset=0.2, gain=-16)
            self.sfx("tick", time_offset=0.5, gain=-16)
            self.play(self._run(2), run_time=1.0)
            self.sfx("pop")
            self.play(self._drop("lait"), pulse(parts[0], 1.05), run_time=0.4)
            self.until("Cette chance", lead=0.1)
            self.play(pulse(parts[0], 1.06), pulse(self.tags[0], 1.2), run_time=0.5)
            self.until("sa probabilité", lead=0.35)
            where = name.get_center()
            name.set_x(SAFE_X)
            self.play(
                FadeOut(rule, shift=0.2 * UP, rate_func=EARLY),
                FadeIn(name, shift=0.2 * UP, rate_func=LATE),
                *self.swap_title(Badge("La probabilité", EMERALD, 36)),
                run_time=0.5,
            )
            self.keep_alive("ses points", name, scale=1.08)
            self.until("ses points", lead=0.2)
            around = halo(parts[0], AMBER).set_z_index(5)
            self.sfx("tick")
            self.play(name.animate.move_to(where), FadeIn(top, shift=0.2 * LEFT), Create(around), run_time=0.5)
            self.until("divisés", lead=0.1)
            self.play(Create(bar), pulse(top, 1.08), run_time=0.4)
            self.until("le total", lead=0.15)
            whole = halo(VGroup(*parts), TEXT).set_z_index(5)
            self.sfx("tick")
            self.play(FadeIn(bottom, shift=0.2 * UP), ReplacementTransform(around, whole), run_time=0.5)
            self.play(pulse(VGroup(*parts), 1.04), pulse(bottom, 1.08), run_time=0.6)

    def beat_06_nombres(self) -> None:
        self._resume(CHAT, HIGH)
        flow = chain("mots", "nombres", "points", size=36)
        flow[:4].set_color(MUTED).set_opacity(0.45)
        flow[4].set_color(AMBER)
        lists = [numbers((w.get_x(), -0.62, 0), 4 + k) for k, w in enumerate(self.words)]
        with self.say(VOIX[6]):
            self.play(
                *self.exits(self.title, *self.words, self.slot, self.guess or self.slot, *self._blocks(), *self.tags),
                *self._lift(),
                *self.swap_title(Badge("D'où viennent les points", AMBER, 34)),
                *self._to_rows(CHAT, HIGH),
                FadeIn(flow, rate_func=LATE),
                run_time=0.7,
            )
            self.keep_alive("chaque mot", *(VGroup(*row) for row in self.rows), flow[4], scale=1.06)
            self.until("chaque mot", lead=0.1)
            self.play(
                LaggedStart(*(pulse(w, 1.1) for w in self.words), lag_ratio=0.3),
                flow[0].animate.set_color(CYAN).set_opacity(1),
                *(FadeOut(m, shift=0.5 * DOWN) for m in (*self._blocks(), *self.tags)),
                run_time=0.8,
            )
            self.until("devient une liste", lead=0.1)
            self.sfx("swish")
            self.play(
                LaggedStart(*(FadeIn(column, shift=0.6 * DOWN) for column in lists), lag_ratio=0.25),
                flow[2].animate.set_color(CYAN).set_opacity(1),
                run_time=0.8,
            )
            self.keep_alive("combinée", *lists, scale=1.08)
            self.until("combinée", lead=0.1)
            self.panel = Panel((SAFE_X, -2.45, 0))
            self.play(FadeIn(self.panel, shift=0.4 * UP), run_time=0.4)
            self.until("des milliards", lead=0.1)
            self.sfx("tick", gain=-15)
            self.sfx("tick", time_offset=0.3, gain=-15)
            self.play(
                *(FadeOut(column, target_position=self.panel, scale=0.4) for column in lists),
                *self.swap_title(Badge("Des milliards de réglages", TEXT, 34)),
                *self.panel.tune(2),
                run_time=0.7,
            )
            self._new_rows(CHAT, LOW)
            self.sfx("pop", time_offset=0.4)
            self.play(self.panel.animate.set_y(-0.4), run_time=0.4)
            self.play(
                LaggedStart(
                    *(FadeIn(VGroup(t, *row), shift=0.5 * DOWN) for t, row in zip(self.tags, self.rows, strict=True)),
                    lag_ratio=0.2,
                ),
                *self.panel.tune(3),
                pulse(flow[4], 1.15),
                run_time=0.7,
            )

    def beat_07_entrainement(self) -> None:
        if not hasattr(self, "panel"):
            self._resume(CHAT, LOW)
            self.panel = Panel((SAFE_X, -0.4, 0))
            self.add(self.panel)

        def fail(word: str) -> None:
            self.sfx("thud", time_offset=0.25, gain=-12)
            self.play(self._drop(word, CORAL), run_time=0.4)

        with self.say(VOIX[7]):
            self.sfx("tick", gain=-15)
            blocks, tags = self._blocks(), self.tags
            self.play(
                *self.exits(self.title, self.panel, *self.words, self.slot, *blocks, *tags),
                *self.swap_title(Badge("L'entraînement", AMBER, 36)),
                *self.panel.tune(9),
                *self._to_rows((1, 3, 6), LOW, path_arc=0.8),
                run_time=0.8,
            )
            count = self._counter("1")
            self.play(FadeIn(count, shift=0.2 * UP), *self.panel.tune(10), run_time=0.5)
            self.keep_alive("Le LLM{elle-elle-emme}", self.panel, scale=1.03)
            self.until("lit le début", lead=0.1)
            for k, value in enumerate(("1 000", "1 000 000", "des milliards")):
                self.sfx("tick", gain=-16)
                new = self._counter(value)
                self.play(
                    FadeOut(count, shift=0.25 * UP, rate_func=EARLY),
                    FadeIn(new, shift=0.25 * UP, rate_func=LATE),
                    LaggedStart(*(pulse(w, 1.12) for w in self.words), lag_ratio=0.25),
                    run_time=self.rt_to("et devine", 1 / (3 - k), high=0.8),
                )
                count = new
            self.until("et devine", lead=0.0)
            fail("jus")
            self.play(self.guess.animate(rate_func=rate_functions.wiggle).shift(0.12 * RIGHT), run_time=0.5)
            self.until("À chaque erreur", lead=0.1)
            self.sfx("tick", gain=-14)
            self.play(
                *self._lift(), *self.panel.tune(3, 0.5), *self._to_rows((3, 4, 3), LOW, path_arc=0.8), run_time=0.5
            )
            fail("café")
            self.until("on corrige", lead=0.0)
            self.sfx("tick", gain=-14)
            self.play(*self._lift(), *self.panel.tune(3), *self._to_rows(CHAT, LOW, path_arc=0.8), run_time=0.6)
            self.until("les réglages", lead=0.0)
            self.sfx("lock_click", time_offset=0.3)
            self.play(self._drop("lait", EMERALD), pulse(VGroup(*self.rows[0]), 1.06), run_time=0.4)
            self.play(pulse(self.guess, 1.15), self._burst(self.guess, EMERALD, 0.9), run_time=0.6)
        self.count = count

    def _counter(self, value: str) -> VGroup:
        """Nombre de phrases lues, à la place de l'équation."""
        parts = VGroup(label("phrases lues :", MUTED, 34, "BOLD"), label(value, TEXT, 34, "BOLD"))
        parts.arrange(RIGHT, buff=0.2, aligned_edge=UP)
        return fit_safe(parts).move_to(EQUATION_POS)

    # ========================= ACTE 4 : application =========================

    def beat_08_calcul(self) -> None:
        self._resume(CHAT, LOW)
        total = tex(("7", AMBER), ("+", TEXT), ("2", AMBER), ("+", TEXT), ("1", AMBER), ("=", TEXT), ("10", TEXT))
        with self.say(VOIX[8]):
            self.sfx("swish", gain=-15)
            self.play(
                *self.exits(self.title, *self.words, self.slot, self.guess or self.slot, *self._blocks(), *self.tags),
                *self._lift(),
                *self.swap_title(Badge("Notre phrase", CYAN, 36)),
                *self._to_rows(CHAT, HIGH),
                run_time=0.7,
            )
            self.keep_alive("Disons", *self.words, self.slot, scale=1.12)
            self.nums = self._numbers(CHAT)
            for r, cue in enumerate(("lait a sept", "café deux", "jus un")):
                self.until(cue, lead=0.1)
                self.sfx("tick")
                self.play(
                    pulse(VGroup(*self.rows[r]), 1.06),
                    FadeIn(self.nums[r], scale=0.4),
                    *self._write(total, 2 * r + 1, max(2 * r - 1, 0)),
                    run_time=0.45,
                )
            self.play(*self._write(total, 7, 5), run_time=0.4)
            self.keep_alive("Sept points", total[6], scale=1.3)

            self.until("Sept points", lead=0.15)
            share = self._share(7, 10)
            self.sfx("swish")
            self.play(
                *self._to_band(),
                *(FadeOut(n, rate_func=EARLY) for n in self.nums),
                ReplacementTransform(total[0], share[0][0]),
                ReplacementTransform(total[6], share[0][2]),
                *(FadeOut(total[k], rate_func=EARLY) for k in range(1, 6)),
                FadeIn(share[0][1], rate_func=LATE),
                *self.swap_title(Badge("7 points sur 10", AMBER, 36)),
                run_time=0.8,
            )
            parts = [VGroup(*row) for row in self.rows]
            around = halo(parts[0], EMERALD).set_z_index(5)
            self.play(Create(around), pulse(share[0], 1.08), run_time=0.6)
            self.keep_alive("soixante-dix", parts[0], self.tags[0], scale=1.05)
            self.until("soixante-dix", lead=0.25)
            self.sfx("chime_warm", time_offset=0.2, gain=-9)
            self.play(
                *self._write(share, 3, 1),
                *self.swap_title(Badge("70 % de chances", EMERALD, 36)),
                run_time=0.5,
            )
            self.play(pulse(share[2], 1.2), pulse(parts[0], 1.05), run_time=0.7)
            self.play(FadeOut(around), pulse(share[2], 1.1), run_time=0.5)
        self.share = share

    def _share(self, points: int, percent_of: int) -> VGroup:
        """Fraction, signe égal et pourcentage. La fraction seule est centrée au départ."""
        above, below = tex((str(points), AMBER), font_size=54), tex((str(percent_of), TEXT), font_size=54)
        line = Line(LEFT, RIGHT, stroke_color=TEXT, stroke_width=5).set_width(0.85)
        fraction = VGroup(above, line, below).arrange(DOWN, buff=0.16)
        equal = tex(("=", TEXT), font_size=54)
        value = tex((rf"{100 * points // percent_of}\,\%", EMERALD), font_size=60)
        whole = VGroup(fraction, equal, value).arrange(RIGHT, buff=0.3).move_to(EQUATION_POS)
        return whole.shift((SAFE_X - fraction.get_x()) * RIGHT)

    def beat_09_deux_reponses(self) -> None:
        parts = [VGroup(*row) for row in self.rows]
        self.arrow = needle().move_to(band_spot(0) + 0.72 * UP)
        values = [
            label(f"{10 * n} %", EMERALD, 25, "BOLD").move_to((t.get_x(), BAND_Y - 1.22, 0))
            for n, t in zip(CHAT, self.tags, strict=True)
        ]
        question = bubble("Que boit le chat ?", size=38).move_to((0, 2.5, 0)).align_to((2.6, 0, 0), RIGHT)
        with self.say(VOIX[9]):
            self.play(
                FadeIn(self.arrow, shift=0.3 * DOWN),
                LaggedStart(*(FadeIn(v, shift=0.2 * UP) for v in values), lag_ratio=0.2),
                *self.swap_title(Badge("Le tirage", AMBER, 36)),
                run_time=0.5,
            )
            self.sfx("tick", time_offset=0.2, gain=-16)
            self.play(self._run(3), run_time=self.rt_to("souvent", 0.9, low=0.6, high=0.9))
            self.sfx("pop")
            self.play(self._drop("lait"), pulse(parts[0], 1.05), run_time=0.4)
            self.until("mais pas toujours", lead=0.35)
            self.sfx("tick", time_offset=0.2, gain=-16)
            self.play(self._run(7.5), run_time=0.7)

            # Le deuxième tirage tombe sur café : une autre réponse à la même question.
            second = [w.copy() for w in (*self.words, self.guess)]
            other = Word("café", AMBER).move_to(self.guess).shift(1.05 * DOWN)
            self.sfx("pop")
            self.play(
                *(w.animate(rate_func=EASE_OUT).shift(1.05 * DOWN) for w in second[:4]),
                FadeIn(other, shift=0.5 * DOWN, rate_func=LATE),
                pulse(parts[1], 1.1),
                run_time=0.5,
            )
            self.until("la même question", lead=0.2)
            self.sfx("pop")
            self.play(
                FadeOut(self.share, rate_func=EARLY), FadeIn(question, shift=0.4 * UP, rate_func=LATE), run_time=0.6
            )
            self.keep_alive("deux réponses", question, scale=1.06)
            self.until("deux réponses", lead=0.1)
            self.play(*self.swap_title(Badge("2 réponses possibles", EMERALD, 36)), hop(self.guess, 0.15), run_time=0.5)
            self.play(
                LaggedStart(pulse(self.guess, 1.18), pulse(other, 1.18), lag_ratio=0.5),
                LaggedStart(pulse(parts[0], 1.05), pulse(parts[1], 1.12), lag_ratio=0.5),
                run_time=1.0,
            )

    def beat_10_un_mot(self) -> None:
        self._resume(CHAT, HIGH)
        with self.say(VOIX[10]):
            self.sfx("swish", gain=-15)
            self.nums = self._numbers(CHAT)
            keep = (*self.words, self.slot, self.guess or self.slot, *self._blocks(), *self.tags)
            self.play(
                *self.exits(self.title, *keep),
                *self._lift(),
                *self.swap_title(Badge("Un seul mot change", AMBER, 36)),
                *self._to_rows(CHAT, HIGH),
                *(FadeIn(n, rate_func=LATE) for n in self.nums),
                run_time=0.8,
            )
            chat, prof = self.words[1], Word("prof", AMBER)
            self.until("un seul mot", lead=0.45)
            change = chain("chat", "prof", size=44)
            change[0].set_color(CYAN)
            change[2].set_color(AMBER)
            self.sfx("swish")
            self.play(
                chat.animate(rate_func=rate_functions.ease_in_quad).stretch(0.02, 1),
                *self._write(change, 1, 0),
                run_time=0.4,
            )
            self.remove(chat)
            self.words[1] = prof
            places = lay([[*self.words, self.slot]], SMALL, [PHRASE_Y])
            prof.move_to(places[id(prof)]).stretch(0.02, 1)
            self.play(
                *(morph(m, places[id(m)]) for m in (*self.words, self.slot)),
                *self._write(change, 3, 1),
                run_time=0.4,
            )
            self.until("le prof", lead=0.05)
            self.play(
                LaggedStart(*(pulse(m, 1.1) for m in (*self.words, self.slot)), lag_ratio=0.3),
                run_time=self.rt_to("Les points", 0.7),
            )
            self.until("Les points", lead=0.1)
            nums = self._numbers(PROF)
            self.sfx("swish")
            for k in range(3):
                self.sfx("tick", time_offset=0.25 + 0.15 * k, gain=-16)
            self.play(
                *self._to_rows(PROF, HIGH, path_arc=1.0),
                *(FadeOut(n, rate_func=EARLY) for n in self.nums),
                *(FadeIn(n, scale=0.5, rate_func=LATE) for n in nums),
                run_time=0.9,
            )
            self.nums = nums
            self.until("café passe", lead=0.15)
            share = self._share(8, 10)
            share.shift((SAFE_X - share.get_x()) * RIGHT)
            self.sfx("clack", time_offset=0.35)
            self.play(self._drop("café"), pulse(VGroup(*self.rows[1]), 1.05), run_time=0.4)
            self.play(
                FadeOut(change, shift=0.2 * UP, rate_func=EARLY),
                FadeIn(share, shift=0.2 * UP, rate_func=LATE),
                pulse(nums[1], 1.3),
                run_time=0.5,
            )
            self.keep_alive("Chaque mot", share, scale=1.06)
            self.until("Chaque mot", lead=0.1)
            ends = [row_spot(1, k, HIGH) + 0.3 * UP for k in (3, 4, 6, 7)]
            links = VGroup(
                *(
                    CubicBezier(w.get_bottom(), w.get_bottom() + 0.3 * DOWN, e + UP, e)
                    .set_stroke(CYAN, 6)
                    .set_fill(opacity=0)
                    .set_z_index(-1)
                    for w, e in zip(self.words, ends, strict=True)
                )
            )
            self.play(
                morph(prof, prof.fresh(tint=CYAN).move_to(prof)),
                LaggedStart(*(Create(m) for m in links), lag_ratio=0.25),
                *self.swap_title(Badge("Chaque mot compte", CYAN, 36)),
                run_time=0.8,
            )
            self.play(
                LaggedStart(*(pulse(w, 1.12) for w in self.words), lag_ratio=0.2),
                pulse(VGroup(*self.rows[1]), 1.05),
                run_time=0.8,
            )

    # ========================= Généralisation et image finale =========================

    def beat_11_vrai_llm(self) -> None:
        self._resume(PROF, HIGH, ("Le", "prof", "boit", "du"))
        rng = np.random.default_rng(5)
        base, count = -3.1, 56

        def heights() -> np.ndarray:
            h = 0.08 + 0.42 * rng.exponential(1.0, count)
            h[rng.integers(8, count - 8)] = 2.9  # à chaque étape, un mot domine
            return np.clip(h, 0.08, 2.9)

        def trunk(k: int, h: float) -> RoundedRectangle:
            x = -3.35 + 5.95 * k / (count - 1)
            color = shade(AMBER, 0.6 * (1 - h / 2.9))
            return block((x, base + h / 2, 0), color, 0.07, h)

        def tally(value: str) -> VMobject:
            return label(value, AMBER, 48, "BOLD").move_to((SAFE_X, 2.5, 0))

        with self.say(VOIX[11]):
            count_label = tally("3 mots")
            keep = (*self.words, self.slot, self.guess or self.slot, *self._blocks(), *self.tags, *self.nums)
            self.play(
                *self.exits(self.title, *keep),
                *self.swap_title(Badge("Et en vrai ?", CYAN, 36)),
                FadeIn(count_label, rate_func=LATE),
                run_time=0.6,
            )
            self.play(
                LaggedStart(
                    *(pulse(VGroup(t, *row), 1.06) for t, row in zip(self.tags, self.rows, strict=True)), lag_ratio=0.3
                ),
                run_time=0.8,
            )
            self.until("Un vrai", lead=0.1)
            forest = VGroup(*(trunk(k, h) for k, h in enumerate(heights())))
            note = label("et morceaux de mots", MUTED, 34, "BOLD").move_to((SAFE_X, 1.85, 0))
            small = VGroup(*self._blocks(), *self.tags, *self.nums)
            self.sfx("whoosh_soft")
            self.play(
                *self._lift(),
                small.animate(rate_func=EARLY).scale(0.15).move_to((SAFE_X, base, 0)).set_opacity(0),
                LaggedStart(*(GrowFromEdge(t, DOWN) for t in forest), lag_ratio=0.02, rate_func=LATE),
                *self.swap_title(Badge("Un vrai LLM", AMBER, 36)),
                run_time=0.9,
            )
            self.remove(small, *small)
            for k, value in enumerate(("100 mots", "10 000 mots", "50 000 mots…")):
                new = tally(value)
                self.sfx("tick", gain=-15)
                self.play(
                    FadeOut(count_label, shift=0.25 * UP, rate_func=EARLY),
                    FadeIn(new, shift=0.25 * UP, rate_func=LATE),
                    *([FadeIn(note, rate_func=LATE)] if k == 1 else []),
                    LaggedStart(
                        *(t.animate(rate_func=there_and_back).stretch(1.12, 1, about_edge=DOWN) for t in forest),
                        lag_ratio=0.01,
                    ),
                    run_time=self.rt_to("à chaque étape", 1 / (3 - k), high=0.8),
                )
                count_label = new
            self.until("à chaque étape", lead=0.1)
            for _ in range(2):
                self.sfx("tick", gain=-15)
                self.play(
                    *(Transform(t, trunk(k, h)) for k, (t, h) in enumerate(zip(forest, heights(), strict=True))),
                    pulse(self.slot, 1.15),
                    run_time=0.6,
                )

            # Trois textes, toujours mot après mot.
            texts = (
                ("Recette", "Fais chauffer le lait"),
                ("Traduction", "The cat drinks milk"),
                ("Poème", "Ô chat, roi du salon"),
            )
            cards = [self._sheet(name, text, 0.95 - 1.55 * k) for k, (name, text) in enumerate(texts)]
            loop = chain("deviner", "ajouter", "recommencer", size=27, buff=0.12)
            cues = ("Recette", "traduction", "poème")
            for k, cue in enumerate(cues):
                self.until(cue, lead=0.25 if k == 0 else 0.1)
                self.sfx("pop", gain=-15)
                extra = (
                    [
                        *self.exits(self.title, *forest),
                        *(FadeOut(t, rate_func=SMOOTH) for t in forest),
                        *self.swap_title(Badge("Toujours mot par mot", CYAN, 36)),
                        FadeIn(loop, rate_func=LATE),
                    ]
                    if k == 0
                    else []
                )
                box, name, words = cards[k]
                self.play(
                    *extra,
                    FadeIn(box, name, shift=0.3 * UP, rate_func=LATE if k == 0 else EASE_OUT),
                    LaggedStart(*(FadeIn(w, shift=0.2 * DOWN) for w in words[:-1]), lag_ratio=0.6, rate_func=LATE),
                    run_time=self.rt_to((*cues, "tout s'écrit")[k + 1], 0.9, low=0.5, high=0.9),
                )
            self.until("comme ça", lead=0.3)
            self.sfx("tick")
            self.play(*(FadeIn(c[2][-1], shift=0.5 * DOWN) for c in cards), run_time=0.4)
            self.play(LaggedStart(*(pulse(c, 1.03) for c in cards), lag_ratio=0.25), run_time=0.8)
        self.carried = cards[0][2][-1]

    def _sheet(self, name: str, text: str, y: float) -> VGroup:
        """Une fiche : son nom, puis son texte découpé en mots."""
        box = RoundedRectangle(
            width=6.0, height=1.35, corner_radius=0.25, fill_color=SURFACE, fill_opacity=1, stroke_color=BORDER
        ).set_stroke(width=3)
        box.move_to((SAFE_X, y, 0))
        title = label(name, MUTED, 27, "BOLD").align_to(box, LEFT).shift(0.3 * RIGHT).set_y(y + 0.33)
        line = label(text, CYAN, 33, "BOLD").align_to(title, LEFT).set_y(y - 0.25)
        words, start = VGroup(), 0
        for word in text.split():
            words.add(line[start : start + len(word)])
            start += len(word)
        words[-1].set_color(AMBER)
        return VGroup(box, title, words)

    def beat_12_pas_vrai(self) -> None:
        self._phrase(*PHRASE)
        verdict = VGroup(
            label("probable", AMBER, 44, "BOLD"), label("≠", CORAL, 54, "BOLD"), label("vrai", EMERALD, 44, "BOLD")
        )
        verdict.arrange(RIGHT, buff=0.3).move_to(EQUATION_POS)
        verdict[2].shift((verdict[0][2].get_bottom()[1] - verdict[2].get_bottom()[1]) * UP)  # même ligne d'écriture
        self._new_rows(CHAT, HIGH)
        self.nums = self._numbers(CHAT)
        bars = [VGroup(t, *row, n) for t, row, n in zip(self.tags, self.rows, self.nums, strict=True)]
        with self.say(VOIX[12]):
            self.guess = Word("lait", AMBER).move_to(self.slot[0])
            self.play(
                *self.exits(self.title, self.carried),
                ReplacementTransform(self.carried, self.guess[1]),
                FadeIn(self.guess[0], rate_func=LATE),
                *self.swap_title(Badge("Attention", CORAL, 38)),
                *(FadeIn(m, rate_func=LATE) for m in (*self.words, self.slot[0], *bars)),
                run_time=0.6,
            )
            self.remove(*self.guess)
            self.add(self.slot, self.guess)
            self.until("probable", lead=0.15)
            self.sfx("pop")
            self.play(FadeIn(verdict[0], scale=0.6), pulse(VGroup(*self.rows[0]), 1.06), run_time=0.4)
            self.until("ne veut pas", lead=0.0)
            self.sfx("thud", gain=-14)
            self.play(FadeIn(verdict[1], scale=2), FadeIn(verdict[2], shift=0.2 * LEFT, rate_func=LATE), run_time=0.5)
            self.keep_alive("Un chat qui", verdict, scale=1.08)
            self.until("Un chat qui", lead=0.1)
            self.keep_alive("on lit", *self.words, self.guess, scale=1.1)
            self.until("on lit", lead=0.2)
            copies = [
                VGroup(*(m.copy() for m in (*self.words, self.guess))).shift(0.92 * k * DOWN) for k in range(1, 5)
            ]
            for k in range(4):
                self.sfx("pop", time_offset=0.2 * k, gain=-17)
            self.play(
                *(FadeOut(b, rate_func=EARLY) for b in bars),
                LaggedStart(*(FadeIn(c, shift=0.5 * DOWN) for c in copies), lag_ratio=0.3),
                run_time=0.9,
            )
            self.keep_alive("Pourtant", *copies, scale=1.03)

            self.until("Pourtant", lead=0.15)
            self.play(
                *(FadeOut(c, shift=0.4 * DOWN, rate_func=EARLY) for c in copies),
                *(FadeIn(b, shift=0.4 * RIGHT, rate_func=LATE) for b in bars),
                run_time=0.7,
            )
            row = VGroup(*self.rows[0])
            self.keep_alive("le digèrent", row, self.nums[0], scale=1.05)
            self.until("le digèrent", lead=0.1)
            self.sfx("thud")
            self.play(
                VGroup(row, self.tags[0], self.nums[0]).animate.set_color(CORAL),
                morph(self.guess, self.guess.fresh(tint=CORAL).move_to(self.guess)),
                run_time=0.4,
            )
            self.play(
                self.guess.animate(rate_func=rate_functions.wiggle).shift(0.12 * RIGHT),
                pulse(verdict[1], 1.35),
                run_time=0.7,
            )
            self.keep_alive("Un LLM{elle-elle-emme}", verdict, scale=1.05)
            self.until("Un LLM{elle-elle-emme}", lead=0.1)
            self.play(*self.swap_title(Badge("Un LLM peut se tromper", CORAL, 36)), pulse(row, 1.05), run_time=0.5)
            self.keep_alive("tromper", self.guess, row, scale=1.08)
            self.play(pulse(verdict, 1.08), pulse(self.guess, 1.15), run_time=0.8)

    def beat_13_image_finale(self) -> None:
        mobs = [*self.words, self.slot]
        with self.say(VOIX[13]):
            places = lay([mobs[:3], mobs[3:]], BIG, HOOK_Y)
            self.sfx("swish", gain=-15)
            self.play(
                *self.exits(self.title, *mobs, self.guess),
                *self._lift(),
                *self.swap_title(self._invite()),
                *(morph(m, places[id(m)]) for m in mobs),
                run_time=0.7,
            )
            self.until("le chat boit", lead=0.0)
            self.play(
                LaggedStart(*(pulse(w, 1.08) for w in self.words), lag_ratio=0.45), run_time=self.rt_to("quoi", 0.95)
            )
            self.until("quoi", lead=0.05)
            self.play(pulse(self.slot, 1.15), run_time=0.6)
            self.until("Du lait", lead=0.25)
            self.sfx("clack", time_offset=0.35)
            self.play(self._drop("lait"), run_time=0.4)
            self.until("probable", lead=0.1)
            likely, true = Badge("probable", AMBER, 40), Badge("vrai ?", EMERALD, 40)
            VGroup(likely, true).arrange(RIGHT, buff=0.35).move_to((SAFE_X, -1.6, 0))
            where = likely.get_center()
            likely.set_x(SAFE_X)
            self.play(pulse(self.guess, 1.08), FadeIn(likely, shift=0.3 * UP), run_time=0.5)
            self.until("Vrai", lead=0.1)
            self.play(
                self.guess.animate(rate_func=rate_functions.wiggle).rotate(0.12),
                likely.animate.move_to(where),
                FadeIn(true, shift=0.3 * UP, rate_func=LATE),
                run_time=0.6,
            )
            self.until("À toi", lead=0.1)
            self.sfx("swish")
            self.play(*self._lift(rate_func=SMOOTH), FadeOut(likely, true, shift=0.3 * DOWN), run_time=0.5)
            self.sfx("chime_warm", gain=-12)
            self.play(LaggedStart(*(hop(m, 0.2) for m in mobs), lag_ratio=0.15), run_time=1.0)
