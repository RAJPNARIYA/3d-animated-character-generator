"""Builds preview.html (interactive, one self-contained file; three.js comes from the jsDelivr CDN), a turnaround sheet and a gesture sheet."""
import base64, html, json, math, os
import numpy as np
from core import config as C

def props(cfg, rig):
    """simple objects some clips need, sized and attached for this character. Positions are Z-up metres, bone-attached ones relative to the bone."""
    J, S = rig['measures'], rig['scale']; b = lambda o, h, c: dict(p='box', o=o, h=h, c=c); y = lambda a, z, r, c: dict(p='cyl', a=a, b=z, r=r, c=c); s = lambda o, r, c: dict(p='ball', o=o, r=r, c=c); out = {}; w = '#C98B55'
    if cfg['kind'] == 'human':
        hz, kz = J['HIP'][2], J['KNEE'][2]; seat = (hz - .012 - (hz - kz) * .50) - .085; cy = .245 * J['ls'] + .15; L = seat - .02
        out['seat'] = dict(shapes=[b([0, cy, seat - .02], [.26, .235, .02], w)] + [b([x * .23, cy + q * .20, L / 2], [.02, .02, L / 2], '#8A5B38') for x in (-1, 1) for q in (-1, 1)], at=[0, 0, 0], scale=S); h = np.array(J['HF']) * .075 * J['hk'] + np.array(J['HN']) * .022; f = np.array(J['HF']); e = [float(q) for q in h * [-1, 1, 1] * S]
        a = (h - f * .062) * [-1, 1, 1]; z = (h + f * .085) * [-1, 1, 1]; out['phone'] = dict(shapes=[dict(p='cyl', a=[float(q) for q in a], b=[float(q) for q in z], r=[.024, .024], c='#2A2E3A', n=12)], at=[0, 0, 0], bone='handR', scale=S); out['crate'] = dict(shapes=[b([0, -.33, .11], [.15, .11, .11], w), b([0, -.445, .11], [.15, .006, .02], '#8A5B38')], at=[0, 0, 0], scale=S)
        out['ladder'] = dict(shapes=[b([x * .20, -.335, 1.1], [.02, .02, 1.1], w) for x in (-1, 1)] + [y([-.2, -.335, z], [.2, -.335, z], [.014, .014], '#8A5B38') for z in np.arange(.2, 2.2, .26).round(2).tolist()], at=[0, 0, 0], scale=S)
    else:
        m = J['mouth']; fy = m[1] * (.98 if cfg['family'] != 'bird' else 1.0); sz = .16 if cfg['family'] != 'bird' else .10; fy = J.get('shY', 0) - .30 * J.get('lg', .3) / .5 - .10 if cfg['family'] != 'bird' else fy - .02
        if J.get('trunk'): fy = J['trunk'][-1][1] - .02
        out['food'] = dict(shapes=[s([x * sz * .5, fy + q * sz * .4, .02], [sz * .55, sz * .5, .035], c) for x, q, c in ((0, 0, '#D9B45A'), (-1, .4, '#CFA548'), (1, -.3, '#E2C172'))], at=[0, 0, 0], scale=S); out['water'] = dict(shapes=[y([0, fy, 0], [0, fy, .035], [sz * 1.1, sz * 1.25], '#7C8AA3'), y([0, fy, .03], [0, fy, .038], [sz * 1.08, sz * 1.08], '#8FD0F0')], at=[0, 0, 0], scale=S); out['seeds'] = dict(shapes=[s([x, fy - .05 + q, .008], [.012, .012, .008], '#C99A4A') for x, q in ((0, 0), (.04, .02), (-.05, .01), (.02, -.05), (-.03, -.04))], at=[0, 0, 0], scale=S)
        out['branch'] = dict(shapes=[y([-.45, -.01, -.005], [.45, .02, -.005], [.022, .016], '#7A5236')], at=[0, 0, 0], scale=S); p = J.get('pivots', {}); hd = p.get('head', [0, 0, 0]); out['ball'] = dict(shapes=[s([0, 0, 0], [.055, .055, .055], '#D9443F')], at=[0, float((m[1] - hd[1]) * .93 * S), float((m[2] - hd[2] - .035) * S)], bone='head', scale=S); out['log'] = dict(shapes=[y([-.22, 0, 0], [.22, 0, 0], [.03, .026], '#8A5B38')], at=[0, float(.02 * S), float(-.13 * S)], bone='trunk5', scale=S)
    return out
def expressions(cfg):
    from animations.human.clips import EXPR; E = {k: dict(v) for k, v in EXPR.items()}
    if cfg['kind'] != 'human': E = dict(neutral={}, happy=dict(squint=.4, browUp=.6), laughing=dict(happyEyes=1, browUp=.6), sad=dict(sadLids=1, browSad=1), angry=dict(angryLids=1, browDown=1), scared=dict(wideEyes=1, browSad=.9, browUp=.4), sleepy=dict(blinkMidL=1, blinkMidR=1), closed=dict(blinkL=1, blinkR=1))
    for v in E.values():
        if v.pop('happyEyes', 0): v['happyEyes'] = 1
        k = v.pop('blink', 0)
        if k: v['blinkMidL'] = v['blinkMidR'] = 2 * k if k < .5 else 1
    return E
