"""Checks the files the game ships, decoded and cut like bank.js does. python check.py [rate] [--candy] [--plot out.png name ...]
Per sound: peak and loudness after gain, attack, brightness, harshness (share of 2.5-6 kHz and >8 kHz energy), onset delay, loop seam."""
import json, subprocess, os, sys, glob
from dsp import *
import dsp
A = [a for a in sys.argv[1:] if not a.startswith('-')]; R = int(A[0]) if A and A[0].isdigit() else 48000
D = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../assets/audio')) + '/' + ('candy/' if '--candy' in sys.argv else ''); man = json.load(open(D + 'manifest.json')); bad = []; dsp.SR = SR = R; X = N(man['xf']); C = {}
SHARP = ('blast', 'bubble', 'bpop', 'splat', 'hit', 'head', 'slam', 'canpop', 'dot', 'step', 'ui_click', 'glow_bye')
print(f"{'sound':14s} n  peak*g  loud*g  att ms  onset ms  centroid  harsh dB   ({R} Hz)")
for sn, sh in man['sheets'].items():
    y = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', D + sh['file'], '-f', 'f32le', '-ar', str(R), '-'], capture_output=True, check=True).stdout, '<f4').reshape(-1, sh['ch']).astype(float); off = int(np.argmax(np.abs(y[:N(.32), 0]))) - N(man['mark'])
    for k, Ls in sh['s'].items():
        M = []; seam = ''
        for i, (s, d, g) in enumerate(Ls):
            a = N(s) + off; x = y[a:a + N(d)].copy()
            if len(x) < N(d) - 2: bad.append((k, 'cut short'))
            if sh['loop']:
                w = np.linspace(0, 1, X, endpoint=False)[:, None]; pre = y[a - X:a]; mis = np.sqrt(((x[-X:] - pre) ** 2).mean() / (x ** 2).mean()); x[-X:] = x[-X:] * (1 - w) + pre * w; j = np.abs(np.diff(np.concatenate([x[-64:], x[:64]]), axis=0)); q = j[63].max() / (np.percentile(np.abs(np.diff(x, axis=0)), 99) + 1e-9); seam = f'seam {q:.2f}, pre-roll {todb(mis):.0f} dB'
                if q > 1.5: bad.append((k, seam))
            pk = np.abs(x).max(); e = np.abs(x).max(1); M.append((pk * g, loud(x, .4 if sh['loop'] else .1) + todb(g), attack_ms(x), np.argmax(e > .1 * pk) / SR * 1000, centroid(x), harsh(x))); C[f'{k}{i}'] = x.mean(1)
            if abs(x.mean()) > .002: bad.append((k, 'dc'))
        m = np.mean(M, 0); print(f'{k:14s} {len(Ls)}  {m[0]:.3f}  {m[1]:6.1f}  {max(q[2] for q in M):6.1f}  {max(q[3] for q in M):7.1f}  {m[4]:8.0f}  {m[5]:7.1f}   {seam}')
        if not k.startswith('ir_'):
            if m[0] > .6: bad.append((k, 'peak %.2f' % m[0]))
            if m[5] > -8: bad.append((k, 'harsh %.1f' % m[5]))
        if k.startswith(SHARP) and not sh['loop'] and max(q[3] for q in M) > 12: bad.append((k, 'late onset %.0f ms' % max(q[3] for q in M)))
print('PROBLEMS:', bad or 'none', '| total KB', sum(os.path.getsize(p) for p in glob.glob(D + '*')) // 1024, '| decoded MB', round(sum(sum(l[1] for l in v) * sh['ch'] for sh in man['sheets'].values() for v in sh['s'].values()) * R * 4 / 2 ** 20))
if '--plot' in sys.argv:
    from PIL import Image, ImageDraw
    P = sys.argv[sys.argv.index('--plot') + 1:]; W, H = 460, 260; im = Image.new('RGB', (4 * W, -(-len(P[1:]) // 4) * H)); dr = ImageDraw.Draw(im)
    for q, name in enumerate(P[1:]):
        x = C[name]; nf = 1024 if len(x) < SR * 3 else 4096; _, _, Z = S.stft(x, SR, nperseg=nf, noverlap=nf - max(16, len(x) // W)); Z = todb(Z); Z = np.clip((Z - Z.max()) / 70 + 1, 0, 1); fy = np.geomspace(min(16000, SR * .45), 40, H - 70); Y = Z[(fy / SR * nf).astype(int)][:, np.linspace(0, Z.shape[1] - 1, W - 6).astype(int)]; ox, oy = q % 4 * W, q // 4 * H
        im.paste(Image.fromarray((np.stack([Y ** .8, Y ** 1.6, .3 * Y + .5 * Y ** 3], -1) * 255).astype(np.uint8)), (ox, oy + 66)); b = np.array_split(x / np.abs(x).max(), W - 6)
        for i, s in enumerate(b): dr.line([ox + i, oy + 40 - s.max() * 22, ox + i, oy + 40 - s.min() * 22], fill=(120, 220, 240))
        for f in (100, 1000, 5000): yy = oy + 66 + int(np.argmin(abs(fy - f))); dr.line([ox, yy, ox + 8, yy], fill='white')
        dr.text((ox + 4, oy + 2), f'{name} {len(x) / SR:.2f}s cen {centroid(x):.0f} harsh {harsh(x):.1f}', fill='white')
    im.save(P[0])
