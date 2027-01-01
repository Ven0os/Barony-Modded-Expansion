"""Bruit d'absorption de Predation, fabrique ici (aucun son repris d'ailleurs) : la gelee claque sur la proie, l'aspire a grosses bulles, l'avale, puis trois notes de vieux jeu.
Meme horloge que l'effet (mod_slime.inl, GULP_GRIP et GULP_ARRIVES) : elle lache prise a 0,20 s et disparait a 0,64 s.
usage : python sons_slime.py <dossier de destination>"""
import os, sys, wave
import numpy as np
RATE, PAS = 44100, 4                                     # un echantillon sur quatre, comme une vieille puce : 11 025 Hz

def bande(x, bas, haut):                                 # passe-bande a deux poles, les bornes peuvent glisser
    y = np.empty_like(x); a = b = c = d = 0.0
    ka, kb = 1 - np.exp(-2 * np.pi * np.broadcast_to(haut, x.shape) / RATE), 1 - np.exp(-2 * np.pi * np.broadcast_to(bas, x.shape) / RATE)
    for i, v in enumerate(x):
        a += ka[i] * (v - a); c += ka[i] * (a - c)
        b += kb[i] * (c - b); d += kb[i] * (b - d)
        y[i] = c - d
    return y
def phase(f): return np.cumsum(f) / RATE
def carre(f, part=.25): return np.where(phase(f) % 1 < part, 1.0, -1.0) + (1 - 2 * part)   # l'onde des vieilles consoles, sans composante continue
def triangle(f): return 4 * np.abs(phase(f) % 1 - .5) - 1

def absorption():
    r = np.random.default_rng(7); t = np.arange(int(RATE * 1.0)) / RATE; son = np.zeros_like(t)
    def pose(debut, x, force):
        i = int(debut * RATE); n = min(len(x), len(son) - i); son[i:i + n] += force * x[:n]
    # 1. la langue de gelee claque : un souffle mouille et un petit coup mou
    u = t[:int(.11 * RATE)]; grain = np.repeat(r.uniform(-1, 1, len(u) // 6 + 1), 6)[:len(u)]
    pose(0, bande(grain, 250., 1900.) * np.exp(-u / .030) * np.clip(u / .002, 0, 1), 2.6)
    pose(0, triangle(120 + 330 * np.exp(-u / .018)) * np.exp(-u / .038), .75)
    # 2. l'aspiration : des bulles de plus en plus serrees et de plus en plus aigues
    a = .10
    while a < .60:
        k = (a - .10) / .50; f0 = (170 + 430 * k ** 1.5) * r.uniform(.84, 1.19); duree = .062 - .026 * k
        u = np.arange(int(duree * RATE)) / RATE; monte = f0 * (1 + .75 * (u / duree) ** 1.6)
        pose(a, (.62 * carre(monte, .25) + .7 * np.sin(2 * np.pi * phase(monte))) * np.clip(u / .004, 0, 1) * np.exp(-u / (.42 * duree)) * np.clip((duree - u) / .006, 0, 1), .34 + .30 * k)
        a += duree * r.uniform(.74, .96)
    u = t[:int(.53 * RATE)]; k = u / u[-1]; souffle = np.repeat(r.uniform(-1, 1, len(u) // 4 + 1), 4)[:len(u)]
    gargouille = .35 + .65 * np.abs(np.sin(np.pi * phase(13 + 17 * k))) ** 1.5                  # l'air passe par hoquets
    pose(.10, bande(souffle, 350 + 900 * k, 900 + 2300 * k ** 1.3) * gargouille * np.clip(k / .15, 0, 1) * np.clip((1 - k) / .05, 0, 1) * (.35 + .65 * k), 2.3)
    # 3. avalee : la gorge se ferme, puis tout descend d'un coup
    u = t[:int(.20 * RATE)]; f = np.where(u < .035, 190 + 5200 * u, 372 * np.exp(-(u - .035) / .062)) + 46
    pose(.625, (np.sin(2 * np.pi * phase(f)) + .45 * triangle(f) + .22 * carre(f, .5)) * np.clip(u / .004, 0, 1) * np.exp(-np.clip(u - .05, 0, None) / .055) * np.clip((.20 - u) / .03, 0, 1), .62)
    grain = np.repeat(r.uniform(-1, 1, len(u) // 5 + 1), 5)[:len(u)]                                # un dernier bruit de levres, mouille
    pose(.620, bande(grain, 500., 2600.) * np.clip(u / .002, 0, 1) * np.exp(-u / .016), 1.5)
    # 4. trois notes qui montent : la proie est a lui
    for i, f in enumerate((523.25, 659.25, 1046.5)):
        u = np.arange(int((.045 if i < 2 else .11) * RATE)) / RATE
        pose(.80 + .045 * i, carre(np.full_like(u, f), .25) * np.exp(-u / .06) * np.clip(u / .002, 0, 1) * np.clip((u[-1] - u) / .004, 0, 1), .17)
    son = np.tanh(1.15 * son); son = np.repeat(son[::PAS], PAS)[:len(t)]                          # l'echantillonneur grossier
    son = np.round(son / np.abs(son).max() * 63) / 63                                               # sept bits : le grain reste sous le son
    return (bande(son, 30., 7500.) * np.clip((t[-1] - t) / .02, 0, 1))

def ecrit(chemin, x, niveau):
    x = (x / np.abs(x).max() * niveau * 32767).astype("<i2")
    with wave.open(chemin, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(x.tobytes())
if __name__ == "__main__":
    os.makedirs(sys.argv[1] + "/sound/mod", exist_ok=True); ecrit(sys.argv[1] + "/sound/mod/absorption.wav", absorption(), .62); print("absorption.wav")
