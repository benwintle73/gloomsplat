# Toy modelling kit: rounded solids with exact normals, built as plain numpy arrays. Metres, +Y up (three.js axes).
# Every primitive returns a B (bag of triangles). Compose with b.add(child, at, rot, s). Colours are sRGB hex, stored linear.
import numpy as np, math
PI = math.pi
DET = [1.]  # detail: 1 = things at real size, more for small toys that get enlarged, less for far scenery
cap = lambda seg, r, a=4.5, b=13.5: max(5, min(seg, round(DET[0] * (a + b * math.sqrt(max(r, 0))))))  # small round things need fewer sides
PAL = dict(coral='#ff5a4e', orange='#ff9a2e', yellow='#ffd23c', mint='#3fd9a4', blue='#2f8cff', violet='#8a5cf6', pink='#ff77b7', cream='#fff9ec', navy='#22305c',
           sky='#8fd6ff', lilac='#c9b2ff', peach='#ffc6a1', lemon='#ffeb9a', blush='#ffc2de', sea='#a8f0d6', teal='#19b8c4', red='#f03e46', green='#5cc95a', wood='#f0c58e', white='#ffffff', leaf='#7fd66b', grass='#a5e07c')
def lin(h):
    if not isinstance(h, str): return np.asarray(h, float)
    h = PAL.get(h, h); c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def mix(a, b, t): return lin(a) * (1 - t) + lin(b) * t
def rot3(r):  # degrees, applied Z then X then Y
    x, y, z = np.radians(r); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
# atlas regions (x0, y0, x1, y1) in 0..1 with v down, see level_tex.py
WHITE = (.985, .985); REG = dict(wood=(0, 0, .5, .25), dots=(.5, 0, .75, .25), cloth=(.75, 0, 1, .25), screen=(0, .25, .25, .5), screen2=(.25, .25, .5, .5), face=(.5, .25, .75, .5), face2=(.75, .25, 1, .5),
           book0=(0, .5, .25, .75), book1=(.25, .5, .5, .75), book2=(.5, .5, .75, .75), gauge=(.75, .5, 1, .75), eye=(0, .75, .125, .875), swirl=(.25, .75, .5, 1), stars=(.5, .75, .75, 1), check=(.125, .75, .25, .875))

class B:
    def __init__(s): s.parts = []  # [P, N, C, U, F, mat]
    def tri(s, P, N, F, col='cream', mat='gloss', uv=None):
        P, N, F = np.asarray(P, float), np.asarray(N, float), np.asarray(F, int).reshape(-1, 3)
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; g = np.cross(b - a, c - a); keep = np.linalg.norm(g, axis=1) > 1e-9; F, g = F[keep], g[keep]
        bad = (g * N[F].sum(1)).sum(1) < 0; F[bad] = F[bad][:, ::-1]  # winding always follows the normals
        C = lin(col); C = np.broadcast_to(C, P.shape).copy(); U = np.broadcast_to(np.array(WHITE), (len(P), 2)).copy() if uv is None else np.asarray(uv, float)
        s.parts.append([P, N, C, U, F, mat]); return s
    def add(s, o, at=(0, 0, 0), rot=(0, 0, 0), sc=1, mat=None):
        R = rot3(rot); k = np.broadcast_to(np.asarray(sc, float), 3); flip = np.prod(k) < 0
        for P, N, C, U, F, m in o.parts:
            n = N / k; n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); s.parts.append([(P * k) @ R.T + np.asarray(at, float), n @ R.T, C.copy(), U.copy(), F[:, ::-1].copy() if flip else F.copy(), mat or m])
        return s
    def tint(s, f):  # f(P, N, C) -> C
        for p in s.parts: p[2] = np.asarray(f(p[0], p[1], p[2]), float)
        return s
    def shade(s, lo, hi, y0, y1): return s.tint(lambda P, N, C: C * (lo + (hi - lo) * np.clip((P[:, 1:2] - y0) / (y1 - y0), 0, 1)))  # soft vertical gradient
    def tris(s): return sum(len(p[4]) for p in s.parts)
    def bounds(s): A = np.concatenate([p[0] for p in s.parts]); return A.min(0), A.max(0)
def grid(nr, nc, close=False): i, j = np.meshgrid(np.arange(nr - 1), np.arange(nc if close else nc - 1), indexing='ij'); a = i * nc + j; b = i * nc + (j + 1) % nc; return np.concatenate([np.stack([a, b, b + nc], -1).reshape(-1, 3), np.stack([a, b + nc, a + nc], -1).reshape(-1, 3)])
def region(name, u, v): x0, y0, x1, y1 = REG[name]; e = .004; return np.stack([x0 + e + np.clip(u, 0, 1) * (x1 - x0 - 2 * e), y0 + e + (1 - np.clip(v, 0, 1)) * (y1 - y0 - 2 * e)], 1)

