"""Vérifie la prononciation de la voix payée, sans aucun appel à ElevenLabs.

    pip install -r requirements-prononciation.txt           # une fois par machine
    python scripts/prononciation.py episodes/ep03_nom            # sons entendus et défauts mesurés
    python scripts/prononciation.py episodes/ep03_nom --extrait  # et un MP3 des mots à faire écouter
    python scripts/prononciation.py episodes/ep03_nom --avis 11 15  # second avis sur ces beats (tous sans numéro)

Un modèle gratuit transcrit les sons (alphabet phonétique). Il ne juge ni l'intonation ni le naturel :
l'oreille de l'utilisateur garde le dernier mot.
"""

import argparse
import logging
import re
import sys
from itertools import pairwise
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

from controle import _spoken_lines
from pydub import AudioSegment

from core.short_scene import _build_elevenlabs_service, _spoken
from core.sync import SpeechClock

MODEL = "Cnam-LMSSC/wav2vec2-french-phonemizer"
# Second avis : un modèle qui écrit des mots. Il tranche les doutes du premier (« te » entendu « de »).
WRITER = "openai/whisper-large-v3-turbo"  # 1,6 Go. La version « small » invente des fautes : ne pas la prendre.
RATE = 16000
SILENCE_DB = -40  # sous le maximum du passage
MAX_GAP = 15  # ms de silence tolérées entre deux lettres d'un sigle
MIN_CH = 120  # ms : un « ch » dure plus longtemps, un « tch » est bref et part d'un coup
LETTERS = dict(
    zip(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        [
            "a",
            "be",
            "se",
            "de",
            "ø",
            "ɛf",
            "ʒe",
            "aʃ",
            "i",
            "ʒi",
            "ka",
            "ɛl",
            "ɛm",
            "ɛn",
            "o",
            "pe",
            "ky",
            "ɛʁ",
            "ɛs",
            "te",
            "y",
            "ve",
            "dubləve",
            "iks",
            "iɡʁɛk",
            "zɛd",
        ],
        strict=True,
    )
)
NASAL = "\u0303"  # le tilde de « on », « an », « in »
STOPS = "pbtdkɡ"  # une consonne occlusive commence par un bref silence, qui est normal
# Mots à faire écouter : prononciation imposée, sigle, « tous », « plus », nom propre au milieu d'une phrase.
RISKY = re.compile(r"[\w'’-]+\{[^{}]+\}|\b[A-Z]{2,}\b|\b(?:tous|plus)\b|(?<=[a-zà-ÿ,] )[A-ZÀ-Ý][a-zà-ÿ]+")


class Ear:
    """Transcrit un audio en sons datés : [(instant, son), ...]."""

    def __init__(self) -> None:
        try:
            import torch
            from transformers import AutoTokenizer, Wav2Vec2ForCTC
        except ImportError:
            sys.exit("Outil absent : pip install -r requirements-prononciation.txt")
        for name in ("httpx", "huggingface_hub", "transformers"):
            logging.getLogger(name).setLevel(logging.ERROR)
        self.torch = torch
        torch.set_num_threads(2)  # sinon deux lancements en même temps se bloquent l'un l'autre
        # Le modèle (380 Mo) n'est téléchargé qu'une fois : ensuite, aucune requête, donc aucun blocage du site.
        for offline in (True, False):
            try:
                self.model = Wav2Vec2ForCTC.from_pretrained(MODEL, local_files_only=offline).eval()
                vocabulary = AutoTokenizer.from_pretrained(MODEL, local_files_only=offline).get_vocab()
                break
            except OSError:
                if not offline:
                    raise
        self.sounds = {i: t for t, i in vocabulary.items()}

    def __call__(self, samples: np.ndarray) -> list[tuple[float, str]]:
        normal = (samples - samples.mean()) / (samples.std() + 1e-7)
        with self.torch.no_grad():
            ids = self.model(self.torch.tensor(normal[None], dtype=self.torch.float32)).logits[0].argmax(-1).tolist()
        heard, previous = [], None
        for k, i in enumerate(ids):
            sound = self.sounds.get(i, "")
            if i != previous and i != self.model.config.pad_token_id:
                if sound == NASAL and heard:
                    heard[-1] = heard[-1][0], heard[-1][1] + NASAL
                elif sound not in ("|", NASAL, "[UNK]"):
                    heard.append((k * 0.02, sound))
            previous = i
        return heard


