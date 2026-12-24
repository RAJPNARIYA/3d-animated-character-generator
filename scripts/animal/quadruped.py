"""Four-legged animals from one anatomical template. Everything species-specific lives in species/*.json.
Rest pose: standing, withers near z = 1 before scaling. Joints per leg: shoulder/hip, elbow/knee, wrist/hock, knuckle, ground."""
import math
import numpy as np
from types import SimpleNamespace as NS
from core.geo import *
from core.face import Eye, build_eyes, build_brow
from materials.atlas import Swatches, bake
from animal.coat import PATTERNS

AGE = dict(baby=dict(head=1.28, leg=.80, len=.84, limb=1.10, size=.52, eye=1.18, muz=.78), young=dict(head=1.10, leg=.95, len=.95, limb=1., size=.82, eye=1.06, muz=.93), adult=dict(head=1, leg=1, len=1, limb=1, size=1, eye=1, muz=1), old=dict(head=1.0, leg=.98, len=1.02, limb=.95, size=1, eye=.95, muz=1.02))
def anatomy(cfg):
    P = cfg['build']; s = dict(P['shape']); g = AGE[cfg['age']]; a = NS(s=s, P=P); a.lg = s['leg'] * g['leg']; a.wz = a.lg + s['chest_h'] * 2 * .78; L = s['length'] * g['len']; a.shY, a.hpY = -L / 2, L / 2; a.cw, a.ch = s['chest_w'], s['chest_h']; a.zc = a.wz - a.ch; k = s['limb'] * g['limb']; a.k = k
    fx, hx = a.cw * s.get('stance', .62), a.cw * s.get('stance', .62) * s.get('hind_w', 1.); kn = s['knuckle']; A = np.array
    if s['foot'] == 'hoof': F = [A([fx * .95, a.shY + .02, a.zc + .06]), A([fx, a.shY + .075, a.lg * .98]), A([fx, a.shY + .035, a.lg * .53]), A([fx, a.shY + .03, a.lg * .14])]; H = [A([hx * .9, a.hpY - .03, a.zc + .02]), A([hx, a.hpY - .125, a.lg * .98]), A([hx, a.hpY + .085, a.lg * .62]), A([hx, a.hpY + .035, a.lg * .14])]
    elif s['foot'] == 'pad': F = [A([fx * .95, a.shY + .02, a.zc + .04]), A([fx, a.shY + .06, a.lg * .85]), A([fx, a.shY + .03, a.lg * .40]), A([fx, a.shY + .02, a.lg * .12])]; H = [A([hx * .95, a.hpY - .02, a.zc]), A([hx, a.hpY - .08, a.lg * .78]), A([hx, a.hpY + .025, a.lg * .36]), A([hx, a.hpY + .01, a.lg * .12])]
    else: F = [A([fx * .92, a.shY + .0, a.zc + .05]), A([fx, a.shY + .085, a.lg * .92]), A([fx, a.shY + .045, a.lg * .26]), A([fx, a.shY - .01, kn])]; H = [A([hx * .9, a.hpY - .02, a.zc - .01]), A([hx, a.hpY - .12, a.lg * .86]), A([hx, a.hpY + .095, a.lg * .42]), A([hx, a.hpY + .02, kn])]
    a.F, a.H = F, H; r = math.radians(s['neck_angle']); nl = s['neck_len'] * (.9 if cfg['age'] == 'baby' else 1); a.N0 = A([0, a.shY + .04, a.zc + a.ch * .30]); a.N2 = a.N0 + A([0, -math.cos(r), math.sin(r)]) * nl; a.N1 = (a.N0 + a.N2) / 2 + A([0, -.02, -.01]); a.hr = s['head'] * g['head']; a.HP = a.N2; a.HC = a.N2 + A([0, -a.hr * s.get('head_fwd', .45), a.hr * s.get('head_up', .35)])
    m = s['muzzle']; d = math.radians(m['drop']); ml = m['len'] * a.hr * g['muz']; a.md = A([0, -math.cos(d), -math.sin(d)]); a.M0 = a.HC + A([0, -a.hr * .35, -a.hr * m.get('low', .22)]); a.M1 = a.M0 + a.md * ml; a.mr0, a.mr1 = m['r0'] * a.hr, m['r1'] * a.hr; a.mup = A([0, -math.sin(d), math.cos(d)]); a.J0 = a.M0 - a.mup * a.mr0 * .35 + A([0, a.hr * .20, 0]); a.ml = ml; a.eye = s['eye']; a.eg = g['eye']
    t = s['tail']; a.tl = t['len']; b = math.radians(t['angle']); a.T0 = A([0, a.hpY + a.cw * .55 * s.get('rump', 1), a.zc + a.ch * s.get('tail_up', .45)]); a.TP = [a.T0]; ang = b
    for i in range(4): a.TP.append(a.TP[-1] + A([0, math.cos(ang), math.sin(ang)]) * a.tl / 4); ang += math.radians(t.get('curl', 0)) / 3
    e = s['ear']; a.E0 = a.HC + A(e['at']) * a.hr; a.trunk = None
    if 'trunk' in s: q = s['trunk']; p = a.HC + A([0, -a.hr * .80, -a.hr * .25]); a.trunk = [p]; an = math.radians(-60); [(a.trunk.append(a.trunk[-1] + A([0, -math.cos(an + i * -.17), math.sin(an + i * -.17)]) * q['len'] / 5)) for i in range(4)]; a.trunk.append(a.trunk[-1] + A([0, -.35, -.95]) * q['len'] / 5); a.tr = np.linspace(q['r0'], q['r1'], 6)
    a.scale = P['height_m'] / 1. * g['size'] * cfg['size'] / a.wz; return a

