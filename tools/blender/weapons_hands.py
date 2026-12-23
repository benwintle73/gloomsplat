# Pip's glove (left; the right one is mirrored at run time): a stuffed cartoon hand with three fat fingers and a thumb. Orange, with cream finger ends,
# a fat cream cuff, a yellow star button, and a quilted mint coat sleeve. Built as distance fields so everything melts together, then skinned.
# Canonical frame, mm: wrist at origin, fingers +y, back of hand +z, thumb +x.
from weapons_lib import *
import bmesh

FING = ['index', 'middle', 'ring']; ALL = FING + ['thumb']
MCP = np.array([(27, 84, 0), (0, 90, 3), (-26, 82, -1)], float)
LEN = np.array([(40, 26, 19), (42, 28, 20), (38, 25, 18)], float)
RAD = np.array([(16.5, 15.8, 15.2, 14.2), (16.8, 16.2, 15.4, 14.4), (16.2, 15.4, 14.6, 13.6)])
REST = [(28, 38, 22), (30, 40, 22), (33, 42, 22)]; SPREAD = [10, 0, -12]
TH = np.array([(24, 22, -9), (47, 56, -21), (61, 84, -29)], float); TLEN = 24.; TRAD = (19., 17.6, 16.6, 15.2)


def rot(axis, deg): a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


def skeleton():
    sk = {}
    for i, n in enumerate(FING):
        M = rot((0, 0, 1), -SPREAD[i]); ax = M @ np.array([-1., 0, 0]); d = M @ np.array([0, 1., 0]); p = MCP[i].copy(); J = [p.copy()]; a = 0
        for k in range(3): a += REST[i][k]; p = p + rot(ax, a) @ d * LEN[i][k]; J.append(p.copy())
        sk[n] = dict(J=np.array(J), ax=ax, r=RAD[i], ab=np.array([0, 0, 1.]))
    d1 = TH[2] - TH[1]; pad = np.array([-.62, .1, -.78]); u = d1 / np.linalg.norm(d1); pad -= u * (pad @ u); pad /= np.linalg.norm(pad); ax = np.cross(u, pad); d2 = rot(ax, 16) @ u
    sk['thumb'] = dict(J=np.array([TH[0], TH[1], TH[2], TH[2] + d2 * TLEN]), ax=ax, r=TRAD, ab=pad); return sk


SK = skeleton()
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def cap(p, a, b, ra, rb, sq=(1, 1, 1)): s = np.array(sq); p, a, b = p * s, np.asarray(a, float) * s, np.asarray(b, float) * s; ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
def finger(p, n):
    J, r = SK[n]['J'], SK[n]['r']; d = None
    for k in range(3): c = cap(p, J[k], J[k + 1], r[k], r[k + 1]); d = c if d is None else smin(d, c, 6)
    return d
def palm(p):
    d = None
    for i in range(3): c = cap(p, [(15, 6, 1), (0, 4, 3), (-15, 6, 0)][i], MCP[i] + (0, -4, -2), 21, 17.5); d = c if d is None else smin(d, c, 16)
    d = smin(d, cap(p, (-19, 18, -9), (-24, 66, -8), 16, 15), 14); d = smin(d, cap(p, TH[0] + (-4, -6, 0), TH[1], 20, TRAD[1]), 14); d = smin(d, cap(p, (27, 54, -8), (42, 58, -16), 12, 11), 16)
    return smin(d, cap(p, (0, 8, 0), (0, -26, 0), 24, 23, (.8, 1, 1)), 14)
def glove(p):
    f = np.stack([finger(p, n) for n in ALL], -1); d = smin(palm(p), f.min(-1), 10); s = np.sort(f[..., :3], -1); al = np.clip((np.min([np.linalg.norm(p - m, axis=-1) for m in MCP], 0) - 19) / 10, 0, 1)
    return np.maximum(d, (3.2 * al - (s[..., 1] - s[..., 0])) * .5 - (1 - al) * 6)  # a small gap keeps neighbouring fingers apart
def tip(n):  # cream finger end: a slightly thicker skin beyond the last joint, with a rolled hem
    J = SK[n]['J']; a = J[2] + (J[3] - J[2]) * .12; d = (J[3] - J[2]) / np.linalg.norm(J[3] - J[2])
    def f(p): q = finger(p, n) - 1.7; t = (p - a) @ d; hem = np.hypot(q + .6, t - 2) - 3.0; b = smin(smax(q, -t, 2.5), hem, 2.5); return np.maximum(b, (2.2 - (np.min([finger(p, m) for m in ALL if m != n], 0) - finger(p, n))) * .5) if n != 'thumb' else b
    return f


