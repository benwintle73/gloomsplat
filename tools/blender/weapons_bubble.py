# The Bubble Cannon: a big pink horn on a plump violet body. Six glowing bubble cells ride a cream wheel facing the player,
# with a small round face in the hub. The yellow collar on the horn slides like a pump.
from weapons_lib import *
from weapons_squeeze import grip, scope

WC = np.array([0., -62, 34]); WR = 41.; CR = 17.5; SIGHT = (0, 0, 150)
ANCHORS = dict(muzzle=(0, 246, 0), sight=SIGHT, trigger=(0, 0, -58), wheel=WC, load=WC + np.array([-WR * .7071, -12, WR * .7071]), nozzle=(0, 150, 0), face=WC + (0, -16, 0))


def build():
    parts.clear()
    sweep('body', 'violet', [(0, -56, 16, 42, 44), (0, -20, 14, 52, 54), (0, 24, 8, 51, 52), (0, 60, 2, 40, 41), (0, 84, 0, 31, 31)], 56, 34, 2.2, (.3, .3))
    lathe('body', 'pink', (0, 70, 0), (0, 1, 0), [(0, 0), (0, 29), (84, 29), (84, 0)], 44, [4, 4], 4)
    torus('body', 'yellow', (0, 70, 0), (0, 1, 0), 34, 7, 48, 14, 1.2)
    lathe('nozzle', 'pink', (0, 146, 0), (0, 1, 0), [(0, 20), (0, 33), (30, 36), (62, 52), (88, 78), (97, 79), (96, 68), (66, 44), (40, 30), (34, 20)], 64, [5, 20, 34, 5, 5, 8, 30, 14], 7)
    torus('nozzle', 'yellow', (0, 239, 0), (0, 1, 0), 74, 8.5, 72, 16)
    lathe('nozzle', 'cream', (0, 170, 0), (0, 1, 0), [(14, 20), (14, 30), (44, 43.5), (47, 42), (18, 24)], 56, [3, 8, 2, 4], 5, True)
    for k in range(8):  # rolled ribs down the outside of the horn
        a = k * math.pi / 4 + .39; c, s = math.cos(a), math.sin(a); sweep('nozzle', 'hot', [(c * q, y, s * q, 4, 4) for y, q in ((160, 33), (184, 37.5), (208, 50), (226, 65))], 12, 16, 2.)
    ball('plug', 'white', (0, 182, 0), 27, 32, 14, (1, 1, .5), (0, 1, 0))
    lathe('pump', 'yellow', (0, 92, 0), (0, 1, 0), [(0, 27), (0, 36), (6, 42), (16, 38), (25, 42), (34, 38), (44, 42), (50, 36), (50, 27)], 52, [5, 6, 5, 6, 5, 6, 5, 4], 5, True)
    # the wheel turns about its own axis, cells are placed at run time
    back = (0, -1, 0); lathe('wheel', 'cream', WC + (0, 6, 0), back, [(0, 0), (0, 52), (6, 61), (13, 57), (13, 24), (11, 0)], 72, [6, 6, 6, 4, 2], 6, scallop=(6, 5, -1, 14))
    for k in range(6): a = math.radians(60 * k); torus('wheel', 'yellow', WC + np.array([math.cos(a) * WR, -7.5, math.sin(a) * WR]), back, 16.5, 3.4, 32, 10)
    lathe('body', 'violet', WC + (0, 0, 0), back, [(0, 0), (0, 20), (14, 24), (18, 21), (16.5, 0)], 40, [2, 5, 3], 5)
    u = np.arange(36) * 2 * math.pi / 36; add('screen', 'white', [WC + (math.cos(a) * 19.5, -18.2, math.sin(a) * 19.5) for a in u], [tuple(range(36))])
    ball('cell', 'white', (0, 0, 0), CR, 28, 18)
    scope(SIGHT, 'yellow', 62, 30, 'violet'); grip(col='blue')
    for s in (-1, 1):
        for r, y, z in ((8.5, 14, 16), (5.5, 32, 4), (4, 24, 30), (3.4, 38, 20)): ball('body', 'sky', (s * (50 - (abs(z - 8) * .06) ** 2 - max(0, y - 20) * .16), y, z), r, 20, 10, (1, 1, .55), (s, 0, .1))
    return dict(wheel=dict(r=WR * S, c=CR * S))


SOFT = {'lens', 'screen', 'cell'}