def sculpt(a):
    s = a.s; k = a.k; hr = a.hr; foot = s['foot']; lr = s['leg_r']; sk = s['skull']; tail = s['tail']; e = s['ear']
    rF = [lr[0] * k, lr[1] * k, lr[2] * k, lr[3] * k]; rH = [lr[0] * 1.22 * k, lr[1] * 1.28 * k, lr[2] * 1.02 * k, lr[3] * k]
    parts = {}
    parts['chest'] = lambda m: smin(ellipsoid(m, (0, a.shY + .06, a.zc), (a.cw, .30 * s['length'] + .02, a.ch)), ellipsoid(m, (0, a.shY - .06, a.zc - a.ch * .15), (a.cw * .72, a.cw * .62, a.ch * .80)), .08)
    parts['spine'] = lambda m: ellipsoid(m, (0, 0, a.zc + a.ch * (s.get('tuck', .06))), (a.cw * s.get('belly', .94), a.hpY * .95, a.ch * s.get('belly', .94)))
    parts['hips'] = lambda m: ellipsoid(m, (0, a.hpY - .04, a.zc + a.ch * .06), (a.cw * .92 * s.get('rump', 1), .24 * s['length'] + .04, a.ch * .90 * s.get('rump', 1)))
    nr = np.array(s['neck_r']) * (1.0, 1.22) if s.get('mane') == 'ruff' else s['neck_r']; parts['neck1'] = lambda m: capsule(m, a.N0, a.N1, nr[0], (nr[0] + nr[1]) / 2); parts['neck2'] = lambda m: capsule(m, a.N1, a.N2 + (a.HC - a.N2) * .4, (nr[0] + nr[1]) / 2, nr[1])
    def skull(m):
        d = ellipsoid(m, a.HC, np.array(sk) * hr); d = smin(d, ellipsoid(m, a.HC + np.array([sk[0] * .50, -.42, -.30]) * hr, np.array([.36, .34, .34]) * hr * s.get('cheek', 1)), .10 * hr / .3); return d
    def muz(m):
        h = s['muzzle'].get('flat', 1.); q = m.copy(); c = a.M0 + ((m - a.M0) @ a.md)[..., None] * a.md; up = (m - c) @ a.mup; q = m + (up * (h - 1))[..., None] * a.mup; return capsule(q, a.M0, a.M1, a.mr0, a.mr1) / max(1, h ** .5)
    line = lambda m: (m - a.J0) @ a.mup + s['muzzle'].get('line', 0) * a.mr1
    def head(m):
        d = smin(skull(m), muz(m), .09 * hr / .3)
        if s.get('jaw', True): w = np.maximum(np.maximum(muz(m) - .035 * hr / .3, line(m)), m[..., 1] - a.J0[1] + .02 * hr + s['muzzle'].get('corner', 0) * a.ml); d = smax(d, -w, .006)
        return d
    parts['head'] = head; parts['jaw'] = None
    def jaw(p):
        m = mirror(p); q = (m - a.J0); d = muz(m) + .006 * hr / .3; d = smax(d, line(m) - .001 * hr / .3, .005 * hr / .3); return smax(d, m[..., 1] - (a.J0[1] + .10 * hr), .02 * hr / .3)
    E1 = a.E0 + np.array(e['dir']) * e['size'] * hr
    def ear(m):
        th = e.get('thick', .055) * hr / .3
        if e['type'] == 'point':
            ax = E1 - a.E0; L = np.linalg.norm(ax); u = ax / L; f = nrm(np.array(e.get('face', (.25, -1, .1)))); f = nrm(f - u * (f @ u)); w = np.cross(u, f); q = m - a.E0; t = np.clip(q @ u / L, 0, 1); R = e['w'] * hr * (1 - t ** 1.6 * .88) * (.72 + .55 * np.sin(np.pi * np.clip(t, 0, 1)) ** .8); q2 = np.hypot((q @ w) / np.maximum(R, 1e-4), (q @ f + .25 * R * 0) / th); d = (q2 - 1) * np.minimum(R, th) * .8; d = smax(d, np.maximum(q @ u - L, -(q @ u) - .1 * L), .01); return smax(d, -ellipsoid(m, a.E0 + u * L * .42 + f * th * 1.15, (np.abs(w) * e['w'] * hr * .55 + np.abs(u) * L * .36 + np.abs(f) * th * .75)), .008)
        if e['type'] == 'round': f = nrm(np.array(e.get('face', (.2, -1, 0)))); c = (a.E0 + E1) / 2; q = m - c; dn = q @ f; r = np.linalg.norm(q - dn[..., None] * f, axis=-1); d = np.maximum(r - e['size'] * hr * .62, np.abs(dn) - th * .5); d = smax(r - e['size'] * hr * .60, np.abs(dn) - th * .55, .02 * hr / .3); return smax(d, -(np.hypot(r / (e['size'] * hr * .42), (dn - th * .8) / (th * .8)) - 1) * th * .7, .01)
        if e['type'] == 'flop': E2 = E1 + np.array(e['drop']) * hr; q = m.copy(); c = (a.E0 + E2) / 2; q[..., 0] = c[0] + (m[..., 0] - c[0]) * 1.7; b = np.array([(c[0] + (v[0] - c[0]) * 1.7, v[1], v[2]) for v in (a.E0, E1, E2)]); return chain(q, b, [e['w'] * hr * .55, e['w'] * hr * .92, e['w'] * hr * .70], .02) * .62
        if e['type'] == 'fan':
            c = a.E0 + np.array([.62, .16, -.12]) * e['size'] * hr; f = nrm(np.array([-.35, -1, 0])); q = m - c; dn = q @ f; w = nrm(np.cross(f, [0, 0, 1])); x, z = q @ w, q @ np.array([0, 0, 1.]); w0 = np.sign(w[0]); x = x * w0; r = np.hypot(x / (.66 * e['size'] * hr), (z + .12 * x) / (.86 * e['size'] * hr)); d = (r - 1) * .55 * e['size'] * hr; return smax(d, np.abs(dn + .10 * np.sin(x * 9) * e['size'] * hr * .4) - th * .5, .015)
    parts['ear'] = ear; T = a.TP
    if tail['type'] in ('fur', 'thin', 'tuft', 'bushy', 'stub'): R = dict(fur=[.9, 1.15, 1.1, .85, .35], thin=[1, .85, .75, .65, .5], tuft=[1, .75, .62, .55, .5], bushy=[.6, 1.5, 1.9, 1.5, .30], stub=[1, 1.1, 1, .8, .5])[tail['type']]; parts['tail'] = lambda m: chain(m, T, [max(.0235, q * tail['r']) for q in R], .02)
    else: parts['tail'] = lambda m: chain(m, T[:2], [max(.03, tail['r']), max(.024, tail['r'] * .7)], .02)
    def leg(J, r, hind):
        def f(m):
            d = chain(m, J[:3], r[:3], .03); d = smin(d, capsule(m, J[2], J[3], r[2] * .96, r[3]), .02)
            if hind: d = smin(d, ellipsoid(m, (J[0] + J[1]) / 2 + [0, .015, .0], (r[0] * 1.02, r[0] * 1.45, np.linalg.norm(J[0] - J[1]) * .72)), .05)
            else: d = smin(d, ellipsoid(m, (J[0] + J[1]) / 2, (r[0] * .95, r[0] * 1.25, np.linalg.norm(J[0] - J[1]) * .62)), .05)
            x, y = J[3][0], J[3][1]
            if foot == 'hoof': h = J[3][2]; c = capsule(m, (x, y - .012, h * .62), (x, y - .034, .012), r[3] * 1.08, r[3] * 1.46); d = smin(d, c, .010)
            elif foot == 'pad': d = smin(d, smax(capsule(m, (x, y, .16), (x, y - .01, .02), r[3] * 1.02, r[3] * 1.18), -m[..., 2], .02), .02)
            else:
                w = r[3] * s.get('paw', 1.35); pw = ellipsoid(m, (x, y - w * .42, w * .62), (w * 1.02, w * 1.42, w * .74))
                for dx in (-.62, 0, .62): pw = smin(pw, ellipsoid(m, (x + dx * w, y - w * (1.42 if dx == 0 else 1.22), w * .46), (w * .40, w * .55, w * .46)), .012)
                d = smin(d, pw, .025)
            return smax(d, -m[..., 2], .010)
        return f
    parts['fleg'] = leg(a.F, rF, 0); parts['hleg'] = leg(a.H, rH, 1)
    if a.trunk is not None: parts['trunk'] = lambda m: chain(m, a.trunk, a.tr, .02) 
    def body(p):
        m = mirror(p); d = smin(parts['chest'](m), parts['spine'](m), .10); d = smin(d, parts['hips'](m), .10); d = smin(d, parts['fleg'](m), .055); d = smin(d, parts['hleg'](m), .055); n = smin(parts['neck1'](m), parts['neck2'](m), .04); d = smin(d, n, .10); d = smin(d, parts['tail'](m), .03); h = head(m)
        d = smin(d, h, .045)
        if s.get('jaw', True): w = np.maximum(np.maximum(muz(m) - .035 * hr / .3, line(m)), m[..., 1] - a.J0[1] + .02 * hr + s['muzzle'].get('corner', 0) * a.ml); d = smax(d, -w, .006)
        if a.trunk is not None: d = smin(d, parts['trunk'](m), .05)
        return smin(d, ear(m), .018)
    a.muz, a.line, a.skull = muz, line, skull; return body, jaw, parts
