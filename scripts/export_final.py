"""Prépare les fichiers à publier après le rendu final : volume sonore, sous-titres, archive de la voix.

    python scripts/export_final.py episodes/ep02_nom

Écrit dans media/export/. L'image n'est pas réencodée.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET_LUFS = -14.0  # niveau courant sur TikTok
FADE = 0.3  # secondes


def loudness(path: Path) -> float:
    command = ["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"]
    report = subprocess.run(command, capture_output=True, text=True, check=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", report)[-1])


def picture_length(path: Path) -> float:
    command = ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0"]
    return float(subprocess.run([*command, str(path)], capture_output=True, text=True, check=True).stdout)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    episode = Path(sys.argv[1]).resolve()
    scene = re.search(r"class (\w+)\(ShortScene\)", (episode / "scene.py").read_text()).group(1)
    source = ROOT / "media" / "videos" / "scene" / "1920p60" / f"{scene}.mp4"
    if not source.is_file():
        sys.exit(f"Rendu final introuvable : {source}")

    folder = ROOT / "media" / "export"
    folder.mkdir(parents=True, exist_ok=True)
    video = folder / f"{episode.name}_final.mp4"
    before = loudness(source)
    # Le dernier SFX peut durer plus que l'image : il s'éteint avec elle, pour que la vidéo boucle sans se figer.
    end = picture_length(source)
    sound = f"volume={TARGET_LUFS - before:.2f}dB,alimiter=limit=0.82:level=false:attack=3:release=60"
    sound += f",afade=t=out:st={end - FADE:.3f}:d={FADE},atrim=end={end:.3f}"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(source), "-c:v", "copy", "-af", sound]
        + ["-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(video)],
        check=True,
    )
    shutil.copy(source.with_suffix(".srt"), video.with_suffix(".srt"))
    voice = shutil.make_archive(str(folder / "voix_elevenlabs"), "zip", ROOT / "media" / "voiceovers", "elevenlabs")
    print(f"Vidéo       : {video.relative_to(ROOT)} ({before:.1f} -> {loudness(video):.1f} LUFS)")
    print(f"Sous-titres : {video.with_suffix('.srt').relative_to(ROOT)}")
    print(f"Voix payée  : {Path(voice).relative_to(ROOT)} (à remettre à l'utilisateur : absente de git)")


if __name__ == "__main__":
    main()
