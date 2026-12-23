# One-off structures in world coordinates: fence, gate, claw machine, arcade booth, assembly hall, dock, tugboat, toy town.
from level_toys import *
PASTEL = ['blush', 'peach', 'lemon', 'sea', 'sky', 'lilac']
def rainbow_at(t, pal=RAINBOW): t = (t % 1) * len(pal); i = int(t); return mix(pal[i], pal[(i + 1) % len(pal)], t - i)
@detail(.8)
def bunting(a, b_, sag=.8, n=11, cs=RAINBOW, k0=0):
    a, b_ = np.array(a, float), np.array(b_, float); t = np.linspace(0, 1, n * 2 + 1); p = a + (b_ - a) * t[:, None]; p[:, 1] -= sag * 4 * t * (1 - t); b = B().add(tube(p, .025, 5, 'cream', 'matte')); yaw = math.degrees(math.atan2(-(b_ - a)[2], (b_ - a)[0]))
    tri = chaikin(np.array([(-.3, 0), (0, -.72), (.3, 0)]), 1)
    for i in range(n): b.add(puff(tri, 1, .03, .015, cs[(i + k0) % len(cs)], 'matte', back=True), p[2 * i + 1], (0, yaw, 0))
    return b
def crayon_post(h, r, c): return B().add(lathe([(r, 0), (r, h - 1.0), (r * .82, h - .92), (r * .3, h - .12), (r * .2, h - .02), (0, h)], 14, c, crease=48)).add(lathe([(r + .012, h - 1.9), (r + .012, h - 1.65)], 14, 'cream')).add(lathe([(r + .012, .5), (r + .012, .75)], 14, 'cream'))
def fence(L, h, k0=0, step=.94, face=1):  # along +x from 0, front at z=0 facing +z, everything behind it
    b = B(); n = round(L / step); st = L / n; o = chaikin(np.array([(-.5, 0), (.5, 0), (.5, .8), (.3, 1.0), (-.3, 1.0), (-.5, .8)]), 0)
    for i in range(n):
        x = (i + .5) * st; k = i + k0
        if k % 7 == 3: b.add(crayon_post(h + 1.15, st * .46, RAINBOW[(k // 7) % 7]), (x, 0, -st * .46)); continue
        hh = h - .1 - .28 * ((k * 3) % 4) / 3; c = mix(rainbow_at(k / 63, ['mint', 'sky', 'lilac', 'pink', 'peach', 'lemon']), 'white', .0 if k % 2 else .3); p = np.array([(-st * .48, 0), (st * .48, 0), (st * .48, hh * .5), (st * .48, hh - .42), (st * .3, hh - .09), (0, hh), (-st * .3, hh - .09), (-st * .48, hh - .42), (-st * .48, hh * .5)]); b.add(puff(p, 1, .22, .1, c, 'gloss', 2), (x, 0, -.25))
        if k % 7 in (0, 5): b.add(sym(SYMS[(k * 5) % 12], .3, 'cream', 'yellow', .05), (x, hh * .66, -.04))
    for y in (.45, h * .5): b.add(rbox(L, .2, .1, .045, 1, 'cream', split=(int(L / 1.5), 0, 0)), (L / 2, y, -.01 - .02))
    return b
def cloud3(s, c='white'): b = B(); [b.add(ball(r * s, 16, 9, c, 'matte'), (x * s, y * s, z * s)) for x, y, z, r in ((-1.1, 0, 0, .7), (-.35, .35, .1, .85), (.55, .2, -.1, .8), (1.25, -.05, .05, .6), (.1, -.1, .5, .65))]; return b
def factory_wall(L, h):  # .5 thick, centred on z=0, along x from 0; both faces dressed
    b = B(); n = round(L / 2.5); w = L / n
    for i in range(n):
        x = (i + .5) * w; c = ['violet', 'blue', 'teal'][i % 3]; b.add(rbox(w - .02, h - .1, .46, .14, 2, c, split=(1, 2, 0)), (x, (h - .1) / 2, 0)); b.add(rbox(w * .5, .46, .5, .16, 2, 'cream'), (x, h + .1, 0))
        for z in (1, -1): b.add(sym(['star', 'sun', 'rocket', 'heart', 'moon', 'flower'][i % 6], .72, ['yellow', 'orange', 'coral', 'pink', 'lemon', 'mint'][i % 6], 'cream', .06), (x, h * .56, z * .215), (0, 0 if z > 0 else 180, 0))
    b.add(rbox(L, .4, .52, .12, 2, 'yellow', split=(n, 0, 0)), (L / 2, .2, 0)); b.add(rbox(L, .24, .52, .1, 2, 'cream', split=(n, 0, 0)), (L / 2, h - .12, 0)); return b
def gate():  # world space, opening x -10..5 at z 37.5
    b = B(); cx, R = -2.5, 8.35
    for i, c in enumerate(['coral', 'orange', 'yellow', 'mint', 'blue', 'violet']): b.add(tube(arc(R - i * .46, 0, 180, 40, (cx, 3.35, 37.5)), .25, 10, c, caps=False), sc=(1, 1, 1))
    for x in (-10.0 - .35, 5.35): b.add(cloud3(.95), (x + (.2 if x > 0 else -.2), 4.0, 37.5)); 
    for x, c in ((-10.27, 'coral'), (5.27, 'coral')): b.add(candy(3.3, .56, .56, c, 'cream', 1.1, r=.2), (x, 0, 37.5))
    for z in (1, -1): r = (0, 0 if z > 0 else 180, 0); b.add(sym('star', 1.5, 'yellow', 'lemon', .28), (cx, 11.1, 37.5 + z * .15), r); b.add(eyes(.17, .36), (cx, 11.3, 37.5 + z * .5), r); b.add(smile(.42, .055), (cx, 11.2, 37.5 + z * .5), r)
    return b
def claw_machine():
    b = B()
    for x in (-15, 9.6):
        for z in (-4, -16): b.add(candy(14.1, 1.1, 1.4, 'coral', 'cream', 2.2), (x, 0, z)); b.add(rbox(1.2, .9, 1.5, .2, 3, 'yellow'), (x, .45, z)); b.add(rbox(1.5, .5, 1.8, .2, 3, 'yellow'), (x, 13.9, z))
        b.add(rbox(.8, .9, 10.6, .3, 3, 'blue', split=(0, 0, 6)), (x, .7, -10)); b.add(rbox(1.0, 1.1, 13.4, .3, 3, 'violet', split=(0, 0, 6)), (x, 14.6, -10))
        for z in np.linspace(-14, -6, 5): b.add(ball(.2, 12, 5, 'yellow', y0=0), (x + (.4 if x < 0 else -.4), .7, z), (0, 0, -90 if x < 0 else 90), sc=(1, .5, 1))
    for z in (-4, -16): b.add(rbox(27.4, 1.3, 1.0, .35, 3, 'violet', split=(14, 0, 0)), (-2.7, 14.9, z)); b.add(rbox(26.4, .16, .3, .06, 1, 'cream'), (-2.7, 15.6, z + (-.32 if z > -10 else .32)))
    for z, s in ((-3.3, 1), (-16.7, -1)):  # marquee
        r = (0, 0 if s > 0 else 180, 0); m = B(); o = chaikin(np.array([(-7, -1.2), (7, -1.2), (7.3, .4), (5.6, 1.5), (3.4, 1.3), (1.9, 2.5), (-1.9, 2.5), (-3.4, 1.3), (-5.6, 1.5), (-7.3, .4)]), 2); m.add(solid(o, 1, .5, .18, 'pink')); m.add(puff(o * [.94, .86], 1, .1, .06, 'violet'), (0, .06, .22)); m.add(sym('star', 1.25, 'yellow', 'coral', .2), (0, .6, .3))
        [m.add(sym(n, .72, c, 'cream', .14), (x, .05, .3)) for n, c, x in (('duck', 'yellow', -2.9), ('rocket', 'coral', 2.9), ('heart', 'pink', -5.2), ('moon', 'lemon', 5.2))]; b.add(m, (-2.7, 17.0, z), r)
        for k in range(len(o)):
            if k % 2 == 0: p = o[k] * [.97, .93]; b.add(ball(.13, 10, 5, 'lemon', 'glow'), (-2.7 + s * p[0], 17.0 + .03 + p[1], z + s * .27))
    return b
def trolley(): return B().add(rbox(2.4, .7, 11.4, .3, 3, 'yellow', split=(0, 0, 5)), (0, 15.95, -10)).add(rbox(2.8, .5, 1.3, .2, 3, 'blue'), (0, 15.9, -4.2)).add(rbox(2.8, .5, 1.3, .2, 3, 'blue'), (0, 15.9, -15.8))
def cart(): return B().add(rbox(3.0, 1.0, 2.6, .35, 3, 'coral'), (0, .6, 0)).add(tube([(-1.1, 1.3, 0), (1.1, 1.3, 0)], .55, 16, 'cream')).add(torus(.6, .12, 20, 8, 'yellow'), (-.7, 1.3, 0), (0, 0, 90)).add(torus(.6, .12, 20, 8, 'yellow'), (.7, 1.3, 0), (0, 0, 90))
def cable(): return B().add(lathe(np.stack([.16 + .05 * np.sin(np.linspace(0, 24 * PI, 73)), np.linspace(0, 1, 73)], 1), 10, 'blue'))
def arcade():
    b = B(); v, t = 'violet', 'yellow'
    b.add(rbox(4.0, 2.9, .2, .08, 2, v, split=(4, 3, 0)), (-2.7, 1.45, -11.2)); b.add(rbox(.2, 2.9, 3.8, .08, 2, v, split=(0, 3, 4)), (-4.6, 1.45, -9.4)); b.add(rbox(.2, 1.05, 3.8, .08, 2, v, split=(0, 1, 4)), (-.8, .525, -9.4)); b.add(rbox(.24, .14, 3.9, .06, 2, t), (-.8, 1.06, -9.4))
    for x in (-4.05, -1.35): b.add(rbox(1.3, 2.9, .2, .08, 2, v, split=(1, 3, 0)), (x, 1.45, -7.5))
    for x, z in ((-4.62, -7.5), (-.78, -7.5), (-4.62, -11.2), (-.78, -11.2)): b.add(tube([(x, .1, z), (x, 2.95, z)], .14, 12, t))
    for x in (-3.4, -2.0): b.add(tube([(x, .05, -7.5), (x, 2.5, -7.5)], .1, 10, 'coral'))
    b.add(tube(arc(.7, 0, 180, 12, (-2.7, 2.2, -7.5)) if 0 else np.array([(-3.4, 2.45, -7.5), (-2.7, 2.62, -7.5), (-2.0, 2.45, -7.5)]), .12, 10, 'coral')); b.add(rbox(1.5, .3, .2, .08, 2, v), (-2.7, 2.78, -7.5))
    b.add(rbox(4.5, .26, 4.4, .12, 3, t, split=(3, 0, 3)), (-2.7, 3.02, -9.35)); b.add(rbox(4.0, .3, 3.9, .14, 3, 'coral'), (-2.7, 3.26, -9.35))
    # marquee on all sides + giant joystick on the roof
    o = o_rrect(4.3, 1.15, .4)
    for z, s in ((-7.3, 0), (-11.35, 180)): b.add(solid(o, 1, .3, .12, 'pink'), (-2.7, 3.95, z)); b.add(puff(o * [.93, .78], 1, .08, .05, 'navy'), (-2.7, 3.95, z + (.13 if s == 0 else -.13)), (0, s, 0)); [b.add(sym(n, .34, c, 'cream', .09), (-2.7 + x * (1 if s == 0 else -1), 3.95, z + (.2 if s == 0 else -.2)), (0, s, 0)) for n, c, x in (('star', 'yellow', 0), ('heart', 'coral', -.95), ('rocket', 'mint', .95), ('ball', 'blue', -1.65), ('smile', 'yellow', 1.65))]
    for x in np.linspace(-4.65, -.75, 12):
        for z in (-7.06, -11.59):
            for y in (3.43, 4.47): b.add(ball(.065, 8, 5, 'lemon', 'glow'), (x, y, z + (-.09 if z > -9 else .09)))
    b.add(cyl(1.15, .3, .1, 26, 'navy'), (-2.7, 3.4, -9.35)); b.add(torus(.85, .14, 26, 8, 'yellow'), (-2.7, 3.72, -9.35)); b.add(tube([(-2.7, 3.5, -9.35), (-2.55, 5.3, -9.25)], .17, 12, 'cream')); b.add(ball(.62, 24, 14, 'coral'), (-2.5, 5.75, -9.2)); [b.add(cyl(.24, .2, .06, 16, c), (-2.7 + x, 3.68, -9.35 + z)) for x, z, c in ((-.0, 1.05, 'mint'), (1.1, .5, 'blue'), (-1.1, .5, 'pink'))] if 0 else None
    for s, at, yaw in (('w', (-4.69, 1.5, -9.4), -90), ('b', (-2.7, 1.5, -11.29), 180)): [b.add(sym(n, .5, c, 'cream', .06), (at[0] + (x if yaw == 180 else 0), at[1], at[2] + (x if yaw != 180 else 0)), (0, yaw, 0)) for n, c, x in (('star', 'yellow', -1.1), ('duck', 'mint', 0), ('heart', 'pink', 1.1))]
    for x in (-4.05, -1.35): b.add(puff(o_rrect(.8, 1.3, .15), 1, .035, col='navy'), (x, 1.55, -7.42)); b.add(sym('ball' if x < -3 else 'smile', .3, 'yellow', 'coral', .05), (x, 1.75, -7.4)); b.add(rbox(.3, .4, .05, .02, 1, 'coral'), (x, 1.12, -7.38)); b.add(rbox(.05, .18, .03, .01, 1, 'lemon', 'glow'), (x, 1.14, -7.352))
    [b.add(sym(n, .26, c, 'cream', .05), (-.72, .52, z), (0, 90, 0)) for n, c, z in (('star', 'yellow', -10.6), ('moon', 'pink', -9.8), ('star', 'mint', -9.0), ('moon', 'yellow', -8.2))]
    # inside: padded walls, big screen and console
    b.add(rbox(3.3, 1.3, .16, .1, 2, 'navy'), (-2.7, 1.95, -11.05)); b.add(puff(o_rrect(1.45, 1.0, .14), 1, .02, .01, 'white', 'glow', tex='screen'), (-3.45, 1.98, -10.98)); b.add(puff(o_rrect(1.45, 1.0, .14), 1, .02, .01, 'white', 'glow', tex='screen2'), (-1.93, 1.98, -10.98))
    b.add(rbox(2.56, .78, .66, .12, 3, 'pink', split=(2, 0, 0)), (-2.7, .39, -10.7)); b.add(rbox(2.6, .2, .74, .08, 3, 'navy'), (-2.7, .86, -10.7), (9, 0, 0)); b.add(rbox(2.6, .1, .7, .04, 2, 'yellow'), (-2.7, .07, -10.7)); [b.add(sym('star', .17, 'yellow', 'cream', .04), (-2.7 + x, .42, -10.38)) for x in (-.95, -.32, .32, .95)]
    for x, c in ((-3.55, 'coral'), (-2.7, 'yellow')): b.add(tube([(x, .92, -10.7), (x + .02, 1.16, -10.66)], .03, 8, 'cream')); b.add(ball(.085, 14, 8, c), (x + .02, 1.21, -10.65)); b.add(cyl(.12, .03, .012, 16, 'violet'), (x, .945, -10.7), (9, 0, 0))
    for i, (x, z, c) in enumerate(((-3.2, -10.76, 'mint'), (-3.08, -10.6, 'sky'), (-2.35, -10.76, 'pink'), (-2.2, -10.6, 'mint'), (-2.05, -10.76, 'lemon'))): b.add(cyl(.06, .05, .02, 12, c, 'glow'), (x, .955 - (z + 10.7) * .16, z), (9, 0, 0))
    b.add(rbox(.5, .08, .3, .035, 2, 'cream'), (-1.72, .98, -10.7), (9, 0, 0)); b.add(tube([(-1.72, 1.0, -10.7), (-1.72, 1.3, -10.82)], .035, 8, 'yellow')); b.add(tube([(-1.86, 1.32, -10.83), (-1.58, 1.32, -10.83)], .06, 10, 'coral')); return b
def arcade_glass(): return B().add(rbox(.06, 1.3, 3.5, .02, 1, 'sky', 'glass'), (-.8, 1.72, -9.4))
def panel_wall(L, y0, y1, seed=0, base='mint', up0='cream', th=.3, win=True):  # hall wall along x from 0, centred on z=0
    b = B(); n = max(1, round(L / 2.4)); w = L / n; h = y1 - y0
    for i in range(n):
        x = (i + .5) * w; up = [up0, 'lemon', up0, 'blush', up0, 'sea'][(i + seed) % 6]
        if y0 < .1: b.add(rbox(w - .015, 1.35, th, .1, 2, base if (i + seed) % 2 else mix(base, 'white', .3), split=(1, 1, 0)), (x, .675, 0)); b.add(rbox(w - .015, h - 1.36, th - .03, .1, 2, up, split=(1, 3, 0)), (x, y0 + 1.36 + (h - 1.36) / 2, 0))
        else: b.add(rbox(w - .015, h, th - .03, .1, 2, up, split=(1, 1, 0)), (x, y0 + h / 2, 0))
        for z in (1, -1):
            r = (0, 0 if z > 0 else 180, 0)
            if y0 < .1:
                b.add(sym(SYMS[(i * 5 + seed) % 12], .36, 'yellow', 'cream', .05), (x, .74, z * (th / 2 - .02)), r)
                if win and w > 1.7: b.add(torus(.72, .12, 22, 6, ['coral', 'blue', 'yellow'][(i + seed) % 3]), (x, 4.0, z * (th / 2 - .03)), (90, 0, 0), sc=(1, .6, 1)); b.add(puff(o_circ(22), .7, .03, .01, 'sky'), (x, 4.0, z * (th / 2 - .015)), r); b.add(puff(o_rrect(.16, .62, .07), 1, .015, .007, 'white'), (x - .22, 4.1, z * (th / 2 + .015)), (r[0], r[1], -28 * z))
    if y0 < .1: b.add(rbox(L, .2, th + .06, .08, 2, 'coral', split=(n, 0, 0)), (L / 2, 1.38, 0))
    b.add(rbox(L, .3, th + .08, .12, 2, 'yellow', split=(n, 0, 0)), (L / 2, y1 - .15, 0)); return b
def hall():
    b = B(); W = lambda x, z, L, yaw, *a, **k: b.add(panel_wall(L, *a, **k), (x, 0, z), (0, yaw, 0))
    W(16, -2, 5, 90, 0, 7, 0); W(16, -12, 14, 90, 0, 7, 1); W(16, -7, 5, 90, 4, 7, 2); W(16, -2, 5, 0, 0, 7, 3); W(25, -2, 5, 0, 0, 7, 4); W(21, -2, 4, 0, 4, 7, 5); W(16, -26, 4, 0, 0, 7, 6); W(24, -26, 6, 0, 0, 7, 7); W(20, -26, 4, 0, 4, 7, 8)
    b.add(rbox(.3, 3.2, 24, .1, 2, 'cream', split=(0, 1, 9)), (30.0, 5.5, -14)); b.add(rbox(.1, 4.0, 23.6, .04, 1, 'sea', split=(0, 2, 9)), (29.93, 2.0, -14))
    for x, z, w, yaw in ((16, -9.5, 5, 90), (23, -2, 4, 0), (22, -26, 4, 0)):  # padded door frames
        d = B()
        for s in (-1, 1): d.add(tube([(s * (w / 2 - .02), .1, 0), (s * (w / 2 - .02), 3.9, 0)], .2, 12, 'coral')); d.add(ball(.24, 14, 8, 'yellow'), (s * (w / 2 - .02), 4.02, 0))
        d.add(tube([(-w / 2, 4.02, 0), (w / 2, 4.02, 0)], .2, 12, 'coral')); [d.add(sym(['star', 'sun', 'star'][i], [.5, .72, .5][i], 'orange' if i == 1 else 'pink', 'lemon', .08), (x_ * w * .3, 5.35, s * .13), (0, 0 if s > 0 else 180, 0)) for i, x_ in enumerate((-1, 0, 1)) for s in (1, -1)]; b.add(d, (x, 0, z), (0, yaw, 0))
    for k in range(4):  # sawtooth roof, open to the sky on the south side of each tooth
        z = -23 + k * 6; b.add(rbox(14.6, .3, 5.6, .14, 2, ['coral', 'yellow', 'mint', 'blue'][k], split=(5, 0, 2)), (23, 8.0, z), (-19, 0, 0)); b.add(rbox(14.5, .34, .34, .15, 3, 'cream', split=(6, 0, 0)), (23, 7.12, z - 2.9))
        for x in (16.1, 19.55, 23, 26.45, 29.9): b.add(tube([(x, 7.1, z + 2.75), (x, 8.9, z + 2.62)], .13, 10, 'cream'))
        for s in (16.05, 29.95): b.add(puff(np.array([(-2.75, 0), (2.75, 0), (2.62, 1.8)]), 1, .12, .05, 'cream', back=True), (s, 7.05, z), (0, -90, 0), sc=(1, 1, 1))
    b.add(rbox(14.5, .34, .34, .15, 3, 'cream', split=(6, 0, 0)), (23, 7.12, -2.1))
    for x in (18.2, 26.2): b.add(tube([(x, 5.55, -22.6), (x, 5.55, -5.4)], .07, 8, 'blue'))  # overhead toy line
    for z, a in ((-22.6, 180), (-5.4, 0)): b.add(tube([(22.2 + 4 * math.cos(math.radians(t)), 5.55, z + 1.6 * math.sin(math.radians(t)) * (1 if a == 0 else -1)) for t in np.linspace(0, 180, 13)], .07, 8, 'blue'))
    for x in (18.2, 26.2):
        for z in (-20, -14, -8): b.add(tube([(x, 5.6, z), (x, 7.4, z)], .05, 6, 'cream'))
    b.add(rbox(1.1, .18, 3.2, .07, 2, 'navy'), (27.8, 2.42, -14)); return b
@detail(.7)
def bead_rail(L):  # along +x, both sides, 1.1 high
    b = B(); n = max(2, round(L / 2.3)); st = L / n
    for i in range(n + 1): x = i * st; b.add(cyl(.1, .98, .04, 10, RAINBOW[i % 7]), (min(max(x, .1), L - .1), 0, 0)); b.add(ball(.13, 12, 7, 'cream'), (min(max(x, .1), L - .1), 1.0, 0))
    for y in (.38, .8): b.add(tube([(0, y, 0), (L, y, 0)], .03, 6, 'cream'))
    for i in range(n):
        for j, y in enumerate((.38, .8)):
            m = 3 + (i * 3 + j) % 4; x0 = .3 if (i + j) % 2 else st - .3 - m * .19
            for k in range(m): b.add(ball(.1, 10, 6, RAINBOW[(i + j * 2 + k // 2) % 7]), (i * st + x0 + k * .19, y, 0), sc=(.92, 1, 1))
    return b
def dock():
    b = B(); b.add(bead_rail(32), (-30, 0, -49.8)); b.add(bead_rail(14), (16, 0, -49.8))
    b.add(rbox(60, .5, .5, .2, 3, 'yellow', split=(24, 0, 0)), (0, -.24, -50.1)); b.add(rbox(60, 2.4, .3, .1, 1, 'violet', split=(24, 1, 0)), (0, -1.5, -50.1)); [b.add(torus(.42, .17, 18, 8, RAINBOW[i % 7], 'matte'), (-28 + i * 4, -1.0, -50.35), (90, 0, 0)) for i in range(15)]
    g = B(); s = 9
    for i in range(s): g.add(rbox(1.9, .12, .42, .05, 2, RAINBOW[i % 7]), (0, .02 + i * .195, -.05 - i * .43), (24, 0, 0))
    for x in (-1, 1): g.add(tube([(x, .0, .1), (x, .95, .05), (x, 2.75, -3.6), (x, 1.8, -3.7)], .07, 10, 'cream')); [g.add(ball(.13, 12, 7, 'coral'), (x, y, z)) for y, z in ((.98, .05), (2.78, -3.6))]
    b.add(g, (9, 0, -49.6)); 
    for x in (2.0, 16.0): b.add(crayon_post(3.0, .24, 'coral' if x < 9 else 'blue'), (x, 0, -49.8))
    return b
def tug():  # local: +z faces the dock, y=0 is the water line, centre of the hull at the origin. 34 long, 14.4 wide
    b = B(); n = 44; t = np.arange(n) * 2 * PI / n; c, s = np.cos(t), np.sin(t); px = 17 * np.sign(c) * np.abs(c) ** .8; pz = 7.2 * np.sign(s) * np.abs(s) ** np.where(c > 0, .8, .55) * np.where(px > 0, 1 - .18 * (px / 17) ** 2, 1); plan = np.stack([px, pz], 1)
    def lift(x): return .9 * np.clip(x / 17, 0, 1) ** 2 + .25 * np.clip(-x / 17, 0, 1) ** 2
    lv = [(-1.2, .8), (0, .91), (1.4, .98), (2.6, 1.0), (3.7, 1.0)]; cols = ['navy', 'coral', 'coral', 'cream']; rings = [np.stack([plan[:, 0] * k, y + lift(plan[:, 0]) * max(0, y) / 1.5, plan[:, 1] * k], 1) for y, k in lv]
    for i in range(4):
        P = np.concatenate([rings[i], rings[i + 1]]); e = np.roll(plan, -1, 0) - np.roll(plan, 1, 0); N = np.stack([e[:, 1], np.full(n, -.12), -e[:, 0]], 1); N[:, 1] *= np.linalg.norm(e, axis=1); b.tri(P, np.concatenate([N, N]), grid(2, n, True), cols[i])
    dk = rings[-1]; b.tri(np.r_[dk, [[0, 3.75, 0]]], np.tile([0, 1., 0], (n + 1, 1)), np.stack([np.full(n, n), np.arange(n), (np.arange(n) + 1) % n], 1), 'wood', 'matte')
    b.add(tube(rings[3] * [1.01, 1, 1.01], .34, 10, 'yellow', 'matte', closed=True)); b.add(tube(dk + [0, .1, 0], .26, 10, 'cream', closed=True))
    for i in range(9): x = -12 + i * 2.9; z = np.interp(x, plan[:n // 2 + 1][::-1, 0], np.abs(pz[:n // 2 + 1])[::-1]); b.add(torus(.62, .2, 20, 8, ['cream', 'mint', 'blue'][i % 3], 'matte'), (x, 1.35, z + .06), (90, 0, 0))
    y = 3.75; b.add(rbox(15, 3.2, 8.6, .8, 4, 'cream', split=(5, 1, 2)), (-1.5, y + 1.6, 0)); b.add(rbox(15.6, .5, 9.2, .24, 3, 'mint', split=(5, 0, 2)), (-1.5, y + 3.3, 0)); b.add(rbox(8, 3.4, 6.6, .9, 4, 'yellow', split=(2, 1, 2)), (1.2, y + 5.2, 0)); b.add(rbox(8.9, .5, 7.5, .24, 3, 'coral', split=(2, 0, 2)), (1.2, y + 7.0, 0)); b.add(ball(1.7, 24, 10, 'blue', y0=0), (1.2, y + 7.2, 0), sc=(1, .7, 1)); b.add(ball(.4, 14, 8, 'yellow'), (1.2, y + 8.6, 0))
    for k in range(6): x = -7.2 + k * 2.3; b.add(torus(.68, .15, 22, 8, 'coral' if k % 2 else 'blue'), (x, y + 1.75, 4.28), (90, 0, 0)); b.add(puff(o_circ(20), .64, .05, col='sky'), (x, y + 1.75, 4.28)); b.add(puff(o_rrect(.14, .6, .06), 1, .02, col='white'), (x - .18, y + 1.85, 4.33), (0, 0, -28))
    for x in (-1.4, 1.2, 3.8): b.add(puff(o_rrect(2.1, 1.6, .5), 1, .1, col='blue'), (x, y + 5.5, 3.26)); b.add(puff(o_rrect(1.8, 1.3, .4), 1, .05, col='sky'), (x, y + 5.5, 3.35)); b.add(puff(o_rrect(.16, 1.0, .07), 1, .02, col='white'), (x - .4, y + 5.55, 3.4), (0, 0, -20))
    f = B().add(lathe(round_prof([(0, 0), (1.35, 0), (1.35, 5.2), (0, 5.2)], .3, 3), 26, 'coral')).add(lathe([(1.37, 2.1), (1.37, 3.4)], 26, 'cream')).add(torus(1.35, .26, 26, 10, 'yellow'), (0, 5.1, 0)).add(cyl(1.1, .1, .02, 20, 'navy', 'matte'), (0, 5.12, 0)); b.add(f, (-6.2, y + 3.3, 0), (0, 0, 7)); [b.add(sym('star', .62, 'yellow', 'coral', .1), (-6.55, y + 6.15, z * 1.34), (0, 0 if z > 0 else 180, 7 * z)) for z in (1, -1)]
    m = tube([(8.5, y, 0), (8.5, y + 9, 0)], [.24, .14], 10, 'cream'); b.add(m); b.add(bunting((8.5, y + 8.8, 0), (15.5, y + 1.0, 0), .5, 9)); b.add(bunting((8.5, y + 8.8, 0), (4.8, y + 7.3, 0), .3, 5)); b.add(duck_big(), (11.5, y + .1, 1.2), (0, 60, 0), sc=2.3)
    for sx, z in ((13.2, 4.7),): b.add(B().add(ball(.75, 20, 10, 'white')).add(ball(.42, 16, 8, 'navy'), (0, -.05, .5), sc=(1, 1.1, .7)).add(ball(.14, 10, 5, 'white'), (.14, .16, .8)), (sx, 2.6, z), (0, 38, 0), sc=(1, 1, .6)); b.add(tube(arc(1.0, 200, 330, 9, (sx + .1, 2.1, z + .35)), .1, 8, 'navy'), (0, 0, 0)) if 0 else None
    return b
# ---------------------------------------------------------------- toy town beyond the fence (simple, all one material)
def house(w, d, h, c, roof, v=0):
    b = B().add(rbox(w, h, d, .22, 2, c, skip='b'), (0, h / 2, 0))
    if v % 3 == 0: b.add(cone(w * .78, w * .85, .2, 14, roof), (0, h - .1, 0)); b.add(ball(.3, 8, 5, 'yellow'), (0, h + w * .85, 0))
    elif v % 3 == 1: p = np.array([(-d * .62, 0), (d * .62, 0), (0, d * .62)]); b.add(solid(chaikin(p, 1), 1, w * 1.12, .2, roof), (0, h - .15, 0), (0, 90, 0))
    else: b.add(ball(w * .56, 16, 7, roof, y0=0), (0, h - .05, 0), sc=(1, .8, d / w)); b.add(cone(.18, 1.1, .05, 8, 'yellow'), (0, h + w * .42, 0))
    for s, D, W in (('+z', d, w), ('-z', d, w), ('+x', w, d), ('-x', w, d)):
        for j in range(max(1, int(h / 2.8))):
            for x in ((-W * .24, W * .24) if W > 3 else (0,)): on(b, puff(o_circ(12) if (v + j) % 2 else o_rrect(1.3, 1.5, .4, 2), .62 if (v + j) % 2 else .8, .08, col='sky' if (v + j) % 3 else 'lemon'), s, D / 2, x, 1.7 + j * 2.6)
    return b
def blocktower(cs, s, seed): b = B(); y = 0; r = np.random.default_rng(seed); [b.add(rbox(s * (1 - i * .06), s * .92, s * (1 - i * .06), s * .1, 2, c, skip='b'), (0, s * .46 + i * s * .92, 0), (0, r.uniform(-14, 14), 0)) or [on(b, sym(SYMS[(seed + i * 5) % 12], s * .3, 'cream', 'yellow', .2), k, s * (1 - i * .06) / 2 - .05, 0, s * .46 + i * s * .92) for k in SIDE] for i, c in enumerate(cs)]; return b
def castle():
    b = B()
    for x, z, h, r, c, rf in ((-13, 0, 13, 3.2, 'blush', 'violet'), (13, 0, 13, 3.2, 'blush', 'violet'), (-6.5, 3, 17, 2.7, 'cream', 'coral'), (6.5, 3, 17, 2.7, 'cream', 'coral'), (0, 0, 25, 4.2, 'lilac', 'blue')):
        b.add(lathe(round_prof([(r * 1.06, 0), (r, h), (r * 1.2, h + .7), (r * 1.2, h + 1.5), (0, h + 1.5)], .3, 2), 18, c), (x, 0, z)); b.add(cone(r * 1.3, r * 2.5, .3, 18, rf), (x, h + 1.4, z)); b.add(ball(.55, 10, 6, 'yellow'), (x, h + 1.5 + r * 2.5, z)); [b.add(puff(o_rrect(1.2, 2.0, .6, 3), 1, .1, col='sky'), (x, y, z + r * 1.03)) for y in np.arange(5, h, 5)]
    b.add(rbox(26, 9, 5, .6, 2, 'cream', skip='b'), (0, 4.5, 0)); [b.add(rbox(1.6, 1.5, 5.2, .3, 2, 'peach'), (x, 9.3, 0)) for x in np.arange(-10, 11, 3.3)]; b.add(puff(o_rrect(5, 6.4, 2.4, 4), 1, .3, col='orange'), (0, 3.1, 4.1)); b.add(puff(o_circ(28), 2.6, .3, col='white'), (0, 20, 3.9)); b.add(puff(o_circ(28), 2.2, .1, col='lemon'), (0, 20, 4.2)); b.add(puff(o_rrect(.3, 1.8, .14), 1, .1, col='navy'), (0, 20.8, 4.35)); b.add(puff(o_rrect(1.4, .3, .14), 1, .1, col='navy'), (.6, 20, 4.35)); return b
def ferris_wheel():  # spins about z, cabins are fixed to the wheel (they are round balls, so it reads fine)
    b = B()
    for z in (-1.4, 1.4): b.add(torus(13, .42, 40, 6, 'coral'), (0, 0, z), (90, 0, 0)); b.add(torus(6.5, .28, 28, 6, 'yellow'), (0, 0, z), (90, 0, 0))
    for i in range(10): a = i * 36; r = math.radians(a); b.add(tube([(0, 0, 0), (math.cos(r) * 13, math.sin(r) * 13, 0)], .24, 6, 'cream')); b.add(ball(1.75, 14, 8, RAINBOW[i % 7]), (math.cos(r) * 13.2, math.sin(r) * 13.2, 0)); b.add(torus(1.78, .2, 14, 5, 'cream'), (math.cos(r) * 13.2, math.sin(r) * 13.2, 0), (90, 0, 0))
    return b.add(ball(1.6, 18, 10, 'yellow'), sc=(1, 1, 1.6))
def mill_blades(): b = B(); [b.add(solid(o_rrect(1.9, 7, .8), 1, .3, .12, ['coral', 'cream'][i % 2]), (-math.sin(math.radians(i * 90)) * 4.6 , math.cos(math.radians(i * 90)) * 4.6, 0), (0, 10, i * 90)) for i in range(4)]; return b.add(ball(1.0, 14, 8, 'yellow'))
@detail(.5)
def town(rng):
    b = None; Z = {}; put = lambda z, o, at, yaw=0, sc=1: Z.setdefault(z, B()).add(o, at, (0, yaw, 0), sc)
    # lawns: near strips beside and behind the yard, far bank across the canal
    lawn = lambda x0, x1, z0, z1, y=-.12, c='grass': B().add(rbox(x1 - x0, .6, z1 - z0, .28, 2, c, split=(4, 0, 4)), ((x0 + x1) / 2, y - .3, (z0 + z1) / 2))
    put('W', lawn(-230, -30.6, -50, 230), (0, 0, 0)); put('E', lawn(30.6, 230, -50, 230), (0, 0, 0)); put('S', lawn(-30.6, 30.6, 54.6, 230), (0, 0, 0)); put('N', lawn(-260, 260, -330, -112, -.6), (0, 0, 0)); put('N', B().add(rbox(520, 2.2, .9, .4, 2, 'cream', split=(20, 0, 0)), (0, -1.6, -112)), (0, 0, 0))
    for z, x, y, sx, sy, sz, c in (('N', -110, -190, 74, 30, 40, 'leaf'), ('N', -30, -225, 80, 44, 46, 'grass'), ('N', 60, -215, 70, 36, 44, 'leaf'), ('N', 150, -200, 84, 48, 50, 'grass'), ('N', -190, -210, 80, 46, 50, 'grass'), ('W', -150, -30, 50, 34, 60, 'leaf'), ('W', -160, 70, 56, 44, 66, 'grass'), ('E', 150, -20, 50, 38, 62, 'grass'), ('E', 158, 84, 56, 32, 60, 'leaf'), ('S', -70, 170, 80, 34, 46, 'leaf'), ('S', 60, 182, 90, 42, 48, 'grass')):
        o = B().add(ball(1, 36, 12, c, 'matte', y0=0)); put(z, o, (x, -1, y), 0, (sx, sy, sz))
        for k in range(5): a = rng.uniform(0, 2 * PI); q = rng.uniform(.45, .85); put(z, tree(int(rng.integers(15))), (x + math.cos(a) * sx * q, -1.5 + sy * math.sqrt(max(0, 1 - q * q)), y + math.sin(a) * sz * q), 0, 4.5)
    def street(z, x0, x1, zz, dz, n, yaw, smin=5, smax=8):
        for i in range(n): w = rng.uniform(smin, smax); h = rng.uniform(5, 13); c = PASTEL[int(rng.integers(6))]; rf = RAINBOW[int(rng.integers(7))]; put(z, house(w, w * rng.uniform(.8, 1.1), h, c, rf, int(rng.integers(30))), (x0 + (x1 - x0) * (i + rng.uniform(.3, .7)) / n, -.4, zz + rng.uniform(-dz, dz)), yaw + rng.uniform(-8, 8))
    street('N', -100, 110, -124, 3, 15, 0, 6, 9); street('N', -120, 130, -146, 6, 13, 0, 8, 12)
    side = lambda z, sx, z0, z1, n: [put(z, house(w := rng.uniform(5, 7.5), w, rng.uniform(4, 11), PASTEL[int(rng.integers(6))], RAINBOW[int(rng.integers(7))], int(rng.integers(30))), (sx * rng.uniform(40, 50), -.1, z0 + (z1 - z0) * (i + .5) / n), 90 * sx + rng.uniform(-10, 10)) for i in range(n)]
    side('W', -1, -44, 54, 8); side('E', 1, -44, 54, 8); [put('S', house(6.5, 6, rng.uniform(5, 10), PASTEL[i % 6], RAINBOW[(i * 3) % 7], i * 4 + 1), (-27 + i * 11, -.1, 66 + (i % 2) * 5), 180) for i in range(6)]
    for z, x, y, cs, s, k in (('N', -46, -132, ['coral', 'yellow', 'blue', 'mint'], 7, 1), ('N', 40, -128, ['violet', 'mint', 'orange'], 7.5, 4), ('W', -62, 18, ['blue', 'pink', 'yellow', 'coral'], 6, 2), ('E', 60, 30, ['mint', 'orange', 'violet', 'yellow'], 6, 7), ('W', -58, -34, ['orange', 'violet', 'mint'], 6, 9), ('E', 58, -30, ['pink', 'blue', 'lemon', 'coral'], 6, 3), ('S', 38, 78, ['yellow', 'blue', 'coral'], 6, 5)): put(z, blocktower(cs, s, k), (x, -.3, y), 12 * k)
    put('N', castle(), (-2, 3, -168), 0, 1.35); put('N', B().add(ball(1, 28, 8, 'leaf', 'matte', y0=0)), (-2, -1, -168), 0, (46, 6, 22))
    put('N', B().add(tube([(-7, 0, 3.4), (0, 17, 2.4), (7, 0, 3.4)], .6, 8, 'blue')).add(tube([(-7, 0, -3.4), (0, 17, -2.4), (7, 0, -3.4)], .6, 8, 'blue')), (72, -.5, -132)); put('W', B().add(lathe(round_prof([(5, 0), (3.2, 15), (0, 15)], .4), 18, 'cream')).add(cone(3.7, 3.4, .3, 18, 'coral'), (0, 14.8, 0)), (-72, -.5, -6))
    for i in range(70):
        a = rng.uniform(0, 1); z, x, y = [('W', -rng.uniform(34, 38), rng.uniform(-46, 54)), ('E', rng.uniform(34, 38), rng.uniform(-46, 54)), ('S', rng.uniform(-30, 30), rng.uniform(58, 62)), ('N', rng.uniform(-110, 110), -rng.uniform(115, 119))][i % 4]; put(z, tree(int(rng.integers(15))), (x, -.2, y), rng.uniform(0, 360), rng.uniform(1.6, 2.6))
    return Z
