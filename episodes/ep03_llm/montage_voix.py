"""Répare « LLM » dans la voix payée, sans aucun appel à ElevenLabs.

    python episodes/ep03_llm/montage_voix.py

Au beat 3, la voix dit « Le LLM » d'un seul souffle. Aux beats 7 et 11, elle détache les lettres : on y monte
la prise du beat 3, en coupant uniquement dans les silences. Les MP3 d'origine ne sont pas modifiés : le résultat
va dans `<nom>_montage.wav`, que `core/sync.py` utilise à la place.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from pydub import AudioSegment
from scene import VOIX

from core.short_scene import _build_elevenlabs_service, _spoken

HIATUS = 30  # ms de silence gardées devant « LLM » : assez pour articuler, trop peu pour hacher
JOIN = 4  # ms de fondu à chaque raccord


def quiet(audio: AudioSegment, start: int, end: int) -> tuple[int, int]:
    """Silence le plus creux entre `start` et `end` (ms) : ses bords, à 30 dB au-dessus du creux."""
    x = np.array(audio.set_channels(1).get_array_of_samples(), dtype=float)
    step = audio.frame_rate // 1000
    level = np.array(
        [20 * np.log10(np.sqrt((x[t * step : (t + 3) * step] ** 2).mean()) + 1) for t in range(start, end)]
    )
    low = int(level.argmin())
    limit = min(level[low] + 30, level.max() - 25)
    a = b = low
    while a > 0 and level[a - 1] < limit:
        a -= 1
    while b < len(level) - 1 and level[b + 1] < limit:
        b += 1
    return start + a, start + b


def join(*parts: AudioSegment) -> AudioSegment:
    result = parts[0]
    for part in parts[1:]:
        result = result.append(part, crossfade=JOIN)
    return result


def tighten(audio: AudioSegment, start: int, end: int, keep: int = HIATUS) -> AudioSegment:
    """Ramène à `keep` ms le silence situé entre `start` et `end`."""
    a, b = quiet(audio, start, end)
    if b - a <= keep:
        return audio
    return join(audio[: a + keep // 2 + JOIN], audio[b - keep // 2 :])


def main() -> None:
    service = _build_elevenlabs_service()

    def take(beat: int) -> tuple[Path, AudioSegment]:
        path = service._audio_path(service._input_data(_spoken(VOIX[beat])))
        return path, AudioSegment.from_file(path)

    def save(path: Path, audio: AudioSegment) -> None:
        audio.export(path.with_name(f"{path.stem}_montage.wav"), format="wav")
        print(f"{path.stem[:40]:40s} {len(AudioSegment.from_file(path)) / 1000:.2f} s -> {len(audio) / 1000:.2f} s")

    # Beat 3 : la bonne prise. Bornes en ms : avant « Le », entre « Le » et « LLM », après « LLM ».
    path, good = take(3)
    before, gap, after = quiet(good, 900, 1340), quiet(good, 1440, 1580), quiet(good, 1980, 2100)
    article = good[before[1] - 20 : after[0] + 12]
    article = tighten(article, gap[0] - before[1] - 30, gap[1] - before[1] + 60)
    letters = good[gap[1] - HIATUS // 2 : after[0] + 12]
    save(path, tighten(good, gap[0] - 40, gap[1] + 40))

    # Beat 7 : « Le LLM » entier est remplacé.
    path, audio = take(7)
    head, tail = quiet(audio, 1900, 2230), quiet(audio, 3130, 3280)
    save(path, join(audio[: head[1] - 20 + JOIN], article, audio[tail[1] - 12 :]))

    # Beat 11 : seul « LLM » est remplacé, entre « vrai » et « en ».
    path, audio = take(11)
    head, tail = quiet(audio, 2200, 2360), quiet(audio, 3020, 3190)
    save(path, join(audio[: head[0] + HIATUS // 2 + JOIN], letters, audio[tail[1] - 12 :]))

    # Beat 2 : le sigle est bon, seul l'arrêt devant lui est raccourci.
    path, audio = take(2)
    save(path, tighten(audio, 3300, 3440))


if __name__ == "__main__":
    main()
