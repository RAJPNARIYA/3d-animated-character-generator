"""Birds: egg-shaped body, hinged beak, three-part wings modelled fully spread, slim legs. Settings in species/bird.json."""
import math
import numpy as np
from core.geo import *
from core.face import Eye, build_eyes
from materials.atlas import Swatches, bake
AGE = dict(baby=(1.25, .6, .5), young=(1.08, .85, .85), adult=(1, 1, 1), old=(1, 1, 1))
def build(cfg, detail=1.):
    P = cfg['build']; s = P['shape']; hs, wl, sz = AGE[cfg['age']]; col = {k: rgb(v) for k, v in P['colors'].items()}; bd = np.array(s['body']); L = s['leg']; zc = L + bd[2] * .92; ti = math.radians(s['tilt']); R = np.array([[1, 0, 0], [0, math.cos(ti), math.sin(ti)], [0, -math.sin(ti), math.cos(ti)]]); hr = s['head'] * hs; top = np.array([0, -bd[1] * .52, zc + bd[2] * .62]); HC = top + np.array([0, -s['neck'] * .55, s['neck'] + hr * .50]); bk = s['beak']; bl, br = bk['len'], bk['r']; B0 = HC + [0, -hr * .80, -hr * .14]; w = s['wing']; wl = w['len'] * wl; ww = w['w']; SH = np.array([bd[0] * .82, -bd[1] * .22, zc + bd[2] * .42]); T0 = np.array([0, bd[1] * .80, zc - bd[2] * .02 + math.sin(-ti) * bd[1] * .5]); tl = s['tail']['len']; tw = s['tail']['w']; TD = nrm([0, 1, -math.tan(ti * .55)])
    def core(m): q = (m - [0, 0, zc]) @ R.T; d = ellipsoid(q, (0, 0, 0), bd); d = smin(d, ellipsoid(q, (0, bd[1] * .55, -.02), (bd[0] * .62, bd[1] * .62, bd[2] * .60)), .08); return d
    def skull(m): return smin(ellipsoid(m, HC, (hr * .98, hr, hr * .96)), capsule(m, top + [0, .05, -.05], HC, bd[0] * .62, hr * .72), .07)
    def body(p): m = mirror(p); d = smin(core(m), skull(m), .06); q = m - T0; y = q @ TD; up = nrm(np.cross([1., 0, 0], TD)); z = q @ up; W = tw * (.55 + .55 * np.clip(y / tl, 0, 1)); f = smax(smax(np.abs(z) - .020, m[..., 0] - W, .02), smax(y - tl - .05 * np.cos(m[..., 0] * 60) * tl, -y - .08, .02), .015); d = smin(d, f, .04); return smin(d, capsule(m, (bd[0] * .42, .02, zc - bd[2] * .55), (bd[0] * .44, .0, L * .90), .062, .034), .03)
    def wing(p):
        x = p[..., 0] - SH[0]; y = p[..., 1] - SH[1]; z = p[..., 2] - SH[2]; t = np.clip(x / wl, 0, 1); lead = -ww * .30 - ww * .22 * np.sin(t * math.pi * .9) + t ** 2 * ww * .55; ch = ww * (1.0 - .18 * t) * (1 - .55 * np.clip((t - .72) / .28, 0, 1) ** 2); sc = .055 * np.abs(np.sin((x / wl) * math.pi * 7)) * ww * 2.0; trail = lead + ch - sc * .5; c = z - .035 * np.sin(t * math.pi) + .10 * np.clip((y - lead) / ww, 0, 1) * .25; th = .020 * (1.25 - .55 * t); return smax(smax(np.abs(c) - th, np.maximum(lead - y, y - trail), .018), np.maximum(-x - .06, x - wl), .018)
    bh = bk['type']
    def beak(m, up):
        if bh == 'cone': d = capsule(m, B0, B0 + [0, -bl, -.012], br, .008)
        elif bh == 'flat': d = capsule(m * [.62, 1, 1.35], (B0) * [.62, 1, 1.35], (B0 + [0, -bl, -.02]) * [.62, 1, 1.35], br * .8, br * .62) * .8
        else: d = chain(m, [B0, B0 + [0, -bl * .62, .0], B0 + [0, -bl * .92, -br * .95]], [br, br * .72, .010], .02)
        z = m[..., 2] - B0[2] + br * .20; return smax(d, -z if up else z + .001, .004) if up else smax(smax(d, z + .001, .004), B0[1] - bl * (.62 if bh == 'hook' else .93) - m[..., 1], .01)
    pat = P['pattern']; pieces = []
    HIP = np.array([bd[0] * .42, .015, zc - bd[2] * .45]); ANK = np.array([bd[0] * .44, .0, .030]); KNEE = (HIP + ANK) / 2 + [0, .0, -.0]; KNEE = np.array([HIP[0], -.035, (HIP[2] + ANK[2]) / 2 + .02]); W1, W2 = SH + [wl * .34, -.02, 0], SH + [wl * .68, -.01, 0]
    B = [('root', None, (0, 0, 0)), ('body', 'root', (0, 0, zc)), ('neck', 'body', tuple(top)), ('head', 'neck', tuple(HC + [0, .02, -hr * .75])), ('jaw', 'head', tuple(B0 + [0, br * .6, -br * .1])), ('tail', 'body', tuple(T0))]
    for sd, x in (('L', 1), ('R', -1)): B += [(n + sd, (p + sd) if p != 'body' else p, tuple(np.asarray(j) * [x, 1, 1])) for n, p, j in (('wing1', 'body', SH), ('wing2', 'wing1', W1), ('wing3', 'wing2', W2), ('thigh', 'body', HIP), ('shin', 'thigh', KNEE), ('foot', 'shin', ANK))]
    B = [(n, p, tuple(float(q) for q in h)) for n, p, h in B]; I = {b[0]: i for i, b in enumerate(B)}; nb = len(B); one = lambda n: (lambda V: np.eye(nb)[np.full(len(V), I[n])])
    def wb(V, F): W = np.zeros((len(V), nb)); m = mirror(V); h = sstep(top[2] + .02, HC[2] - hr * .55, V[:, 2]) * (V[:, 1] < bd[1] * .3); n = sstep(top[2] - .10, top[2] + .04, V[:, 2]) * (V[:, 1] < 0); t = sstep(T0[1] - .02, T0[1] + .08, V[:, 1]); W[:, I['head']] = h; W[:, I['neck']] = n * (1 - h); W[:, I['tail']] = t * (1 - n); W[:, I['body']] = np.maximum(0, 1 - W.sum(1)); k = sstep(zc - bd[2] * .62, L * .95, V[:, 2]) * (np.abs(m[:, 0] - HIP[0]) < .09) * (V[:, 1] < .12); W *= (1 - k)[:, None]; W[:, I['thighL']] = k * (V[:, 0] > 0); W[:, I['thighR']] = k * (V[:, 0] <= 0); return smooth_weights(V, F, W, 5)
    def feathers(c, p, k): return c * (1 + .10 * k * (noise3(p * [1, .5, 1], 42) - .5) + .05 * k * np.sin((p[:, 1] + .35 * np.sin(np.abs(p[:, 0]) * 40) * .05) * 75))[:, None]
    def pbody(p, n):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; c = np.tile(col['base'], (len(p), 1)); r = np.sqrt((x / (bd[0] * .78)) ** 2 + ((z - zc + .04) / (bd[2] * .90)) ** 2); hd = sstep(HC[2] - hr * 1.05, HC[2] - hr * .85, z) * (y < bd[1] * .4)
        c = mix(c, col['light'], sstep(1.05, .85, r) * (y < .02) * sstep(.15, -.25, n[:, 1]) * (1 - hd) * (pat != 'hood')); c = mix(c, col['dark'], sstep(T0[1] + .05, T0[1] + .12, y) * .85)
        if pat == 'hood': c = mix(c, col['light'], np.maximum(hd, sstep(T0[1] + .05, T0[1] + .12, y)))
        if pat == 'disc': q = np.hypot((x - hr * .40) / (hr * .50), (z - HC[2] - hr * .05) / (hr * .58)); c = mix(c, col['light'], sstep(1.05, .92, q) * (y < HC[1])); c = mix(c, col['dark'], .6 * sstep(.62, .70, noise3(p, 24)) * (1 - hd) * (y < 0))
        if pat != 'hood' and pat != 'disc': c = mix(c, col['dark'], .5 * sstep(HC[2] + hr * .55, HC[2] + hr * .85, z)); 
        return feathers(c, p, 1.)
    def pwing(p, n):
        x = np.abs(p[:, 0]) - SH[0]; y = p[:, 1] - SH[1]; c = np.tile(col['wing'], (len(p), 1)); t = np.clip(x / wl, 0, 1); lead = -ww * .30 - ww * .22 * np.sin(t * math.pi * .9) + t ** 2 * ww * .55; v = (y - lead) / ww; c = mix(c, col['dark'], sstep(.60, .66, v + .05 * np.abs(np.sin(t * math.pi * 7)))); c = mix(c, col['base'], sstep(.30, .24, v + .04 * np.abs(np.sin(t * math.pi * 9)))); ln = np.abs(np.sin(t * math.pi * 7)); return c * (1 - .16 * (ln < .10) * (v > .3))[:, None]
    ex = SH[0] + wl + .1; V, F = retopo(body, (-bd[0] - .12, HC[1] - hr - .1, L * .6), (bd[0] + .12, T0[1] + tl + .14, HC[2] + hr + .1), .0135, 2100 * detail, 'sym', relax=10); pieces.append(dict(name='body', V=V, F=F, paint=pbody, W=wb(V, F), mesh='Body', mat=0))
    V, F = retopo(wing, (SH[0] - .09, SH[1] - ww * .8, SH[2] - .12), (ex, SH[1] + ww * 1.1, SH[2] + .12), .0105, 620 * detail, 'pair', relax=5); W = np.zeros((len(V), nb)); x = np.abs(V[:, 0]) - SH[0]; a, b = sstep(wl * .24, wl * .44, x), sstep(wl * .58, wl * .78, x)
    for sd, q in (('L', V[:, 0] > 0), ('R', V[:, 0] <= 0)): W[:, I['wing1' + sd]] = (1 - a) * q; W[:, I['wing2' + sd]] = (a - b).clip(0) * q; W[:, I['wing3' + sd]] = b * q
    pieces.append(dict(name='wings', V=V, F=F, paint=pwing, W=W / W.sum(1, keepdims=True), mesh='Body', mat=0))
    for up, n in ((1, 'head'), (0, 'jaw')): f = lambda p, u=up: beak(mirror(p), u); V, F = retopo(f, (-.13, B0[1] - bl - .06, B0[2] - br * 2.4), (.13, B0[1] + br + .04, B0[2] + br * 1.6), .0068, 190 * detail, 'sym', relax=4); pieces.append(dict(name='beak' + 'LU'[up], V=V, F=F, paint=lambda p, n: mix(np.tile(col['beak'], (len(p), 1)), rgb('#A8485A'), (n[:, 2] * (-1 if up else 1) > .8) * (np.abs(p[:, 2] - B0[2] + br * .2) < .006) * .9), W=one(n)(V), mesh='Body', mat=0))
    cols = dict(eyewhite=np.array([1, 1, 1.]) * .985, iris=col['eyes'], pupil=rgb('#15131A'), lash=rgb('#231B26'), skin=(col['light'] if pat in ('hood', 'disc') else col['base']) * .97, legs=col['legs'], claw=col['legs'] * .55, crest=col['crest']); sw = Swatches(cols)
    def piece(n, V, F, sn, w, mesh='Body', mat=0, morphs=None): V = np.asarray(V); pieces.append(dict(name=n, V=V, F=F, sw=sn, W=w(V), mesh=mesh, mat=mat, morphs=morphs or {}))
    owl = pat == 'disc'; es = s['eye'] * hr; ax = (.30, -.95, .05) if owl else (.66, -.74, .08); eyes = []
    for x in (1, -1): a = nrm(np.array(ax) * [x, 1, 1]); e0 = HC + np.array([x * (.42 if owl else .60), -.60, .16]) * hr; eyes.append(Eye(body, 0, 0, es, es * 1.06, es * .46, x, .3, tuple(a), e0 + a * .5))
    for q in build_eyes(eyes, sw, dict(iris=.88, pup=.62 if owl else .78, lash=.0060)): piece(q['name'], q['V'], q['F'], q['sw'], one('head'), 'Face', q['mat'], q['morphs'])
    for x, sd in ((1, 'L'), (-1, 'R')):
        m = np.array([x, 1, 1]); r = .0145 if P['height_m'] < .6 else .019; V, F = tube(np.array([HIP + [0, 0, -.03], KNEE, KNEE + (ANK - KNEE) * .12, ANK]) * m, [[1, 0, 0]] * 4, r, r, 8); zz = V[:, 2]; k = sstep(KNEE[2] + .02, KNEE[2] - .02, zz); W = np.zeros((len(V), nb)); W[:, I['shin' + sd]] = k; W[:, I['thigh' + sd]] = 1 - k; piece('leg', V, F, 'legs', lambda V, W=W: W)
        for an, ln in ((0, .105), (30, .088), (-30, .088), (180, .055)): d = np.array([math.sin(math.radians(an)), -math.cos(math.radians(an)), 0]); q = np.array([ANK * m + [0, 0, .002], ANK * m + d * ln * .55 + [0, 0, -.008], ANK * m + d * ln + [0, 0, -.018]]); V, F = tube(q, [[0, 0, 1.]] * 3, [r * 1.05, r * 1.0, r * .75], [r, r * .8, r * .6], 7); piece('toe', V, F, 'legs', one('foot' + sd)); V, F = tube(np.array([q[2], q[2] + d * .018 + [0, 0, -.006]]), [[0, 0, 1.]] * 2, [r * .6, r * .1], [r * .5, r * .1], 6); piece('claw', V, F, 'claw', one('foot' + sd))
    if s.get('crest'):
        k = s['crest'] * hr
        if owl:
            for x in (1, -1): c = HC + np.array([x * .55, .0, .72]) * hr; V, F = tube(np.array([c - [0, 0, .05], c + np.array([x * .10, .02, .22]) * hr, c + np.array([x * .22, .05, .55]) * hr]), [[0, -1, 0]] * 3, [.055, .042, .006], [.035, .028, .006], 8); piece('crest', V, F, 'crest', one('head'))
        else:
            for i in range(4): c = HC + np.array([0, -.10 + .24 * i, .90 - .05 * i * i]) * hr; V, F = tube(np.array([c - [0, 0, .03], c + np.array([0, .16, .34]) * k, c + np.array([0, .55, .62]) * k]), [[1, 0, 0]] * 3, [.018, .022, .004], [.024, .030, .004], 8); piece('crest', V, F, 'crest', one('head'))
    baked = [p for p in pieces if 'paint' in p]; img, UV, ov = bake(baked, sw, None, [body], cfg.get('texture_size', 1024))
    for p, u in zip(baked, UV): p['uvl'] = u
    H = HC[2] + hr; J = dict(zc=float(zc), HIP=[float(q) for q in HIP], KNEE=[float(q) for q in KNEE], ANK=[float(q) for q in ANK], pivots={b[0]: list(b[2]) for b in B}, stride=1., mouth=[float(q) for q in B0 + [0, -bl, 0]], foot='claw'); return dict(bones=B, pieces=pieces, sw=sw, image=img, rig=J, scale=P['height_m'] / H * sz * cfg['size'], overlap=ov)
