// LEVEL 2, CANDY KINGDOM. Same rules as ../layout.js: colliders, cover, spawns and objectives live here and nowhere else.
// Metres. Start at z=+51, head north: cookie bank, chocolate river, lollipop forest, cake courtyard, castle gate, boss arena.
import { coversOf } from '../layout.js';
const boxes = []; let id = 0;
const box = (kind, x, z, hx, hz, h, o = {}) => { const y0 = o.y0 || 0, b = { kind, id: 'k' + id++, x, z, y: y0 + h / 2, hx, hz, hy: h / 2, yaw: 0, surface: 'wood', ...o }; boxes.push(b); return b; };
const pads = []; // jelly trampolines: walk on to one and fly. vy is the take-off speed (height = vy^2 / 28)
const pad = (x, z, vy = 9.5, r = 1.15) => pads.push({ x, z, vy, r });
const soft = { surface: 'concrete' }, choc = { surface: 'wood' }, hard = { surface: 'metal' };
// small things, by name
const gum = (x, z, r = 1.2, h = 2) => box('gumdrop', x, z, r, r, h, soft);                 // big sugar gumdrop, tall cover
const mac = (x, z, yaw = 0) => box('macaron', x, z, .8, .8, 1.3, { yaw, ...soft });         // stack of macarons
const waf = (x, z, yaw = 0, hx = 1.5) => box('wafer', x, z, hx, .3, 1.05, { yaw, ...choc }); // low wafer wall
const lol = (x, z, h = 7) => box('lolly', x, z, .32, .32, h, hard);                         // lollipop tree: only the stick collides
const cane = (x, z, h = 5) => box('cane', x, z, .3, .3, h, hard);                           // candy cane post
const bar = (x, z, hx, hz, h = 3.2, yaw = 0) => box('chocbar', x, z, hx, hz, h, { yaw, ...choc }); // wall of chocolate squares
const cup = (x, z, r = 1.9, h = 3.4) => box('cupcake', x, z, r, r, h, soft);                // giant cupcake
const don = (x, z, yaw = 0) => box('donut', x, z, 1.35, .5, 1.05, { yaw, ...soft });        // doughnut half sunk on its edge, low cover