def make(d, env=None, log=print, pictures=True):
    from rendering.stage import env_list, env_data; from export.glb import Reader
    cfg = json.load(open(os.path.join(d, 'config.json'))); rig = json.load(open(os.path.join(d, 'rig.json'))); g = os.path.join(d, cfg['id'] + '.glb'); r = Reader(g); env = env or cfg.get('environment', 'studio'); P = np.concatenate([p['P'] for p in r.prims]); L = float(np.ptp(P[:, 2])); hb = next(np.array(h) for n, _, h in rig['bones'] if n == 'head'); envs = {k: {a: v for a, v in env_data(k).items() if a not in ('props', 'scatter')} for k in env_list()}
    sub = f"{cfg['age_group'].replace('_', ' ')} {cfg['gender']}, {str(cfg['role']).replace('_', ' ')}" if cfg['kind'] == 'human' else ' '.join(str(x).replace('_', ' ') for x in (cfg['age'], cfg.get('breed') or '', cfg['species']) if x); data = dict(glb=base64.b64encode(open(g, 'rb').read()).decode(), clips=rig['clips'], height=rig['height'], length=L, head=max(.12, float(P[:, 1].max() - hb[2]) * (.8 if cfg['kind'] == 'human' else 1.)), envs=envs, environment=env, expressions=expressions(cfg), props=props(cfg, rig)); t = open(os.path.join(os.path.dirname(__file__), 'viewer.html')).read()
    t = t.replace('__TITLE__', html.escape(cfg['name'])).replace('__SUB__', html.escape(f"{sub} · {len(rig['clips'])} animations · ID {cfg['id']}")).replace('__DATA__', json.dumps(data, separators=(',', ':')).replace('</', '<\\/')); open(os.path.join(d, 'preview.html'), 'w').write(t)
    if pictures:
        try: sheets(d, cfg, rig, r, env)
        except Exception as e: log('note: pictures were skipped (' + str(e).split('\n')[0] + '); preview.html is complete')
    return os.path.join(d, 'preview.html')
def prop_rows(cfg, rig, r, clip, pose, xf=np.eye(4)):
    """the clip's prop as renderer rows, following its bone"""
    from rendering.stage import primitive
    p = props(cfg, rig).get((rig['clips'].get(clip) or {}).get('prop'))
    if not p: return []
    o = np.concatenate([primitive(q) for q in p['shapes']]).copy(); o[:, :3] = o[:, :3] * p['scale'] + p['at']; M = np.eye(4)
    if p.get('bone') in r.names: from export.glb import _Q; M = _Q.T @ r.globals(pose[0])[r.names.index(p['bone'])] @ _Q
    M = xf @ M; o[:, :3] = o[:, :3] @ M[:3, :3].T + M[:3, 3]; o[:, 3:6] = o[:, 3:6] @ M[:3, :3].T; return [o]
def sheets(d, cfg, rig, r, env):
    import cv2; from rendering.stage import Stage
    h = rig['height']; P = np.concatenate([p['P'] for p in r.prims]); L = max(h, float(np.ptp(P[:, 2])) * .92); c = np.array([0, -(P[:, 2].max() + P[:, 2].min()) / 2, h * .50]); idle = 'Idle' if 'Idle' in r.clips else None; rest = r.sample(idle, 0.) if idle else ([(np.array(r.nodes[j]['translation']), np.array([0, 0, 0, 1.]), np.ones(3)) for j in r.joints], np.zeros(len(r.keys))); st = Stage(720, 760, 'studio', blur=False); ims = []
    def shot(st, pose, yaw, dist, tgt, up=.10, fov=24, pr=()): a = math.radians(yaw); e = np.array(tgt) + np.array([-math.sin(a), -math.cos(a), up]) * dist; return st.render([('c', r.png, r.pose(*pose))], e, tgt, fov, props=pr).copy()
    for y in (0, 40, 90, 180): ims.append(shot(st, rest, y, L * 2.85, c))
    cv2.imwrite(os.path.join(d, 'turnaround.jpg'), np.hstack(ims), [1, 92]); H = Stage(1280, 900, env, clear=((0, 0, L * .35),)); cv2.imwrite(os.path.join(d, 'portrait.jpg'), shot(H, rest, 32, L * 2.75, c, .14, 26), [1, 93]); names = list(r.clips)
    if names:
        s2 = Stage(300, 320, 'studio', blur=False); T = []
        for n in names: D = r.clips[n][0][-1]; p = r.sample(n, D * (.62 if not rig['clips'][n]['hold'] else .97), False); im = shot(s2, p, 32, L * (3.3 if cfg['kind'] == 'human' else 3.6), c + [0, 0, .05 * h], .16, 24, prop_rows(cfg, rig, r, n, p)); cv2.putText(im, n, (10, 24), 0, .6, (60, 45, 35), 1, cv2.LINE_AA); T.append(im)
        k = 6 if len(T) > 5 else len(T)
        while len(T) % k: T.append(np.full_like(T[0], 245))
        cv2.imwrite(os.path.join(d, 'gestures.jpg'), np.vstack([np.hstack(T[i:i + k]) for i in range(0, len(T), k)]), [1, 90])
