"""Render everything, measure it, set per-variant gain from the loudness table, pack into sprite sheets, encode, write manifest.
usage: python build.py [sheet ...]     (no args = all; needs numpy, scipy, ffmpeg)"""
import sys, os, json, subprocess, wave as wav, glob
from ambience import *; from voice import bark, dot, KINDS
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../assets/audio')); TMP = os.environ.get('TMPDIR', '/tmp') + '/splat_audio'; os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
def v(f, n, *a): return lambda: [f(*a, i) for i in range(n)]
def one(f, *a): return lambda: [f(*a)]
# name: (target, clips). target = loudest 100 ms (loops: 400 ms), K-weighted dB, at the sound's reference distance. THIS TABLE IS THE MIX.
SHEETS = {
 'blasters': (1, 128, {'blast': (-15, v(blast, 10)), 'bubble': (-14.5, v(bubble, 7)), 'bpop': (-24, v(bpop, 8)), 'lowpaint': (-27, v(lowpaint, 6))}),
 'feedback': (1, 112, {'hit': (-17.5, v(hit, 12)), 'head': (-17, v(head, 3))}),
 'rescue': (2, 112, {'rescue': (-15, v(rescue, 7))}),
 'splats': (1, 96, {'splat_mat': (-21, v(splat, 8, 'mat')), 'splat_hollow': (-20.5, v(splat, 8, 'hollow')), 'splat_block': (-20.5, v(splat, 7, 'block')), 'splat_body': (-20, v(splat, 8, 'body')), 'windup': (-21, v(windup, 3)), 'goo_launch': (-19, v(goo_launch, 5)), 'goo_whoosh': (-19, v(goo_whoosh, 4)), 'goo_splat': (-21, v(goo_splat, 6))}),
 'handling': (1, 96, {'canpop': (-21, v(canpop, 6)), 'shake': (-22, v(shake, 6)), 'slam': (-20, v(slam, 6)), 'prime': (-23, v(prime, 6)), 'cell': (-22, v(cell, 6)), 'pump': (-22, v(pump, 6)), 'dry': (-24, v(dry, 3)), 'swap': (-25, v(swap, 2)), 'ads': (-32, v(ads, 2)), 'grab': (-30, v(grab, 3))}),
 'moves': (1, 96, {'step_mat': (-33, v(step, 8, 'mat')), 'step_hollow': (-32, v(step, 6, 'hollow')), 'step_block': (-32, v(step, 6, 'block')), 'jump': (-27, v(jump, 3)), 'land': (-26, v(land, 3)), 'splatted': (-18, v(splatted, 4)), 'lowglow': (-27, one(lowglow)), 'glow_land': (-23, v(glow_land, 3)), 'glow_hop': (-29, v(glow_hop, 4))}),
 'ui': (2, 112, {'ui_hover': (-35, one(ui, 'hover')), 'ui_click': (-28, one(ui, 'click')), 'ui_objective': (-27, one(ui, 'objective')), 'ui_checkpoint': (-26, one(ui, 'checkpoint')), 'ui_use': (-22, one(ui, 'use'))}),
 'barks': (1, 64, {f'{k}{w}': ({'hum': -24, 'giggle': -18}.get(k, -20), v(bark, 4 if k in ('spot', 'hurt', 'giggle', 'cheer', 'hum') else 3, k, w)) for k in KINDS for w in range(3)}),
 'dot': (1, 96, {'dot': (-22, v(dot, 12))}),
 'big': (2, 96, {'flood': (-14.5, one(flood)), 'slimed': (-18, one(slimed)), 'respawn': (-21, one(respawn)), 'glow_bye': (-23, v(glow_bye, 3)), 'st_stage': (-19, one(stage)), 'st_wave': (-17.5, one(wave)), 'fill': (-19.5, v(fill, 3)), 'st_complete': (-12.5, one(complete)), 'clunk': (-19, one(clunk))}),
 'far': (2, 64, {'toot': (-28, v(toot, 2)), 'chime': (-29, v(chime, 3)), 'bird': (-29, v(bird, 8)), 'toy': (-29, v(toy, 4))}),
 'rooms': (2, 160, {'ir_' + k: (None, one(space, k)) for k in ROOMS}),
 'beds': (2, 64, {'breeze~': (-36, one(breeze)), 'factory~': (-30, one(factory))}),
 'machines': (1, 64, {'canal~': (-30, one(canal)), 'musicbox~': (-25, one(musicbox)), 'claw~': (-28, one(claw)), 'ding~': (-28, one(ding))}),
 # stereo where width matters; the rest is mono (memory on phones), placed left or right and given a stereo room by audio.js
 **{k: (c, q, {k + '~': (t, one(LAYERS[k]))}) for k, c, q, t in (('m_pad', 2, 80, -31.5), ('m_box', 1, 56, -27), ('m_pluck', 2, 96, -25.7), ('m_bass', 1, 48, -28.5), ('m_beat', 1, 64, -26), ('m_bells', 1, 64, -24), ('m_answer', 1, 64, -25.5), ('m_whistle', 1, 56, -25), ('m_brass', 1, 56, -28), ('m_sneak', 1, 56, -26))},
}
RATE = []                                                                       # extra encoder flags (candy.py: 24 kHz files, half the bits for the same quality below 11 kHz)
MARK, LEAD, GAP, PRE, POST = .1, .4, .08, .05, .1
def write_wav(p, x):
    r = np.random.default_rng(1); d = (r.random(x.shape) - r.random(x.shape)) * .5 * (np.abs(x) > 0)
    with wav.open(p, 'wb') as w: w.setnchannels(1 if x.ndim == 1 else x.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(np.round(x * 32767 + d), -32768, 32767).astype('<i2').tobytes())
