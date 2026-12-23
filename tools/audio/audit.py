"""Analyse the offline engine mixes in shots/audio/*.f32 (made by tools/dev/audio/bench.mjs render): loudness and peaks over time, harshness, spectrum balance.
python audit.py [name ...]"""
import sys, os
from dsp import *
D = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../shots/audio')) + '/'; W = dict(music_story=8, music_full=10, places=3, win=2)
def L(x): return -.691 + 10 * np.log10((kweight(x) ** 2).sum(1).mean() + 1e-12)
for n in sys.argv[1:] or sorted(f[:-4] for f in os.listdir(D) if f.endswith('.f32')):
    x = np.fromfile(D + n + '.f32', '<f4').reshape(-1, 2).astype(float); w = W.get(n, 1); k = N(w); seg = [x[i:i + k] for i in range(0, len(x) - k + 1, k)]; f, X = spectrum(x); X = X / X.sum(); band = lambda a, b: 10 * np.log10(X[(f >= a) & (f < b)].sum() + 1e-12); j = np.abs(np.diff(x, axis=0)).max()
    print(f'{n}: peak {np.abs(x).max():.3f} ({todb(np.abs(x).max()):.1f} dBFS), overall {L(x):.1f}, loudest 0.4 s {loud(x, .4):.1f}, harsh {harsh(x):.1f} dB, bands <120 {band(20, 120):.0f} | 120-500 {band(120, 500):.0f} | 500-2k {band(500, 2000):.0f} | 2-5k {band(2000, 5000):.0f} | >5k {band(5000, 24000):.0f}, biggest sample step {j:.2f}')
    print(f'   loudness per {w} s:', ' '.join('%.0f' % L(s) for s in seg)); print('   peak:', ' '.join('%.2f' % np.abs(s).max() for s in seg))