def nets(f, vox, lo, hi):
    """naive surface nets"""
    ax = [np.arange(a, b, vox) for a, b in zip(lo, hi)]; sh = [len(a) for a in ax]; D = np.concatenate([f(np.stack(np.meshgrid(ax[0][s:s + 24], ax[1], ax[2], indexing='ij'), -1)) for s in range(0, sh[0], 24)]); I = D < 0
    acc = np.zeros((*[n - 1 for n in sh], 3)); cnt = np.zeros(acc.shape[:3]); sl = lambda o: tuple(slice(o[a], sh[a] - 1 + o[a]) for a in range(3)); C = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for a in range(3):
        for o in C:
            if o[a]: continue
            e = list(o); e[a] = 1; d0, d1 = D[sl(o)], D[sl(e)]; x = (d0 < 0) != (d1 < 0); t = np.where(x, d0 / np.where(x, d0 - d1, 1), 0)
            for b in range(3): acc[..., b] += x * (o[b] + (t if b == a else 0))
            cnt += x
    m = cnt > 0; idx = np.full(cnt.shape, -1); idx[m] = np.arange(m.sum()); V = (np.argwhere(m) + acc[m] / cnt[m][:, None]) * vox + np.array(lo); F = []
    for a in range(3):
        b, e = (a + 1) % 3, (a + 2) % 3; s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[a] = slice(0, -1); s1[a] = slice(1, None); q = np.argwhere(I[tuple(s0)] != I[tuple(s1)]); q = q[(q[:, b] > 0) & (q[:, e] > 0) & (q[:, b] < sh[b] - 1) & (q[:, e] < sh[e] - 1)]
        eb, ee = np.eye(3, dtype=int)[b], np.eye(3, dtype=int)[e]; Q = np.stack([idx[tuple((q - o).T)] for o in (eb + ee, ee, 0 * eb, eb)], 1); fl = I[tuple(q.T)]; Q[~fl] = Q[~fl][:, ::-1]; F.append(Q)
    F = np.concatenate(F); return V, F[(F >= 0).all(1)]


def thin(V, F, target):  # decimate without losing the silhouette
    me = bpy.data.meshes.new('t'); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, target / (2 * len(F))); dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).data
    r = np.array([v.co for v in e.vertices]), [tuple(p.vertices) for p in e.polygons]; bpy.data.objects.remove(o); return r


BONES = ['hand', 'forearm'] + [f'{n}{k}' for n in ['thumb'] + FING for k in (1, 2, 3)]
def weights(V):
    W = np.zeros((len(V), len(BONES))); fd = np.stack([finger(V, n) for n in ALL], 1); own = fd.argmin(1); ss = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
    for i, n in enumerate(ALL):
        m = own == i; q = V[m]; J = SK[n]['J']; bl = np.zeros((m.sum(), 3))
        for k in range(3):
            d = J[k + 1] - J[k]; d = d / np.linalg.norm(d); pv = (J[k] - J[k - 1]) / np.linalg.norm(J[k] - J[k - 1]) if k else d; b = d + pv; b /= np.linalg.norm(b); r = SK[n]['r'][k]; bl[:, k] = ss(((q - J[k]) @ b + r * (.95 if k == 0 else .7)) / (r * (1.7 if k == 0 else 1.4)))
        bl[:, 0] *= ss(1 - (fd[m, i] - 1) / 11); bl[:, 1] *= bl[:, 0]; bl[:, 2] *= bl[:, 1]; c = [BONES.index(f'{n}{k}') for k in (1, 2, 3)]; ix = np.where(m)[0]; W[ix, 0] = 1 - bl[:, 0]; W[ix, c[0]] = bl[:, 0] - bl[:, 1]; W[ix, c[1]] = bl[:, 1] - bl[:, 2]; W[ix, c[2]] = bl[:, 2]
    f = ss((8 - V[:, 1]) / 40); W[:, 1] = W[:, 0] * f; W[:, 0] *= 1 - f; return W


def build():
    """list of (V, F, colour, weights)"""
    out = []; one = lambda V, b: np.eye(len(BONES))[[BONES.index(b)] * len(V)]
    V, F = thin(*nets(glove, 2.6, (-62, -40, -108), (100, 150, 42)), 4300); out.append((V, F, 'orange', weights(V)))
    for n in ALL: J = SK[n]['J']; lo, hi = np.min(J[2:], 0) - 24, np.max(J[2:], 0) + 24; V, F = thin(*nets(tip(n), 1.9, lo, hi), 820); out.append((V, F, 'cream', one(V, f'{n}3')))
    parts.clear()
    lathe('w', 'cream', (0, -38, 0), (0, 1, 0), [(0, 0), (0, 38), (32, 38), (32, 0)], 48, [13, 13], 8)   # fat rolled cuff
    P = np.array([(0, 48, 40.)]);  # star button sits on the back of the hand
    for _ in range(40): P[0, 2] -= np.clip(glove(P), -3, 6)[0] * .8
    c = P[0]; lathe('s', 'yellow', c - (0, 0, 3), (0, .04, 1), [(0, 0), (0, 16), (6, 17), (8.5, 13), (8, 0)], 36, [2, 3, 3], 4); badge('s', 'white', star(10), c + (0, .2, 5.0), (0, .04, 1), (0, 1, 0), 2.6, 1.6)
    ys = np.linspace(-26, -578, 84); R = []  # quilted sleeve: soft rolls that widen towards the elbow
    for y in ys: t = min(1, (-y - 26) / 304); q = abs(math.sin((-y - 26) / 46 * math.pi)) ** .6; r = 26 + 13 * t ** .8 + 5 * q; a = np.arange(28) * 2 * math.pi / 28; R.append(np.stack([np.cos(a) * r, np.full(28, y), np.sin(a) * r * .94], 1))
    rings('f', 'mint', R)
    for p, b in (('w', 'hand'), ('s', 'hand'), ('f', 'forearm')):
        for V, F, c in parts[p]: out.append((V, F, c, one(V, b)))
    return out
