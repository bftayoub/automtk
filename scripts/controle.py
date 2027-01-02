"""Contrôle un épisode avant de le montrer : texte, durée, alertes, moments figés, planches d'images.

    python scripts/controle.py episodes/ep02_nom --script       # le texte seul, avec sa durée mesurée
    python scripts/controle.py episodes/ep02_nom                # rendu dev gratuit, puis contrôle complet
    python scripts/controle.py episodes/ep02_nom --vraie-voix   # voix payée déjà en cache, après feu vert

Aucun mode n'appelle ElevenLabs. `--vraie-voix` échoue si une phrase manque dans le cache.
"""

import argparse
import hashlib
import logging
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MAX_DURATION = 120  # secondes
CHARS_PER_SECOND = 15.6  # débit réel de l'épisode 1, respirations et transitions comprises
MAX_BEAT, MAX_SENTENCE = 180, 105  # caractères
MAX_STILL = 1.5  # secondes sans mouvement notable
MAX_INTRO = 30  # secondes avant l'acte 3 : les maths ne se font pas attendre
FAST_VOICE = 1.2  # la vraie voix peut être plus rapide que prévu
# Mots dont la prononciation dépend du sens : la voix peut se tromper.
AMBIGUOUS = {
    "tous": "« touSS » si le mot est seul (tous{tousse} les faire tomber), « tou » devant un nom",
    "plus": "« pluSS » pour une addition ou une quantité, « plu » dans une négation",
    "fils": "« fiSS » (enfant) ou « fil »",
    "sens": "« sanSS »",
    "os": "« oSS » au singulier, « o » au pluriel",
}
AMBIGUOUS_WORD = re.compile(
    rf"\b({'|'.join(AMBIGUOUS)})\b(?!\{{)" r"(?! (?:un|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|cent|mille)\b)",
    re.IGNORECASE,
)
LETTERS = re.compile(r"\b(?!(?:IA|LLM)\b)(?:[A-Z]{2,3}|[D-Z])\b(?![{'’])")  # noms de points et de vecteurs : AB, M…
TEASER = re.compile(r"prochain(?:e)? (?:épisode|vidéo)|(?:épisode|vidéo) suivante?|abonne", re.IGNORECASE)
SUSPENSE = re.compile(r"myst[èé]r\w*|\bsecrets?\b", re.IGNORECASE)
# Prononciations imposées qui ont mal sonné avec la vraie voix.
MISREAD = {
    r"\{[^{}]*\bemme\b[^{}]*\}": "« emme » est lu « amme », comme dans « femme »",
    r"LLM\{[^{}]*-[^{}]*\}": "les tirets hachent le sigle, qui se dit d'un seul souffle",
    r"\{effe\}": "« effe » est lu « effet » : couper la voyelle en trop, ou changer l'écriture",
    r"\{tchat[^{}]*\}": "on entend un « t » : « ChatGPT » commence par « ch »",
}
OBJECTION = re.compile(r"[^.!?…]+\?\s+Non\b")  # « … ? Non ! »