def rbox(sx, sy, sz, r=.1, seg=2, col='cream', mat='gloss', split=(0, 0, 0), tex=None, skip=''):
    """Rounded box centred at the origin. split = extra cuts across the flat spans (for baked light). skip='b' drops the underside."""
    split = (0, 0, 0) if DET[0] < .7 and sx * sy * sz < 60 else split; seg = 1 if r * DET[0] < .125 or DET[0] < .8 else min(seg, 2) if r * DET[0] < .2 else seg; h = np.array([sx, sy, sz]) / 2; r = min(r, *(h * .999)); i = h - r; col_ = []
    sg = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for q in range(4):
        for k in range(seg + 1): a = (q + k / seg) * PI / 2; col_.append((math.cos(a), math.sin(a), sg[q][0], sg[q][1]))
        n = split[0] if q % 2 == 0 else split[2]; c = col_[-1]; d = sg[(q + 1) % 4]
        for k in range(1, n + 1): t = k / (n + 1); col_.append((c[0], c[1], c[2] + (d[0] - c[2]) * t, c[3] + (d[1] - c[3]) * t))
    A = np.array(col_); rows = [(-PI / 2 + PI / 2 * k / seg, -1) for k in range(seg + 1)] + [(0, -1 + 2 * k / (split[1] + 1)) for k in range(1, split[1] + 1)] + [(PI / 2 * k / seg, 1) for k in range(seg + 1)]
    if 'b' in skip: rows = rows[1:]
    P, N = [], []
    for la, sy_ in rows:
        c, s_ = math.cos(la), math.sin(la); n = np.stack([A[:, 0] * c, np.full(len(A), s_), A[:, 1] * c], 1); P.append(np.stack([A[:, 2] * i[0], np.full(len(A), sy_ * i[1]), A[:, 3] * i[2]], 1) + n * r); N.append(n)
    m = len(A); F = [grid(len(rows), m, True)]; P, N = np.concatenate(P), np.concatenate(N); nb = len(P); caps = [(len(rows) - 1, 1)] + ([(0, -1)] if 'b' not in skip else [])
    if split[0] and split[2]:  # gridded lids
        for ri, sy_ in caps:
            gx, gz = np.meshgrid(np.linspace(-i[0], i[0], split[0] + 2), np.linspace(-i[2], i[2], split[2] + 2), indexing='ij'); q = np.stack([gx.ravel(), np.full(gx.size, sy_ * h[1]), gz.ravel()], 1); F.append(grid(*gx.shape) + len(P)); P = np.concatenate([P, q]); N = np.concatenate([N, np.tile([0, sy_, 0], (len(q), 1))])
    else:
        for ri, sy_ in caps:
            k = np.arange(m); F.append(np.stack([np.full(m, len(P)), ri * m + k, ri * m + (k + 1) % m], 1)); P = np.concatenate([P, [[0, sy_ * h[1], 0]]]); N = np.concatenate([N, [[0, sy_, 0]]])
    uv = None
    if tex:
        sz_ = np.array([sx, sy, sz]); L = int(np.argmax(sz_)); o = [k for k in range(3) if k != L]; u = P[:, L] / sz_[L] + .5; v = (P[:, o[0]] + P[:, o[1]]) / max(sz_[o[0]] + sz_[o[1]], 1e-6) + .5; uv = region(tex, u * min(1, sz_[L] / 2.4), v * min(1, sz_[o].sum() / 1.2))
    return B().tri(P, N, np.concatenate(F), col, mat, uv)
