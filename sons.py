"""Coups de feu du fusil, tir du Railgun et pierre du Colosse, fabriques ici (aucun son repris d'ailleurs). usage : python sons.py <dossier de destination>"""
import os, sys, wave
import numpy as np

RATE = 44100

def low(x, cutoff):                                 # passe-bas a un pole
    a = np.exp(-2 * np.pi * cutoff / RATE)
    y, last = np.empty_like(x), 0.0
    for i, v in enumerate(x):
        last = (1 - a) * v + a * last
        y[i] = last
    return y

def shot(seed, pitch):
    r = np.random.default_rng(seed)
    t = np.arange(int(RATE * 0.55)) / RATE
    noise = r.uniform(-1, 1, t.size)
    crack = (noise - low(noise, 1800)) * np.exp(-t / 0.007)             # le claquement
    body = low(r.uniform(-1, 1, t.size), 2200 * pitch) * np.exp(-t / 0.045)   # la detonation
    freq = (55 + 130 * np.exp(-t / 0.035)) * pitch
    thump = np.sin(2 * np.pi * np.cumsum(freq) / RATE) * np.exp(-t / 0.085)   # le coup sourd
    tail = low(r.uniform(-1, 1, t.size), 700) * np.exp(-t / 0.16) * np.clip(t / 0.02, 0, 1)   # la queue
    u = np.clip(t - 0.012, 0, None)                                     # le chien de la platine : un claquement de fer, juste derriere le coup
    lock = (t >= 0.012) * sum(g * np.sin(2 * np.pi * f * pitch * u) * np.exp(-u / d) for f, d, g in ((2150, .022, .5), (3480, .014, .35), (5200, .008, .2)))
    mix = np.tanh(1.3 * crack + 2.4 * body + 1.7 * thump + 1.0 * tail) + 0.22 * lock
    echo = int(RATE * 0.085)
    mix[echo:] += 0.16 * low(mix[:-echo], 1200)
    mix *= np.clip((t[-1] - t) / 0.08, 0, 1)                            # fin sans clic
    return (mix / np.abs(mix).max() * 0.92 * 32767).astype('<i2')

def headshot(seed, pitch):                          # tir a la tete : un choc sec d'os, puis un tintement clair et court
    r = np.random.default_rng(seed)
    t = np.arange(int(RATE * 0.38)) / RATE
    u = np.clip(t - .018, 0, None)
    ring = (t >= .018) * sum(g * np.sin(2 * np.pi * f * pitch * u) * np.exp(-u / d) for f, d, g in ((1320, .085, 1.0), (1980, .060, .6), (3310, .030, .3)))
    thump = np.sin(2 * np.pi * np.cumsum(85 + 90 * np.exp(-t / .015)) / RATE) * np.exp(-t / .045)
    return ended(1.0 * knock(r, t, 0, 1.5 * pitch, .8) + .9 * thump + .55 * ring, .08, .8)

def rail():
    r = np.random.default_rng(99)
    t = np.arange(int(RATE * 1.1)) / RATE
    noise = r.uniform(-1, 1, t.size)
    boom = np.sin(2 * np.pi * np.cumsum(38 + 120 * np.exp(-t / 0.07)) / RATE) * np.exp(-t / 0.22)   # le coup lourd
    blast = low(noise, 2600) * np.exp(-t / 0.08)
    freq = 190 + 3300 * np.exp(-t / 0.11)                             # le trait de laser qui file
    phase = 2 * np.pi * np.cumsum(freq) / RATE
    beam = (np.sin(phase + 2.5 * np.sin(phase * 0.5)) + 0.6 * np.sin(phase * 1.507)) * np.exp(-t / 0.30) * np.clip(t / 0.004, 0, 1)
    sparks = (noise - low(noise, 4000)) * (r.uniform(0, 1, t.size) > 0.985) * np.exp(-t / 0.35)      # le crepitement
    tail = low(r.uniform(-1, 1, t.size), 900) * np.exp(-t / 0.38) * np.clip(t / 0.03, 0, 1)
    mix = np.tanh(1.7 * boom + 2.2 * blast + 0.75 * beam + 2.0 * sparks + 1.3 * tail)
    echo = int(RATE * 0.13)
    mix[echo:] += 0.2 * low(mix[:-echo], 2500)
    mix *= np.clip((t[-1] - t) / 0.12, 0, 1)
    return (mix / np.abs(mix).max() * 0.97 * 32767).astype('<i2')