// ---- edge of the kingdom: biscuit fence ----
box('wall', -30.3, 2, .3, 53, 4, choc); box('wall', 30.3, 2, .3, 53, 4, choc); box('wall', 0, 54.3, 30, .3, 4, choc);
// ---- cookie bank z 54..42 ----
box('cookiehut', -10, 46, 1.8, 1.6, 3, choc); cup(9, 47.5); cup(-23, 47, 2.2, 3.8); gum(21, 48.5, 1.4, 2.2); mac(3.6, 45.4, .3); mac(-15.6, 44.4); lol(14.5, 51); lol(-4.6, 52.2, 6); waf(-3, 44.2, .08);
// ---- chocolate river z 41..37: nobody walks through chocolate. wide bridge x -6..0, side bridge x 19..22 ----
box('river', -18, 39, 12, 2, 6, { see: true }); box('river', 9.5, 39, 9.5, 2, 6, { see: true }); box('river', 26, 39, 4, 2, 6, { see: true });
box('bridgeRail', -5.85, 39, .15, 2.3, .95, choc); box('bridgeRail', -.15, 39, .15, 2.3, .95, choc); box('bridgeRail', 18.85, 39, .15, 2.3, .95, choc); box('bridgeRail', 22.15, 39, .15, 2.3, .95, choc);
// ---- lollipop forest z 36..4: three gumball machines, winding paths, trampolines ----
const machines = [[-22, 25.5], [21.5, 21], [-1.5, 9.5]].map(([x, z], i) => { box('machine', x, z, 1.1, 1.1, 4.2, { n: i, ...hard }); return { p: [x, 0, z], r: 2.6 }; });
bar(-10.5, 30.5, 3.4, .55); bar(7.5, 31.5, .55, 2.9); bar(-14, 19.5, .55, 3.6); bar(12.2, 24.5, .55, 3.4); bar(1.5, 19.5, 4.2, .55); bar(-7.6, 13.2, .55, 2.6); bar(9.8, 10.8, 3.2, .55); bar(-22, 14.4, 3, .55); bar(22, 10.8, 2.6, .55);
gum(-1.8, 27.4, 1.5, 2.4); gum(16.8, 31.5); gum(-26.5, 31, 1.4, 2.2); gum(-26.4, 19.8); gum(26.4, 27.6, 1.5, 2.3); gum(6.2, 14.8); gum(-15.4, 9.6, 1.3, 2.1); gum(17.4, 14.6, 1.1, 1.9);
don(-6.2, 33.4, .15); don(2.6, 24, -.25); don(-19, 29.8, .5); don(17.2, 21.4, 1.4); don(-4.6, 17, .3); don(3.4, 10.4, 1.35); don(25.6, 17.2, .2);
mac(-12.8, 25.4); mac(-9.2, 22.6, .4); mac(8.6, 27.4, .2); mac(20.6, 26.4, .5); mac(-19.6, 20.6, .3); mac(13.8, 17.6); mac(-3.8, 5.6, .2); waf(-11.6, 6, .2); waf(6.4, 5.8, -.15); waf(-21, 8.4, -.3); waf(20.4, 6.2, .25);
for (const [x, z, h] of [[-7.4, 27.4, 8], [4.6, 34.2, 7], [12.6, 34.4, 6.5], [-16.6, 34, 7.5], [-28, 25.6, 7], [-17.2, 24, 6], [5.4, 21.8, 7.5], [16.6, 26.8, 8], [27.6, 22.2, 7], [-10.8, 16.6, 7], [-26.6, 12.4, 7.5], [13.4, 7.4, 7.5], [27.4, 8.4, 6.5], [-18.8, 4.8, 7]]) lol(x, z, h);
pad(-4.8, 23.4); pad(9.4, 18.6); pad(-17.8, 16.8); pad(23.8, 31.2);
// ---- cake courtyard z 4..-20: chocolate fountain, raised wafer decks reached by trampoline, the castle gate ----
box('fountain', 0, -7.5, 2.5, 2.5, 3.6, soft);
for (const s of [-1, 1]) { box('deck', s * 23, -8, 3.4, 4.6, 2.6, choc); box('deckRail', s * 26.1, -8, .15, 4.4, .9, { y0: 2.6, ...choc }); mac(s * 21.4, -10.6, .2 * s); boxes.at(-1).y += 2.6; pad(s * 17.6, -6.4, 10.2); cup(s * 13.4, -14.4, 1.8, 3.2); cup(s * 14.2, 1.2, 1.6, 3); cane(s * 6.4, -18.4, 6); }
waf(-7, -2.2, .12); waf(7.2, -2.6, -.1); waf(-6.4, -12.6, -.2); waf(6.2, -12.2, .2); don(-11.2, -7.8, 1.5); don(11, -8.2, 1.62); mac(-2.6, .6, .3); mac(3, 1.6); gum(-19.6, 1, 1.2, 2); gum(20, .4, 1.2, 2); don(0, -14.6);
// castle wall z -20.6, gate x -3.6..3.6
box('castle', -17, -20.6, 13.3, .7, 7, choc); box('castle', 17, -20.6, 13.3, .7, 7, choc); box('castle', 0, -20.6, 3.7, .7, 2.6, { y0: 4.4, part: 'lintel', ...choc });
for (const s of [-1, 1]) box('tower', s * 5.6, -20.6, 1.8, 1.8, 10, choc);
const doors = [{ kind: 'gate', id: 'gate', x: 0, z: -20.6, y: 2.2, hx: 3.7, hz: .4, hy: 2.2, yaw: 0, surface: 'wood' }]; // added after the walk map is made, removed when the gate opens
// ---- castle arena z -21..-49.7 ----
for (const [x, z] of [[-13, -28.5], [13, -28.5], [-15.5, -40.5], [15.5, -40.5]]) gum(x, z, 1.5, 2.3);
waf(-6.4, -27, .25); waf(6.4, -27, -.25); don(-9.6, -34.6, 1.2); don(9.6, -34.6, -1.2); don(-7.4, -45.4, -.5); don(7.4, -45.4, .5); mac(-21, -34, .3); mac(21, -34); waf(-22.4, -44, .9); waf(22.4, -44, -.9); cup(-25.6, -26.4, 2, 3.6); cup(25.6, -26.4, 2, 3.6);
pad(-18.4, -30.6); pad(18.4, -30.6); pad(-12.4, -46.4); pad(12.4, -46.4);
box('backwall', 0, -50, 30, .3, 5, choc);

