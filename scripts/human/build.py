"""Turns a validated human configuration into geometry, texture, skeleton weights and face shapes."""
import math
import numpy as np
from core.geo import *
from core.face import *
from materials.atlas import Swatches, bake
from human.body import *
from human.hair import *
from human.clothes import *
import human.clothes as CL

FING = ('uarm', 'farm', 'hand', 'idx1', 'idx2', 'fin1', 'fin2', 'thumb', 'thigh', 'shin', 'foot')
def skeleton(d, tail):
    b = [('root', None, (0, 0, 0)), ('hips', 'root', (0, .006, d.hz)), ('spine', 'hips', (0, .015, d.T(.74))), ('chest', 'spine', (0, .02, d.T(.93))), ('neck', 'chest', (0, .028, d.nz)), ('head', 'neck', (0, .025, d.HO))]
    hp = d.hp
    for s, x in (('L', 1), ('R', -1)):
        J = dict(uarm=d.SH, farm=d.EL, hand=d.WR, idx1=hp(.070, .034, 0), idx2=hp(.099, .037, 0), fin1=hp(.070, -.011, 0), fin2=hp(.099, -.013, 0), thumb=hp(.018, .026, .004), thigh=d.HIP, shin=d.KNEE, foot=d.ANK); Pn = dict(uarm='chest', farm='uarm' + s, hand='farm' + s, idx1='hand' + s, idx2='idx1' + s, fin1='hand' + s, fin2='fin1' + s, thumb='hand' + s, thigh='hips', shin='thigh' + s, foot='shin' + s)
        b += [(n + s, Pn[n], tuple(np.asarray(J[n]) * [x, 1, 1])) for n in FING]
    if tail: b += [('hair1', 'head', tuple(d.h2w(tail[0]))), ('hair2', 'hair1', tuple(d.h2w(tail[1])))]
    return [(n, p, tuple(float(q) for q in h)) for n, p, h in b]

