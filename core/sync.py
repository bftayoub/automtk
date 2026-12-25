"""Estime à quel instant la voix prononce chaque mot, sans transcription ni appel d'API.

Principe : les silences de l'audio sont associés aux signes de ponctuation du texte.
Entre deux repères, la position avance proportionnellement au nombre de lettres.
"""

from functools import lru_cache
from pathlib import Path

import numpy as np
from pydub import AudioSegment

STRONG_PAUSES = ".!?…:"
PAUSES = STRONG_PAUSES + ",;—"
FRAME = 0.01  # résolution de l'analyse, en secondes
MIN_SILENCE = 0.08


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

        xs, ts = [0.0], [start]
        for mark, silence in _match(marks, expected, silences, elapsed, text):
            xs += [self._position[mark], self._position[mark + 1]]
            ts += list(silences[silence])
        self._xs, self._ts = xs + [self._position[-1]], ts + [end]

    def time_at(self, index: int) -> float:
        """Instant, en secondes depuis le début de l'audio, du caractère `index`."""
        return float(np.interp(self._position[index], self._xs, self._ts))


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