def check_script(episode: Path, measure: bool = False) -> tuple[list[str], str]:
    """Contrôle la voix écrite dans script.md (les lignes citées `> ...`)."""
    text = (episode / "script.md").read_text()
    beats = _spoken_lines(text)
    readable = [re.sub(r"\{[^{}]*\}", "", b) for b in beats]
    lengths = measured_lengths(beats) if measure else None
    kind = "mesurée avec la voix gratuite" if lengths else "estimée"
    lengths = lengths or [len(b) / CHARS_PER_SECOND for b in readable]
    if kind != "estimée":
        for k, beat in enumerate(readable):
            start = round(sum(lengths[:k]))
            print(f"  {start // 60}:{start % 60:02d}  {lengths[k]:4.1f} s  {len(beat):3d} car  {beat[:70]}")
    seconds = sum(lengths)
    problems = []
    print(
        f"Voix : {len(beats)} textes, {sum(map(len, readable))} caractères, "
        f"durée {kind} {seconds:.0f} s (maximum {MAX_DURATION} s)"
    )
    if seconds > MAX_DURATION:
        excess = (seconds - MAX_DURATION) * CHARS_PER_SECOND
        problems.append(f"TROP LONG : couper environ {excess:.0f} caractères")
    before, *maths = re.split(r"^## ACTE 3\b", text, flags=re.MULTILINE)
    if maths:
        intro = sum(lengths[: len(_spoken_lines(before))])
        print(f"Début des maths (acte 3) : {intro:.0f} s (maximum {MAX_INTRO} s)")
        if intro > MAX_INTRO:
            problems.append(f"MATHS TROP TARD : l'acte 3 commence à {intro:.0f} s pour {MAX_INTRO} s maximum")
    else:
        problems.append("ACTE 3 INTROUVABLE : titre « ## ACTE 3 » attendu dans script.md")
    for beat in readable:
        if len(beat) > MAX_BEAT:
            problems.append(f"BEAT TROP DENSE ({len(beat)} caractères) : « {beat[:60]}… »")
        for sentence in re.findall(r"[^.!?…:]+[.!?…:]+", beat):
            if len(sentence.strip()) > MAX_SENTENCE:
                problems.append(f"PHRASE TROP LONGUE ({len(sentence.strip())}) : « {sentence.strip()[:70]}… »")
        if TEASER.search(beat):
            problems.append(f"ANNONCE D'UN AUTRE ÉPISODE : « {beat[:60]}… » (la fin reste sur le cours du jour)")
        if match := SUSPENSE.search(beat):
            print(f"  ton à vérifier : « {match.group()} » dans « {beat[:60]}… » : pas de faux suspense")
        if match := OBJECTION.search(beat):
            print(
                f"  objection à vérifier : « {match.group().strip()} » : la plupart des gens le pensent-ils vraiment ?"
            )
    for beat in beats:
        for match in AMBIGUOUS_WORD.finditer(beat):
            around = beat[max(match.start() - 18, 0) : match.end() + 22]
            print(f"  prononciation à vérifier : « …{around}… » : {AMBIGUOUS[match.group().lower()]}")
        for pattern, reason in MISREAD.items():
            for match in re.finditer(pattern, beat):
                print(f"  prononciation risquée : « {match.group()} » : {reason}")
        if names := sorted(set(LETTERS.findall(beat))):
            print(f"  prononciation à vérifier : {', '.join(names)} : imposer la lecture lettre à lettre, AB{{a-bé}}")
    return problems, " ".join(readable)


def _spoken_lines(text: str) -> list[str]:
    return re.findall(r"^> (?!\*\*)(.+)$", text, re.MULTILINE)


def measured_lengths(beats: list[str]) -> list[float] | None:
    """Durée de chaque texte dit par la voix gratuite, respirations comprises. None sans connexion.

    Le nombre de caractères ne suffit pas : les questions et les phrases courtes ajoutent des pauses.
    """
    sys.path.insert(0, str(ROOT))
    from pydub import AudioSegment

    from core.short_scene import GTTS_SPEED, VOICE_CACHE_DIR, FreeVoice, _spoken

    logging.getLogger("manim").setLevel(logging.ERROR)

    def length(beat: str) -> float:
        text = _spoken(beat)
        # Un dossier par phrase : l'index du cache ne supporte pas les écritures simultanées.
        folder = VOICE_CACHE_DIR / "mesure" / hashlib.sha1(f"{GTTS_SPEED} {text}".encode()).hexdigest()[:16]
        folder.mkdir(parents=True, exist_ok=True)
        voice = FreeVoice(lang="fr", global_speed=GTTS_SPEED, cache_dir=folder)
        return AudioSegment.from_file(folder / voice._wrap_generate_from_text(text)["final_audio"]).duration_seconds

    try:
        with ThreadPoolExecutor(6) as pool:
            return list(pool.map(length, beats))
    except Exception as error:  # sans réseau, l'estimation suffit pour continuer
        print(f"  voix gratuite indisponible ({type(error).__name__}) : durée estimée seulement")
        return None


def render(episode: Path, scene: str, media_dir: Path, *options: str, **env: str) -> subprocess.Popen:
    command = ["manim", "-c", "config/manim_dev.cfg", "--progress_bar", "none", "--media_dir", str(media_dir)]
    return subprocess.Popen(
        [*command, *options, str(episode / "scene.py"), scene],
        cwd=ROOT,
        # COLUMNS : sans lui, les alertes sont coupées sur plusieurs lignes.
        # Clé vide : même un .env local ne peut pas déclencher d'appel payant.
        env={**os.environ, "AUDIO_MODE": "dev", "COLUMNS": "400", "ELEVEN_API_KEY": "", **env},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )


