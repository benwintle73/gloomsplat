"""Shared DSP for Splat Squad's synthesised audio. 48 kHz float, deterministic (every random source is seeded by name)."""
import numpy as np
from scipy import signal as S
SR = 48000
N = lambda sec: int(round(sec * SR))
T = lambda n: np.arange(n) / SR
HZ = lambda m: 440 * 2 ** ((np.asarray(m, float) - 69) / 12)
db = lambda x: 10 ** (x / 20)
todb = lambda x: 20 * np.log10(np.maximum(np.abs(x), 1e-9))
def rng(*k):
    h = 2166136261
    for c in repr(k): h = ((h ^ ord(c)) * 16777619) & 0xffffffff
    return np.random.default_rng(h)

# ---- filters (causal, so attacks never pre-ring)
def filt(x, kind, f, o=2): return S.sosfilt(S.butter(o, np.clip(np.asarray(f, float), 8, SR * .49), kind, fs=SR, output='sos'), x, axis=0)
def lp(x, f, o=2): return filt(x, 'lowpass', f, o)
def hp(x, f, o=2): return filt(x, 'highpass', f, o)
def bp(x, a, b, o=2): return filt(x, 'bandpass', [a, b], o)

# ---- sources and envelopes
def noise(n, r): return r.standard_normal(n) * .35
def env(n, a, tau, at=0.):
    """raised-cosine attack a (s), exponential decay tau (s), starting at `at`"""
    t = T(n) - at; k = np.clip(t / max(a, 1e-5), 0, 1); return np.where(t < 0, 0, (.5 - .5 * np.cos(np.pi * k)) * np.exp(-np.maximum(0, t - a) / tau))
def gate(n, a, b):
    """fade in over a, out over the last b seconds"""
    t = T(n); return np.sin(np.pi / 2 * np.clip(t / a, 0, 1)) ** 2 * np.sin(np.pi / 2 * np.clip((n / SR - t) / b, 0, 1)) ** 2
def tone(f, ph=0.): return np.sin(2 * np.pi * np.cumsum(f) / SR + ph)
def glide(n, f0, f1, tau): return f1 + (f0 - f1) * np.exp(-T(n) / tau)
def bloop(n, f0, f1, rise, tau, a=.003, at=0.):
    """the basic bubble: a sine whose pitch swoops from f0 to f1 (exponentially, over `rise` s) and dies away"""
    t = np.maximum(0, T(n) - at); f = f0 * (f1 / f0) ** np.clip(t / rise, 0, 1.15); return tone(f * (T(n) >= at)) * env(n, a, tau, at)
def modal(n, fs, taus, amps, r, at=0., hit=.001):
    """damped modes struck by a soft contact pulse `hit` seconds long"""
    y = np.zeros(n); i = N(at); m = n - i
    if m <= 0: return y
    t = T(m)
    for f, k, a in zip(fs, taus, amps):
        if f < 15000: y[i:] += a * np.exp(-t / k) * np.sin(2 * np.pi * f * t + r.uniform(-.3, .3))
    w = np.hanning(max(3, N(hit)) + 2)[1:-1]; return S.fftconvolve(y, w / w.sum())[:n]
def droplets(n, count, r, t0, t1, f=(500, 1900), tau=(.004, .012), decay=.06, amp=1.):
    """little wet plips scattered after t0, thinning out"""
    y = np.zeros(n)
    for _ in range(count):
        at = min(t1, t0 + r.exponential(decay)); fr = np.exp(r.uniform(*np.log(f))); k = r.uniform(*tau); i = N(at); m = min(N(k * 7), n - i)
        if m > 50: y[i:i + m] += bloop(m, fr, fr * r.uniform(1.25, 1.9), k * 3, k, .0015) * amp * r.uniform(.2, 1) ** 1.6 * (f[0] / fr) ** .4
    return y