def round_prof(pts, r, n=3):  # rounds the inner corners of an (r, y) profile
    pts = [np.array(p, float) for p in pts]; rr = r if isinstance(r, (list, tuple)) else [r] * len(pts); out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); k = min(rr[i], lu * .49, lv * .49)
        if k < 1e-4: out += [b, b]; continue
        p, q = b + u / lu * k, b + v / lv * k
        for t in np.linspace(0, 1, n + 1): out.append((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q)
    return np.array(out + [pts[-1]])
def lathe(prof, seg=16, col='cream', mat='gloss', a0=0, a1=360, colf=None, crease=50):
    """Spin an (r, y) profile (bottom to top, outside on the right) about Y. colf(i) colours whole angular sectors (split verts)."""
    pr = np.asarray(prof, float); seg = seg if colf or a1 - a0 < 359 else cap(seg, pr[:, 0].max()); d = np.diff(pr, axis=0); L = np.linalg.norm(d, axis=1); ok = L > 1e-7; pr = pr[np.concatenate([[True], ok])]; d = np.diff(pr, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); R, NN, Fr = [], [], []
    for k in range(len(pr)):
        A, C = n[max(k - 1, 0)], n[min(k, len(n) - 1)]
        if A @ C > math.cos(math.radians(crease)): R.append(pr[k]); NN.append(A + C)
        else: R += [pr[k], pr[k]]; NN += [A, C]
    R, NN = np.array(R), np.array(NN); full = abs(a1 - a0 - 360) < 1e-6; b = B(); sect = [(a0, a1, seg, col)]
    if colf: st = (a1 - a0) / seg; sect = [(a0 + st * i, a0 + st * (i + 1), 1, colf(i)) for i in range(seg)]; full = False
    for s0, s1, sg, c in sect:
        cl = full and not colf; A = np.radians(np.linspace(s0, s1, sg + 1)[:sg if cl else None]); ca, sa = np.cos(A), np.sin(A); P = np.stack([R[:, :1] * ca, np.repeat(R[:, 1:], len(A), 1), R[:, :1] * sa], -1).reshape(-1, 3); N = np.stack([NN[:, :1] * ca, np.repeat(NN[:, 1:], len(A), 1), NN[:, :1] * sa], -1).reshape(-1, 3); b.tri(P, N, grid(len(R), len(A), cl), c, mat)
    return b
def cyl(r, h, bev=.03, seg=16, col='cream', mat='gloss', n=2, r2=None, bottom=False, **k):  # stands on y=0
    r2 = r if r2 is None else r2; p = [(0, 0), (r, 0), (r2, h), (0, h)] if bottom else [(r - bev, 0), (r, bev), (r2, h), (0, h)]; return lathe(round_prof(p, bev, n), seg, col, mat, **k)
def cone(r, h, tip=.05, seg=16, col='cream', mat='gloss', **k): return lathe(round_prof([(0, 0), (r, 0), (tip * .6, h), (0, h)], [0, r * .18, tip, 0], 3), seg, col, mat, **k)
def ball(r, seg=16, rings=None, col='cream', mat='gloss', colf=None, y0=-90, **k): seg = seg if colf else cap(seg, r, 2.5, 19); rings = max(3, min(rings or seg, seg // 2 + 1)); rings = max(2, rings // 2 + 1) if y0 == 0 else rings; a = np.radians(np.linspace(y0, 90, rings + 1)); return lathe(np.stack([np.cos(a) * r, np.sin(a) * r], 1), seg, col, mat, colf=colf, crease=80, **k)
def torus(R, r, seg=24, rs=8, col='cream', mat='gloss', **k): rs = cap(rs, r, 3.5, 8); a = np.linspace(-PI, PI, rs + 1); return lathe(np.stack([R + np.cos(a) * r, np.sin(a) * r], 1), seg, col, mat, crease=80, **k)  # lies flat
def tube(path, r, seg=10, col='cream', mat='gloss', caps=True, colf=None, closed=False, ell=1.):
    p = np.asarray(path, float); n = len(p); seg = cap(seg, float(np.max(r))); rr = np.broadcast_to(np.asarray(r, float), n); T = np.gradient(p, axis=0) if not closed else np.roll(p, -1, 0) - np.roll(p, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], [0, 1, 0]); u = np.cross(T[0], [1, 0, 0]) if np.linalg.norm(u) < 1e-3 else u; u /= np.linalg.norm(u); P, N = [], []; A = np.linspace(0, 2 * PI, seg, endpoint=False)
    for k in range(n):
        u = u - T[k] * (u @ T[k]); u /= np.linalg.norm(u); v = np.cross(T[k], u); d = np.cos(A)[:, None] * u + np.sin(A)[:, None] * v * ell; P.append(p[k] + d * rr[k]); N.append(np.cos(A)[:, None] * u * ell + np.sin(A)[:, None] * v)
    b = B()
    if colf:
        for k in range(n if closed else n - 1): j = (k + 1) % n; b.tri(np.concatenate([P[k], P[j]]), np.concatenate([N[k], N[j]]), grid(2, seg, True), colf(k), mat)
    else:
        if closed: P.append(P[0]); N.append(N[0])
        b.tri(np.concatenate(P), np.concatenate(N), grid(len(P), seg, True), col, mat)
    if caps and not closed:
        for k, s_ in ((0, -1), (n - 1, 1)): # domed ends
            c = colf(0 if k == 0 else n - 2) if colf else col; Q, M = [P[k]], [N[k]]
            for t in ((.5, .85) if np.max(rr) * DET[0] > .09 else (.6,)): Q.append(p[k] + (P[k] - p[k]) * math.cos(t * PI / 2) + T[k] * s_ * rr[k] * math.sin(t * PI / 2)); M.append(N[k] * math.cos(t * PI / 2) + T[k] * s_ * math.sin(t * PI / 2))
            e = len(Q) - 1; f = grid(e + 1, seg, True); q = np.arange(seg); f = np.concatenate([f, np.stack([np.full(seg, (e + 1) * seg), e * seg + q, e * seg + (q + 1) % seg], 1)]); b.tri(np.concatenate(Q + [[p[k] + T[k] * s_ * rr[k]]]), np.concatenate(M + [[T[k] * s_]]), f, c, mat)
    return b
def arc(R, a0, a1, n, c=(0, 0, 0)): a = np.radians(np.linspace(a0, a1, n)); return np.stack([c[0] + np.cos(a) * R, c[1] + np.sin(a) * R, np.full(n, float(c[2]))], 1)

# ---- outlines (unit size, counter-clockwise in xy) and puffy reliefs
def chaikin(p, n=2):
    p = np.asarray(p, float)
    for _ in range(n): q = np.roll(p, -1, 0); p = np.stack([p * .75 + q * .25, p * .25 + q * .75], 1).reshape(-1, 2)
    return p
def o_star(k=5, inn=.52, rnd=1): a = np.arange(2 * k) * PI / k + PI / 2; r = np.where(np.arange(2 * k) % 2 == 0, 1.12, inn * 1.02); return chaikin(np.stack([np.cos(a) * r, np.sin(a) * r], 1), rnd)
def o_circ(n=16, r=1): a = np.arange(n) * 2 * PI / n; return np.stack([np.cos(a), np.sin(a)], 1) * r
def o_heart(n=18): t = np.arange(n) * 2 * PI / n; return np.stack([-16 * np.sin(t) ** 3, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t) + 2.4], 1) / 16.5
def o_moon(n=7): a = np.radians(np.linspace(55, 305, n + 3)); b = np.radians(np.linspace(282, 78, n)); return np.concatenate([np.stack([np.cos(a), np.sin(a)], 1), np.stack([.42 + np.cos(b) * .74, np.sin(b) * .74], 1)]) + [.12, 0]
def o_cloud(): return blob([(-.55, -.12, .4), (-.12, .2, .52), (.42, .06, .44), (.72, -.2, .3), (0, -.3, .3), (-.8, -.28, .24)], flat=-.5, n=36)
def o_flower(k=6, n=30): t = np.arange(n) * 2 * PI / n; r = .78 + .22 * np.cos(k * t); return np.stack([np.cos(t) * r, np.sin(t) * r], 1)
def o_gear(k=8): a = []; [a.extend([((i - .3) / k, .78), ((i - .2) / k, 1.02), ((i + .2) / k, 1.02), ((i + .3) / k, .78)]) for i in range(k)]; a = np.array(a); return chaikin(np.stack([np.cos(a[:, 0] * 2 * PI) * a[:, 1], np.sin(a[:, 0] * 2 * PI) * a[:, 1]], 1), 0)
def o_rrect(w, h, r, n=3): c = [(w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)]; return np.array([(x + math.cos(math.radians(a + 90 * k / n)) * r, y + math.sin(math.radians(a + 90 * k / n)) * r) for x, y, a in c for k in range(n + 1)])
def blob(cs, flat=None, n=24):  # outline of a union of circles seen from its middle
    out = []; 
    for a in np.arange(n) * 2 * PI / n:
        d = np.array([math.cos(a), math.sin(a)]); best = .1
        for x, y, r in cs: b = d @ [x, y]; q = b * b - (x * x + y * y - r * r); best = max(best, b + math.sqrt(q)) if q > 0 else best
        p = d * best; out.append(p if flat is None else (p[0], max(p[1], flat)))
    p = np.array(out); return p * .75 + np.roll(p, 1, 0) * .125 + np.roll(p, -1, 0) * .125
def earclip(p):
    n = len(p); ix = list(range(n)); out = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); g = 0
    while len(ix) > 3 and g < 4000:
        g += 1; best = None
        for k in range(len(ix)):
            a, b, c = ix[k - 1], ix[k], ix[(k + 1) % len(ix)]; ar = cr(p[a], p[b], p[c])
            if ar <= 1e-12: continue
            if any(cr(p[a], p[b], p[q]) >= 0 and cr(p[b], p[c], p[q]) >= 0 and cr(p[c], p[a], p[q]) >= 0 for q in ix if q not in (a, b, c)): continue
            s = np.linalg.norm(p[a] - p[c])
            if best is None or s < best[0]: best = (s, k, a, b, c)
        if best is None: break
        out.append(best[2:]); ix.pop(best[1])
    return out + [tuple(ix)] if len(ix) == 3 else out or [(0, 0, 0)]