def build(names):
    mp = OUT + '/manifest.json'; man = json.load(open(mp)) if os.path.exists(mp) else {}; man = {'sr': SR, 'mark': MARK, 'xf': .02, 'beat': round(BEAT / SR, 9), 'sheets': {k: s for k, s in man.get('sheets', {}).items() if k in SHEETS}}
    for name in names:
        ch, kbps, snds = SHEETS[name]; Z = lambda s: np.zeros((N(s), ch) if ch == 2 else N(s)); parts = [Z(LEAD)]; i = N(MARK); m = np.array([.25, .5, .75, 1, .75, .5, .25]) * .9; parts[0][i - 3:i + 4] = m if ch == 1 else st(m); pos = N(LEAD); ent = {}   # the click bank.js aligns to
        for key, (target, fn) in snds.items():
            loop = key.endswith('~'); k = key.rstrip('~'); ent[k] = []
            for x in fn():
                x = x if x.ndim == ch else x.mean(1) if ch == 1 else st(x); pk = np.abs(x).max(); x = x * (.85 / pk); g = pk / .85 if target is None else db(target - loud(x, .4 if loop else .1))
                if loop: assert len(x) % 160 == 0, k; x = np.concatenate([x[-N(PRE):], x, x[:N(POST)]])
                ent[k].append([round((pos + (N(PRE) if loop else 0)) / SR, 6), round((len(x) - (N(PRE + POST) if loop else 0)) / SR, 6), round(float(g), 4)]); parts += [x, Z(GAP)]; pos += len(x) + N(GAP)
        w = f'{TMP}/{name}.wav'; f = f'{name}.mp3'; write_wav(w, np.concatenate(parts)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-c:a', 'libmp3lame', '-b:a', f'{kbps}k', *RATE, '-compression_level', '0', '-map_metadata', '-1', f'{OUT}/{f}'], check=True); os.remove(w)
        man['sheets'][name] = {'file': f, 'ch': ch, 'loop': any(k.endswith('~') for k in snds), 's': ent}; print(f'{name:10s} {pos / SR:6.1f}s {os.path.getsize(f"{OUT}/{f}") // 1024:5d} KB', flush=True)
        json.dump(man, open(mp, 'w'), separators=(',', ':'))
    print('total KB', sum(os.path.getsize(p) for p in glob.glob(OUT + '/*')) // 1024)
if __name__ == '__main__': build(sys.argv[1:] or list(SHEETS))