def _masks(a, parts):
    a.muzzle_mask = lambda p, k=1.: sstep(.05 * a.hr, -.02 * a.hr, a.muz(mirror(p)) - .015) * sstep(-.05 * a.hr, .22 * a.hr * k, -(p[:, 1] - a.M0[1] - a.hr * .10)) if a.trunk is None else np.zeros(len(p)); a.head_mask = lambda p: sstep(.10 * a.hr, .0, np.minimum(a.skull(mirror(p)), a.muz(mirror(p)))); a.leg_mask = lambda p: sstep(a.lg * 1.12, a.lg * .92, p[:, 2]); a.ear_mask = lambda p: sstep(.035, .005, parts['ear'](mirror(p)))

def skeleton(a):
    b = [('root', None, (0, 0, 0)), ('hips', 'root', (0, a.hpY - .06, a.zc + a.ch * .2)), ('spine', 'hips', (0, .10, a.zc + a.ch * .3)), ('chest', 'spine', (0, a.shY + .20, a.zc + a.ch * .3)), ('neck1', 'chest', a.N0), ('neck2', 'neck1', a.N1), ('head', 'neck2', a.N2), ('jaw', 'head', a.J0)]
    for i in range(4): b.append((f'tail{i + 1}', 'hips' if i == 0 else f'tail{i}', a.TP[i]))
    if a.trunk is not None: b += [(f'trunk{i + 1}', 'head' if i == 0 else f'trunk{i}', a.trunk[i]) for i in range(5)]
    for sd, x in (('L', 1), ('R', -1)):
        b.append(('ear' + sd, 'head', a.E0 * [x, 1, 1]))
        for q, J, par in (('f', a.F, 'chest'), ('h', a.H, 'hips')):
            for i, n in enumerate(('up', 'lo', 'cn', 'ft')): b.append((q + n + sd, par if i == 0 else q + ('up', 'lo', 'cn')[i - 1] + sd, J[i] * [x, 1, 1]))
    return [(n, p, tuple(float(v) for v in h)) for n, p, h in b]

