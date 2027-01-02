"""Retouche gratuite de la voix payée de l'épisode 10.

    python episodes/ep10_derivation/montage_voix.py

Beat 6 : la voix dit « une fonction effet » au lieu de « f ». La voyelle ajoutée après le « f » est coupée, dans la
prise payée elle-même. L'original ne change pas : le rendu prend le fichier `_montage.wav` posé à côté.
"""

import sys
from pathlib import Path

from pydub import AudioSegment

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

from controle import _spoken_lines

from core.short_scene import _build_elevenlabs_service, _spoken

BEAT = 6
CUT, RESUME = 1505, 1660  # ms : fin du « f », puis le silence qui suit la voyelle en trop


def main() -> None:
    beat = _spoken_lines((Path(__file__).parent / "script.md").read_text())[BEAT - 1]
    service = _build_elevenlabs_service()
    source = service._audio_path(service._input_data(" ".join(_spoken(beat).split())))
    audio = AudioSegment.from_file(source)
    edited = audio[:CUT].fade_out(25) + audio[RESUME:].fade_in(5)
    target = source.with_name(f"{source.stem}_montage.wav")
    edited.export(target, format="wav")
    print(f"{target.relative_to(ROOT)} : {len(audio)} ms -> {len(edited)} ms")


if __name__ == "__main__":
    main()
