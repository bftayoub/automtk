"""Synthétise les SFX de base de la chaîne dans assets/sfx/ (WAV mono 44,1 kHz, 16 bits).

python scripts/generate_sfx.py            # crée seulement les fichiers absents
python scripts/generate_sfx.py --force    # régénère tout (écrase les sons remplacés à la main)
"""

import argparse
from collections.abc import Callable
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt

SR = 44_100  # même fréquence que la voix ElevenLabs : aucun rééchantillonnage au mixage
SIREN_PASS = 1.1  # secondes avant que l'ambulance passe devant l'auditeur
OUT_DIR = Path(__file__).resolve().parents[1] / "assets" / "sfx"
RNG = np.random.default_rng(0)  # reconstruit par son dans main() : sorties reproductibles


def timeline(duration: float) -> np.ndarray:
    return np.arange(int(duration * SR)) / SR


def bandpass(x: np.ndarray, low: float, high: float) -> np.ndarray:
    return sosfiltfilt(butter(2, [low, high], btype="band", fs=SR, output="sos"), x)


def lowpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    return sosfiltfilt(butter(2, cutoff, btype="low", fs=SR, output="sos"), x)


def chirp(t: np.ndarray, start: float, end: float, tau: float) -> np.ndarray:
    """Sinus qui glisse de `start` vers `end` Hz avec la constante de temps `tau`."""
    freq = end + (start - end) * np.exp(-t / tau)
    return np.sin(2 * np.pi * np.cumsum(freq) / SR)


def modes(t: np.ndarray, *partials: tuple[float, float, float]) -> np.ndarray:
    """Somme de résonances amorties (fréquence, amplitude, décroissance en secondes)."""
    return sum(amp * np.sin(2 * np.pi * freq * t) * np.exp(-t / decay) for freq, amp, decay in partials)


def swept_noise(t: np.ndarray, path: np.ndarray, width_octaves: float = 0.5) -> np.ndarray:
    """Bruit dont la bande passante suit la fréquence `path` (en Hz) au cours du temps."""
    noise = RNG.standard_normal(t.size)
    out = np.zeros_like(t)
    for center in np.geomspace(150, 9_000, 24):
        weight = np.exp(-0.5 * (np.log2(path / center) / width_octaves) ** 2)
        out += weight * bandpass(noise, center / 1.15, center * 1.15) / np.sqrt(center)
    return out


def whoosh_soft() -> np.ndarray:
    t = timeline(0.65)
    u = t / t[-1]
    path = 280 * 2 ** (2.4 * np.sin(np.pi * u**0.85))
    return swept_noise(t, path) * np.sin(np.pi * u**0.8) ** 2


def swish() -> np.ndarray:
    t = timeline(0.28)
    u = t / t[-1]
    path = 1_400 * 2 ** (2.0 * u)
    return swept_noise(t, path, 0.4) * np.sin(np.pi * u**0.6) ** 2


def pop() -> np.ndarray:
    t = timeline(0.14)
    return chirp(t, 320, 880, 0.02) * np.exp(-t / 0.028)


def tick() -> np.ndarray:
    t = timeline(0.06)
    return modes(t, (2_300, 1.0, 0.007), (4_100, 0.35, 0.004))


def clack() -> np.ndarray:
    t = timeline(0.16)
    hit = bandpass(RNG.standard_normal(t.size), 1_200, 5_000) * np.exp(-t / 0.004)
    return modes(t, (820, 1.0, 0.022), (1_610, 0.6, 0.014), (2_740, 0.3, 0.008)) + 0.5 * hit


def thud() -> np.ndarray:
    t = timeline(0.4)
    # Les 210 Hz et 340 Hz portent l'impact sur un haut-parleur de téléphone.
    body = chirp(t, 150, 52, 0.05) * np.exp(-t / 0.10)
    knock = modes(t, (210, 0.55, 0.045), (340, 0.3, 0.025))
    dust = lowpass(RNG.standard_normal(t.size), 900) * np.exp(-t / 0.015)
    return body + knock + 0.4 * dust


