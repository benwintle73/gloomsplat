# Builds the whole level: node tools/dev/level/dump_layout.mjs /tmp/l.json && /opt/bl/v/bin/python tools/blender/level_build.py /tmp/l.json [--fast = no light bake] [--lite = phone version]
# Places toys on the collision boxes, bakes soft sky light with colour bounce into the vertex colours (Cycles), writes assets/models/level.glb.bin
import bpy, sys, os, json, struct, gzip, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from level_world import *
from level_ground import build_ground
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets'); FAST, LITE = '--fast' in sys.argv, '--lite' in sys.argv; BASE = DET[0] = .6 if LITE else 1.; t0 = time.time(); log = lambda *a: print(f'{time.time() - t0:5.1f}s', *a, flush=True)
L = json.load(open(sys.argv[1])); BX = L['boxes']; rng = np.random.default_rng(11); S = {}  # S[zone] = static bag
zone = lambda x, z: ('dockW' if x < 0 else 'dockE') if z < -28 else ('hall' if x > 15.8 and z < -1.5 else 'plaza') if z < 4 else ('stackN' if z < 20.2 else 'stackS') if z < 36.6 else 'gate'
def put(o, x, y, z, yaw=0, zn=None, sc=1): S.setdefault(zn or zone(x, z), B()).add(o, (x, y, z), (0, yaw, 0), sc)
DEG = 180 / PI
# ---- toy boxes. Each block of stacks has its own colour family; neighbours never share a style or a body colour
fam = dict(W=[('blue', 'cream', 'yellow', 'coral'), ('mint', 'cream', 'coral', 'yellow'), ('violet', 'lemon', 'pink', 'mint'), ('teal', 'cream', 'yellow', 'pink'), ('cream', 'blue', 'coral', 'mint')],
           M=[('coral', 'cream', 'yellow', 'sky'), ('yellow', 'cream', 'coral', 'blue'), ('orange', 'cream', 'violet', 'yellow'), ('cream', 'coral', 'blue', 'yellow'), ('pink', 'cream', 'violet', 'yellow')],
           E=[('pink', 'cream', 'yellow', 'violet'), ('violet', 'cream', 'yellow', 'pink'), ('mint', 'yellow', 'coral', 'cream'), ('blue', 'cream', 'pink', 'yellow'), ('cream', 'violet', 'orange', 'pink')])
con = [b for b in BX if b['kind'].startswith('container')]; used = []
def covered(b, d):  # is that side against another box?
    for q in con:
        if q is b: continue
        gx, gz = abs(q['x'] - b['x']) - q['hx'] - b['hx'], abs(q['z'] - b['z']) - q['hz'] - b['hz']; same = abs(q['y'] - b['y']) < .5
        if d == '+y' and gx < -.6 and gz < -.6 and q['hx'] * q['hz'] >= b['hx'] * b['hz'] * .8 and 1 < q['y'] - b['y'] < 3: return True
        if same and d[1] == 'x' and gx < .4 and gz < -b['hz'] and (q['x'] > b['x']) == (d[0] == '+'): return True
        if same and d[1] == 'z' and gz < .4 and gx < -b['hx'] and (q['z'] > b['z']) == (d[0] == '+'): return True
    return False
for b in con:
    f = 'W' if b['x'] < -8 else 'E' if b['x'] > 9 else 'M'; near = [u for u in used if abs(u[0]['x'] - b['x']) < 14 and abs(u[0]['z'] - b['z']) < 17 and abs(u[0]['y'] - b['y']) < 4]; best = None
    for st in STYLES:
        for sc_ in fam[f]:
            pen = rng.uniform(0, 1.2) + (2.5 if st == 'crayon' and b['level'] > 0 else 0) + (1.3 if st in ('quilt', 'coach') else 0) + sum(1.5 / (1 + .35 * k) for k, u in enumerate(used[::-1]) if u[1] == st)
            for u in near: d = math.hypot(u[0]['x'] - b['x'], (u[0]['z'] - b['z']) * .3); pen += ((4 if u[1] == st else 0) + (5 if u[2][0] == sc_[0] else 0)) / (1 + d * .3)
            if best is None or pen < best[0]: best = (pen, st, sc_)
    _, st, sc_ = best; used.append((b, st, sc_)); sides = (('+x', '-z'), ('-x', '+z'), ('+z', '+x'), ('-z', '-x')) if b['axis'] == 'x' else [(k, k) for k in SIDE]
    put(toybox(2 * max(b['hx'], b['hz']), st, sc_, list(rng.permutation(SYMS)[:5]), [l for l, w in sides if not covered(b, w)], top=not covered(b, '+y')), b['x'], b['level'] * 2.6 + .005, b['z'], 90 if b['axis'] == 'x' else 0)
