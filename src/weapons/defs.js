// Tuning for both blasters. Angles in radians, metres, seconds. View space: x right, y up, -z forward.
const D = Math.PI / 180;
export const PAINT = ['#ff4b5c', '#ff8a1e', '#ffc81e', '#2fcf8e', '#1f8dff', '#8a55ff', '#ff5fae']; // every shot walks along this rainbow
export const PER_COLOUR = 3; // paintballs before the colour moves on
// Climb per shot: [pitch, yaw] in degrees. Up first, then a slow right hook, then left: learnable.
const CLIMB = [[.56, 0], [.50, .05], [.46, .09], [.42, .14], [.38, .18], [.34, .20], [.31, .18], [.29, .11], [.27, 0], [.26, -.11], [.25, -.20], [.24, -.25], [.24, -.25], [.23, -.20], [.23, -.09], [.22, .04], [.22, .14], [.22, .22], [.22, .23], [.22, .18]].map(a => a.map(v => v * D));
export const DEFS = [
  {
    id: 'squeeze', key: 'sq', name: 'BIG SQUEEZE', magSize: 30, reserveMax: 180, auto: true, period: 60 / 640, damage: 27, headMult: 2, limbMult: .8, falloff: [32, 75, .62], force: 1, pellets: 1, range: 150,
    spread: { hip: .0062, ads: .00035, bloomHip: .0030, bloomAds: .00055, maxHip: .026, maxAds: .0045, move: .010, air: .022, recover: 7.5 }, climb: CLIMB,
    adsTime: .2, adsFov: .80, eye: .285, viewFov: 45, hip: { p: [.148, -.176, -.355], r: [.02, .13, -.03] },
    kick: { pos: [.12, .10, 1.15], rot: [2.3, .9, 2.2], ads: .34, punch: [.15, .09, .20], sq: [5.5, 8] },
  },
  {
    id: 'bubble', key: 'bb', name: 'BUBBLE CANNON', magSize: 6, reserveMax: 36, auto: false, period: 60 / 75, damage: 17, headMult: 1.6, limbMult: .85, falloff: [8.5, 24, .28], force: 1.6, pellets: 9, cone: .05, coneAds: .036, range: 60,
    spread: { hip: .048, ads: .034, bloomHip: .012, bloomAds: .004, maxHip: .066, maxAds: .042, move: .006, air: .015, recover: 4.5 }, climb: [[2.8 * D, .35 * D], [2.8 * D, -.4 * D]],
    adsTime: .22, adsFov: .95, eye: .285, viewFov: 46, hip: { p: [.160, -.160, -.390], r: [.02, .13, -.03] },
    kick: { pos: [.25, .75, 4.3], rot: [7.2, 1.7, 3.6], ads: .5, punch: [.75, .26, .7], sq: [13, 10] },
  },
];
export const PUMP = { start: .13, back: .27, fwd: .31, end: .47, travel: .040 };
// Big Squeeze reload. gun and jar: [t, x,y,z, rx,ry,rz, ease] (jar offsets are in blaster space, turning about its neck); hand: [t, anchor, finger openness on the way]
const HOME = [0, 0, 0, 0, 0, 0];
export const RELOAD = {
  dur: 2.15, fireFrom: 1.72, adsFrom: 1.70, commit: 1.50,
  gun: [[0, ...HOME], [.30, -.030, .030, -.030, .08, .18, -.16], [.42, -.030, .034, -.034, .10, .20, -.20], [.52, -.036, .014, -.030, .04, .20, -.10, 'o'], [.80, -.010, -.016, -.030, -.05, .12, -.24], [1.28, -.010, -.016, -.030, -.05, .12, -.24], [1.46, -.034, .040, -.036, .12, .20, -.18], [1.54, -.034, .004, -.030, .02, .20, -.12, 'o'], [1.72, -.024, .022, -.020, .06, .12, -.10], [2.10, ...HOME]],
  jar: [[0, ...HOME], [.40, ...HOME], [.56, -.058, .100, .010, 0, 0, .10, 'o'], [.72, -.052, .100, .030, .15, .1, -.38], [1.26, -.052, .100, .030, .15, .1, -.38], [1.40, -.050, .090, .006, 0, 0, .06], [1.50, ...HOME, 'i']],
  shake: [.70, 1.26, 4, .040], // from, to, beats, travel along the jar
  twist: [1.54, 1.72, -.75], // screws home with a quarter turn: from, to, angle
  hand: [[0, 'fore'], [.04, 'fore'], [.32, 'jar', .9], [1.76, 'jar'], [2.08, 'fore', .9]],
  ev: [[.42, 'magout'], [.70, 'shake'], [1.50, 'magin'], [1.70, 'bolt']],
};
// Bubble Cannon: intro, one cell at a time, outro
export const CELLS = {
  intro: .34, each: .50, push: .34, outro: .36,
  gun: [[0, ...HOME], [.34, -.060, .040, -.030, .16, .10, -.22]], sway: [[0, 0, 0, 0, 0, 0, 0], [.28, 0, -.004, 0, -.01, 0, .02], [.35, 0, -.010, -.012, .05, -.03, .03, 'o'], [.50, 0, 0, 0, 0, 0, 0]],
};
export const CELL_COLOURS = ['#ff7ab8', '#ffb23c', '#ffe04a', '#4fe0a8', '#55b4ff', '#a884ff'];
