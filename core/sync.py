"""Estime à quel instant la voix prononce chaque mot, sans transcription ni appel d'API.

Principe : les silences de l'audio sont associés aux signes de ponctuation du texte.
Entre deux repères, la position avance proportionnellement au nombre de lettres.
"""

import re
from functools import lru_cache
from pathlib import Path

import numpy as np
from pydub import AudioSegment

STRONG_PAUSES = ".!?…:"
PAUSES = STRONG_PAUSES + ",;—"
FRAME = 0.01  # résolution de l'analyse, en secondes
MIN_SILENCE = 0.08

# Respirations : silence minimal, en secondes, après une question ou une longue phrase.
QUESTION_PAUSE = 0.8
LONG_SENTENCE_PAUSE = 0.65
END_PAUSE = 0.6  # à la fin de chaque texte : deux beats ne s'enchaînent jamais sans respirer
LONG_SENTENCE = 45  # nombre de caractères à partir duquel une phrase est longue


class SpeechClock:
    def __init__(self, text: str, audio_path: str | Path) -> None:
        self.text = text
        start, end, silences = _analyse(str(audio_path))
        # Poids cumulé avant chaque caractère : la ponctuation ne prend presque pas de temps.
        weights = [1.0 if c.isalnum() else 0.35 if c.isspace() else 0.01 for c in text]
        self._position = np.concatenate([[0.0], np.cumsum(weights)])

        marks = [i for i, c in enumerate(text[:-1]) if c in PAUSES and text[i + 1].isspace()]
        voiced = (end - start) - sum(b - a for a, b in silences)
        expected = [voiced * self._position[i] / self._position[-1] for i in marks]
        elapsed, removed = [], 0.0
        for a, b in silences:
            elapsed.append(a - start - removed)
            removed += b - a

        self.end = end
        self.pauses: dict[int, tuple[float, float]] = {}  # signe de ponctuation -> silence qui le suit
        xs, ts = [0.0], [start]
        for mark, silence in _match(marks, expected, silences, elapsed, text):
            self.pauses[mark] = silences[silence]
            xs += [self._position[mark], self._position[mark + 1]]
            ts += list(silences[silence])
        self._xs, self._ts = xs + [self._position[-1]], ts + [end]

    def time_at(self, index: int) -> float:
        """Instant, en secondes depuis le début de l'audio, du caractère `index`."""
        return float(np.interp(self._position[index], self._xs, self._ts))


class WithPauses:
    """À combiner avec un service de voix : marque un arrêt après les questions et les longues phrases.

    Le silence est ajouté dans une copie de l'audio. L'original en cache n'est pas modifié, et
    changer la durée des pauses ne redemande jamais la voix à l'API.
    """

    def _wrap_generate_from_text(self, text: str, **kwargs: object) -> dict:
        data = super()._wrap_generate_from_text(text, **kwargs)
        source = Path(self.cache_dir) / data["final_audio"]
        # Une retouche gratuite de la voix (mot remplacé par une meilleure prise) passe avant l'original, qui reste intact.
        edited = source.with_name(f"{source.stem}_montage.wav")
        source = edited if edited.is_file() else source
        target = source.with_name(f"{source.stem}_pauses.wav")
        _extend_pauses(data["input_text"], source, target)
        data["final_audio"] = target.name
        return data


def _extend_pauses(text: str, source: Path, target: Path) -> None:
    audio = AudioSegment.from_file(source)
    clock = SpeechClock(text, source)
    result, position = AudioSegment.empty(), 0
    # Une phrase finit devant une majuscule ou à la fin du texte : « pour trois... et » continue.
    for sentence in re.finditer(r".+?[.!?…]+(?=\s+[A-ZÀ-Ý«]|\s*$)", text):
        wanted = _pause_after(sentence.group().strip())
        last = sentence.end() - 1
        if last >= len(text) - 1:
            begin, finish = clock.end, len(audio) / 1000
            wanted = max(wanted, END_PAUSE)
        elif last in clock.pauses:
            begin, finish = clock.pauses[last]
        else:
            continue  # aucune respiration à cet endroit : on ne coupe jamais dans la parole
        missing = round(1000 * (wanted - (finish - begin)))
        if missing > 0:
            cut = round(1000 * (begin + finish) / 2)
            result += audio[position:cut] + AudioSegment.silent(missing, frame_rate=audio.frame_rate)
            position = cut
    (result + audio[position:]).export(target, format="wav")


def _pause_after(sentence: str) -> float:
    if sentence.endswith("?"):
        return QUESTION_PAUSE
    return LONG_SENTENCE_PAUSE if len(sentence) >= LONG_SENTENCE else 0.0


def _match(marks, expected, silences, elapsed, text) -> list[tuple[int, int]]:
    """Associe dans l'ordre ponctuations et silences.

    On compare les durées parlées entre deux repères successifs, et non les positions
    absolues : une phrase lue plus vite que la moyenne ne décale pas les suivantes.
    """
    # Une ponctuation sans pause est rare après une phrase, fréquente après une virgule.
    skip_mark = np.cumsum([0] + [0.9 if text[i] in STRONG_PAUSES else 0.3 for i in marks])
    # Un silence sans ponctuation est d'autant plus suspect qu'il est long.
    skip_silence = np.cumsum([0] + [1.5 * (b - a) for a, b in silences])

    best = {(-1, -1): (0.0, None)}  # (ponctuation, silence) -> (coût, repère précédent)
    for i in range(len(marks)):
        for j in range(len(silences)):
            best[i, j] = min(
                (
                    cost
                    + abs((expected[i] - (expected[k] if k >= 0 else 0)) - (elapsed[j] - (elapsed[q] if q >= 0 else 0)))
                    + (skip_mark[i] - skip_mark[k + 1])
                    + (skip_silence[j] - skip_silence[q + 1]),
                    (k, q),
                )
                for (k, q), (cost, _) in best.items()
                if k < i and q < j and (k >= 0) == (q >= 0)
            )
    node = min(
        best,
        key=lambda n: best[n][0] + (skip_mark[-1] - skip_mark[n[0] + 1]) + (skip_silence[-1] - skip_silence[n[1] + 1]),
    )
    pairs = []
    while node != (-1, -1):
        pairs.append((marks[node[0]], node[1]))
        node = best[node][1]
    return pairs[::-1]


@lru_cache(maxsize=64)
def _analyse(audio_path: str) -> tuple[float, float, list[tuple[float, float]]]:
    """Début et fin de la parole, et silences intérieurs, en secondes."""
    audio = AudioSegment.from_file(audio_path).set_channels(1)
    samples = np.array(audio.get_array_of_samples(), dtype=float)
    size = int(audio.frame_rate * FRAME)
    frames = samples[: samples.size // size * size].reshape(-1, size)
    level = np.sqrt((frames**2).mean(axis=1))
    voiced = np.flatnonzero(level > np.percentile(level, 95) * 10 ** (-30 / 20))
    gaps = np.flatnonzero(np.diff(voiced) * FRAME >= MIN_SILENCE)
    silences = [((voiced[g] + 1) * FRAME, voiced[g + 1] * FRAME) for g in gaps]
    return voiced[0] * FRAME, (voiced[-1] + 1) * FRAME, silences
