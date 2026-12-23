# The Big Squeeze: a fat rounded paint blaster. Blue bean body, yellow trumpet nozzle, coral squeeze bulb at the back,
# a see-through paint jar leaning to the left on top, a round face that counts paintballs and a big round lens on a stalk.
from weapons_lib import *

JAR = np.array([-17., 62, 34]); JD = np.array([-.53, 0, .848]); JD /= np.linalg.norm(JD)
GLASS = [(16, 28), (24, 36), (46, 40.5), (74, 40.5), (98, 33), (108, 20)]; SIGHT = (0, -8, 146); FACE = np.array([0, -70, 68.]); FN = np.array([0, -.90, .44]); FN /= np.linalg.norm(FN)
ANCHORS = dict(muzzle=(0, 236, 0), sight=SIGHT, trigger=(0, 0, -58), jar=JAR, jarDir=JAR + JD * 100, bulb=(0, -76, 2), nozzle=(0, 150, 0), face=FACE)


def grip(y=0, col='violet'):  # chunky raked handle, shared by both blasters
    sweep('body', col, [(0, y - 34, -18, 19, 25), (0, y - 41, -52, 18, 23), (0, y - 52, -92, 19.5, 24), (0, y - 62, -128, 22, 27), (0, y - 66, -144, 22, 27)], 36, 26, 2.4, (.3, .7))
    sweep('body', 'yellow', [(0, y + 34, -30, 6.5, 6.5), (0, y + 33, -62, 6.5, 6.5), (0, y + 10, -86, 6.5, 6.5), (0, y - 34, -88, 6.5, 6.5)], 16, 22, 2.)
    sweep('trigger', 'coral', [(0, y + 7, -34, 7, 6), (0, y + 2, -50, 8, 6.5), (0, y + 1, -62, 8, 6.5), (0, y + 6, -74, 7.5, 6)], 20, 14, 2.2)
    for s in (-1, 1): badge('body', 'cream', circle(6.5), (s * 19, y - 47, -72), (s, 0, 0), (0, 0, 1), 2.5, 2)


def scope(c, col='yellow', foot=44, inner=30, post='cream'):  # round lens on a soft stalk
    c = np.asarray(c, float); torus('body', col, c, (0, 1, 0), inner + 5.4, 5.8, 52, 16, 1.6); sweep('body', post, [(c[0], c[1], foot - 6, 15, 17), (c[0], c[1], (foot + c[2] - inner) / 2, 8.5, 10), (c[0], c[1], c[2] - inner - 9, 10, 11)], 28, 16, 2.1, (.2, .2))
    u = np.arange(36) * 2 * math.pi / 36; add('lens', 'white', [c + (math.cos(a) * (inner + 2), 0, math.sin(a) * (inner + 2)) for a in u], [tuple(range(36))]); ball('body', 'coral', c + (0, 0, inner + 11.5), 6)


def build():
    parts.clear()
    sweep('body', 'blue', [(0, -80, 2, 37, 39), (0, -40, 3, 43, 44), (0, 20, 4, 46, 47), (0, 80, 3, 44, 45), (0, 130, 1, 38, 39), (0, 168, 0, 33, 33)], 56, 44, 2.35, (.45, .3))
    sweep('body', 'cream', [(0, -6, -20, 27, 26), (0, 40, -23, 33, 28), (0, 100, -21, 31, 26), (0, 142, -14, 25, 24)], 40, 30, 2.3, (.8, .8))      # belly
    for y, w in ((108, 44.5),): sweep('body', 'yellow', [(0, y - 9, 2, w, w + 1), (0, y + 9, 2, w - 2.4, w - 1.4)], 56, 6, 2.35, (.12, .12))   # hoop
    # nozzle: soft trumpet with a rolled lip, coral throat, wet paint waiting inside
    lathe('nozzle', 'yellow', (0, 150, 0), (0, 1, 0), [(0, 26), (0, 36), (20, 37), (46, 38), (70, 52), (84, 57), (88, 46), (60, 31), (40, 27), (40, 20)], 56, [6, 12, 26, 26, 7, 5, 18, 8], 7)
    torus('nozzle', 'coral', (0, 153, 0), (0, 1, 0), 36, 7.5, 52, 14, 1.2)
    lathe('nozzle', 'coral', (0, 186, 0), (0, 1, 0), [(0, 18), (0, 32), (18, 35), (22, 33), (12, 27), (6, 18)], 44, 3, 4, True)
    ball('plug', 'white', (0, 190, 0), 27, 32, 14, (1, 1, .5), (0, 1, 0))
    # squeeze bulb: three soft rolls
    lathe('bulb', 'coral', (0, -70, 2), (0, -1, .06), [(0, 0), (0, 30), (6, 31), (14, 37), (22, 33), (30, 36), (38, 31), (46, 31), (56, 22), (60, 0)], 44, [2, 3, 7, 5, 7, 5, 9, 12], 6)
    lathe('body', 'yellow', (0, -72, 2), (0, 1, -.06), [(-6, 26), (-6, 37), (6, 41), (6, 26)], 48, 5, 5, True)
    # jar socket and jar
    lathe('body', 'yellow', JAR - JD * 10, JD, [(0, 20), (0, 38), (15, 41), (20, 37), (20, 31), (6, 20)], 48, [5, 6, 4, 4, 4, 4], 5, True)
    lathe('can', 'coral', JAR, JD, [(4, 0), (4, 31), (12, 31), (12, 35.5), (30, 35.5), (33, 30), (18, 27), (18, 0)], 60, [3, 2, 5, 5, 3, 2], 5, scallop=(15, 2.6, 13, 29))
    lathe('can', 'coral', JAR, JD, [(103, 0), (103, 23), (107, 25), (116, 20), (119, 0)], 40, [2, 4, 7], 6)
    badge('can', 'yellow', star(14), JAR + JD * 118, JD, (0, 1, 0), 3.5, 2)
    lathe('glass', 'white', JAR, JD, GLASS, 44, 14, 6)
    # face: a round window in a cream surround on a neck
    lathe('body', 'cream', FACE - FN * 11, FN, [(0, 0), (0, 30), (12, 36), (16, 33), (15, 27), (13, 0)], 48, [8, 5, 3, 2], 6); sweep('body', 'blue', [(0, -48, 38, 24, 20), (0, -58, 66, 20, 15)], 30, 10, 2.2, (.3, .5))
    u = np.arange(40) * 2 * math.pi / 40; a, b, d = frame(FN); add('screen', 'white', [FACE + d * 4.4 + (a * math.cos(q) + b * math.sin(q)) * 27.5 for q in u], [tuple(range(40))])
    for s in (-1, 1): ball('body', 'coral', FACE + np.array([s * 25, 6, 24.]), 8.5, 20, 12)                        # little ears
    scope(SIGHT); grip()
    for s in (-1, 1):  # stickers and big friendly buttons
        badge('body', 'yellow', star(17), (s * 43.5, 20, 6), (s, 0, .08), (0, .1, 1), 4, 2.2)
        for i in range(3): badge('body', 'cream', pill(11, 4.2), (s * 42.4, 58 + i * 13, 8), (s, .04, .1), (0, 1, 0), 4, 2)
        ball('body', 'cream', (s * 38.5, -46, 14), 6.5, 18, 10, (1, 1, .6), (s, 0, .3))
    return dict(jar=dict(p=JAR.tolist(), d=JD.tolist(), glass=[list(map(float, p)) for p in fillet(GLASS, 14, 6)]))


SOFT = {'glass', 'lens', 'screen'}