log('boxes', sum(S[k].tris() for k in S))
# ---- everything else that has a collider
cnt = {}
for b in BX:
    k = b['kind']; n = cnt[k] = cnt.get(k, -1) + 1; x, z, yaw, h = b['x'], b['z'], b['yaw'] * DEG, 2 * b['hy']
    f = dict(barrier=lambda: bumper(n + n // 3), crate=lambda: block(n), pallets=lambda: books(h, n), drums=lambda: pots(n), spool=lambda: reel(n), bollard=lambda: peg(n), forklift=digger, generator=musicbox, winch=jackbox, rack=shelves, guardbooth=booth, truck=truck, flatbed=cradle).get(k)
    if f: put(f(), x, 0, z, yaw + (90 if k == 'barrier' and b['hx'] < 1 else 0))
    if k == 'mast': put(candy(9.0, .56, .56, 'coral', 'cream', 1.2, r=.26), x, 0, z); put(rbox(.6, .5, .6, .16, 3, 'yellow'), x, .25, z)
# ---- playground tunnel
t = B(); n = 14; w = 12.19 / n
for i in range(n):
    c = RAINBOW[i % 7]; x = -6.095 + (i + .5) * w; t.add(rbox(w + .01, .12, 2.46, .05, 2, c, split=(0, 0, 1)), (x, 2.54, 0))
    for s in (-1, 1):
        t.add(rbox(w + .01, 2.52, .12, .05, 2, c, split=(0, 2, 0)), (x, 1.26, s * 1.17))
        if i % 2 == 0: [t.add(puff(o_circ(18), .3, .03, col='cream'), (x, 1.5, s * 1.17 + q * .05), (0, 0 if q > 0 else 180, 0)) for q in (1, -1)]
for x in (-6.12, 6.12): t.add(tube([(x, .0, 1.2), (x, 2.3, 1.2), (x, 2.5, 1.0), (x, 2.5, -1.0), (x, 2.3, -1.2), (x, 0, -1.2)], .13, 12, 'yellow')); [t.add(ball(.2, 12, 7, 'coral'), (x, 2.45, s * 1.16)) for s in (-1, 1)]
[t.add(ball(.07, 8, 5, RAINBOW[(i * 2) % 7] if i % 2 else 'lemon', 'glow'), (-5.6 + i * .86, 2.46, 0)) for i in range(14)]
put(t, -1.3, 0, 20.2, zn='stackN')
# ---- structures
S['fenceW'], S['fenceE'] = B(), B()
for a, b_ in ((54, 2), (2, -50)): S['fenceW'].add(fence(a - b_, 4, int((54 - a) / .94)), (-30, 0, a), (0, 90, 0)); S['fenceE'].add(fence(a - b_, 4, 20 + int((54 - a) / .94)), (30, 0, b_), (0, -90, 0))
S['gate'].add(fence(60, 4, 9), (30, 0, 54), (0, 180, 0)).add(factory_wall(20, 3.2), (-30, 0, 37.5)).add(factory_wall(25, 3.2), (5, 0, 37.5)).add(gate())
S['plaza'].add(claw_machine()).add(arcade()).add(arcade_glass()); S['hall'].add(hall()); S['dockE'].add(dock())
# treats on top of the stacks and lines of flags
DET[0] = 2.2 * BASE
for o, x, y, z, yaw, s in ((duck_big(), -1.3, 5.2, 29.5, 20, 2.6), (rocket_big('coral', 'blue'), 16.9, 5.2, 28.5, 0, 5.2), (rocket_big('violet', 'yellow'), -18.4, 5.2, 11.5, 0, 5), (little(0), -21, 5.2, 28.6, 0, 5.5), (little(6), 11.7, 5.2, 11.5, 0, 4.6), (little(5), 1.3, 5.2, 12.0, 25, 5), (little(1), -3.9, 5.2, 12.8, 10, 5), (little(7), -20, 5.2, -36, 0, 4.5), (duck_big(), 17, 5.2, -34, 200, 2.0), (little(2), -22.6, 5.2, -14, 90, 3.2)): put(o, x, y, z, yaw, sc=s)
DET[0] = BASE
for a, b_, k in (((-14.5, 7.6, 33), (-5.2, 7.6, 32.4), 0), ((-14.5, 5.2, 25), (-5.2, 5.4, 25.6), 3), ((2.6, 7.7, 32.5), (10.4, 7.7, 33.2), 2), ((2.6, 7.7, 25.4), (10.4, 7.7, 24.8), 5), ((-14.5, 5.1, 15.5), (-5.2, 5.1, 15), 1), ((-14.5, 5.1, 7.5), (-5.2, 5.1, 8), 4), ((2.6, 5.1, 14.5), (10.4, 5.1, 15), 0), ((2.6, 5.1, 7.2), (10.4, 5.1, 7.6), 3), ((-10.8, 3.2, 37.6), (-6.7, 4.2, 45), 2), ((-3.3, 4.2, 43), (5.4, 3.3, 37.7), 5), ((-14, 7.4, -29.3), (2.0, 3.0, -49.7), 1), ((-14, 7.4, -29.3), (-18.9, 5.3, -35), 3), ((9.6, 9.5, -16.6), (15, 5.3, -33.4), 0)): put(bunting(a, b_, .7, max(6, round(math.dist(a, b_))), k0=k), 0, 0, 0, zn=zone((a[0] + b_[0]) / 2, a[2]))
back = town(np.random.default_rng(4)); log('static', {k: S[k].tris() for k in S}, 'town', {k: back[k].tris() for k in back})
# ---- moving parts (m_*) and kickable toys (p_*), each in its own local space
hoop = np.linspace(-PI, PI, 11)
M = dict(m_trolley=trolley(), m_cart=cart(), m_cable=cable(), m_hub=hub(), m_finger=claw_finger(), m_engine=engine().add(engine_glow()), m_fan=fan(), m_pinwheel=pinwheel(1.9), m_key=key(.75), m_dancer=dancer(), m_jack=jackhead(), m_boat=tug(), m_ferris=ferris_wheel(), m_blades=mill_blades(),
         m_ball0=balloon('coral', 'cream'), m_ball1=balloon('blue', 'yellow'), m_ball2=balloon('violet', 'pink'), m_toy0=B().add(little(2), sc=1.5), m_toy1=B().add(little(4), sc=1.5), m_toy2=B().add(little(3), sc=1.5), m_toy3=B().add(little(6), sc=1.5), m_slat=rbox(1.0, .06, .3, .025, 1, 'teal', 'matte'), m_hook=tube([(0, 0, 0), (0, -.42, 0)], .03, 6, 'cream').add(ball(.09, 10, 6, 'coral')),
         p_cube=rbox(.42, .42, .42, .07, 2, 'white'), p_ring=torus(.24, .085, 20, 8, 'white'), p_ball=ball(.2, 16, 9, colf=lambda i: ['white', mix('white', 'navy', .3)][i // 4 % 2]), p_floaty=lathe(np.stack([.75 + np.cos(hoop) * .28, np.sin(hoop) * .28], 1), 24, colf=lambda i: 'coral' if i // 4 % 2 else 'cream', crease=80))
for k in ('m_toy0', 'm_toy1', 'm_toy2', 'm_toy3'): M[k] = detail(.8)(lambda n: B().add(little(n), sc=1.5))([2, 4, 3, 6][int(k[-1])])
G = build_ground(); log('ground', G.tris(), 'moving', {k: M[k].tris() for k in M})
# ---- bake: open sky, white light, vertex colours bounce
bags = [('s', k, S[k], np.zeros(3)) for k in S if S[k].parts] + [('b', k, back[k], np.zeros(3)) for k in back] + [('g', 'ground', G, np.zeros(3))]
for i, k in enumerate(M): bags.append(('m', k, M[k], np.array([(i % 8) * 60 - 200, 200 + (i // 8) * 60, 0.]) if k != 'm_boat' else np.array([7, L['waterY'], -60.4])))
Ps, Ns, Cs, Fs, refs, o = [], [], [], [], [], 0
for kind, name, bag, off in bags:
    for p in bag.parts: Ps.append(p[0] + off); Ns.append(p[1]); Cs.append(p[2]); Fs.append(p[4] + o); refs.append((p, o, len(p[0]))); o += len(p[0])
P, N, C, F = (np.concatenate(a) for a in (Ps, Ns, Cs, Fs)); log('verts', len(P), 'tris', len(F))
from level_cull import seen
st = np.concatenate([np.full(sum(len(p[4]) for p in bag.parts), kind != 'm' or name == 'm_boat') for kind, name, bag, off in bags]); keep = np.ones(len(F), bool); keep[st] = seen(P, F[st], L); F = F[keep]; log('seen', len(F)); o = 0
for r in refs: k = len(r[0][4]); r[0][4] = r[0][4][keep[o:o + k]]; o += k
if FAST: irr = ao = np.ones((len(P), 3))
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('w'); q = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1).astype('f4')  # to Blender's Z up
    me.vertices.add(len(P)); me.vertices.foreach_set('co', q(P).ravel()); me.loops.add(len(F) * 3); me.loops.foreach_set('vertex_index', F.ravel().astype('i4')); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype='i4') * 3); me.update(calc_edges=True)
    a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C * .85, np.ones(len(C))].astype('f4').ravel()); me.color_attributes.active_color = me.color_attributes.new('bake', 'FLOAT_COLOR', 'POINT')
    me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.normals_split_custom_set_from_vertices(q(N).tolist())
    ob = bpy.data.objects.new('w', me); sc = bpy.context.scene; sc.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True); m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'col'; d = nt.nodes.new('ShaderNodeBsdfDiffuse'); ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(at.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], ou.inputs[0]); me.materials.append(m)
    sc.world = w = bpy.data.worlds.new('w'); w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = 40; cy.max_bounces = cy.diffuse_bounces = 2; cy.use_denoising = cy.use_adaptive_sampling = False; cy.seed = 3; log('scene ready')
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS'); irr = np.empty(len(P) * 4, 'f4'); me.color_attributes['bake'].data.foreach_get('color', irr); irr = irr.reshape(-1, 4)[:, :3].astype(float); log('baked', irr.mean(0), irr.max())
    # floor light map from the same scene
    from scipy.ndimage import gaussian_filter; from PIL import Image
    g = bpy.data.meshes.new('g'); g.from_pydata([(-30, 50, .004), (30, 50, .004), (30, -54, .004), (-30, -54, .004)], [], [(0, 3, 2, 1)]); uv = g.uv_layers.new(name='u')
    for i, c in enumerate([(0, 1), (0, 0), (1, 0), (1, 1)]): uv.data[i].uv = c
    go = bpy.data.objects.new('g', g); sc.collection.objects.link(go); IW, IH = 512, 896; im = bpy.data.images.new('ao', IW, IH, float_buffer=True); gm = bpy.data.materials.new('gm'); gm.use_nodes = True; x = gm.node_tree.nodes.new('ShaderNodeTexImage'); x.image = im; gm.node_tree.nodes.active = x; g.materials.append(gm)
    ob.select_set(False); go.select_set(True); bpy.context.view_layer.objects.active = go; cy.samples = 48; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='IMAGE_TEXTURES', margin=0); a = np.empty(IW * IH * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(IH, IW, 4)[::-1, :, :3]
    a = np.clip(np.stack([gaussian_filter(a[..., k], .8) for k in range(3)], -1), 0, 1); a = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); Image.fromarray((a * 255).astype('u1')).save(os.path.join(OUT, 'textures/level_floor_light.webp'), quality=90, method=6); Image.fromarray((a * 255).astype('u1')).resize((256, 448)).save(os.path.join(OUT, 'mobile/textures/level_floor_light.webp'), quality=88); log('floor light', a.mean())
    # vertices buried inside a neighbour bake black and would smear dark blotches over big faces: take the light of the vertices around them
    bad = irr.max(1) < .09; E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]])
    for _ in range(4):
        g = ~bad[E[:, 1]]; w = np.bincount(E[g, 0], minlength=len(P)); nw = np.stack([np.bincount(E[g, 0], irr[E[g, 1], k], len(P)) for k in range(3)], 1); fix = bad & (w > 0); irr[fix] = nw[fix] / w[fix][:, None]; bad &= ~fix
    ao = np.clip(irr / ((1 + N[:, 1]) / 2 + (1 - N[:, 1]) / 2 * .6)[:, None], 0, 1.06) * .62 + .38  # shade stays soft and friendly