const D = 180, squad = (mode, ...s) => ({ [mode]: s });
export const layout = {
  id: 2, name: 'Candy Kingdom', boxes, covers: coversOf(boxes.filter(b => !['river', 'castle', 'tower', 'lolly', 'cane', 'bridgeRail', 'deckRail', 'backwall', 'deck'].includes(b.kind) && b.y - b.hy < .3)), bounds: { x0: -30, x1: 30, z0: -49.7, z1: 54 }, doors, pads, machines,
  start: { p: [-3, 0, 51], yaw: 0 }, menuCam: [-3, 2.3, 44, 6], waterY: -.55, river: { z0: 37, z1: 41, bridges: [[-6, 0], [18.7, 22.3]] }, lights: [],
  zones: { bank: [-32, 32, 37, 56], forest: [-32, 32, 4, 37], court: [-32, 32, -20.6, 4], arena: [-32, 32, -56, -20.6] },
  // targets on the castle wall: they slide by +-amp on x (or y) and need a few splats each
  targets: [{ p: [-15, 4.4, -19.75], r: 1.05, axis: 'x', amp: 4.5, w: .7 }, { p: [15, 4.4, -19.75], r: 1.05, axis: 'x', amp: 4.5, w: .85 }, { p: [0, 5.7, -19.75], r: .95, axis: 'x', amp: 2.2, w: 1.15 }],
  boss: { p: [0, 0, -38], r: 14, home: [0, -37] },
  sweets: [[27.8, .9, 51.6], [-27.8, .9, 43.6], [-28.2, .9, 34.4], [28, .9, 13.4], [-4.8, 4.2, 23.4], [4.2, .9, 8], [23, 3.6, -5.2], [-23, 3.6, -5.2], [-28, .9, -18.4], [27.8, .9, -47.6]],
  objectives: { hut: { p: [0, 0, -17], r: 3 }, extract: { p: [0, 0, -38], r: 3 } },
  winLine: 'You did it, Pip! Even the big one just wanted a friend!',
  squads: {
    bank: { patrol: [[-3, 31, 0, [[-3, 31], [-4, 34.6]]], [4.6, 29, 0, [[4.6, 29], [-3.6, 30]]], [20.4, 33, 0, [[20.4, 33], [22, 29]]]] },
    west: squad('guard', [-19, 26.8, D], [-24, 22.4, D], [-20, 22.4, D]), east: squad('guard', [18.6, 19, D], [24, 19, D], [23.4, 24.6, D]), mid: squad('guard', [-4.4, 8.4, 0], [1.4, 7, 0], [-1, 13, 0], [5.6, 8.4, 0]),
    court: squad('guard', [-8, -5, 0], [8, -5, 0], [-4, -16, 0], [4.6, -16, 0]), court2: squad('alert', [-27.6, -16, 0], [27.6, -16, 0], [-10.4, -18, 0], [10.4, -18, 0]),
    call1: squad('alert', [-24, -47, D], [24, -47, D]), call2: squad('alert', [-26, -31, D], [26, -31, D], [0, -48, D]),
  },
};