def second_opinion(voices: dict[int, tuple[str, np.ndarray]]) -> None:
    """Affiche, sous le texte prévu, ce qu'un second modèle gratuit a compris."""
    from transformers import WhisperForConditionalGeneration, WhisperProcessor

    for offline in (True, False):
        try:
            processor = WhisperProcessor.from_pretrained(WRITER, local_files_only=offline)
            model = WhisperForConditionalGeneration.from_pretrained(WRITER, local_files_only=offline).eval()
            break
        except OSError:
            if not offline:
                raise
    print("\nSecond avis (les nombres en chiffres sont normaux) :")
    for number, (text, samples) in voices.items():
        sound = processor(samples, sampling_rate=RATE, return_tensors="pt").input_features.to(model.dtype)
        words = model.generate(sound, language="fr", task="transcribe", max_new_tokens=200)
        print(f"beat {number:2d} prévu   : {text}")
        print(f"        entendu : {processor.batch_decode(words, skip_special_tokens=True)[0].strip()}")


def loudness(samples: np.ndarray) -> np.ndarray:
    """Volume par tranche de 5 ms, en dB sous le maximum."""
    step = RATE // 200
    blocks = samples[: len(samples) // step * step].reshape(-1, step)
    level = 20 * np.log10(np.sqrt((blocks**2).mean(1)) + 1e-6)
    return level - level.max()


def simple(sounds: str) -> str:
    """Sons sans les nuances que le modèle confond : é et è, a et â, voyelle nasale ou non."""
    return sounds.replace("ɛ", "e").replace("ɑ", "a").replace(NASAL, "")


def best_match(heard: list[tuple[float, str]], expected: str, around: float) -> tuple[int, int] | None:
    """Suite de sons la plus proche de `expected` autour de cet instant (écart d'un son sur trois au plus)."""
    goal, best = simple(expected), None
    for i, (t, _) in enumerate(heard):
        for size in range(max(len(goal) - 1, 1), len(goal) + 2):
            if abs(t - around) > 0.7 or i + size > len(heard):
                continue
            found = simple("".join(s for _, s in heard[i : i + size]))
            row = list(range(len(goal) + 1))
            for a, x in enumerate(found, 1):
                last, row[0] = row[0], a
                for b, y in enumerate(goal, 1):
                    last, row[b] = row[b], min(row[b] + 1, row[b - 1] + 1, last + (x != y))
            if best is None or (row[-1], abs(t - around)) < best[0]:
                best = (row[-1], abs(t - around)), (i, i + size - 1)
    return best[1] if best and best[0][0] <= max(len(goal) // 3, 1) else None


def check_acronym(word: str, heard: list, level: np.ndarray, around: float) -> tuple[str, list[str]]:
    """Un sigle se dit d'un seul souffle : les bons sons, et aucun silence entre les lettres."""
    expected = "".join(LETTERS[c] for c in word)
    if (match := best_match(heard, expected, around)) is None:
        return "?", [f"« {word} » introuvable : attendu {expected}, à écouter"]
    part = heard[match[0] : match[1] + 1]
    sounds, problems = "".join(s for _, s in part), []
    if simple(sounds) != simple(expected):
        problems.append(f"« {word} » entendu {sounds} au lieu de {expected}")
    gap = 0
    for (a, _), (b, sound) in pairwise(part):
        if sound not in STOPS:
            gap += 5 * int((level[int(a * 200) : int(b * 200)] < SILENCE_DB).sum())
    if gap > MAX_GAP:
        problems.append(f"« {word} » haché : {gap} ms de silence entre les lettres")
    return sounds, problems


def check_ch(word: str, heard: list, samples: np.ndarray, around: float) -> list[str]:
    """Un « t » devant « ch » : le bruit du « ch » est trop court."""
    from scipy.signal import butter, sosfiltfilt

    times = [t for t, s in heard if s == "ʃ" and abs(t - around) < 1.0]
    if not times:
        return [f"« {word} » : « ch » introuvable, à écouter"]
    at = min(times, key=lambda t: abs(t - around))
    noise = loudness(sosfiltfilt(butter(4, 2500, "high", fs=RATE, output="sos"), samples))
    start, stop = max(int((at - 0.35) * 200), 0), int((at + 0.06) * 200)
    window = noise[start:stop]
    window = window - np.percentile(window, 95)
    peak = len(window) // 3 + int(window[len(window) // 3 :].argmax())
    first = last = peak
    while first > 0 and window[first - 1] > -22:
        first -= 1
    while last < len(window) - 1 and window[last + 1] > -10:
        last += 1
    length = 5 * (last - first)
    return [f"« {word} » : « t » devant « ch » (bruit de {length} ms, trop bref)"] if length < MIN_CH else []


def video_starts(texts: list[str]) -> list[float | None]:
    """Début de chaque texte dans la dernière vidéo rendue avec la vraie voix, d'après ses sous-titres."""
    files = [*ROOT.glob("media/controle_vraie_voix/videos/scene/*/*.srt"), *ROOT.glob("media/export/*.srt")]
    if not files:
        return [None] * len(texts)
    cues = []
    for block in max(files, key=lambda f: f.stat().st_mtime).read_text().strip().split("\n\n"):
        _, times, *words = block.split("\n")
        h, m, s = times.split(" --> ")[0].replace(",", ".").split(":")
        cues.append((int(h) * 3600 + int(m) * 60 + float(s), " ".join(words)))
    return [next((t for t, words in cues if text.startswith(words[:25])), None) for text in texts]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("episode", type=Path)
    parser.add_argument("--extrait", action="store_true", help="MP3 des mots à faire écouter, dans media/export/")
    parser.add_argument("--avis", type=int, nargs="*", metavar="BEAT", help="second avis, sur ces beats ou sur tous")
    parser.add_argument("--original", action="store_true", help="ignore les retouches `_montage.wav`")
    args = parser.parse_args()

    service, ear = _build_elevenlabs_service(), Ear()
    beats = _spoken_lines((args.episode / "script.md").read_text())
    starts = video_starts([re.sub(r"\{[^{}]*\}", "", b) for b in beats])
    problems, missing, clips, voices = [], [], AudioSegment.empty(), {}
    for number, (beat, start) in enumerate(zip(beats, starts, strict=True), 1):
        spoken = " ".join(_spoken(beat).split())
        path = service._audio_path(service._input_data(spoken))
        if not path.is_file():
            missing.append(number)
            continue
        edited = path.with_name(f"{path.stem}_montage.wav")
        path = edited if edited.is_file() and not args.original else path
        audio = AudioSegment.from_file(path)
        mono = audio.set_channels(1).set_frame_rate(RATE)
        samples = np.array(mono.get_array_of_samples(), dtype=float) / 32768
        voices[number] = re.sub(r"\{[^{}]*\}", "", beat), samples
        heard, level, clock = ear(samples), loudness(samples), SpeechClock(spoken, path)
        print(f"beat {number:2d} : {''.join(s for _, s in heard)}")
        rolled, french = (sum(s in r for _, s in heard) for r in (("ɾ", "r"), ("ʁ",)))
        if rolled > french:
            print(f"      <- accent étranger : {rolled} « r » roulés pour {french} français")
            problems.append(f"beat {number} : accent étranger, {rolled} « r » roulés pour {french} français")
        cursor = 0
        for match in RISKY.finditer(beat):
            word, _, imposed = match.group().rstrip("}").partition("{")
            said = _spoken(match.group())
            cursor = spoken.index(said, cursor)
            begin, end = clock.time_at(cursor), clock.time_at(cursor + len(said))
            cursor += len(said)
            around = "".join(s for t, s in heard if begin - 0.25 <= t <= end + 0.25)
            found = []
            if word.isupper() and len(word) > 1 and word not in ("IA",):
                around, found = check_acronym(word, heard, level, begin)
            if imposed.startswith(("ch", "tch")):
                found += check_ch(word, heard, samples, begin)
            clip_at = (
                f"vidéo {int(start + begin) // 60}:{int(start + begin) % 60:02d}" if start is not None else "    -     "
            )
            print(f"    {clip_at}  {word:12s} {around}{'   <- ' + ' ; '.join(found) if found else ''}")
            problems += [f"beat {number}, {clip_at} : {p}" for p in found]
            clips += audio[max(int(1000 * begin) - 900, 0) : int(1000 * end) + 900] + AudioSegment.silent(500)
    if len(missing) == len(beats):
        sys.exit("Rien n'a été vérifié : aucune voix payée en cache pour cet épisode.")
    if args.avis is not None:
        second_opinion({n: v for n, v in voices.items() if n in args.avis or not args.avis})
    if args.extrait and len(clips):
        target = ROOT / "media" / "export" / f"{args.episode.resolve().name}_mots_a_ecouter.mp3"
        target.parent.mkdir(parents=True, exist_ok=True)
        clips.export(target, format="mp3")
        print(f"\nÀ faire écouter : {target.relative_to(ROOT)} ({len(clips) / 1000:.0f} s)")
    if missing:
        print(f"\nNON VÉRIFIÉS, sans voix payée en cache : beats {', '.join(map(str, missing))}")
    print(
        "\nÀ CORRIGER :" if problems else "\nAucun défaut de prononciation mesuré. Lire quand même les sons ci-dessus."
    )
    print(*(f"  - {p}" for p in problems), sep="\n")
    sys.exit(bool(problems or missing))


if __name__ == "__main__":
    main()