def halve(o):  # half the points: merge whichever neighbours sit closer, so star tips and corners survive
    r = np.roll(o, -1, 0); k = int(np.linalg.norm((r - o)[1::2], axis=1).sum() < np.linalg.norm((r - o)[::2], axis=1).sum()); return (o[k::2] + r[k::2]) / 2
def puff(o, s, d, bev=None, col='yellow', mat='gloss', seg=1, back=False, tex=None):
    """Outline o scaled by s, raised d along +z with a rounded rim (z from 0 to d)."""
    o = np.asarray(o, float); o = halve(o) if DET[0] < .7 and len(o) >= 16 and len(o) % 2 == 0 and s <= 1.2 else o[::2] if len(o) >= 14 and len(o) % 2 == 0 and s * DET[0] < .15 and np.ptp(np.linalg.norm(o, axis=1)) < .3 else o; o = o * s; o = o[::-1] if (o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]).sum() < 0 else o; bev = min(d * .9, s * .13) if bev is None else bev; e0 = o - np.roll(o, 1, 0); e1 = np.roll(o, -1, 0) - o; n0 = np.stack([e0[:, 1], -e0[:, 0]], 1); n1 = np.stack([e1[:, 1], -e1[:, 0]], 1); n0 /= np.linalg.norm(n0, axis=1)[:, None] + 1e-9; n1 /= np.linalg.norm(n1, axis=1)[:, None] + 1e-9; n = n0 + n1; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
    P, N = [np.c_[o, np.zeros(len(o))]], [np.c_[n, np.zeros(len(o))]]
    for k in range(seg + 1): a = PI / 2 * k / seg; P.append(np.c_[o - n * bev * (1 - math.cos(a)), np.full(len(o), d - min(bev, d) + min(bev, d) * math.sin(a))]); N.append(np.c_[n * math.cos(a), np.full(len(o), math.sin(a))])
    if d - min(bev, d) < .4 * d or d < .06: P.pop(0); N.pop(0); P[0][:, 2] = 0; N[0][:, 2] += .35
    top = P[-1][:, :2]; m = len(o); k = np.arange(m); c = top.mean(0); a_, b_ = top - c, np.roll(top, -1, 0) - c; F = [grid(len(P), m, True)]
    if (a_[:, 0] * b_[:, 1] - a_[:, 1] * b_[:, 0]).min() > 1e-7 and m > 8: F.append(np.stack([np.full(m, len(P) * m), (len(P) - 1) * m + k, (len(P) - 1) * m + (k + 1) % m], 1)); P.append([[*c, d]]); N.append([[0, 0, 1.]])  # fan from the middle shades evenly
    else: F.append(np.array(earclip(top)) + (len(P) - 1) * m)
    if back: F.append(np.array(earclip(o)) + sum(map(len, P))); P.append(np.c_[o, np.zeros(len(o))]); N.append(np.tile([0, 0, -1.], (len(o), 1)))
    P, N = np.concatenate(P), np.concatenate(N); uv = None
    if tex: lo, hi = o.min(0), o.max(0); q = (P[:, :2] - lo) / (hi - lo); uv = region(tex, q[:, 0], q[:, 1])
    return B().tri(P, N, np.concatenate(F), col, mat, uv)
def solid(o, s, d, bev=None, col='yellow', mat='gloss', seg=2): b = B(); h = puff(o, s, d / 2, bev, col, mat, seg); return b.add(h).add(h, rot=(0, 180, 0), sc=(-1, 1, 1)) if True else b  # two-sided, centred on z=0
def quad(w, h, tex, col='white', mat='gloss'): return B().tri([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]], [[0, 0, 1]] * 4, [[0, 1, 2], [0, 2, 3]], col, mat, region(tex, np.array([0, 1, 1, 0.]), np.array([0, 0, 1, 1.])))
