# Drops small faces that can never be seen from anywhere the player can stand. Keeps big faces (they cast the shadows) and a one-face margin.
import numpy as np, multiprocessing as mp
from mathutils.bvhtree import BVHTree
def eyes(layout, step=2.6):
    B = layout['boxes']; b = layout['bounds']; out = []
    for x in np.arange(b['x0'] + .6, b['x1'], step):
        for z in np.arange(b['z0'] + .5, b['z1'], step):
            q = next((k for k in B if k['y'] - k['hy'] < 1.2 and (lambda dx, dz, c, s: abs(dx * c - dz * s) < k['hx'] + .25 and abs(dx * s + dz * c) < k['hz'] + .25)(x - k['x'], z - k['z'], np.cos(k['yaw']), np.sin(k['yaw']))), None)
            if q is None: out += [(x, 1.05, z), (x, 1.75, z)]
            elif q['y'] + q['hy'] < 1.8: out.append((x, q['y'] + q['hy'] + 1.9, z))  # standing on low things
    return np.array(out + [(-9.4, 2.1, z) for z in (28, 32, 37)])
def _work(a):
    lo, hi = a; r = np.zeros(hi - lo, bool); rc = _T.ray_cast; g = np.random.default_rng(lo)
    for s in range(lo, hi, 4096):
        e = min(hi, s + 4096); c, n = _C[s:e], _N[s:e]; pick = g.integers(0, len(_E), (e - s, 90)); d = _E[pick] - c[:, None]; l = np.linalg.norm(d, axis=2); ok = (d * n[:, None]).sum(2) > .02 * l; key = np.where(ok, l * (.5 + g.random(l.shape)), 1e9); od = np.argsort(key, 1)[:, :22]
        for i in range(e - s):
            ci = c[i]
            for k in od[i]:
                if key[i, k] > 1e8: break
                o = ci + n[i] * .004; h = rc(o.tolist(), d[i, k].tolist(), float(l[i, k]) - .01)
                if h[0] is None: r[s + i - lo] = True; break
    return r
def seen(P, F, layout):
    global _T, _C, _N, _E
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; n = np.cross(b - a, c - a); A = np.linalg.norm(n, axis=1) / 2; _N = n / np.maximum(A * 2, 1e-12)[:, None]; _C = (a + b + c) / 3; m = (a + b + c) / 3; big = A > .004; _C = np.concatenate([m] + [(m * .45 + k * .55)[big] for k in (a, b, c)]); _N = np.concatenate([_N] + [_N[big]] * 3); _E = eyes(layout); _T = BVHTree.FromPolygons(P.tolist(), F.tolist(), all_triangles=True)
    cut = np.linspace(0, len(_C), 97).astype(int)
    with mp.get_context('fork').Pool(4) as p: v = np.concatenate(p.map(_work, zip(cut[:-1], cut[1:]), 1))
    w = v[:len(F)].copy(); w[big] |= v[len(F):].reshape(3, -1).any(0); v = w; m = np.zeros(len(P), bool); m[F[v].ravel()] = True; return m[F].any(1) | (A > .3)
