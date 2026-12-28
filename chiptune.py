# Une musique refaite en 8-bits : basse en triangle, melodie et accords en ondes carrees, batterie en bruit, comme une console. usage : chiptune.py <entree.wav> <sortie.wav>
import sys
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import median_filter
src, out = sys.argv[1:3]
SR, x = wavfile.read(src); x = x.astype(np.float64); mono = x.mean(1) if x.ndim > 1 else x
mono /= np.abs(mono).max()
HOP = SR // 60                                                  # une console change ses notes 60 fois par seconde
N = 8192
f, t, Z = signal.stft(mono, SR, nperseg=N, noverlap=N - HOP, boundary='zeros')
A = np.abs(Z)
H = signal.medfilt2d(A[:, ::1].astype(np.float32), (1, 21)) if A.size < 5e6 else np.stack([median_filter(row, 21) for row in A])   # ce qui tient : les notes
T = A.shape[1]
# --- tempo
f2, t2, Z2 = signal.stft(mono, SR, nperseg=1024, noverlap=1024 - HOP, boundary='zeros')
M2 = np.log1p(60 * np.abs(Z2)); flux = np.maximum(0, np.diff(M2, axis=1, prepend=M2[:, :1]))
on = flux.sum(0); on = on - signal.convolve(on, np.ones(45) / 45, 'same'); on = np.maximum(0, on)
ac = np.correlate(on, on, 'full')[len(on) - 1:]
lags = np.arange(20, 72); w = np.exp(-.5 * (np.log2(60 * 60 / lags / 118) / .7) ** 2)
best = lags[np.argmax(ac[lags] * w)]
fine = np.linspace(best - 1, best + 1, 401); many = [on[np.clip((np.arange(0, T - 1, p)[:, None] + np.arange(0, p, 1)[None]).astype(int), 0, T - 1)].sum(0).max() / len(np.arange(0, T - 1, p)) for p in fine]
beat = fine[int(np.argmax(many))]; phase = max(np.arange(0, beat, .5), key=lambda p: on[np.clip(np.round(np.arange(p, T - 1, beat)).astype(int), 0, T - 1)].mean())
step = beat / 4                                                   # la double croche
grid = np.round(np.arange(phase % step, T, step)).astype(int); grid = np.unique(np.concatenate([[0], grid, [T]]))
print('tempo %.1f, %d pas' % (3600 / beat, len(grid)))
# --- notes : force de chaque note, avec ses harmoniques
def table(lo, hi, harm):
    notes = np.arange(lo, hi + 1); S = np.zeros((len(notes), len(grid) - 1))
    seg = np.stack([H[:, a:max(a + 1, b)].mean(1) for a, b in zip(grid[:-1], grid[1:])], 1)
    white = seg / (np.stack([np.convolve(c, np.ones(61) / 61, 'same') for c in seg.T], 1) + 1e-3 * seg.max())
    seg = np.sqrt(seg) * np.minimum(white, 4)
    for i, n in enumerate(notes):
        f0 = 440 * 2 ** ((n - 69) / 12)
        for h in range(1, harm + 1):
            c = f0 * h * N / SR; r = max(1, c * .02); a, b = int(max(1, np.floor(c - r))), int(np.ceil(c + r)) + 1
            if b < len(seg): S[i] += seg[a:b].max(0) * .8 ** (h - 1)
        sub = f0 / 2 * N / SR                                       # une octave trop haut : penalisee
        a, b = int(max(1, sub - 1)), int(sub + 2); S[i] -= .35 * seg[a:b].max(0)
    return notes, S
def track(notes, S, stay, leap):                                   # la ligne la plus plausible : Viterbi
    D = np.abs(notes[:, None] - notes[None]); cost = leap * np.minimum(D, 12) + stay * (D > 0)
    S = S / (S.max(0).mean() + 1e-9); V = S[:, 0].copy(); B = []
    for k in range(1, S.shape[1]): Q = V[:, None] - cost; j = Q.argmax(0); B.append(j); V = Q[j, np.arange(len(notes))] + S[:, k]
    p = [int(V.argmax())]
    for j in reversed(B): p.append(int(j[p[-1]]))
    return np.array(p[::-1])