# ---- dynamics
def sat(x, d=2.): return np.tanh(x * d) / np.tanh(d)
def clip(x, ceil=.95, knee=.7): a = np.abs(x) / ceil; return np.sign(x) * ceil * np.where(a < knee, a, knee + (1 - knee) * np.tanh((a - knee) / (1 - knee)))
def norm(x, pk=.9): return x / (np.max(np.abs(x)) + 1e-12) * pk
def follow(x, a, rel, hop=16):
    p = np.abs(x) if x.ndim == 1 else np.abs(x).max(1); m = -(-len(p) // hop); q = np.pad(p, (0, m * hop - len(p))).reshape(m, hop).max(1); ka, kr = np.exp(-hop / SR / a), np.exp(-hop / SR / rel); e = np.empty(m); v = 0.
    for i, s in enumerate(q.tolist()): v = s + (v - s) * (ka if s > v else kr); e[i] = v
    return np.interp(np.arange(len(p)), np.arange(m) * hop, e)
def comp(x, thr=-18, ratio=3, a=.004, rel=.12): g = db(-np.maximum(0, todb(follow(x, a, rel)) - thr) * (1 - 1 / ratio)); return x * (g if x.ndim == 1 else g[:, None])
def soft(x, top=6500, low=45):
    """the house tone: nothing below 45 Hz, the top rolled away. Every one-shot goes through this"""
    return hp(lp(x, top), low, 1)
def finish(x, fade=.02, pk=.9):
    """centre, declick both ends, normalise (build.py sets the real level)"""
    x = x - x.mean(0); m = min(len(x) // 3, N(fade)); w = np.cos(np.linspace(0, np.pi / 2, m)) ** 2; x = x.copy(); x[-m:] = (x[-m:].T * w).T; k = 24; x[:k] = (x[:k].T * np.linspace(0, 1, k)).T; return norm(x, pk)

# ---- stereo, mixing
def st(l, r=None): return np.stack([l, l if r is None else r], 1)
def pan(x, p): a = (p + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.2
def put(y, x, at, g=1.):
    """add x into y at `at` seconds"""
    i = N(at); m = min(len(x), len(y) - i)
    if m > 0: y[i:i + m] += (st(x[:m]) if y.ndim == 2 and x.ndim == 1 else x[:m]) * g
def conv(x, ir): x = st(x) if x.ndim == 1 else x; return np.stack([S.fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
# ---- circular versions for loops: seamless by construction
def cadd(y, x, at, g=1.):
    """add x into the loop y at SAMPLE `at`, wrapping round the end"""
    n = len(y); i = int(at) % n; x = st(x) if y.ndim == 2 and x.ndim == 1 else x
    while len(x): m = min(len(x), n - i); y[i:i + m] += x[:m] * g; x = x[m:]; i = 0
def cfilt(x, fn): f = np.fft.rfftfreq(len(x), 1 / SR); H = fn(np.maximum(f, 1e-3)); return np.fft.irfft(np.fft.rfft(x, axis=0) * (H if x.ndim == 1 else H[:, None]), len(x), axis=0)
def cbp(lo, hi, o=2): return lambda f: 1 / np.sqrt(1 + (lo / f) ** (2 * o)) / np.sqrt(1 + (f / hi) ** (2 * o))
def cconv(x, ir): n = len(x); h = np.zeros((n, 2)); cadd(h, ir, 0); x = st(x) if x.ndim == 1 else x; return np.fft.irfft(np.fft.rfft(x, axis=0) * np.fft.rfft(h, axis=0), n, axis=0)
def clfo(n, cycles, r, lo=.5, hi=1.): t = np.arange(n) / n; y = sum(r.uniform(.4, 1) * np.sin(2 * np.pi * (k * t + r.uniform())) for k in cycles); y = (y - y.min()) / (np.ptp(y) + 1e-9); return lo + (hi - lo) * y

# ---- rooms: soft, rounded, plastic and padding rather than steel and concrete. (length, RT60 at 125 250 500 1k 2k 4k, build-up, early echoes)
ROOMS = {'yard': (.9, (.8, .75, .65, .5, .35, .2), .03, (.031, .057, .102)), 'lane': (.9, (.75, .8, .75, .6, .42, .24), .012, (.017, .034, .051, .068)), 'tunnel': (.6, (.5, .55, .55, .48, .36, .2), .002, (.009, .018, .027, .036, .045)), 'hall': (1.7, (1.6, 1.6, 1.45, 1.2, .85, .45), .015, (.023, .044, .071, .098)), 'booth': (.35, (.25, .25, .22, .2, .16, .1), .001, (.005, .009, .013))}
def space(kind):
    dur, rt, build, early = ROOMS[kind]; n = N(dur); t = T(n); out = []
    for c in (0, 1):
        r = rng('room', kind, c); w = noise(n, r); y = sum(bp(w, f / 1.41, f * 1.41) * 10 ** (-3 * t / k) for f, k in zip((125, 250, 500, 1000, 2000, 4000), rt)) * (1 - np.exp(-t / build))
        for i, e in enumerate(early): j = N(e * r.uniform(.94, 1.06)); m = N(.003); y[j:j + m] += r.standard_normal(m) * np.exp(-T(m) / .0009) * .5 * .75 ** i
        y = hp(lp(y, 5200, 1), 110); y[-N(.05):] *= np.linspace(1, 0, N(.05)); out.append(y)
    y = np.stack(out, 1); return y / np.sqrt((y ** 2).sum(0).mean())

# ---- metering
def kweight(x): return hp(x + hp(x, 1500, 1) * (db(4) - 1), 38)
def loud(x, win=.1):
    """loudest K-weighted level (dB) in any window; one-shots use 100 ms, loops 400 ms"""
    y = kweight(x); p = y ** 2 if y.ndim == 1 else (y ** 2).sum(1); w = min(len(p), N(win)); c = np.concatenate([[0], np.cumsum(p)]); return -.691 + 10 * np.log10((c[w:] - c[:-w]).max() / N(win) + 1e-12)
def attack_ms(x): p = np.abs(x) if x.ndim == 1 else np.abs(x).max(1); k = p.max(); return (np.argmax(p > .9 * k) - np.argmax(p > .1 * k)) / SR * 1000
def spectrum(x): m = x if x.ndim == 1 else x.mean(1); return np.fft.rfftfreq(len(m), 1 / SR), np.abs(np.fft.rfft(m)) ** 2 + 1e-20
def centroid(x): f, X = spectrum(x); return (X * f).sum() / X.sum()
def harsh(x):
    """harshness: share of energy (dB) in 2.5 to 6 kHz where ears are most sensitive, plus everything above 8 kHz"""
    f, X = spectrum(x); return 10 * np.log10((X[(f > 2500) & (f < 6000)].sum() + X[f > 8000].sum()) / X.sum())
