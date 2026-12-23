# Toy modelling helpers for the first-person blasters. Everything is a soft closed solid with rolled edges, coloured per vertex: no textures at all.
# Units: millimetres. x right, y forward (nozzle), z up, bore axis x=0 z=0. Exported in metres.
import bpy, math, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); OUT = os.path.join(ROOT, 'assets', 'models'); S = .001
PAL = dict(coral='#ff5a4e', orange='#ff8a1e', yellow='#ffcb2e', mint='#3fd9a4', blue='#2f8cff', violet='#8a5cf6', pink='#ff77b7', cream='#fff5e2', navy='#22305c', white='#ffffff', sky='#8fdcff', hot='#ff4f9e')
LOD = .78  # segment density of every round thing
parts = {}  # part name -> [(verts, faces, colour name)]


def lin(name): h = PAL[name].lstrip('#'); c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def add(part, col, V, F): V = np.asarray(V, float); parts.setdefault(part, []).append((V, F, col)); return V


def frame(d): d = np.asarray(d, float); d = d / np.linalg.norm(d); h = np.array([0, 0, 1.]) if abs(d[2]) < .9 else np.array([0, 1., 0]); u = np.cross(h, d); u /= np.linalg.norm(u); return u, np.cross(d, u), d


def fillet(P, R, seg=5):
    """round the inner corners of a 2D polyline. R: one radius or a list per inner corner"""
    P = [np.asarray(p, float) for p in P]; out = [P[0]]; R = [R] * (len(P) - 2) if np.isscalar(R) else R
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1:i + 2]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u / lu, v / lv; th = math.acos(np.clip(u @ v, -1, 1)); r = R[i - 1]
        if r <= 0 or th > 3.1: out.append(b); continue
        t = min(r / math.tan(th / 2), lu * .49, lv * .49); r = t * math.tan(th / 2); m = (u + v) / np.linalg.norm(u + v); o = b + m * (r / math.sin(th / 2)); p0, p1 = b + u * t - o, b + v * t - o
        a0 = math.atan2(p0[1], p0[0]); da = (math.atan2(p1[1], p1[0]) - a0 + math.pi) % (2 * math.pi) - math.pi; n = max(1, round(seg * abs(da) / 1.57))
        out += [o + r * np.array([math.cos(a0 + da * k / n), math.sin(a0 + da * k / n)]) for k in range(n + 1)]
    out.append(P[-1]); q = [out[0]]
    for p in out[1:]:
        if np.linalg.norm(p - q[-1]) > .02: q.append(p)
    return np.array(q)


def rings(part, col, R, closed=False, caps=(True, True)):
    """quad strip over equal rings. End rings may be capped by one n-gon"""
    n = len(R[0]); m = len(R); F = [(i * n + k, i * n + (k + 1) % n, ((i + 1) % m) * n + (k + 1) % n, ((i + 1) % m) * n + k) for i in range(m - (not closed)) for k in range(n)]
    if not closed:
        if caps[0]: F.append(tuple(range(n))[::-1])
        if caps[1]: F.append(tuple(range((m - 1) * n, m * n)))
    return add(part, col, np.concatenate(R), F)


def lathe(part, col, p0, axis, prof, n=40, r=0, seg=5, closed=False, scallop=None):
    """spin (distance, radius) points about an axis. r rounds the corners, scallop = (count, depth, t0, t1) for grippy knobs"""
    u, w, d = frame(axis); p0 = np.asarray(p0, float)
    n = round(n * LOD); seg = max(3, round(seg * .75))
    if closed: r = [r] * len(prof) if np.isscalar(r) else (list(r) + [r[-1]] * len(prof))[:len(prof)]; r = r[1:] + r[:1]; q = np.array(prof, float); q = fillet([(q[0] + q[1]) / 2, *q[1:], q[0], (q[0] + q[1]) / 2], r, seg)[:-1]
    else: q = fillet(prof, r, seg)
    a = np.arange(n) * 2 * math.pi / n; R = []
    for t, rr in q:
        k = rr
        if scallop and scallop[2] < t < scallop[3]: k = rr - scallop[1] * (.5 + .5 * np.cos(a * scallop[0]))
        R.append(p0 + d * t + np.outer(np.cos(a) * k, u) + np.outer(np.sin(a) * k, w))
    e = [abs(q[0][1]) < .3, abs(q[-1][1]) < .3]
    for i, z in ((0, e[0]), (-1, e[1])):
        if z: q[i][1] = .3; R[i] = p0 + d * q[i][0] + np.outer(np.cos(a) * .3, u) + np.outer(np.sin(a) * .3, w)
    return rings(part, col, R, closed)