bn, bs = table(28, 50, 4); bass = track(bn, bs, .22, .006)
mn, ms = table(60, 88, 4); lead = track(mn, ms, .16, .012)
cn, cs = table(48, 72, 3); cs = cs.copy()
for k in range(cs.shape[1]):                                       # les accords ne doublent ni la melodie ni la basse
    for n in (mn[lead[k]], ): cs[np.abs(cn - n) < 1, k] = 0
cs = np.stack([np.convolve(r, np.ones(4) / 4, 'same') for r in cs])  # un accord tient au moins un temps
hold = 4; chords = []
for k in range(0, cs.shape[1], hold):
    v = cs[:, k:k + hold].mean(1).copy(); got = []
    for _ in range(3):
        i = int(v.argmax()); got.append(cn[i]); v[max(0, i - 2):i + 3] = -9; v[[j for j in (i - 12, i + 12) if 0 <= j < len(v)]] = -9
    chords += [sorted(got)] * hold
def power(lo, hi):
    a, b = int(lo * N / SR), int(hi * N / SR); p = np.sqrt((A[a:b] ** 2).sum(0)); s = np.array([p[u:max(u + 1, v)].mean() for u, v in zip(grid[:-1], grid[1:])]); return np.clip(s / (np.percentile(s, 95) + 1e-9), 0, 1)
pb, pl, pc = power(35, 160), power(250, 2200), power(150, 900)
# --- voix de la puce
L = len(mono); edge = np.minimum(np.round(np.arange(T + 1) * HOP).astype(int), L)
def voice(freqs, vols, wave):                                       # une hauteur et un volume (16 crans) par trame
    fr = np.repeat(freqs, HOP)[:L]; fr = np.pad(fr, (0, max(0, L - len(fr)))); vo = np.repeat(np.round(np.clip(vols, 0, 1) * 15) / 15, HOP)[:L]; vo = np.pad(vo, (0, max(0, L - len(vo))))
    vo = np.convolve(vo, np.hanning(265) / np.hanning(265).sum(), 'same')   # 6 ms : pas de clic quand le volume change
    ph = np.cumsum(fr / SR); y = wave(ph % 1.0, fr / SR); return y * vo
def blep(p, d): d = np.maximum(d, 1e-9); return np.where(p < d, 2 * p / d - (p / d) ** 2 - 1, np.where(p > 1 - d, ((p - 1) / d) ** 2 + 2 * (p - 1) / d + 1, 0))
def pulse(duty): return lambda p, d: np.where(p < duty, 1.0, -1.0) + blep(p, d) - blep((p - duty) % 1.0, d) - (2 * duty - 1)
def tri(p, d): return 4 * np.abs(p - .5) - 1                         # triangle lisse : les marches sifflaient
hz = lambda n: 440 * 2 ** ((np.asarray(n, float) - 69) / 12)
F = lambda: np.zeros(T)
bf, bv, lf, lv, av = F(), F(), F(), F(), F(); af = [F(), F(), F()]
since = 0
for k, (a, b) in enumerate(zip(grid[:-1], grid[1:])):
    n = np.arange(b - a); struck = on[a:min(T, a + 3)].max() > np.percentile(on, 80)
    bf[a:b] = hz(bn[bass[k]]); bv[a:b] = 1.0 if pb[k] > .18 else 0
    if k and pb[k] > .18 and (bass[k] != bass[k - 1] or struck): bv[b - 1 if b - a < 2 else a] = .3
    if k == 0 or lead[k] != lead[k - 1] or (struck and pl[k] > pl[k - 1] * 1.15): since = 0
    age = since + n; since += b - a
    vib = np.where(age > 14, .18 * np.sin(age * 2 * np.pi / 10), 0)
    lf[a:b] = hz(mn[lead[k]] + vib); lv[a:b] = (.45 + .55 * np.exp(-age / 14)) * (np.clip(pl[k] * 1.25, .35, 1) if pl[k] > .1 else 0)
    c = chords[min(k, len(chords) - 1)]; 
    for v in range(3): af[v][a:b] = hz(c[v])                         # trois notes tenues : l'arpege rapide gresillait
    av[a:b] = (.55 + .45 * np.exp(-n / 5)) * np.clip(pc[k] * 1.1, .25, 1) * (pc[k] > .08)