def lock_click() -> np.ndarray:
    t = timeline(0.22)
    latch = modes(t, (2_150, 0.6, 0.006), (3_480, 0.4, 0.004), (5_200, 0.2, 0.003))
    bolt = modes(t, (430, 0.9, 0.020), (1_270, 0.7, 0.012), (2_900, 0.4, 0.007))
    delay = int(0.075 * SR)
    return 0.7 * latch + np.concatenate([np.zeros(delay), bolt[:-delay]])


def chime_warm() -> np.ndarray:
    t = timeline(1.7)
    out = np.zeros_like(t)
    for i, freq in enumerate((523.25, 659.25, 783.99)):  # do, mi, sol
        start = int(i * 0.07 * SR)
        s = t[: t.size - start]
        attack = 1 - np.exp(-s / 0.006)
        note = modes(s, (freq, 1.0, 0.45), (2 * freq, 0.28, 0.25), (3 * freq, 0.08, 0.12))
        out[start:] += attack * note
    return lowpass(out, 5_000)


def sirene_doppler() -> np.ndarray:
    """Sirène à deux tons qui passe à 10 % de la vitesse du son, entendue du trottoir.

    Le décalage n'est pas imité : chaque instant du son met le temps du trajet pour arriver.
    Le passage devant l'auditeur est à `SIREN_PASS` secondes.
    """
    sound, speed, closest = 340.0, 34.0, 4.0  # m/s, m/s, m
    sent = np.linspace(-SIREN_PASS - 0.2, 2.6, int(4 * SR))
    received = sent + np.hypot(speed * sent, closest) / sound
    tone = np.where((sent / 0.36).astype(int) % 2 == (sent < 0), 435.0, 580.0)  # deux tons français
    phase = 2 * np.pi * np.cumsum(tone) * (sent[1] - sent[0])
    t = timeline(SIREN_PASS + 2.3)
    heard = np.interp(t - SIREN_PASS + closest / sound, received, phase)
    horn = sum(np.sin(k * heard) / k**0.9 for k in range(1, 8))
    near = np.hypot(speed * (t - SIREN_PASS), closest) / closest
    fade = np.minimum(1, (t[-1] - t) / 0.8)
    return bandpass(horn, 300, 3_800) * near**-0.45 * fade


# Nom du son -> (synthèse, niveau de crête en dBFS)
SOUNDS: dict[str, tuple[Callable[[], np.ndarray], float]] = {
    "whoosh_soft": (whoosh_soft, -3),
    "pop": (pop, -3),
    "tick": (tick, -5),
    "clack": (clack, -3),
    "swish": (swish, -4),
    "thud": (thud, -1),
    "lock_click": (lock_click, -3),
    "chime_warm": (chime_warm, -4),
    "sirene_doppler": (sirene_doppler, -4),
}


def master(x: np.ndarray, peak_db: float) -> np.ndarray:
    """Retire l'offset, adoucit les bords contre les clics, puis cale la crête."""
    x = x - x.mean()
    fade_in, fade_out = int(0.001 * SR), int(0.012 * SR)
    x[:fade_in] *= np.linspace(0, 1, fade_in)
    x[-fade_out:] *= np.linspace(1, 0, fade_out)
    x *= 10 ** (peak_db / 20) / np.abs(x).max()
    return (x * 32_767).astype(np.int16)


def main() -> None:
    global RNG
    parser = argparse.ArgumentParser(description="Synthétise les SFX de base.")
    parser.add_argument("--force", action="store_true", help="régénère aussi les fichiers existants")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, (synth, peak_db) in SOUNDS.items():
        path = OUT_DIR / f"{name}.wav"
        if path.exists() and not args.force:
            print(f"  gardé  {path.name}")
            continue
        RNG = np.random.default_rng(0)
        data = master(synth(), peak_db)
        wavfile.write(path, SR, data)
        print(f"  écrit  {path.name}  ({data.size / SR:.2f} s)")


if __name__ == "__main__":
    main()
