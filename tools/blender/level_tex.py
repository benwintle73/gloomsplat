# Draws the three level textures: sticker atlas, play-mat tile (tint + normal), canal paint. /opt/bl/v/bin/python tools/blender/level_tex.py
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt, gaussian_filter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets'); K = 4; P = dict(coral='#ff5a4e', orange='#ff9a2e', yellow='#ffd23c', mint='#3fd9a4', blue='#2f8cff', violet='#8a5cf6', pink='#ff77b7', cream='#fff5e2', navy='#22305c', sky='#8fd6ff', leaf='#7fd66b')
def save(im, name, q=92):
    im.save(f'{OUT}/textures/{name}.webp', quality=q, method=6); os.makedirs(f'{OUT}/mobile/textures', exist_ok=True); im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(f'{OUT}/mobile/textures/{name}.webp', quality=88, method=6)
def star(cx, cy, r, rot=-90, k=5, inn=.5): return [(cx + math.cos(math.radians(rot + i * 180 / k)) * r * (1 if i % 2 == 0 else inn), cy + math.sin(math.radians(rot + i * 180 / k)) * r * (1 if i % 2 == 0 else inn)) for i in range(2 * k)]
def heart(cx, cy, s): return [(cx + 16 * math.sin(t) ** 3 * s / 16, cy - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * s / 16) for t in np.linspace(0, 2 * math.pi, 40)]
def tile(w, h, bg): im = Image.new('RGB', (w * K, h * K), bg); return im, ImageDraw.Draw(im)
def atlas():
    A = Image.new('RGB', (1024, 1024), 'white'); put = lambda im, x, y, w, h: A.paste(im.resize((w, h), Image.LANCZOS), (x, y)); C = lambda d, x, y, r, c: d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=P.get(c, c)); poly = lambda d, p, c: d.polygon([(a * K, b * K) for a, b in p], fill=P.get(c, c)); box = lambda d, x0, y0, x1, y1, r, c: d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], r * K, fill=P.get(c, c)); line = lambda d, p, w, c: d.line([(a * K, b * K) for a, b in p], fill=P.get(c, c), width=int(w * K), joint='curve')
    y, x = np.mgrid[0:256, 0:512] / 256.; g = np.sin((y * 9 + .5 * np.sin(x * 3.1 + y * 5) + .16 * np.sin(x * 9)) * 2 * np.pi); wood = 1 - .055 * (g * .5 + .5) ** 3 - .02 * np.sin(y * 60 + x * 2); A.paste(Image.fromarray((np.clip(wood[..., None] * [1, .985, .96], 0, 1) * 255).astype('u1')), (0, 0))
    im, d = tile(256, 256, P['sky']); box(d, 0, 170, 256, 256, 0, 'leaf'); C(d, 60, 190, 60, '#a5e07c'); C(d, 200, 60, 26, 'yellow'); [box(d, 20 + i * 48, 120 - (i % 2) * 34, 56 + i * 48, 134 - (i % 2) * 34, 6, 'coral') for i in range(5)]; [poly(d, star(38 + i * 48, 100 - (i % 2) * 34, 12), 'yellow') for i in range(5)]; C(d, 70, 176, 20, 'violet'); C(d, 63, 171, 5, 'white'); C(d, 77, 171, 5, 'white'); C(d, 64, 172, 2.4, 'navy'); C(d, 78, 172, 2.4, 'navy'); put(im, 0, 256, 256, 256)  # little platform game
    im, d = tile(256, 256, '#3a2b86'); [C(d, 128, 150, 120 - i * 16, c) for i, c in enumerate(['coral', 'orange', 'yellow', 'mint', 'blue', 'violet'])]; C(d, 128, 150, 24, '#3a2b86'); box(d, 0, 150, 256, 256, 0, '#3a2b86'); poly(d, heart(128, 196, 26), 'pink'); [poly(d, star(x_, y_, r), 'yellow') for x_, y_, r in ((30, 40, 13), (222, 34, 15), (60, 205, 10), (200, 212, 12), (128, 20, 9))]; put(im, 256, 256, 256, 256)
    for i, (bg, a, b) in enumerate((('blue', 'yellow', 'coral'), ('coral', 'cream', 'mint'), ('mint', 'violet', 'yellow'))):  # picture-book covers
        im, d = tile(256, 256, P[bg]); d.rounded_rectangle([14 * K, 14 * K, 242 * K, 242 * K], 22 * K, outline=P['cream'], width=6 * K)
        if i == 0: C(d, 128, 120, 60, a); poly(d, star(128, 120, 44), 'cream'); [C(d, 60 + k * 34, 210, 9, b) for k in range(5)]
        elif i == 1: poly(d, heart(128, 122, 66), a); poly(d, heart(128, 120, 38), b); [poly(d, star(50 + k * 52, 212, 13), 'yellow') for k in range(4)]
        else: C(d, 128, 128, 66, a); C(d, 152, 112, 56, bg); [poly(d, star(q[0], q[1], q[2]), b) for q in ((170, 90, 20), (190, 160, 13), (60, 60, 12), (70, 205, 14))]
        put(im, i * 256, 512, 256, 256)
    save(A, 'level_atlas')