def build(cfg, detail=1.):
    a = anatomy(cfg); P = a.P; s = a.s; col = {k: rgb(v) for k, v in P['colors'].items()}; a.col = col; body, jaw, parts = sculpt(a); _masks(a, parts); hr = a.hr; B = skeleton(a); I = {b[0]: i for i, b in enumerate(B)}; nb = len(B); pieces = []; hasjaw = s.get('jaw', True)
    # ------------------------------------------------ weights: soft nearest body part, split along each limb
    def split(W, k, names, J, p):
        """share weight k along a joint chain"""
        t = np.zeros((len(p), len(names))); d = np.array([np.linalg.norm(p - (J[i] + np.clip(((p - J[i]) @ (J[i + 1] - J[i])) / max(1e-9, (J[i + 1] - J[i]) @ (J[i + 1] - J[i])), 0, 1)[:, None] * (J[i + 1] - J[i])), axis=1) for i in range(len(names))]); q = np.exp(-(d - d.min(0)) / .016).T; q /= q.sum(1, keepdims=True)
        for i, n in enumerate(names): W[:, I[n]] += k * q[:, i]
    def weights(V, F, it=9):
        m = mirror(V); W = np.zeros((len(V), nb)); sg = .020; E = lambda n: np.exp(-np.maximum(parts[n](m), -.03) / sg); y = V[:, 1]; tr = np.exp(-np.maximum(np.minimum(np.minimum(parts['chest'](m), parts['spine'](m)), parts['hips'](m)), -.03) / sg); ch = 1 - sstep(a.shY + .08, a.shY + .30, y); hi = sstep(a.hpY - .28, a.hpY - .02, y); W[:, I['chest']] = tr * ch; W[:, I['hips']] = tr * hi; W[:, I['spine']] = tr * np.maximum(0, 1 - ch - hi); W[:, I['neck1']] = E('neck1'); W[:, I['neck2']] = E('neck2'); W[:, I['head']] = np.exp(-np.maximum(np.minimum(a.skull(m), a.muz(m)), -.045) / sg) * 1.6
        for q, J, n in (('f', a.F, 'fleg'), ('h', a.H, 'hleg')):
            k = E(n) * (1 - sstep(a.zc - a.ch * .25, a.zc + a.ch * .55, V[:, 2])); D = J[3] + np.array([0, -.03, -J[3][2]])
            for sd, x in (('L', 1), ('R', -1)): split(W, k * (V[:, 0] * x > 0), [q + z + sd for z in ('up', 'lo', 'cn', 'ft')], np.array(J + [D]) * [x, 1, 1], V)
        split(W, E('tail') * (y > a.T0[1] - .06), [f'tail{i + 1}' for i in range(4)], np.array(a.TP), V)
        if a.trunk is not None: split(W, E('trunk') * 1.3 * (y < a.trunk[0][1] + .03), [f'trunk{i + 1}' for i in range(5)], np.array(a.trunk), V)
        e = E('ear') * 2.5 * (np.linalg.norm(m - a.E0, axis=1) > .05 * hr)
        for sd, x in (('L', 1), ('R', -1)): W[:, I['ear' + sd]] = e * (V[:, 0] * x > 0)
        W /= W.sum(1, keepdims=True) + 1e-12; return smooth_weights(V, F, W, it) if F is not None else W
    base = PATTERNS[P['pattern']]
    def paint(p, n):
        c = np.tile(col['base'], (len(p), 1)); c = base(a, p, n, c); m = mirror(p); z = p[:, 2]
        if s['foot'] == 'hoof': c = mix(c, col.get('hoof', rgb('#4A3B34')), sstep(a.F[3][2] * .80, a.F[3][2] * .72, z))
        if s['foot'] == 'pad': c = mix(c, col['light'], .7 * (z < .05) * (p[:, 1] < 9) * (np.abs(np.sin(np.arctan2(m[:, 0] - a.F[3][0], .001 + np.abs(((p[:, 1] - a.shY + a.hpY * 0 + 9) % 1))) * 9)) > .35) * (n[:, 1] < -.2))
        if s['ear']['type'] in ('point', 'round', 'fan'): f = nrm(np.array(s['ear'].get('face', (.25, -1, .1)))); c = mix(c, col.get('ear_in', np.clip(col['light'] * [1, .82, .78], 0, 1)), .85 * a.ear_mask(p) * sstep(.25, .75, np.stack([np.abs(n[:, 0]) * np.sign(n[:, 0] * p[:, 0] + 1e-9), n[:, 1], n[:, 2]], 1) @ f) * (np.linalg.norm(m - a.E0, axis=1) > .12 * hr))
        if hasjaw: c = mix(c, rgb('#7A2E3E'), (np.abs(a.line(m)) < .016 * hr / .3) * (n @ a.mup < -.5) * (a.muz(m) < .0 * hr) * (p[:, 1] < a.J0[1] + .05 * hr))
        for q in P.get('nostrils', []): c = mix(c, col['nose'] * .55, sstep(1.1, .8, np.linalg.norm((m - (a.M1 + np.array(q['at']) * a.mr1)) / (np.array(q['r']) * a.mr1), axis=1)))
        if P['pattern'] != 'zebra' and s.get('nose') == 'skin': c = mix(c, col['nose'], .65 * sstep(-.1 * hr, -.40 * hr, p[:, 1] - a.M1[1] - a.mr1 * .2 + .15 * hr) * a.muzzle_mask(p))
        blush = P.get('blush', 0)
        if P.get('ear_dark'): c = mix(c, col['dark'], P['ear_dark'] * a.ear_mask(p) * (np.linalg.norm(m - a.E0, axis=1) > .10 * hr))
        if blush: c = mix(c, rgb('#F4A08E'), blush * (1 - sstep(.5, 1.1, np.linalg.norm((m - (a.HC + np.array([.72, -.52, -.38]) * hr)) / (np.array([.26, .3, .18]) * hr), axis=1))))
        fur = noise3(p * [1, .45, .8], 60) - .5; return c * (1 + .085 * P.get('fur', 1) * fur)[:, None]
    y0 = min(a.M1[1] - a.mr1, a.trunk[-1][1] - .15 if a.trunk is not None else 9) - .14; y1 = max(q[1] for q in a.TP) + .20; ex = max(a.cw + .16, (a.E0[0] + s['ear']['size'] * hr * 1.5) + .06); zt = max(a.wz + .12, a.HC[2] + hr * 1.35 + max(0, s['ear']['dir'][2]) * s['ear']['size'] * hr, max(q[2] for q in a.TP) + .2)
    V, F = retopo(body, (-ex, y0, -.06), (ex, y1, zt), .0165, 4300 * detail, 'sym', relax=14); W = weights(V, F); pieces.append(dict(name='body', V=V, F=F, paint=paint, W=W, mesh='Body', mat=0)); bi = pieces[0]
    def follow(V, F=None): src = bi['V']; return np.array([bi['W'][np.argsort(((src - v) ** 2).sum(1))[:6]].mean(0) for v in np.asarray(V)])
    one = lambda n: (lambda V, F: np.eye(nb)[np.full(len(V), I[n])])
    if hasjaw:
        lo = np.minimum(a.J0, a.M1) - a.mr0 * 1.3; hi = np.maximum(a.J0, a.M1) + a.mr0 * 1.3
        def pj(p, n): m = mirror(p); c = paint_plain(p, n); t = (n @ a.mup); c = mix(c, rgb('#8A3648'), (t > .5) * (a.muz(m) < -.012 * hr / .3)); return mix(c, rgb('#F08A92'), (t > .5) * (a.muz(m) < -.10 * a.mr1 - .01) * (np.abs(p[:, 0]) < a.mr1 * .62))
        def paint_plain(p, n): c = np.tile(col['base'], (len(p), 1)); c = base(a, p, n, c); return mix(c, col['light'], .55 * (P['pattern'] not in ('zebra', 'mask', 'solid', 'points', 'socks', 'dapple')))
        V, F = retopo(jaw, (-a.mr0 * 1.5, lo[1], lo[2]), (a.mr0 * 1.5, hi[1], hi[2]), .0105 * max(.8, hr / .3), 420 * detail, 'sym', relax=8); pieces.append(dict(name='jaw', V=V, F=F, paint=pj, W=one('jaw')(V, F), mesh='Body', mat=0))
    # ------------------------------------------------ manes, tail hair
    L = []
    def lk(p0, p1, p2, r, r2=.012): P_ = bez(p0, p1, p2); t = np.linspace(0, 1, len(P_)); L.append((P_, np.interp(t, [0, .45, 1], [r, r, r2])))
    mane = s.get('mane', 'none'); rng = np.random.default_rng(3); X = np.array([1., 0, 0])
    if mane == 'horse':
        A0, A1 = a.N0 + [0, .10, s['neck_r'][0] * .82], a.HC + [0, .30 * hr, sk_top(a)]; ax = nrm(A1 - A0); up = nrm(np.cross(X, ax)); up = up if up[2] > 0 else -up
        for i, t in enumerate(np.linspace(0, 1, 10)): c = A0 + (A1 - A0) * t; c = raycast(body, [c + up * .5], -up)[0]; sd = 1 if i % 3 else -1; x = (.150 + .015 * math.sin(i * 2.1)) * sd; lk(c - up * .03, c + up * .075 + X * .085 * sd, c - up * (.17 + .03 * math.sin(i * 1.7)) + X * x - ax * .03, .056, .018); lk(c - up * .02 - ax * .02, c + up * .06, c + up * .035 + X * .05 * sd + ax * .04, .046, .028)
        c = a.HC + [0, -.25 * hr, sk_top(a) * .98]; [lk(c + X * x * .4 + [0, .06, 0], c + [x, -.14 * hr / .3 * .5, .045], c + [x * 1.7, -.30 * hr, -.42 * hr], .032, .010) for x in (-.032, .006, .040)]
    if mane == 'lion':
        for ring, (rad, off, ln, r) in enumerate(((1.02, .10, .42, .24), (1.20, .55, .55, .27), (1.12, 1.05, .62, .27))):
            n = (15, 17, 15)[ring]
            for i in range(n): th = 2 * math.pi * (i + .5 * (ring % 2)) / n; d = np.array([math.sin(th), 0, math.cos(th)]); c = a.HC + np.array([0, (off - .08) * hr, -.10 * hr * ring]) + d * hr * rad * np.array([.92, 0, .95]); lk(c - d * hr * .25, c + d * hr * .22 + [0, .10 * hr, 0], c + d * hr * ln * .62 + [0, .42 * hr, -.16 * hr], r * hr, .05 * hr)
    if mane == 'crest':
        A0, A1 = a.N0 + [0, .10, s['neck_r'][0] * .82], a.HC + [0, .25 * hr, sk_top(a)]; ax = nrm(A1 - A0); up = nrm(np.cross(X, ax)); up = up if up[2] > 0 else -up
        for t in np.linspace(0, 1, 11): c = raycast(body, [A0 + (A1 - A0) * t + up * .5], -up)[0]; lk(c - up * .02, c + up * .05, c + up * .085 + ax * .01, .026, .014)
    def locks(p):
        d = chain(p, *L[0], 1e-6)
        for q, r in L[1:]: d = smin(d, chain(p, q, r, 1e-6), .010)
        return d
    if L:
        al = np.concatenate([q for q, _ in L]); mc = col.get('mane', col['dark']); V, F = retopo(locks, tuple(al.min(0) - .10), tuple(al.max(0) + .10), .0125, (2000 if mane == 'lion' else 1100) * detail, 'one', relax=6); pm = lambda p, n: np.tile(mc, (len(p), 1)) * (1 + .22 * (noise3(p, 34) - .5) + .10 * n[:, 2])[:, None]; W = follow(V)
        if mane == 'lion': k = sstep(.6 * hr, 1.6 * hr, V[:, 1] - a.HC[1]); W = np.zeros((len(V), nb)); W[:, I['head']] = 1 - k; W[:, I['neck2']] = k
        W[:, [I['earL'], I['earR']]] = 0; W /= W.sum(1, keepdims=True) + 1e-9; pieces.append(dict(name='mane', V=V, F=F, paint=pm, W=W, mesh='Body', mat=0))
    tt = s['tail']['type']
    if tt in ('hair', 'tuft'):
        L2 = []; T = a.TP
        if tt == 'hair':
            for i in range(9): th = i * 2.4; o = np.array([math.sin(th) * .035, math.cos(th) * .025, 0]); q = np.array([T[0] + [0, .02, .0], T[1] + o + [0, .05, .02], T[2] + o * 2.0, T[3] + o * 2.4, T[4] + o * 1.6 + [0, 0, -.02 * (i % 3)]]); q = smoothpath(q, 9); L2.append((q, np.interp(np.linspace(0, 1, 9), [0, .3, .7, 1], [.028, .040, .038, .012])))
        else: L2.append((np.array([T[4] - (T[4] - T[3]) * .25, T[4], T[4] + (T[4] - T[3]) * .45]), np.array([.030, .055, .012]) * s['tail'].get('tuft', 1)))
        def f2(p):
            d = chain(p, *L2[0], 1e-6)
            for q, r in L2[1:]: d = smin(d, chain(p, q, r, 1e-6), .010)
            return d
        al = np.concatenate([q for q, _ in L2]); V, F = retopo(f2, tuple(al.min(0) - .08), tuple(al.max(0) + .08), .0115, (620 if tt == 'hair' else 130) * detail, 'one', relax=6); W = np.zeros((len(V), nb)); split(W, np.ones(len(V)), [f'tail{i + 1}' for i in range(4)], np.array(T), V); mc = col.get('mane', col['dark']); pieces.append(dict(name='tailhair', V=V, F=F, paint=lambda p, n: np.tile(mc, (len(p), 1)) * (1 + .22 * (noise3(p, 34) - .5))[:, None], W=smooth_weights(V, F, W, 6), mesh='Body', mat=0))
    # ------------------------------------------------ eyes, nose, teeth, horns, claws
    lidc = np.clip(PATTERNS[P['pattern']](a, (a.HC + np.array([[a.eye['at'][0] * .9, a.eye['at'][1], a.eye['at'][2]]]) * hr), np.array([[0, -1., .3]]), col['base'][None].copy())[0], 0, 1) * .97
    cols = dict(eyewhite=np.array([1, 1, 1.]) * .985, iris=col['eyes'], pupil=rgb('#17141A'), lash=rgb('#2A2024'), brow=np.clip(col['dark'] * .9, 0, 1), skin=lidc, nose=col['nose'], tooth=rgb('#FFFBF0'), horn=col.get('horn', rgb('#D8C8A8')), claw=rgb('#4A4048'), whisker=rgb('#F2EEE6'), collar=col.get('collar', rgb('#D9443F')), gold=rgb('#E8B84B')); sw = Swatches(cols)
    def piece(n, V, F, sn, w=None, mesh='Body', mat=0, morphs=None): pieces.append(dict(name=n, V=np.asarray(V), F=F, sw=sn, W=(w or one('head'))(np.asarray(V), F), mesh=mesh, mat=mat, morphs=morphs or {}))
    ey = a.eye; sz = ey['size'] * hr * a.eg; hb = lambda p: body(p); eyes = []
    for x in (1, -1): ax = nrm(np.array(ey['axis']) * [x, 1, 1]); e0 = a.HC + np.array(ey['at']) * hr * [x, 1, 1]; eyes.append(Eye(body, 0, 0, sz, sz * ey.get('tall', 1.12), sz * .46, x, ey.get('fwd', .4), tuple(ax), e0 + ax * .6))
    for q in build_eyes(eyes, sw, dict(iris=ey.get('iris', .78), pup=ey.get('pupil', .62), slit=ey.get('slit', 1.), lash=.0062)): piece(q['name'], q['V'], q['F'], q['sw'], mesh='Face', mat=q['mat'], morphs=q['morphs'])
    if s.get('brows', True) and ey['axis'][1] < -.8:
        for x in (1, -1): q = build_brow(lambda p: body(p), x, a.HC[0] + ey['at'][0] * hr, a.HC[2] + (ey['at'][2] + ey['size'] * a.eg * 1.55) * hr, .15 * hr, .030 * hr, bend=.03 * hr); piece(q['name'], q['V'], q['F'], 'brow', mesh='Face', morphs=q['morphs'])
    if s.get('nose') == 'pad':
        c = raycast(body, [a.M1 + a.md * .4 + a.mup * a.mr1 * .34], -a.md)[0]; r = a.mr1; V, F = sphere((0, 0, 0), (r * .58, r * .34, r * .40), 14, 9); V[:, 0] *= 1 + .30 * np.clip(V[:, 2] / (r * .4), -1, 1); piece('nose', V + c + a.md * -.02 * hr, F, 'nose', mat=1)
    tz = s['muzzle'].get('teeth', 0)
    if tz and hasjaw:
        for x in (1, -1):
            for top, nme, at, h in ((1, 'head', .86, tz), (0, 'jaw', .93, tz * .8)): c = a.M0 + (a.M1 - a.M0) * at + X * x * a.mr1 * .52; c = c - a.mup * ((c - a.J0) @ a.mup + s['muzzle'].get('line', 0) * a.mr1); d = -a.mup if top else a.mup; V, F = tube([c - d * .012, c + d * h * a.mr1 * .45, c + d * h * a.mr1 * .85], [a.md] * 3, np.array([.15, .11, .02]) * a.mr1, np.array([.15, .11, .02]) * a.mr1, 7); piece('tooth', V, F, 'tooth', one(nme))
    if P.get('tusks'):
        for x in (1, -1): p = a.HC + np.array([.42 * x, -.62, -.42]) * hr; q = smoothpath([p, p + np.array([.05 * x, -.10, -.14]), p + np.array([.07 * x, -.26, -.17]), p + np.array([.05 * x, -.38, -.09])], 9); V, F = tube(q, [[x, 0, 0]] * 9, np.linspace(.036, .008, 9), np.linspace(.036, .008, 9), 9); piece('tusk', V, F, 'tooth')
    if P.get('horns'):
        for x in (1, -1): p = a.HC + np.array([.52 * x, .10, .62]) * hr; q = smoothpath([p, p + np.array([.10 * x, 0, .04]), p + np.array([.16 * x, -.03, .12]), p + np.array([.14 * x, -.06, .20])], 9); V, F = tube(q, [[0, -1, 0]] * 9, np.linspace(.032, .006, 9), np.linspace(.032, .006, 9), 9); piece('horn', V, F, 'horn')
    if P.get('whiskers'):
        for x in (1, -1):
            for i in (-1, 0, 1): c = raycast(body, [a.M1 + np.array([x * .6, .10 * hr, i * .10 * hr * .5])], [-x, 0, 0])[0]; q = [c, c + np.array([x * .30, -.03, .05 * i + .02]) * hr, c + np.array([x * .62, .06, .10 * i]) * hr]; V, F = tube(smoothpath(q, 6), [[0, 0, 1]] * 6, np.linspace(.010, .003, 6) * hr, np.linspace(.010, .003, 6) * hr, 5); piece('whisker', V, F, 'whisker')
    if 'collar' in P.get('features', []): c = a.N0 * .35 + a.N2 * .65; ax = nrm(a.N2 - a.N0); u = X; v = np.cross(ax, u); pts = []; [pts.append(raycast(body, [c + (u * math.cos(t) + v * math.sin(t)) * .6], -(u * math.cos(t) + v * math.sin(t)))[0]) for t in np.linspace(0, 2 * math.pi, 25)]; V, F = tube(pts, [ax] * 25, .012, .024, 8); piece('collar', V, F, 'collar', lambda V, F: follow(V)); q = pts[6] if pts[6][2] < pts[18][2] else pts[18]; V, F = sphere(q + [0, -.012, -.04], (.026, .010, .026), 12, 7); piece('tag', V, F, 'gold', lambda V, F: follow(V), mat=1)
    baked = [p for p in pieces if 'paint' in p]; occ = [body] + ([jaw] if hasjaw else []) + ([locks] if L else []); img, UV, ov = bake(baked, sw, None, occ, cfg.get('texture_size', 1024))
    for p, u in zip(baked, UV): p['uvl'] = u
    J = dict(F=[list(map(float, q)) for q in a.F], H=[list(map(float, q)) for q in a.H], N0=list(map(float, a.N0)), N1=list(map(float, a.N1)), N2=list(map(float, a.N2)), shY=float(a.shY), hpY=float(a.hpY), zc=float(a.zc), ch=float(a.ch), cw=float(a.cw), lg=float(a.lg), wz=float(a.wz), hr=float(hr), mouth=list(map(float, a.M1)), stride=float(a.lg / .62), foot=s['foot'], trunk=[list(map(float, q)) for q in a.trunk] if a.trunk is not None else [], gait=P.get('gait', {}))
    J['pivots'] = {b[0]: list(b[2]) for b in B}; return dict(bones=B, pieces=pieces, sw=sw, image=img, rig=J, scale=a.scale, overlap=ov)
def sk_top(a): return a.s['skull'][2] * a.hr * .92