# --- batterie : grosse caisse et tom qui tombent, aucun bruit blanc
low, mid = [flux[int(a * 1024 / SR):int(b * 1024 / SR)].sum(0) for a, b in ((30, 170), (1200, 5000))]
def hits(v, q, gap):
    p, _ = signal.find_peaks(v, height=np.percentile(v, q), distance=gap, prominence=np.percentile(v, 75) * .6); return p
dr = np.zeros(L + SR)
def add(at, y): dr[at:at + len(y)] += y
q = lambda n: np.exp(-np.arange(n) / (n / 5)) * np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / 60, 0, 1)
for h in hits(low, 90, 9): n = int(.13 * SR); p = np.cumsum((45 + 130 * np.exp(-np.arange(n) / (.022 * SR))) / SR); add(edge[h], tri(p % 1, 0) * q(n) * 1.1)
sn = hits(mid, 93, 14)
for h in sn: n = int(.09 * SR); p = np.cumsum((180 + 160 * np.exp(-np.arange(n) / (.015 * SR))) / SR); add(edge[h], tri(p % 1, 0) * q(n) * .55)   # un petit tom, sans souffle
dr = dr[:L]
# --- melange : seulement les voix de la puce et la batterie, sans fond ni echo
y_b, y_l, y_a = voice(bf, bv, tri), voice(lf, lv, pulse(.25)), sum(voice(v, av, pulse(.5)) for v in af) * .5
left = .50 * y_b + .30 * y_l + .15 * y_a + .42 * dr; right = .50 * y_b + .26 * y_l + .19 * y_a + .42 * dr
y = np.stack([left, right], 1); y = signal.sosfilt(signal.butter(2, 32, 'high', fs=SR, output='sos'), y, axis=0); y = signal.sosfilt(signal.butter(2, 13000, fs=SR, output='sos'), y, axis=0)
live = np.where(np.abs(mono) > .01)[0]; fade = np.clip(np.minimum((np.arange(L) - live[0]) / 400, (live[-1] - np.arange(L)) / (SR * .4)), 0, 1); y = (y * fade[:, None])[live[0]:live[-1]]
y /= np.abs(y).max() * 1.1
wavfile.write(out, SR, y.astype(np.float32))
# --- controle : les memes notes que l'original ? (12 notes de la gamme, seconde par seconde)
def chroma(s):
    ff, _, Q = signal.stft(s, SR, nperseg=16384, noverlap=8192); ok = (ff > 60) & (ff < 2200); pc_ = np.round(12 * np.log2(ff[ok] / 440) + 69).astype(int) % 12
    return np.stack([np.abs(Q[ok][pc_ == i]).sum(0) for i in range(12)])
def close(a, b, lag=0): n = min(a.shape[1], b.shape[1]); b = np.roll(b[:, :n], lag, 1); a = a[:, :n]; z = lambda m: (m - m.mean(0)) / (m.std(0) + 1e-9); return (z(a) * z(b)).mean()
ca = chroma(mono[live[0]:live[-1]])
for name, s in (('mix', y.mean(1)), ('puce seule', (.5 * y_b + .3 * y_l + .17 * y_a)[live[0]:live[-1]])): cb = chroma(s); print('%s : ressemblance des notes %.2f, decalee %.2f' % (name, close(ca, cb), close(ca, cb, 40)))
print('grosse caisse %d, caisse claire %d, duree %.1f s' % (len(hits(low, 90, 9)), len(sn), len(y) / SR))
