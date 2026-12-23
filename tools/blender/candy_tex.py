# Textures of Candy Kingdom: icing floor with sprinkles, waffle, chocolate, sugar and crumb grain. /opt/bl/v/bin/python tools/blender/candy_tex.py
import os, math, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, distance_transform_edt
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets')
def save(a, name, q=90, mob=.5):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); im.save(f'{OUT}/textures/candy_{name}.webp', quality=q, method=6); os.makedirs(f'{OUT}/mobile/textures', exist_ok=True); im.resize((int(im.width * mob), int(im.height * mob)), Image.LANCZOS).save(f'{OUT}/mobile/textures/candy_{name}.webp', quality=88, method=6)
def normal(H, k): gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * k; gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * k; N = np.stack([-gx, gy, np.ones_like(H)], -1); return N / np.linalg.norm(N, axis=2, keepdims=True) * .5 + .5
def noise(n, s, seed): a = gaussian_filter(np.random.default_rng(seed).normal(size=(n, n)), s, mode='wrap'); return a / a.std()
down = lambda a, s: a.reshape(a.shape[0] // s, s, a.shape[1] // s, s, -1).mean((1, 3)).squeeze()
def floor():  # 4 m: softly spread icing, a few sugar sprinkles pressed in
    n, S = 1024, 2; m = n * S; r = np.random.default_rng(4); y, x = np.mgrid[0:m, 0:m] / m; sw = np.sin(2 * np.pi * (3 * y + .22 * np.sin(2 * np.pi * (x + .2)) + .1 * np.sin(2 * np.pi * (3 * x + y)))) * .5 + np.sin(2 * np.pi * (2 * x + .3 * np.sin(2 * np.pi * 2 * y))) * .25; H = sw * 5 + noise(m, 26, 1) * 1.1; im = Image.new('RGB', (m, m), 'white'); hm = Image.new('L', (m, m), 0); d, dh = ImageDraw.Draw(im), ImageDraw.Draw(hm)
    for _ in range(64):
        cx, cy, a = *r.uniform(0, m, 2), r.uniform(0, math.pi); l, w = 24 * S / 2, 9 * S // 2 * 2; c = ['#ff86ab', '#ffe27a', '#8fe8c4', '#b99cff', '#8fdcff', '#ffb877'][r.integers(6)]
        for ox in (-m, 0, m):
            for oy in (-m, 0, m):
                p = [(cx + ox - math.cos(a) * l, cy + oy - math.sin(a) * l), (cx + ox + math.cos(a) * l, cy + oy + math.sin(a) * l)]
                for D, f in ((d, c), (dh, 255)): D.line(p, fill=f, width=int(w)); [D.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=f) for q in p]
    h = np.array(hm) / 255.; q = np.tile(h > .5, (3, 3))[m - 60:2 * m + 60, m - 60:2 * m + 60]; di = np.clip(distance_transform_edt(q)[60:-60, 60:-60] / (w / 2), 0, 1); dome = np.sqrt(1 - (1 - di) ** 2); sh = gaussian_filter((h > .5).astype(float), 7, mode='wrap') * (h < .5); t = np.array(im) / 255. * (1 - .28 * sh)[..., None] * (.965 + .035 * np.clip(sw + .3, 0, 1))[..., None]; save(down(t, S), 'mat', 90); save(normal(down(H + dome * 9, S), .5), 'mat_n', 92)
def waffle():  # 1 m: 5 x 5 pockets
    n = 512; y, x = np.mgrid[0:n, 0:n] / n * 5; u, v = abs(x % 1 - .5) * 2, abs(y % 1 - .5) * 2; e = np.maximum(u, v); h = np.clip((e - .62) / .26, 0, 1); h = h * h * (3 - 2 * h); f = noise(n, 1.6, 5) * .02 + noise(n, 14, 6) * .03; t = np.stack([.80 + .2 * h + f, .68 + .3 * h + f, .52 + .44 * h + f], -1); save(t, 'waffle', 88); save(normal(gaussian_filter(h, 2, mode='wrap') * 17 + f * 8, .5), 'waffle_n', 90)
def choc():  # flowing chocolate: long folds along v
    n = 512; y, x = np.mgrid[0:n, 0:n] / n; w = x + .06 * np.sin(2 * np.pi * (y + .1)) + .035 * np.sin(2 * np.pi * (2 * y + x)); a = np.sin(2 * np.pi * (4 * w + .4 * np.sin(2 * np.pi * (y + w)))) * .5 + .5; b = np.sin(2 * np.pi * (7 * w - y + .3 * np.sin(2 * np.pi * 2 * y))) * .5 + .5; h = a ** 1.5 * .7 + b ** 2 * .3; s = np.clip((h - .72) / .28, 0, 1)[..., None]; c = np.array([.40, .20, .115]) + np.array([.17, .10, .06]) * h[..., None]; c = c * (1 - .6 * s) + np.array([.93, .72, .52]) * .6 * s; save(c, 'choc', 88); save(normal(gaussian_filter(h, 3, mode='wrap') * 26, .5), 'choc_n', 90)
def grain():  # R sugar crystals, G crumb height, B soft mottling. 1 tile = about 1 m
    n = 512; r = np.random.default_rng(8); z = np.zeros((n, n)); k = r.integers(0, n, (5200, 2)); z[k[:, 0], k[:, 1]] = r.uniform(.5, 1, len(k)); R = np.clip(gaussian_filter(z, .8, mode='wrap') * 5, 0, 1); p = np.zeros((n, n)); k = r.integers(0, n, (420, 2)); p[k[:, 0], k[:, 1]] = r.uniform(.4, 1, len(k)); pits = np.clip(gaussian_filter(p, 3.2, mode='wrap') * 60, 0, 1); G = np.clip(.62 + noise(n, 2.2, 9) * .1 - pits * .45, 0, 1); save(np.stack([R, G, np.clip(.5 + noise(n, 30, 10) * .2, 0, 1)], -1), 'grain', 92)
floor(); waffle(); choc(); grain()