def torus(part, col, c, axis, R, r, n=44, m=14, flat=1.):  # flat stretches the tube along the axis
    n = round(n * LOD); m = round(m * LOD); u, w, d = frame(axis); A = np.arange(n) * 2 * math.pi / n; b = np.arange(m) * 2 * math.pi / m
    return rings(part, col, [np.asarray(c) + d * math.sin(q) * r * flat + np.outer(np.cos(A), u) * (R + math.cos(q) * r) + np.outer(np.sin(A), w) * (R + math.cos(q) * r) for q in b], True)


def ball(part, col, c, r, n=28, m=16, sq=(1, 1, 1), axis=(0, 0, 1)):
    n = round(n * LOD); m = round(m * LOD); u, w, d = frame(axis); R = []; A = np.arange(n) * 2 * math.pi / n
    for k in range(m + 1): q = math.pi * k / m; s = max(math.sin(q), .015); R.append(np.asarray(c) + (np.outer(np.cos(A) * s * sq[0], u) + np.outer(np.sin(A) * s * sq[1], w) - d * math.cos(q) * sq[2]) * r)
    return rings(part, col, R)


def sweep(part, col, keys, n=40, m=36, e=2.5, dome=(1, 1), up=(1, 0, 0)):
    """soft superellipse skin along a spline. keys: [(x,y,z, half width, half height[, exponent])], ends closed by domes (length as share of half height)"""
    n = 4 * round(n * LOD / 4); m = max(6, round(m * .6))
    K = np.array([list(k) + [e] * (6 - len(k)) for k in keys], float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K[:, :3], axis=0), axis=1))]; f = PchipInterpolator(L, K) if len(K) > 2 else (lambda t: K[0] + (K[-1] - K[0]) * (np.asarray(t)[..., None] / L[-1])); T = L[-1]
    d0, d1 = dome[0] * K[0, 4], dome[1] * K[-1, 4]; q = np.linspace(0, 1, 6); ts = np.r_[d0 * (1 - np.cos(q * 1.5708)), np.linspace(d0, T - d1, m)[1:-1], T - d1 + d1 * np.sin(q * 1.5708)]; th = np.arange(n) * 2 * math.pi / n; R = []
    for t in ts:
        k = f(t); a, b = f(max(0, t - .5)), f(min(T, t + .5)); d = b[:3] - a[:3]; d /= np.linalg.norm(d); x = np.array(up, float); x -= d * (x @ d); x /= np.linalg.norm(x); y = np.cross(d, x); s = 1.
        if t < d0: s = math.sqrt(max(1e-4, 1 - (1 - t / d0) ** 2))
        elif t > T - d1: s = math.sqrt(max(1e-4, 1 - ((t - T + d1) / d1) ** 2))
        c, si = np.cos(th), np.sin(th); X = np.sign(c) * np.abs(c) ** (2 / k[5]) * k[3] * s; Y = np.sign(si) * np.abs(si) ** (2 / k[5]) * k[4] * s; R.append(k[:3] + np.outer(X, x) + np.outer(Y, -y))
    return rings(part, col, R)


