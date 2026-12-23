# Fits Pip's glove to the blasters: voxelises the toy around each contact, seats the palm, then solves finger joints so each finger rests on the
# surface without sinking in. Writes assets/models/weapons.json (hand poses, anchors, jar shape, skeleton) in three.js axes.
import sys, json
from weapons_lib import *
import weapons_squeeze as SQ, weapons_bubble as BB, weapons_hands as H
from mathutils import Matrix
from scipy.ndimage import distance_transform_edt, map_coordinates
from scipy.optimize import minimize
C3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); VOX = 2.


class Field:  # signed distance (mm) of a set of closed solids inside a box
    def __init__(s, pcs, c, half):
        s.lo = np.array(c, float) - half; n = (2 * np.array(half) / VOX).astype(int) + 1; occ = np.zeros(n, bool); hi = s.lo + n * VOX; ys = s.lo[1] + np.arange(n[1]) * VOX + .013; zs = s.lo[2] + np.arange(n[2]) * VOX + .017
        for v, f, _ in pcs:
            a, b = v.min(0), v.max(0)
            if (b < s.lo).any() or (a > hi).any(): continue
            t = BVHTree.FromPolygons(v.tolist(), [tuple(int(i) for i in q) for q in f])
            for j in np.where((ys >= a[1]) & (ys <= b[1]))[0]:
                for k in np.where((zs >= a[2]) & (zs <= b[2]))[0]:
                    x = a[0] - 1; hits = []
                    while len(hits) < 24:
                        h = t.ray_cast(Vector((x, ys[j], zs[k])), Vector((1, 0, 0)))
                        if h[0] is None: break
                        hits.append(h[0].x); x = h[0].x + .01
                    for q in range(0, len(hits) - 1, 2): i0, i1 = [int(np.ceil((w - s.lo[0]) / VOX)) for w in hits[q:q + 2]]; occ[max(i0, 0):max(i1, 0), j, k] = True
        s.d = ((distance_transform_edt(~occ) - distance_transform_edt(occ)) * VOX).astype(np.float32)
    def __call__(s, P): return map_coordinates(s.d, ((P - s.lo) / VOX).T, order=1, mode='nearest')


def fk(n, a):
    s = H.SK[n]; J = s['J']; R = H.rot(s['ab'], a[1]) @ H.rot(s['ax'], a[0]); p = J[0]; out = [p]
    for k, f in enumerate((0, a[2], a[3])): R = R @ H.rot(s['ax'], f) if k else R; p = p + R @ (J[k + 1] - J[k]); out.append(p)
    return np.array(out)
def lims(n):
    if n == 'thumb': return [(-28, 34), (-38, 30), (-14, 42), (-22, 50)]
    r = H.REST[H.FING.index(n)]; return [(-r[0] - 12, 80 - r[0]), (-9, 9), (-r[1], 92 - r[1]), (-r[2], 60 - r[2])]
def solve(field, M, tips=None, want=1.):
    pose, pen = {}, 0
    for n in H.ALL:
        r = H.SK[n]['r']; L = lims(n); ts = np.linspace(0, 1, 5); tgt = (tips or {}).get(n)
        def pts(a): J = fk(n, a) @ M[:3, :3].T + M[:3, 3]; return np.concatenate([J[k] + (J[k + 1] - J[k]) * ts[:, None] for k in range(3)]), np.concatenate([r[k] + (r[k + 1] - r[k]) * ts for k in range(3)])
        def cost(a):
            b = np.clip(a, [l[0] for l in L], [l[1] for l in L]); P, R = pts(b); g = field(P) - R * .93; c = 40 * np.sum(np.minimum(g, 0) ** 2) + 60 * np.sum((a - b) ** 2)
            c += 4 * np.sum((P[-1] - tgt) ** 2) if tgt is not None else want * (np.sum(np.clip(g[5:], 0, 60) ** 2) * .12 + np.clip(g[-1], 0, 60) ** 2 * .4)
            return c + .02 * np.sum((b - np.array([0, 0, 0, b[2] * .5])) ** 2) + .25 * b[1] ** 2 * (n != 'thumb')
        best = min((minimize(cost, x0, method='Nelder-Mead', options=dict(maxiter=700, xatol=.05, fatol=.01)) for x0 in ((-25, 0, -20, -8), (0, 0, 0, 0), (25, 0, 20, 5), (-10, 0, 40, 20), (5, 15, 5, 5), (5, -15, 5, 5))), key=lambda q: q.fun)
        a = np.clip(best.x, [l[0] for l in L], [l[1] for l in L]); P, R = pts(a); g = field(P) - R; pose[n] = [round(float(v), 2) for v in a]; pen = min(pen, g.min()); print(f'   {n:7s}', pose[n], 'gap tip %.1f min %.1f' % (g[-1], g.min()))
    return pose, pen
