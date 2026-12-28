"""La voix du Dealer : un enregistrement ordinaire devient grave et resonant, sans perdre les mots.
usage : python voix_boss.py <enregistrement (wav, m4a, mp3...)> <dossier de sortie> [grave=6]
Plusieurs repliques dans le meme fichier : une seconde de silence les separe, chacune sort dans son propre fichier."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, sosfilt
RATE = 44100
def lit(chemin, filtres):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", chemin, "-af", filtres, "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, "<f4").astype(float)
def ecrit(x, chemin):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-map_metadata", "-1", "-c:a", "pcm_s16le", chemin], input=x.astype("<f4").tobytes(), check=True)
def bande(x, bas, haut):
    return sosfilt(butter(2, [bas, haut], "band", fs=RATE, output="sos"), x)
def decoupe(x, silence=.8):  # (debut, fin) de chaque replique
    n = RATE // 100; e = np.sqrt(np.mean(x[: x.size // n * n].reshape(-1, n) ** 2, 1)); seuil = max(np.percentile(e, 98) * .06, 1e-4)
    haut = np.flatnonzero(e > seuil); L = []
    for i in haut:
        if L and i - L[-1][1] < silence * 100: L[-1][1] = i
        else: L.append([i, i])
    return [(max(0, a - 6) * n, min(x.size, (b + 14) * n)) for a, b in L if b - a >= 12]
def grave(x, demis, garde):  # plus bas de tant de demi-tons ; garde : la gorge ne grandit pas autant que la note, les mots restent clairs
    p = 2 ** (-demis / 12); f = f"rubberband=pitch={p}:formant={'preserved' if garde else 'shifted'}:transients=smooth"
    b = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-af", f, "-f", "f32le", "-"], input=x.astype("<f4").tobytes(), capture_output=True, check=True).stdout
    y = np.frombuffer(b, "<f4").astype(float); return np.pad(y, (0, max(0, x.size - y.size)))[: x.size]
def salle(duree, graine=7):  # une grande salle de pierre : premiers retours nets, puis une queue sombre
    r = np.random.default_rng(graine); t = np.arange(int(RATE * duree)) / RATE; h = r.normal(0, 1, t.size) * np.exp(-t * 6.9 / duree) * np.clip((t - .025) / .03, 0, 1)
    h = sosfilt(butter(2, [70, 1900], "band", fs=RATE, output="sos"), h); h /= np.sqrt(np.sum(h ** 2))
    for d, g in ((.031, .5), (.047, .42), (.071, .36), (.103, .28)): h[int(d * RATE)] += g
    return h
def boss(x, demis=6):  # une voix de boss qu'on comprend : la parole devant, le grave et la salle derriere
    x = np.concatenate((x / (np.abs(x).max() + 1e-9), np.zeros(int(RATE * 1.4))))
    e = np.sqrt(np.convolve(x ** 2, np.ones(1200) / 1200, "same")); x = x * (np.maximum(e, .03) / e.max()) ** -.35  # les fins de mots remontent
    voix, gorge, coffre = grave(x, demis, False), grave(x, demis, True), grave(x, demis + 5, False)
    mix = .75 * voix + .75 * gorge + .22 * sosfilt(butter(2, 220, "low", fs=RATE, output="sos"), coffre)
    mix = mix + .9 * bande(mix, 1500, 4500)  # les consonnes
    mix = np.tanh(1.1 * mix / (np.percentile(np.abs(mix), 99.7) + 1e-9))
    son = mix + .16 * fftconvolve(mix, salle(1.1))[: mix.size]
    son = sosfilt(butter(2, 55, "high", fs=RATE, output="sos"), son); e = np.abs(son); fin = np.flatnonzero(e > e.max() * .008)[-1]; son = son[: fin + 1]
    k = min(son.size, int(RATE * .2)); son[-k:] *= np.linspace(1, 0, k); return son / np.abs(son).max() * .95
if __name__ == "__main__":
    source, sortie = sys.argv[1:3]; demis = float(sys.argv[3]) if len(sys.argv) > 3 else 6; os.makedirs(sortie, exist_ok=True)
    x = lit(source, "highpass=f=70,afftdn=nr=14:nf=-42"); P = decoupe(x)
    for k, (a, b) in enumerate(P):
        y = boss(x[a:b].copy(), demis); ecrit(y, os.path.join(sortie, f"dealer_{k + 1}.wav")); print(f"replique {k + 1} : {(b - a) / RATE:.2f} s, {y.size / RATE:.2f} s avec la resonance")