def knock(r, t, at, pitch, sharp=1.0):               # deux pierres qui se touchent : trois modes courts et un grain de choc
    u = np.clip(t - at, 0, None)
    on = (t >= at)
    modes = sum(g * np.sin(2 * np.pi * f * pitch * u) * np.exp(-u / d) for f, d, g in ((310, .030, 1.0), (730, .016, .7), (1490, .009, .45)))
    grain = r.uniform(-1, 1, t.size)
    return on * (modes + sharp * (grain - low(grain, 900)) * np.exp(-u / .006))

def ended(mix, fade, level):
    mix = np.tanh(mix)
    t = np.arange(mix.size) / RATE
    mix *= np.clip((t[-1] - t) / fade, 0, 1)
    return (mix / np.abs(mix).max() * level * 32767).astype('<i2')

def stone_rise():                                   # la pierre grimpe le long du corps, puis se verrouille
    r = np.random.default_rng(31)
    t = np.arange(int(RATE * 0.75)) / RATE
    noise = r.uniform(-1, 1, t.size)
    rub = low(noise, 1500) - low(noise, 180)
    pulse = low((r.uniform(0, 1, t.size) > .9975).astype(float) * r.uniform(.4, 1, t.size) * 60, 90)      # le frottement accroche et lache
    grind = rub * (0.35 + pulse) * np.clip(t / .03, 0, 1) * np.clip((.24 - t) / .05, 0, 1) * 2.2
    steps = sum(knock(r, t, a, p, .6) * g for a, p, g in ((.02, 1.25, .35), (.07, 1.1, .4), (.12, 1.35, .45), (.16, .95, .5)))
    lock = knock(r, t, .205, .62, .9) * 1.3
    u = np.clip(t - .205, 0, None)
    thump = (t >= .205) * np.sin(2 * np.pi * np.cumsum(48 + 50 * np.exp(-u / .03)) / RATE) * np.exp(-u / .13) * 1.5
    return ended(grind + steps + lock + thump, .1, .9)

def stone_hit(seed, pitch):                         # un coup sur la statue : sec, sourd, deux graviers qui tombent
    r = np.random.default_rng(seed)
    t = np.arange(int(RATE * 0.42)) / RATE
    thump = np.sin(2 * np.pi * np.cumsum((70 + 60 * np.exp(-t / .02)) * pitch) / RATE) * np.exp(-t / .06)
    return ended(1.2 * knock(r, t, 0, .7 * pitch) + 1.1 * thump + .16 * knock(r, t, .13, 1.9 * pitch) + .1 * knock(r, t, .2, 2.4 * pitch), .06, .85)

def stone_burst():                                  # la coque explose : coup lourd, souffle, puis les morceaux qui retombent
    r = np.random.default_rng(77)
    t = np.arange(int(RATE * 1.25)) / RATE
    boom = np.sin(2 * np.pi * np.cumsum(36 + 95 * np.exp(-t / .05)) / RATE) * np.exp(-t / .19)
    noise = r.uniform(-1, 1, t.size)
    blast = low(noise, 2300) * np.exp(-t / .07) + .5 * low(noise, 600) * np.exp(-t / .22)
    crack = sum(knock(r, t, a, p, 1.0) for a, p in ((0, .55), (.012, .8), (.03, .68)))
    falling = sum(knock(r, t, .14 + .85 * q ** 1.4 + .02 * r.uniform(), 1.0 + 1.5 * r.uniform(), .5) * (.42 - .32 * q) for q in np.linspace(0, 1, 17))
    return ended(1.6 * boom + 2.0 * blast + .9 * crack + falling, .15, .95)

def write(name, samples):
    with wave.open('%s/%s.wav' % (out, name), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(samples.tobytes())

out = sys.argv[1] + '/sound/mod'
os.makedirs(out, exist_ok=True)
for i, pitch in enumerate((1.0, 0.92, 1.08), 1):
    write('coup_%d' % i, shot(i * 7, pitch))
write('rail', rail())
write('tete_1', headshot(41, 1.0))
write('tete_2', headshot(42, 1.06))
write('pierre_prise', stone_rise())
write('pierre_choc_1', stone_hit(5, 1.0))
write('pierre_choc_2', stone_hit(6, .88))
write('pierre_eclat', stone_burst())
print('3 coups de feu, le Railgun et 4 sons de pierre dans', out)