def build(cfg, detail=1.):
    c = cfg; d = Dims(c); face = c['face']; col = {k: rgb(v) for k, v in c['colors'].items()}; skin = col['skin']; blush = np.clip(skin * [1.02, .74, .70] + [.05, 0, 0], 0, 1); hairc = col['hair']; o = c['outfit']; acc = o['accessories']; fem = d.fem; kid = c['age_group'] == 'child'; old = c['age_group'] == 'elderly'; hat = 'cap' if 'cap' in acc else 'police_cap' if 'police_cap' in acc else None
    head = head_fn(c); hf, tf, hlow, tail = hair_fn(c['hair']['style'], head); zc = 1.312 - .10 * (FACE[face['shape']][1] - 1); beard = beard_fn(c['beard'], head, zc)
    if hat and hf: h0 = hf; hf = lambda p: smax(h0(p), p[..., 2] - 1.60, .02)
    B = skeleton(d, tail); I = {b[0]: i for i, b in enumerate(B)}; nb = len(B); w2h, h2w = d.w2h, d.h2w; pieces = []
    top, bot, sho = top_fn(d, o['top']), bottom_fn(d, o['bottom']), shoe_fn(d, o['shoes']); hand = hand_fn(d); G = CL.TOPS[o['top']]; bare_arm = G['sleeve'] < 1; bare_leg = o['bottom'] in ('shorts', 'skirt', 'none'); g_ = CL.BOTTOMS[o['bottom']]; ankle = not bare_leg and g_['end'] > CL.SHOES[o['shoes']]['top'] - .02
    H_ = lambda f: (lambda p: f(w2h(p)) * d.hs)
    occ = [H_(head), top, bot, lambda p: sho(mirror(p)), lambda p: hand(mirror(p)), neck_fn(d)] + ([H_(hf)] if hf else [])
    # ------------------------------------------------ weights
    sst = sstep; T = d.T
    def blank(V): return np.zeros((len(V), nb))
    def side(W, V, n, w): W[:, I[n + 'L']] += w * (V[:, 0] > 0); W[:, I[n + 'R']] += w * (V[:, 0] <= 0)
    def trunk(W, z, k): h = 1 - sst(T(.70), T(.84), z); ch = sst(T(.86), T(1.02), z); W[:, I['hips']] += h * k; W[:, I['spine']] += (1 - h - ch) * k; W[:, I['chest']] += ch * k
    ua, fa = nrm(d.EL - d.SH), nrm(d.WR - d.EL); body0 = torso_fn(d, .008)
    def w_leg(W, V, k):
        z = V[:, 2]; lr = 1 / (1 + np.exp(-V[:, 0] / .012)); kn = 1 - sst(d.KNEE[2] - .055, d.KNEE[2] + .055, z)
        for s, q in (('L', lr), ('R', 1 - lr)): W[:, I['thigh' + s]] += k * (1 - kn) * q; W[:, I['shin' + s]] += k * kn * q
    def w_top(V, F):
        W = blank(V); m = mirror(V); z = V[:, 2]; da = np.minimum(capsule(m, d.SH, d.EL, .066, .058), capsule(m, d.EL, d.WR, .058, .050)); dt = body0(V); e = lambda q: np.exp(-np.maximum(q, -.02) / .016); u = (m - d.SH) @ ua; arm = e(da) / (e(da) + e(dt)) * sst(-.02, .09, u); arm = np.where((m[:, 0] < d.SH[0] * .66) | (z < T(.72)), 0, arm); arm = np.where((m[:, 0] > d.SH[0] + .12) & (da < .03), 1, arm); f = sst(-.055, .055, (m - d.EL) @ nrm(ua + fa))
        lg = (1 - sst(d.hz - .10, d.hz + .03, z)); trunk(W, z, (1 - arm) * (1 - lg)); side(W, V, 'uarm', arm * (1 - f)); side(W, V, 'farm', arm * f); w_leg_soft(W, V, lg); return smooth_weights(V, F, W, 10)
    def w_leg_soft(W, V, k):
        z = V[:, 2]; lr = sst(-.12, .12, V[:, 0]); kn = 1 - sst(d.KNEE[2] - .09, d.KNEE[2] + .05, z)
        for s, q in (('L', lr), ('R', 1 - lr)): W[:, I['thigh' + s]] += k * (1 - kn * .8) * q; W[:, I['shin' + s]] += k * kn * .8 * q
    def w_bot(V, F):
        W = blank(V); th = 1 - sst(d.hz - .10, d.hz + .08, V[:, 2]); W[:, I['hips']] = 1 - th; (w_leg_soft if o['bottom'] == 'skirt' else w_leg)(W, V, th); return smooth_weights(V, F, W, 10)
    def w_hand(V, F):
        W = blank(V); q = (mirror(V) - d.WR) / d.hk; L = np.stack([q @ d.HF, q @ d.HT, q @ d.HN], 1); a = L[:, 0]; df = np.array([np.minimum(capsule(L, x, y, .0112, .0108), capsule(L, y, z, .0108, .0094)) for x, y, z in finger_bones()]); fid = df.argmin(0); dth = np.minimum(capsule(L, *THUMB[:2], .0165, .0135), capsule(L, *THUMB[1:], .0135, .0112)); td = nrm([.707, .707, .1]); tw = sst(.004, .024, (L - THUMB[0]) @ td) * (dth < df.min(0) - .002) * (L[:, 1] > .030); f1 = np.minimum(sst(.062, .078, a), 1 - tw); jt = np.array([.070 + f[2] * .5 for f in FG])[fid]; f2 = np.minimum(sst(-.007, .007, a - jt), f1); ix = (fid == 0).astype(float); cu = np.minimum((1 - sst(-.012, .014, a)) * (1 - tw), 1 - tw - f1)
        for n, w in (('thumb', tw), ('farm', cu), ('hand', np.maximum(0, 1 - tw - f1 - cu)), ('idx1', (f1 - f2) * ix), ('idx2', f2 * ix), ('fin1', (f1 - f2) * (1 - ix)), ('fin2', f2 * (1 - ix))): side(W, V, n, w)
        return smooth_weights(V, F, W, 1)
    def one(n): return lambda V, F: np.eye(nb)[np.full(len(V), I[n])]
    def w_head(V, F):
        W = blank(V); z = V[:, 2]; nk = (np.hypot(V[:, 0], V[:, 1] - .02) < .09); h = np.where(nk & (z < d.HO + .03 * d.hs), sst(d.HO - .06, d.HO + .03, z), 1); W[:, I['head']] = h; W[:, I['neck']] = (1 - h) * sst(d.nz - .05, d.nz + .02, z); W[:, I['chest']] = 1 - W.sum(1); return W
    def w_hair(V, F):
        W = blank(V); z = V[:, 2]; k = sst(d.HO + .03, d.nz - .06, z) * .75; W[:, I['head']] = 1 - k; W[:, I['neck']] = k * .5; W[:, I['chest']] = k * .5; return W
    # ------------------------------------------------ painted sculpts
    def add(n, fn, lo, hi, h, faces, mode, paint, w, xf=None, back=None):
        V, F = retopo(fn, lo, hi, h, faces * detail, mode)
        if xf: V = xf(V)
        pieces.append(dict(name=n, V=V, F=F, paint=(lambda p, q: paint(back(p), q)) if back else paint, W=w(V, F), mesh='Body', mat=0))
    stub = c['beard'] in ('stubble', 'short_beard', 'full_beard', 'goatee', 'moustache')
    def p_head(p, n):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; m = np.stack([x, y, z], 1); q = np.tile(skin, (len(p), 1)); r = np.linalg.norm((m - [.118, -.150, 1.352]) / [.042, .06, .028], axis=1); q = mix(q, blush, (.62 if fem or kid else .40) * (1 - sstep(.3, 1.1, r))); r = np.linalg.norm((p - [0, -.245, 1.382]) / [.032, .035, .024], axis=1); q = mix(q, blush, .34 * (1 - sstep(.4, 1.3, r))); r = np.linalg.norm((m - [.240, .004, 1.414]) / [.022, .026, .038], axis=1); q = mix(q, blush * .95, .45 * (1 - sstep(.7, 1.1, r)))
        if stub: r = smax(z - np.interp(x, [0, .06, .115, .16, .21], [zc + .045, zc + .035, zc + .03, zc + .075, zc + .16]), y - .02, .02); q = mix(q, mix(skin, hairc, .55), .55 * (1 - sstep(-.02, .012, r)))
        if c['hair']['style'] == 'buzz': q = mix(q, hairc, .5 * sstep(1.55, 1.60, z + .3 * np.maximum(0, y) - .02))
        if old:
            for zz in (1.560, 1.585): q = mix(q, skin * .80, (y < 0) * (x < .085) * .55 * (1 - sstep(.001, .004, np.abs(z - zz - .012 * np.cos(x * 30)))))
            s = np.abs(x - np.interp(z, [zc + .0, zc + .055], [.078, .042])); q = mix(q, skin * .80, (y < 0) * (z > zc) * (z < zc + .055) * .5 * (1 - sstep(.001, .004, s)))
        if fem: r = np.hypot(p[:, 0] / .060, (z - zc + .002) / .019); q = mix(q, col.get('lips', blush), (y < 0) * .70 * (1 - sstep(.80, 1.05, r)))
        return q
    add('head', head, (-.29, -.30, 1.16), (.29, .25, 1.72), .0095, 1500, 'sym', p_head, w_head, h2w, w2h)
    nk = neck_fn(d); add('neck', nk, (-.11, -.09, d.nz - .17), (.11, .14, d.HO + .17), .010, 170, 'sym', lambda p, n: np.tile(skin * .97, (len(p), 1)), w_head)
    hp_ = lambda base: (lambda p, n: mix(np.tile(base, (len(p), 1)), np.clip(base * 1.25 + .06, 0, 1), .55 * sstep(.2, .95, n[:, 2]) * sstep(1.52, 1.72, p[:, 2])) * (1 + .10 * np.sin(p[:, 0] * 90 + p[:, 2] * 30))[:, None])
    if hf and hat:                                                        # under a hat: only a close layer at the sides and back, no fringe
        hf0 = hf; hf = lambda p: smax(smax(hf0(p), np.minimum(head(p) - .020, 9.) - 9. * (p[..., 2] < 1.50), .006), np.maximum(-(p[..., 1] + .055), p[..., 2] - 1.62) - .2 * (p[..., 2] < 1.44), .012)
    if hf: add('hair', hf, (-.36, -.36, hlow), (.36, .36, 1.90), .0085, 2300, 'one', hp_(hairc), w_hair, h2w, w2h)
    if tf:
        def w_tail(V, F): W = blank(V); k = sstep(d.h2w(tail[0])[2] - .02, d.h2w(tail[1])[2], V[:, 2]); a = 1 - sstep(-.04, .10, V[:, 1] - d.h2w((0, .20, 0))[1]); k = sstep(.50, .02, (V[:, 2] - d.h2w((0, 0, 1.18))[2]) / (.42 * d.hs)); W[:, I['hair2']] = k; W[:, I['hair1']] = 1 - k; return W
        add('hairtail', tf, (-.14, .12, 1.12), (.14, .46, 1.66), .009, 420, 'one', hp_(hairc), w_tail, h2w, w2h)
    if beard: add('beard', beard, (-.27, -.32, 1.08), (.27, .10, 1.54), .0065, 1000 if c['beard'] != 'moustache' else 420, 'sym', lambda p, n: np.tile(hairc, (len(p), 1)) * (1 + .12 * np.sin(p[:, 0] * 260))[:, None], one('head'), h2w, w2h)
    r = .62 + .0; inner = rgb(o.get('inner_color') or '#FFFFFF'); long = G['hem'] < .55
    add('top', top, (-.75, -.33, (G['hem'] * d.ls if long else T(G['hem'])) - .05), (.75, .40, d.nz + .12), .0108, 1500 + 500 * long, 'sym', garment_paint(d, o['top'], col['top'], o.get('pattern', 'plain'), rgb(o.get('pattern_color') or '#FFFFFF'), inner), w_top)
    if o['bottom'] != 'none': g = CL.BOTTOMS[o['bottom']]; add('bottom', bot, (-.40, -.33, (g['skirt'] if 'skirt' in g else g['end']) * (d.ls if 'skirt' in g or g['end'] > .2 else 1) - .04), (.40, .33, d.hz + .22), .0105, 850, 'sym', bottom_paint(d, o['bottom'], col['bottom']), w_bot)
    if bare_leg or ankle: add('legs', leg_fn(d) if bare_leg else leg_fn(d, .055, .045, .036), (.0, -.12, .06), (.30, .12, d.hz + .12), .0095, 300, 'pair', lambda p, n: np.tile(skin, (len(p), 1)), lambda V, F: smooth_weights(V, F, (lambda W: (w_leg(W, V, np.ones(len(V))), W)[1])(blank(V)), 6))
    if bare_arm:
        def w_arm(V, F): W = blank(V); f = sst(-.05, .05, (mirror(V) - d.EL) @ nrm(ua + fa)); side(W, V, 'uarm', 1 - f); side(W, V, 'farm', f); return smooth_weights(V, F, W, 5)
        L = d.limb * .5 + .5; add('arms', arm_fn(d, .050 * L, .043 * L, .034 * L, 2), (.04, -.13, d.WR[2] - .08), (d.WR[0] + .08, .13, d.SH[2] + .09), .0085, 420, 'pair', lambda p, n: np.tile(skin, (len(p), 1)), w_arm)
    add('hands', hand, tuple(d.WR + [-.10, -.17, -.24]), tuple(d.WR + [.17, .13, .09]), .0038, 1100, 'pair', lambda p, n: mix(np.tile(skin, (len(p), 1)), blush, .25 * sst(.11, .14, (mirror(p) - d.WR) @ d.HF / d.hk)), w_hand)
    X = d.ANK[0]; add('shoes', sho, (X - .11, -.24, -.03), (X + .11, .14, CL.SHOES[o['shoes']]['top'] + .09), .0078, 340, 'pair', shoe_paint(d, o['shoes'], col['shoes']), lambda V, F: (lambda W, k: (side(W, V, 'foot', 1 - k), side(W, V, 'shin', k), W)[2])(blank(V), sst(.12, .17, V[:, 2]) * (o['shoes'] == 'boots')))
    if hat: hc = rgb(o.get('hat_color') or c['colors']['top']); add('hat', hat_fn(hat), (-.33, -.44, 1.50), (.33, .33, 1.86), .0085, 1500, 'sym', lambda p, n: mix(np.tile(hc, (len(p), 1)), hc * .55, (1 - sstep(1.602, 1.605, p[:, 2])) if hat == 'police_cap' else (p[:, 1] < -.225) * .4), one('head'), h2w, w2h)
    if 'backpack' in acc:
        off = [0, .0 + d.belly * .2, d.T(.93) - .93]; pc = rgb(o.get('bag_color') or '#33497F'); pc2 = np.clip(pc * 1.35 + .05, 0, 1)
        def f_pack(p): p = p - off; m = mirror(p); r = rbox(m, (0, .222, .930), (.138, .082, .182), .062); r = smin(r, rbox(m, (0, .306, .872), (.104, .036, .088), .032), .010); r = smin(r, rbox(m, (.146, .215, .835), (.020, .045, .062), .018), .008); return smax(r, -smax(np.abs(r) - .005, np.abs(p[..., 2] - 1.012) - .003, .002), .003)
        add('pack', f_pack, (-.21, .08, off[2] + .70), (.21, .39, off[2] + 1.16), .0098, 520, 'sym', lambda p, n: mix(mix(np.tile(pc, (len(p), 1)), pc2, sstep(.316, .322, p[:, 1]) * (p[:, 2] < off[2] + .965)), rgb('#F26B4E'), sstep(1.0065, 1.0095, p[:, 2] - off[2]) * (1 - sstep(1.0145, 1.0175, p[:, 2] - off[2]))), one('chest'))
    # ------------------------------------------------ swatch-coloured small parts
    cols = dict(eyewhite=np.array([1, 1, 1.]) * .985, iris=col['eyes'], pupil=rgb('#1A171E'), lash=rgb('#231B26'), brow=np.clip(hairc * (.8 if hairc.mean() > .35 else 1), 0, 1), skin=skin * .985, trim=np.clip(col['top'] * .82, 0, 1), collar=(np.array([1, 1, 1.]) if G['neck'] in ('hood', 'crew') and o['top'] in ('hoodie',) else col['top'] if G['neck'] != 'lapel' else inner), white=np.array([1, 1, 1.]), metal=rgb('#C9D2DC'), gold=rgb('#E8B84B'), dark=rgb('#2A2E3A'), accent=rgb(o.get('accent_color') or '#F26B4E'), bag2=np.clip(rgb(o.get('bag_color') or '#33497F') * 1.35 + .05, 0, 1), cream=rgb('#FFF3D6'), glass=rgb('#1D2430'), tear=rgb('#BFE6FF'), gum=rgb('#E58FA0'))
    sw = Swatches(cols)
    def piece(n, V, F, s, w=None, mesh='Body', mat=0, morphs=None, uvv=None): pieces.append(dict(name=n, V=np.asarray(V), F=F, sw=s, W=w if isinstance(w, np.ndarray) else (w or one('head'))(np.asarray(V), F), mesh=mesh, mat=mat, morphs=morphs or {}, uvv=uvv))
    es = dict(small=.88, medium=1., large=1.13)[face['eye_size']] * (1.10 if kid else 1.05 if fem else 1.); ey = [Eye(head, .0835 * FACE[face['shape']][0], 1.440, .0465 * es, .0545 * es, .021 * es, s) for s in (1, -1)]
    for q in build_eyes(ey, sw, dict(lash=.0085 if fem else .0060), h2w): piece(q['name'], q['V'], q['F'], q['sw'], mesh='Face', mat=q['mat'], morphs=q['morphs'])
    for s in (1, -1): q = build_brow(head, s, .088 * FACE[face['shape']][0], 1.526 + .06 * (es - 1), .046, dict(thin=.0075, medium=.0115, thick=.0145)[face['brows']], h2w); piece(q['name'], q['V'], q['F'], 'brow', mesh='Face', morphs=q['morphs'])
    mw = .062 * dict(small=.88, medium=1., wide=1.14)[face['mouth']]; per = dict(friendly=dict(o=.55, c=1.1), confident=dict(o=.30, c=.9), shy=dict(o=.12, w=.72, c=.7), aggressive=dict(o=.14, w=.92, c=-.55), nervous=dict(o=.22, w=.86, c=-.2), mysterious=dict(o=.10, w=.86, c=.6), cheerful=dict(o=.8, w=1.05, c=1.25), serious=dict(o=.10, w=.86, c=.1), calm=dict(o=.12, w=.88, c=.7)).get(c['personality'], dict(o=.4, c=.9))
    q = build_mouth(head, zc, mw, .020, .040, h2w, per); piece('mouth', q['V'], q['F'], None, mesh='Face', morphs=q['morphs'], uvv=q['uvv'])
    for s in (1, -1):                                                      # a tear waits inside each eye until the "tears" shape slides it out
        e = ey[s < 0]; t = snap(head, [[s * .098, -.20, 1.362]])[0][0]; V, F = sphere(t + [0, -.004, 0], (.0085, .0065, .013), 10, 6); V[:, 2] += np.maximum(0, V[:, 2] - t[2]) * .8; hid = e.c - e.n * .03 + (V - t) * .1; piece('tear', h2w(hid), F, 'tear', mesh='Face', mat=1, morphs=dict(tears=h2w(V) - h2w(hid)))
    surf = lambda pts, f=top: snap(f, pts); near = None
    def follow(V, F):                                                      # accessories copy the weights of the closest garment points
        src = next(p for p in pieces if p['name'] == 'top'); V = np.asarray(V); return np.array([src['W'][np.argsort(((src['V'] - v) ** 2).sum(1))[:5]].mean(0) for v in V])
    def ribbon(n, pts, k, w, h, s, lift=.004, f=top, seg=8, wt=None): q, g = surf(smoothpath(pts, k), f); V, F = tube(q, g, w, h, seg, lift); piece(n, V, F, s, wt or follow); return q, g
    nz = d.nz; nr = .080 if not fem else .072; nn = G['neck']; bl = d.belly
    if nn in ('crew', 'hood', 'band'): a = np.linspace(0, 2 * math.pi, 25); V, F = tube([(nr * math.sin(k), .026 - (nr + .004) * math.cos(k), nz + (.0 if nn != 'band' else .012) - .026 * math.cos(k)) for k in a], [[0, 0, 1]] * 25, .0135 if nn != 'band' else .007, .024 if nn != 'band' else .030, 8); piece('collar', V, F, 'collar' if nn != 'crew' else 'trim', one('chest'))
    if nn in ('collar', 'lapel'):
        V, F = tube([(nr * math.sin(k), .026 - (nr + .002) * math.cos(k), nz + .008 - .020 * math.cos(k)) for k in np.linspace(.42, 2 * math.pi - .42, 23)], [[0, 0, 1]] * 23, .008, .030, 8); piece('collar', V, F, 'collar', one('chest'))
        for s in (1, -1):
            A = np.array([[s * .012, -.062, nz + .012], [s * .088, -.030, nz + .026], [s * .092, -.075, nz - .022], [s * .046, -.118, nz - .058]]); A = np.vstack([A, A + [0, -.009, .006]]); F = orient_out(A, [(4, 5, 6, 7)], lambda q: np.array([0, -1., .3])); F = F + [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; F = F if s > 0 else [f if i == 0 else f[::-1] for i, f in enumerate(F)]; piece('collarflap', A, F, 'collar', one('chest'))
    front = lambda x, z: raycast(top, [[x, -.6, z]], [0, 1, 0])[0]
    if o['top'] == 'hoodie':
        for s in (1, -1): q, g = ribbon('cord', [(s * .046, -.135, nz - .062), (s * .048, -.150, nz - .10), (s * .050, -.150, T(1.0)), (s * .052, -.150, T(.952))], 8, .0052, .0052, 'cream', .004, seg=6); V, F = tube([q[-1], q[-1] - [0, 0, .010], q[-1] - [0, 0, .022]], [g[-1]] * 3, .0066, .0066, 6, .004); piece('cord', V, F, 'accent', follow)
    if 'tie' in acc: z0 = nz - .045; z1 = T(.79); V, F = tube([front(0, z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 9)], [[0, -1, .1]] * 9, np.array([.017, .013, .015, .018, .021, .024, .027, .024, .004]), .006, 8, .006); piece('tie', V, F, 'accent', follow)
    if 'backpack' in acc:
        for s in (1, -1): k = d.sw; ribbon('strap', [(s * .095 * k, .165, T(1.075)), (s * .112 * k, .085, nz), (s * .120 * k, .0, nz + .015), (s * .122 * k, -.085, nz - .03), (s * .122 * k, -.150, T(1.03)), (s * .130 * k, -.155, T(.93)), (s * .155 * k, -.130, T(.835)), (s * .200 * k, -.030, T(.790)), (s * .185 * k, .090, T(.785)), (s * .140 * k, .150, T(.790))], 26, np.interp(np.arange(26), [0, 14, 17, 25], [.0255, .0255, .012, .012]), .0085, 'bag2')
    if 'id_card' in acc:
        for s in (1, -1): ribbon('lanyard', [(s * .098, -.040, nz - .015), (s * .080, -.120, nz - .065), (s * .040, -.155, T(1.0)), (s * .004, -.165, T(.890))], 12, .0075, .0022, 'accent', .0065)
        a, b = front(0, T(.89)), front(0, T(.80)); z = nrm(a - b); y = nrm(np.array([0, 1., 0]) - z * z[1]); R = np.stack([np.cross(y, z), y, z], 1); k = a - z * .050 - y * .018; wt = follow(k[None], None); W = lambda V, F: np.repeat(wt, len(V), 0)
        for off, hh, s in (((0, 0, 0), (.034, .003, .044), 'white'), ((0, -.0032, .034), (.034, .0009, .010), 'accent'), ((-.013, -.0032, -.001), (.014, .0009, .017), 'bag2'), ((-.013, -.0040, .002), (.007, .0009, .008), 'skin'), ((.017, -.0032, .008), (.011, .0009, .0024), 'metal'), ((.017, -.0032, -.001), (.011, .0009, .0024), 'metal'), ((0, -.0032, -.031), (.025, .0009, .0032), 'metal')): V, F = box(k + R @ np.array(off), hh, R); piece('idcard', V, F, s, W)
    for gl in ('glasses', 'sunglasses'):
        if gl in acc:
            for e in ey:
                a = np.linspace(0, 2 * math.pi, 25); r = [e.at(np.array(0.), np.array(0.)) + e.n * .010 + e.u * 1.22 * e.W * math.cos(q) + e.v * 1.12 * e.H * math.sin(q) * (1 - .06 * math.cos(2 * q)) for q in a]; V, F = tube(r, [e.n] * 25, .0042, .0042, 6); piece('glasses', h2w(V), F, 'dark')
                if gl == 'sunglasses': cc = np.mean(r[:-1], 0); V = np.array(r[:-1] + [cc + e.n * .004]); F = orient_out(V, [(i, (i + 1) % 24, 24) for i in range(24)], lambda q: e.n); piece('lens', h2w(V), F, 'glass', mat=1)
                o1 = r[0] if (r[0][0] * e.sd > r[12][0] * e.sd) else r[12]; V, F = tube(smoothpath([o1, [e.sd * .205, -.10, 1.452], [e.sd * .222, .02, 1.455], [e.sd * .222, .05, 1.43]], 9), [[e.sd, 0, .2]] * 9, .0040, .0028, 6, .004); piece('glasses', h2w(V), F, 'dark')
            i = [min(((e.at(np.array(q * .0), np.array(.0)) + e.n * .010 + e.u * 1.22 * e.W * q) for q in (1, -1)), key=lambda v: abs(v[0])) for e in ey]; V, F = tube([i[0], (i[0] + i[1]) / 2 + [0, -.010, .008], i[1]], [[0, 0, 1.]] * 3, .0042, .0036, 6); piece('glasses', h2w(V), F, 'dark')
    if 'stethoscope' in acc:
        for s in (1, -1): ribbon('steth', [(s * .02, .10, nz + .02), (s * .095, .03, nz + .02), (s * .10, -.08, nz - .02), (s * .075, -.15, T(1.02)), (s * .055, -.16, T(.93)), (s * .05, -.16, T(.90) if s > 0 else T(.87))], 18, .0058, .0058, 'dark', .008, seg=6)
        q = front(-.05, T(.855)); V, F = sphere(q + [0, -.010, 0], (.021, .010, .021), 14, 7); piece('steth', V, F, 'metal', follow)
    if 'earrings' in acc:
        for s in (1, -1): V, F = sphere((s * .214, .0, 1.345), (.010, .010, .012), 10, 6); piece('earring', h2w(V), F, 'gold', mat=1)
    if 'necklace' in acc:
        ribbon('necklace', [(-.085, .0, nz - .01), (-.06, -.10, nz - .05), (0, -.14, nz - .10), (.06, -.10, nz - .05), (.085, .0, nz - .01)], 17, .0030, .0030, 'gold', .004, seg=6); q = front(0, nz - .105); V, F = sphere(q + [0, -.006, 0], (.010, .006, .012), 10, 6); piece('necklace', V, F, 'gold', follow)
    if 'watch' in acc: a = np.linspace(0, 2 * math.pi, 17); ce = d.WR - fa * .016; u1 = nrm(np.cross(fa, [0, 1, 0])); v1 = np.cross(fa, u1); rr = .046 * (.55 + .45 * d.limb) + (.012 if G['sleeve'] > 1 else -.004); V, F = tube([ce + (u1 * math.cos(q) + v1 * math.sin(q)) * rr for q in a], [fa] * 17, .003, .010, 8); piece('watch', V, F, 'dark', one('farmL')); V, F = sphere(ce + u1 * np.sign(u1[0]) * (rr + .003), (.016, .016, .016), 12, 7); piece('watch', V, F, 'metal', one('farmL'))
    if 'belt' in acc or 'badge' in G and G['badge']:
        z = T(.672); a = np.linspace(0, 2 * math.pi, 33); q = raycast(lambda p: np.minimum(top(p), bot(p)), [[.5 * math.sin(k), -.5 * math.cos(k), z] for k in a], np.array([[-math.sin(k), math.cos(k), 0] for k in a])[0]) if False else np.array([raycast(lambda p: np.minimum(top(p), bot(p)), [[.5 * math.sin(k), -.5 * math.cos(k), z]], [-math.sin(k), math.cos(k), 0])[0] for k in a]); V, F = tube(q, [[0, 0, 1.]] * 33, .006, .017, 8); piece('belt', V, F, 'dark', follow); V, F = box(q[0] + [0, -.007, 0], (.020, .004, .015)); piece('belt', V, F, 'gold', follow)
    if G.get('badge'):
        q = front(.078, T(1.012)); V, F = sphere(q + [0, -.004, 0], (.016, .005, .019), 6, 5); piece('badge', V, F, 'gold', follow)
        for s in (1, -1): p0 = np.array([[s * d.SH[0] * .72, .012, d.SH[2] + .10], [s * (d.SH[0] + .045), .012, d.SH[2] + .07]]); q, g = snap(top, p0); V, F = tube([q[0], q.mean(0) + [0, 0, .006], q[1]], [g[0]] * 3, .020, .005, 8, .005); piece('epaulette', V, F, 'dark', follow)
    if hat == 'police_cap': V, F = sphere((0, -.232, 1.662), (.024, .010, .028), 6, 5); piece('capbadge', h2w(V), F, 'gold')
    if 'scarf' in acc: a = np.linspace(0, 2 * math.pi, 25); V, F = tube([(.100 * math.sin(k), .024 - .104 * math.cos(k), nz + .010 - .028 * math.cos(k)) for k in a], [[0, 0, 1]] * 25, .030, .036, 10); piece('scarf', V, F, 'accent', one('neck')); ribbon('scarf', [(.05, -.13, nz - .03), (.06, -.16, T(1.0)), (.07, -.16, T(.90))], 8, .034, .010, 'accent', .010)
    if 'bindi' in acc: q = raycast(head, [[0, -1, 1.505]], [0, 1, 0])[0]; V, F = sphere(q, (.0075, .004, .0075), 10, 5); piece('bindi', h2w(V), F, 'accent')
    if o['shoes'] == 'sneakers':
        for s in (1, -1):
            for y in (-.052, -.074, -.096): xs = np.linspace(-.024, .024, 5); f = lambda p: sho(mirror(p)); q = raycast(f, [[s * (X + .003) + k, y + .006 * math.cos(k * 60), .3] for k in xs], [0, 0, -1]); V, F = tube(q, grad(f, q), .0050, .0045, 6, .002); piece('laces', V, F, 'white', one('footL' if s > 0 else 'footR'))
    # ------------------------------------------------ texture
    baked = [p for p in pieces if 'paint' in p]; img, UV, ov = bake(baked, sw, mouth_painter(dict(mouth=rgb('#6E2438'), tongue=rgb('#F07C7C')), mw, .020, .040 * 1.), occ, cfg.get('texture_size', 1024))
    for p, u in zip(baked, UV): p['uvl'] = u
    J = {k: [float(x) for x in np.asarray(getattr(d, k)).ravel()] for k in ('SH', 'EL', 'WR', 'HIP', 'KNEE', 'ANK', 'HF', 'HT', 'HN')}; J.update(hk=float(d.hk), hs=float(d.hs), HO=float(d.HO), nz=float(d.nz), hz=float(d.hz), ts=float(d.ts), ls=float(d.ls), al=float(d.al), belly=float(d.belly), sw=float(d.sw), spine=[0, .015, float(d.T(.74))], chest=[0, .02, float(d.T(.93))], tail=bool(tail))
    return dict(bones=B, pieces=pieces, sw=sw, image=img, rig=J, scale=c['height_cm'] / 175., overlap=ov)