def warnings_in(log: str) -> list[str]:
    found = re.findall(r"(?:RETARD|HORS SAFE ZONE|CHEVAUCHEMENT|SFX absent).*", log)
    return [re.sub(r"\s+\w+\.py:\d+.*", "", line).strip() for line in found]


def still_moments(video: Path) -> tuple[int, list[tuple[float, float]]]:
    """Part du temps en mouvement et passages figés. Le fond animé, très sombre, est ignoré."""
    fps, width, height = 10, 135, 240
    command = ["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={fps},scale={width}:{height}"]
    raw = subprocess.run([*command, "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, height, width).astype(int)
    moving = (np.abs(np.diff(frames, axis=0)) > 16).sum((1, 2)) > 6
    edges = np.flatnonzero(np.diff(np.concatenate([[True], moving, [True]])))
    runs = [(a / fps, (b - a) / fps) for a, b in zip(edges[::2], edges[1::2], strict=True)]
    return round(100 * moving.mean()), [run for run in runs if run[1] >= MAX_STILL]


def contact_sheets(video: Path, folder: Path) -> list[Path]:
    """Toute la vidéo à 2 images par seconde, 30 secondes par planche."""
    folder.mkdir(exist_ok=True)
    for old in folder.glob("planche_*.png"):
        old.unlink()
    filters = "fps=2,scale=540:-1,crop=540:640:0:80,scale=200:-1,tile=10x6"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", filters, str(folder / "planche_%d.png")], check=True
    )
    return sorted(folder.glob("planche_*.png"))


def check_render(episode: Path, script: str, real_voice: bool) -> list[str]:
    scene = re.search(r"class (\w+)\(ShortScene\)", (episode / "scene.py").read_text()).group(1)
    folder = ROOT / "media" / ("controle_vraie_voix" if real_voice else "")
    with tempfile.TemporaryDirectory() as scratch:
        main = render(episode, scene, folder, **({"AUDIO_MODE": "prod"} if real_voice else {}))
        fast = (
            None
            if real_voice
            else render(
                episode, scene, Path(scratch), "-r", "270,480", "--fps", "15", GTTS_SPEED=f"{1.23 * FAST_VOICE:.3f}"
            )
        )
        log = main.communicate()[0]
        fast_log = fast.communicate()[0] if fast else ""
    if main.returncode:
        sys.exit(f"Le rendu a échoué :\n{log[-3000:]}")

    problems = warnings_in(log) + [f"VOIX RAPIDE : {line}" for line in warnings_in(fast_log)]
    if fast and fast.returncode:
        problems.append("VOIX RAPIDE : le rendu a échoué")
    video = folder / "videos" / "scene" / "960p30" / f"{scene}.mp4"
    probe = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)]
    duration = float(subprocess.run(probe, capture_output=True, text=True, check=True).stdout)
    motion, still = still_moments(video)
    print(f"Vidéo : {duration:.1f} s, en mouvement {motion} % du temps : {video.relative_to(ROOT)}")
    print(*re.findall(r"Passage en prod : .*?\)\.", log))
    if duration > MAX_DURATION:
        problems.append(f"TROP LONG : {duration:.1f} s pour {MAX_DURATION} s maximum")
    problems += [f"FIGÉ {length:.1f} s à t={start:.1f} s" for start, length in still]

    subtitles = re.sub(r"\d+\n\S+ --> \S+\n", "", video.with_suffix(".srt").read_text())
    if " ".join(subtitles.split()) != " ".join(script.split()):
        problems.append("VOIX DU CODE différente de script.md")
    for sheet in contact_sheets(video, episode / "debug_frames"):
        print(f"  à ouvrir et regarder : {sheet.relative_to(ROOT)}")
    return problems


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("episode", type=Path, help="dossier de l'épisode")
    parser.add_argument("--script", action="store_true", help="contrôle seulement le texte")
    parser.add_argument("--vraie-voix", action="store_true", help="utilise la voix ElevenLabs déjà en cache")
    args = parser.parse_args()
    episode = args.episode.resolve()

    problems, script = check_script(episode, measure=args.script)
    if not args.script:
        problems += check_render(episode, script, args.vraie_voix)
    print("\nÀ CORRIGER :" if problems else "\nAucun défaut détecté automatiquement.")
    print(*(f"  - {p}" for p in problems), sep="\n")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
