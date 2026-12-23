import * as THREE from 'three';
const $ = s => document.querySelector(s), el = (c, p, h = '') => { const e = document.createElement('div'); e.className = c; e.innerHTML = h; p.append(e); return e; };
export class Hud {
  constructor(G) {
    this.G = G; const r = this.root = $('#hud'); this.v = new THREE.Vector3(); this.spread = 0;
    this.cross = el('cross', r, '<i></i><i></i><i></i><i></i><b></b>'); this.hit = el('hit', r, '<i></i><i></i><i></i><i></i>');
    this.dmg = el('dmgdirs', r); this.hurt = el('hurt', r);
    this.ammo = el('ammo', r, '<div class="wn"></div><div class="row"><span class="mag"></span><span class="res"></span></div><div class="pips"></div>');
    this.objv = el('obj', r, '<div class="ot"></div><div class="bar"><i></i></div>'); this.mark = el('mark', r, '<i></i><span></span>');
    this.radio = el('radio', r, '<b></b><span></span>'); this.tape = el('tape', r, '<b></b><div><i></i></div>'); this.vit = el('vit', r, '<div class="seg">' + '<i><b></b></i>'.repeat(5) + '</div>'); this.prompt = el('prompt', r, '<span></span><div class="bar"><i></i></div>'); this.feed = el('feed', r); this.fps = el('fps', r); this.fade = el('fade', r);
    const E = G.events;
    E.on('enemy:hit', p => { this.hit.className = 'hit on' + (p.killed ? ' kill' : p.part === 'head' ? ' head' : ''); this.hitT = p.killed ? .34 : .16; this.hit.style.animation = 'none'; void this.hit.offsetWidth; this.hit.style.animation = ''; if (p.killed) { const n = this.streak = G.time.t - (this.streakT ?? -9) < 3 ? this.streak + 1 : 1; this.streakT = G.time.t; const d = el('kill', this.feed, n > 3 ? `Colour combo x${n}!` : n === 3 ? 'Triple splat!' : n === 2 ? 'Double splat!' : p.part === 'head' ? 'Right on the nose!' : ['Rescued!', 'New friend!', 'Splat!'][Math.random() * 3 | 0]); while (this.feed.children.length > 3) this.feed.firstChild.remove(); setTimeout(() => d.remove(), 1900); } });
    E.on('player:damage', p => { if (!p.from) return; const d = el('dir', this.dmg); d.f = p.from; d.t = 1.3; (this.dirs ||= []).push(d); });
    E.on('mission:objective', p => { this.objv.firstChild.textContent = p.text; this.objv.classList.remove('new'); void this.objv.offsetWidth; this.objv.classList.add('new'); });
    E.on('mission:radio', p => { this.radio.firstChild.textContent = p.who; this.radio.lastChild.textContent = p.text; this.radio.classList.add('on'); this.radioT = p.dur; });
    this.slimed = el('slimed', this.fade, '<b>Slimed!</b><span>Shake it off and try again</span>'); E.on('player:death', () => { this.fadeTo = 1; this.fadeK = .8; this.slimed.classList.add('on'); }); E.on('mission:respawn', () => setTimeout(() => this.slimed.classList.remove('on'), 500)); E.on('mission:respawn', () => { this.fadeTo = 0; this.fadeK = 1.6; this.dirs?.forEach(d => d.remove()); this.dirs = []; });
    E.on('goo:launch', p => { const e = G.player.eyePos, a = Math.atan2(p.pos.x - e.x, -(p.pos.z - e.z)) + G.player.yaw; if (Math.cos(a) > .6) return; const d = el('dir in', this.dmg); d.f = p.pos; d.t = 1; (this.dirs ||= []).push(d); }); // goo coming from off screen
    E.on('mission:win', () => { this.fadeTo = 0; });
    this.fadeV = 1; this.fadeTo = 0; this.fadeK = .7;
  }
  update(dt) {
    const G = this.G, P = G.player, W = G.weapons.hud?.() || {}, M = G.mission; const S = (e, k, v) => { if (e['_' + k] !== v) { e['_' + k] = v; e.style[k] = v; } }, X = (e, v) => { if (e._t !== v) { e._t = v; e.textContent = v; } };
    // crosshair: gap is the real cone in pixels
    const px = Math.tan(W.spread || 0.01) / Math.tan(THREE.MathUtils.degToRad(G.camera.fov / 2)) * innerHeight / 2; this.spread += (px - this.spread) * Math.min(1, dt * 22);
    this.cross.style.setProperty('--g', this.spread.toFixed(1) + 'px'); S(this.cross, 'opacity', (P.alive ? Math.max(0, 1 - P.ads * 1.8) * (P.sprinting || W.reloading ? .25 : .9) : 0).toFixed(2));
    if (this.hitT > 0 && (this.hitT -= dt) <= 0) this.hit.className = 'hit';
    const [wn, row, pips] = this.ammo.children; X(wn, W.name || ''); X(row.children[0], String(W.mag ?? '')); X(row.children[1], String(W.reserve ?? '')); row.classList.toggle('low', W.mag <= (W.magSize || 30) * .25);
    if (pips._n !== W.magSize + '/' + W.mag) { pips._n = W.magSize + '/' + W.mag; pips.innerHTML = Array.from({ length: W.magSize || 0 }, (_, i) => `<i class="${i < W.mag ? 'f' : ''}"></i>`).join(''); }
    const h = P.health / 100; S(this.hurt, 'opacity', Math.min(1, Math.max(0, (1 - h) * 1.25 + (h < .4 ? Math.sin(G.time.t * 7) * .07 : 0))).toFixed(2));
    const segs = this.vit.firstChild.children; for (let i = 0; i < 5; i++) S(segs[i].firstChild, 'width', Math.round(Math.max(0, Math.min(1, h * 5 - i)) * 100) + '%'); this.vit.classList.toggle('lo', h < .4);
    const c = Math.round(Math.min(1, G.colour.shown * 1.02) * 100); X(this.tape.firstChild, c + '%'); S(this.tape.lastChild.firstChild, 'width', c + '%');
    if (this.dirs) for (let i = this.dirs.length - 1; i >= 0; i--) { const d = this.dirs[i]; d.t -= dt; if (d.t <= 0) { d.remove(); this.dirs.splice(i, 1); continue; } const a = Math.atan2(d.f.x - P.pos.x, -(d.f.z - P.pos.z)) + P.yaw; d.style.transform = `rotate(${a}rad)`; d.style.opacity = Math.min(1, d.t); }
    if (this.radioT > 0 && (this.radioT -= dt) <= 0) this.radio.classList.remove('on');
    const pr = M?.prompt; this.prompt.classList.toggle('on', !!pr); if (pr) X(this.prompt.firstChild, G.pad.on ? pr.replace('Hold E', 'Hold ' + G.pad.names.sq) : G.mobile ? pr.replace('Hold E', 'Hold the hand button') : pr); this.prompt.lastChild.firstChild.style.width = Math.min(100, (M?.useT || 0) / 1.4 * 100) + '%';
    const hb = this.objv.lastChild; hb.classList.toggle('on', M?.stage === 3); if (M?.stage === 3) hb.firstChild.style.width = M.hold * 100 + '%';
    if (M?.target?.r !== undefined && M.target && P.alive) { const p = M.target.p, v = this.v.set(p[0], 1.9, p[2]).project(G.camera), on = v.z < 1, x = on ? v.x : -v.x, y = on ? v.y : -1; const cx = Math.max(-.88, Math.min(.88, x)), cy = Math.max(-.78, Math.min(.78, y)); const d = Math.hypot(p[0] - P.pos.x, p[2] - P.pos.z); S(this.mark, 'opacity', String((d < 2.5 ? 0 : 1) * (1 - P.ads * .75))); this.mark.style.transform = `translate(${((cx + 1) / 2 * innerWidth).toFixed(1)}px,${((1 - cy) / 2 * innerHeight).toFixed(1)}px)`; X(this.mark.lastChild, Math.round(d) + ' m'); } else S(this.mark, 'opacity', '0');
    this.fadeV += Math.sign(this.fadeTo - this.fadeV) * Math.min(Math.abs(this.fadeTo - this.fadeV), dt * this.fadeK); S(this.fade, 'opacity', this.fadeV.toFixed(3));
    if (G.settings.showFps) { this._f = (this._f || 0) + 1; this._ft = (this._ft || 0) + G.time.raw; if (this._ft > .5) { X(this.fps, `${Math.round(this._f / this._ft)} fps  ${G.lighting.stats?.() || ''}`); this._f = this._ft = 0; } } else X(this.fps, '');
  }
}