def badge(part, col, outline, c, nrm, up, h=3., r=1.6, bend=None):
    """puffy sticker: 2D outline raised along nrm. bend(P) may drop points on to a curved body"""
    d = np.asarray(nrm, float); d /= np.linalg.norm(d); v = np.asarray(up, float); v -= d * (v @ d); v /= np.linalg.norm(v); u = np.cross(v, d); P = np.array(outline, float); n = len(P)
    t = np.roll(P, -1, 0) - np.roll(P, 1, 0); no = np.stack([t[:, 1], -t[:, 0]], 1); no /= np.linalg.norm(no, axis=1)[:, None]; R = []
    for ins, hh in [(0, -3), (0, h - r)] + [(r * (1 - math.cos(q)), h - r + r * math.sin(q)) for q in (.4, .8, 1.2, 1.57)]:
        q = P - no * ins; W = np.asarray(c) + np.outer(q[:, 0], u) + np.outer(q[:, 1], v)
        if bend: W = bend(W)
        R.append(W + d * hh)
    return rings(part, col, R)


def star(r, k=.52, n=5, seg=6, rot=90):  # five fat rounded points
    out = []; P = [np.array([math.cos(a), math.sin(a)]) * (r if i % 2 == 0 else r * k) for i in range(2 * n) for a in [math.radians(rot + 180 * i / n)]]
    for i, p in enumerate(P):
        a, b = P[i - 1], P[(i + 1) % len(P)]; w = .42 if i % 2 == 0 else .3
        for t in np.linspace(0, 1, seg): q0, q1 = p + (a - p) * w, p + (b - p) * w; out.append((1 - t) ** 2 * q0 + 2 * t * (1 - t) * p + t * t * q1)
    return out
def circle(r, n=28): return [(r * math.cos(a), r * math.sin(a)) for a in np.arange(n) * 2 * math.pi / n]
def pill(l, r, n=8): return [(sx * (l - r) + r * math.cos(a), r * math.sin(a)) for sx, a0 in ((1, -1.5708), (-1, 1.5708)) for a in a0 + np.linspace(0, math.pi, n)]




def mesh(name, pcs):
    V, F, C, o = [], [], [], 0
    for v, f, c in pcs: V.append(v); F += [tuple(int(i) + o for i in q) for q in f]; C.append(np.repeat((lin(c) if isinstance(c, str) else np.asarray(c))[None], len(v), 0) if isinstance(c, str) or np.ndim(c) == 1 else c); o += len(v)
    me = bpy.data.meshes.new(name); me.from_pydata((np.concatenate(V) * S).tolist(), [], F); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return ob, np.concatenate(C)


def occlusion(P, Nn, trees, dist=.05, rays=40):
    """hemisphere visibility per point, near hits count most"""
    g = np.arange(rays) + .5; z = np.sqrt(1 - g / rays); r = np.sqrt(g / rays); a = g * 2.399963; D = np.stack([r * np.cos(a), r * np.sin(a), z], 1); out = np.ones(len(P))
    for i in range(len(P)):
        u, w, d = frame(Nn[i]); o = Vector(P[i] + d * .0006); s = 0.; dirs = D @ np.stack([u, w, d])
        for q in dirs:
            v = Vector(q); b = dist
            for t in trees:
                h = t.ray_cast(o, v, b)
                if h[3] is not None: b = h[3]
            s += min(1, b / dist) ** .7
        out[i] = s / rays
    return out


def paint(ob, C, trees, strength=.8, dist=.05):
    """write colour x occlusion. Shade gets richer, not dirtier: dark areas keep their hue"""
    me = ob.data; n = len(me.vertices); P = np.empty(n * 3); me.vertices.foreach_get('co', P); Nn = np.array([v.normal for v in me.vertices]); ao = 1 - (1 - occlusion(P.reshape(-1, 3), Nn, trees, dist)) * strength; ao = ao[:, None]
    c = np.clip(C, .004, 1) ** (1 + (1 - ao) * .75) * (.22 + .78 * ao); a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[c, np.ones(n)].astype(np.float32).ravel()); me.color_attributes.active_color = a; return ao


def tree(ob): return BVHTree.FromPolygons([v.co for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons])
def tris(ob): return len(ob.data.polygons)