PALM = np.array([(18, 64, -20), (0, 66, -18), (-18, 60, -19), (14, 44, -22), (0, 44, -20), (-16, 40, -21), (20, 30, -27), (0, 26, -21), (-16, 22, -24)], float)
def seat(field, M, dof, press=1.2, wk=.06):  # slide and roll a little so the palm lies on the surface
    c0 = np.array([0, 54, -18.])
    def mat(q): R = H.rot((1, 0, 0), q[3]) @ H.rot((0, 1, 0), q[4]) @ H.rot((0, 0, 1), q[5]); N = np.eye(4); N[:3, :3] = M[:3, :3] @ R; N[:3, 3] = M[:3, 3] + M[:3, :3] @ (c0 - R @ c0 + np.array(q[:3])); return N
    def cost(q): N = mat(q); g = field(PALM @ N[:3, :3].T + N[:3, 3]) + press; return 6 * np.sum(np.minimum(g, 0) ** 2) + np.sum(np.sort(np.clip(g, 0, 30))[:6] ** 2) * .5 + np.sum((np.array(q) / np.array(dof)) ** 2) * wk
    r = minimize(cost, np.zeros(6), method='Powell', options=dict(maxiter=60)); print('   seat', np.round(r.x, 1), 'cost %.1f' % r.fun); return mat(r.x)
def basis(f, back, at, canon, right=False):
    """f finger direction, back = back-of-hand direction; canonical point `canon` lands on toy point `at`"""
    f = np.array(f, float); f /= np.linalg.norm(f); b = np.array(back, float); b -= f * (b @ f); b /= np.linalg.norm(b); x = np.cross(f, b); M = np.eye(4); M[:3, 0] = -x if right else x; M[:3, 1] = f; M[:3, 2] = b; M[:3, 3] = np.array(at, float) - M[:3, :3] @ np.array(canon, float); return M
def export(M, pose, right=False): R = M[:3, :3] @ np.diag([-1, 1, 1]) if right else M[:3, :3]; q = Matrix((C3 @ R @ C3.T).tolist()).to_quaternion(); p = C3 @ M[:3, 3] * S; return dict(p=[round(float(v), 5) for v in p], q=[round(v, 5) for v in (q.x, q.y, q.z, q.w)], f=pose)


def run():
    only = sys.argv[1:]; path = f'{OUT}/weapons.json'; old = json.load(open(path)) if os.path.exists(path) else {}; res = old.get('grasps', {})
    def go(name, field, M, right=False, tips=None, dof=(4, 4, 3, 3, 4, 3), press=1.2, want=1., wk=.06):
        if only and name not in only: return
        print(name); field = field(); M = seat(field, M, dof, press, wk) if dof else M; pose, pen = solve(field, M, tips, want); res[name] = export(M, pose, right); res[name]['pen'] = round(float(pen), 2)
    for mod, k in ((SQ, 'sq'), (BB, 'bb')):
        extra = mod.build(); A = mod.ANCHORS; pcs = [p for n, l in parts.items() if n not in ('lens', 'screen', 'cell') for p in l]; y_ = math.radians(20)
        f = (-math.sin(y_), .93 * math.cos(y_), -.28); bk = (math.cos(y_), math.sin(y_), 0)
        go(f'{k}_grip', lambda: Field(pcs, (0, -30, -90), (90, 110, 100)), basis(f, bk, (19, -52, -96), (-4, 56, -20), True), True, tips={'index': (2, 16, -56)}, dof=(4, 4, 3, 2, 3, 2), wk=1.)
        fy = 104 if k == 'sq' else 118; ph, al = math.radians(66), math.radians(38); t = np.array([math.sin(ph), 0, -math.cos(ph)]); f = t * math.cos(al) + np.array([0, math.sin(al), 0]); bk = (-math.cos(ph), 0, -math.sin(ph)); z = -50 if k == 'sq' else -41
        go(f'{k}_fore', lambda: Field(pcs, (0, fy, -10), (110, 130, 110)), basis(f, bk, (-14, fy - 4, z), (0, 58, -20)))
        if k == 'sq':  # palm behind the jar as the player sees it, fingers coming round from the left, so the jar stays in full view
            J, D = SQ.JAR, SQ.JD; r = np.cross((0, 1, 0), D); c = J + D * 62; go('sq_jar', lambda: Field(parts['can'] + parts['glass'], c, (100, 110, 100)), basis(r + D * .12 + np.array([0, -.10, 0]), (0, 1, 0), c + np.array([0, 38, 0]) - r * 6, (0, 58, -20)))
        else:
            go('bb_cell', lambda: Field(parts['cell'], (0, 0, 0), (90, 110, 90)), basis((.45, .80, .30), (-.55, .1, -.8), (0, 0, 0), (12, 96, -42)), dof=None, tips={'thumb': (-13, -14, 22), 'index': (21, 14, 14), 'middle': (12, 28, -6)}, want=.35)
        old.setdefault('anchors', {})[k] = {n: [round(float(v), 5) for v in C3 @ np.array(p) * S] for n, p in A.items()}
        if 'jar' in extra: old['jar'] = dict(p=(C3 @ np.array(extra['jar']['p']) * S).round(5).tolist(), d=(C3 @ np.array(extra['jar']['d'])).round(5).tolist(), glass=[[round(a * S, 5), round(b * S, 5)] for a, b in extra['jar']['glass']])
        else: old['wheel'] = extra['wheel']
    fs = {n: dict(ax=(C3 @ q['ax']).round(5).tolist(), ab=(C3 @ q['ab']).round(5).tolist()) for n, q in H.SK.items()}
    old['grasps'] = res; old['hand'] = dict(fingers=fs); json.dump(old, open(path, 'w'), indent=1); print('saved', path)


if __name__ == '__main__': run()