def finish(p, o, n):  # colour x light
    c = np.clip(p[2] * ao[o:o + n] ** 1.1, 0, 1)
    return p[0], p[1], p[2] if p[5] in ('glow', 'glass', 'ground') else c, p[3], p[4], p[5]
# ---- GLB
buf = bytearray(); views, acc, ms, nodes, mats = [], [], [], [], []
def push(a, ct, ty, target, norm=False, mm=False, stride=None):
    while len(buf) % 4: buf.append(0)
    v = dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=target); d = dict(bufferView=len(views), componentType=ct, count=len(a), type=ty)
    if stride: v['byteStride'] = stride
    if norm: d['normalized'] = True
    if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    views.append(v); buf.extend(a.tobytes()); acc.append(d); return len(acc) - 1
it = iter(refs); tot = {}
for kind, name, bag, off in bags:
    by = {}
    for p in bag.parts: r = finish(*next(it)); by.setdefault('backdrop' if kind == 'b' else r[5], []).append(r)
    for mt, ps in by.items():
        k = 0; A = [[], [], [], [], []]
        for p in ps:
            for i in range(4): A[i].append(p[i])
            A[4].append(p[4] + k); k += len(p[0])
        P_, N_, C_, U_, F_ = map(np.concatenate, A); rec = np.concatenate([np.round(P_ * 1024), np.round(N_ * 256), np.round(np.sqrt(np.clip(C_, 0, 1)) * 255), np.round(U_ * 4096)], 1).astype('i4')[F_.ravel()]; _, ix, inv = np.unique(rec, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); od = np.argsort(ix); rk = np.empty_like(od); rk[od] = np.arange(len(od)); rec = rec[ix[od]]; I = rk[inv].reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
        nn = np.zeros((len(rec), 4), '<i2'); nn[:, :3] = np.clip(rec[:, 3:6] * 128, -32767, 32767); cc = np.full((len(rec), 4), 65535, '<u2'); cc[:, :3] = np.round((rec[:, 6:9] / 255.) ** 2 * 65535); I = I.astype('<u4' if len(rec) > 65535 else '<u2')
        at = dict(POSITION=push((rec[:, :3] / 1024).astype('<f4'), 5126, 'VEC3', 34962, mm=True), NORMAL=push(nn, 5122, 'VEC3', 34962, True, stride=8), COLOR_0=push(cc, 5123, 'VEC4', 34962, True))
        if mt not in ('backdrop', 'glass'): at['TEXCOORD_0'] = push((rec[:, 9:11] / 4096).astype('<f4'), 5126, 'VEC2', 34962)
        if mt not in mats: mats.append(mt)
        key_ = f'{name}|{mt}'; ms.append(dict(name=key_, primitives=[dict(attributes=at, indices=push(I.ravel(), 5125 if I.itemsize == 4 else 5123, 'SCALAR', 34963), material=mats.index(mt))])); nodes.append(dict(name=key_, mesh=len(ms) - 1)); tot[key_] = len(I)
while len(buf) % 4: buf.append(0)
j = json.dumps(dict(asset=dict(version='2.0', generator='level_build'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=ms, materials=[dict(name='toy_' + m) for m in mats], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))]), separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
raw = struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + buf; fn = os.path.join(OUT, f"models/level{'_lite' * LITE}.glb.bin")
with open(fn, 'wb') as f: f.write(gzip.compress(raw, 9, mtime=0))  # gzipped GLB, level.js inflates it
log(tot); log('total', sum(tot.values()), 'tris', len(raw) / 1e6, 'MB raw', os.path.getsize(fn) / 1e6, 'MB')