def mat():  # 4 m = 2 x 2 jigsaw tiles
    n = 1024; S = 2; m = n * S; im = Image.new('L', (m, m), 0); d = ImageDraw.Draw(im); w = int(5 * S)
    def edge(horizontal, k, t0, sgn):
        L = m / 2; pts = []; r = .085 * L
        for a, b in [(0, 0), (.40, 0)] + [(.5 + math.cos(t) * r / L * 1.25, sgn * (.095 + math.sin(t) * r / L * 1.15)) for t in np.linspace(math.radians(215), math.radians(-35), 22)] + [(.60, 0), (1, 0)]: u, v = (t0 + a) * L, k * L + b * L; pts.append((u, v) if horizontal else (v, u))
        for ox in (-m, 0, m):
            for oy in (-m, 0, m): d.line([(p[0] + ox, p[1] + oy) for p in pts], fill=255, width=w, joint='curve')
    for k in (0, 1):
        for t in (0, 1): edge(True, k, t, 1 if (k + t) % 2 else -1); edge(False, k, t, -1 if (k + t) % 2 else 1)
    g = np.array(im) > 128; q = np.tile(g, (3, 3))[m - 200:2 * m + 200, m - 200:2 * m + 200]; dist = distance_transform_edt(~q)[200:-200, 200:-200] / S; h = np.clip(dist / 13., 0, 1); h = np.sqrt(1 - (1 - h) ** 2)  # soft pillow rim, px
    yy, xx = np.mgrid[0:m, 0:m] / S; dim = .05 * np.maximum(0, np.cos(xx * 2 * np.pi / 32) * np.cos(yy * 2 * np.pi / 32)) ** 6  # faint pressed dots in the foam
    H = gaussian_filter(h * 5.0 + dim * 9 * (h > .98), 1.2, mode='wrap'); gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2 * S; gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2 * S; N = np.stack([-gx, gy, np.full_like(H, 1.6)], -1); N /= np.linalg.norm(N, axis=2, keepdims=True); N = (N * .5 + .5); N = N.reshape(n, S, n, S, 3).mean((1, 3)); save(Image.fromarray((N * 255).astype('u1')), 'level_mat_n', 94)
    a = .8 + .2 * np.clip(dist / 5, 0, 1) ** .7; chk = ((np.floor(yy / (n / 2)) + np.floor(xx / (n / 2))) % 2); a = a * (1 - .035 * chk); a = a.reshape(n, S, n, S).mean((1, 3)); save(Image.fromarray((np.repeat(a[..., None], 3, 2) * [255, 253, 255]).astype('u1')).resize((512, 512), Image.LANCZOS), 'level_mat', 92)
def canal():  # glossy blue paint with soft white swirl lines
    n = 512; r = np.random.default_rng(5); pts = r.random((22, 2)); y, x = np.mgrid[0:n, 0:n] / n; wx = x + .03 * np.sin(2 * np.pi * (y * 2 + .2)); wy = y + .03 * np.sin(2 * np.pi * (x * 2)); ds = []
    for px, py in pts: dx = np.abs(wx - px); dy = np.abs(wy - py); dx = np.abs(((wx - px + .5) % 1) - .5); dy = np.abs(((wy - py + .5) % 1) - .5); ds.append(np.sqrt(dx ** 2 + dy ** 2))
    ds = np.sort(np.array(ds), 0); e = ds[1] - ds[0]; l = np.clip(1 - e / .022, 0, 1); l = gaussian_filter(l * l * (3 - 2 * l), 1, mode='wrap'); t = np.clip(ds[0] / .16, 0, 1)[..., None]; c = np.array([.17, .62, .98]) * (1 - t) + np.array([.25, .72, 1.]) * t; c = c * (1 - l[..., None] * .75) + np.array([.92, .99, 1.]) * l[..., None] * .75; save(Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')), 'level_canal', 90)
atlas(); mat(); canal()
