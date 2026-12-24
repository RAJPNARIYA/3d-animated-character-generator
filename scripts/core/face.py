"""Eyes, eyelids, brows and mouth with expression shape keys. Shared by humans and animals."""
import math
import numpy as np
from core.geo import *
from materials.atlas import MOUTH

class Eye:
    """A shallow dome set into the head. frame: c centre, u right, v up, n outwards."""
    def __init__(s, head, x, z, W, H, D, sd, fwd=.55, axis=(0, -1, 0), start=None):
        s.W, s.H, s.D, s.sd = W, H, D, sd; p = raycast(head, [start if start is not None else [sd * x, -1.5, z]], [0, 1, 0] if start is None else -np.asarray(axis, float))[0]
        n = nrm(grad(head, p[None])[0] + np.asarray(axis, float) * fwd); s.n = n; s.u = nrm(np.cross([0, 0, 1.], n)); s.v = np.cross(n, s.u); s.c = p - n * D * .55
        ring = [(q * math.cos(a), q * math.sin(a)) for q in (.5, .72, .86) for a in np.linspace(0, 6.28, 30)]
        for _ in range(200):
            if head(np.array([s.at(np.array(q[0]), np.array(q[1])) for q in ring])).min() > .0012 * W / .05: break
            s.c = s.c + n * W * .012
    def at(s, x, y, l=0.):
        z = np.sqrt(np.maximum(0, 1 - x * x - y * y))[..., None]; x, y = np.asarray(x)[..., None], np.asarray(y)[..., None]
        return s.c + s.u * x * (s.W + l) + s.v * y * (s.H + l) + s.n * z * (s.D + l)

def eye_pieces(e, sw, gaze=(0, 0), pupil=1., lid=0., arc=-1., tilt=0., lower=1., style=None):
    """-> list of (name, V, F, swatch, eye_material?) for one expression state; topology never changes, so states become shape keys"""
    st = dict(iris=.70, pup=.63, slit=1., lash=.0062, lids='skin', hl=True); st.update(style or {}); NA = 28; A = np.linspace(0, 2 * math.pi, NA + 1)[:-1]; x, y = np.cos(A), np.sin(A); k = e.W / .05; out = []
    ri = st['iris'] * pupil; ox, oy = -.07 * e.sd + gaze[0], -.03 + gaze[1]; m = math.hypot(ox, oy); lim = .94 - ri
    if m > lim > 0: ox *= lim / m; oy *= lim / m
    def ring(L): return np.array(L).reshape(-1, 3), grid_faces(len(L), NA, True)
    V, F = ring([e.at(x, y) - e.n * .022 * k, *[e.at(q * x, q * y) for q in (1, .96, .88, .78, .66, .53, .39, .25, .12, .001)]]); out.append(('white', V, F, 'eyewhite', 1))
    V, F = ring([e.at(ri * q * x + ox, ri * q * y + oy, .0014 * k) for q in (1, .9, .8, .7, .6)]); out.append(('iris', V, F, 'iris', 1))
    pr = ri * st['pup']; V, F = ring([e.at(pr * q * x * st['slit'] + ox, pr * q * y + oy, .0021 * k) for q in (1, .8, .55, .3, .001)]); out.append(('pupil', V, F, 'pupil', 1))
    if st['hl']:
        a = np.linspace(0, 2 * math.pi, 13)[:-1]
        for hx, hy, r in ((.25, .30, .19), (-.24, -.32, .09)): L = [e.at(ox + hx * ri / .7 + r * q * np.cos(a), oy + hy * ri / .7 + r * q * np.sin(a), (.0030 + .0006 * (1 - q)) * k) for q in (1, .001)]; out.append(('glint', np.array(L).reshape(-1, 3), grid_faces(2, 12, True), 'eyewhite', 1))
    n = 17; xs = np.sin(np.linspace(-1, 1, n) * math.pi / 2) * .9995; top = np.sqrt(1 - xs ** 2); meet = np.clip(-.18 + arc * (.46 * (1 - xs ** 2) - .20), -top, top); sl = tilt * xs * e.sd     # tilt>0: inner corner down (angry)
    for up in (1, -1):
        ll = np.clip((lid if up > 0 else lower * max(0, (lid - .12) / .88)) + (sl * -.45 * (1 if up > 0 else 0) + (abs(tilt) * .22 if up > 0 else 0)) * (1 - lid), 0, 1); ed = np.clip(up * top * (1 - ll) + meet * ll, -top, top); l = (.0056 if up > 0 else .0050) * k
        P = [e.at(xs, up * top, l) - e.n * .022 * k] + [e.at(xs, up * top + (ed - up * top) * q, l) for q in np.linspace(0, 1, 7)]; out.append(('lid' + 'UL'[up < 0], np.array(P).reshape(-1, 3), grid_faces(8, n), st['lids'], 0))
        if up > 0:
            c = e.at(xs * .985, ed * .985, .0064 * k); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.tile(e.n, (n, 1)); S = np.cross(T, N); w = st['lash'] * k * (1 - np.abs(xs) ** 6 * .75) * (1 + .35 * np.clip(xs * e.sd, 0, 1)); L = np.array([c + S * (w * math.cos(q))[:, None] + N * (.0042 * k * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 7)[:-1]]).transpose(1, 0, 2)[1:-1]; out.append(('lash', L.reshape(-1, 3), grid_faces(L.shape[0], 6, True), 'lash', 0))
    return out

EYE_STATES = dict(blinkL=dict(lid=1), blinkR=dict(lid=1), blinkMidL=dict(lid=.5), blinkMidR=dict(lid=.5), happyEyes=dict(lid=1, arc=1), squint=dict(lid=.42), angryLids=dict(tilt=1.), sadLids=dict(tilt=-1.), wideEyes=dict(pupil=.74),
                  lookL=dict(gaze=(.20, 0)), lookR=dict(gaze=(-.20, 0)), lookU=dict(gaze=(0, .18)), lookD=dict(gaze=(0, -.18)))
def build_eyes(eyes, sw, style=None, xf=lambda v: v):
    """-> pieces: dicts(name,V,F,uv,mat,morphs). Each expression is stored as an offset from the open eye."""
    out = []
    for e in eyes:
        base = eye_pieces(e, sw, lid=.05, style=style); ST = {}
        for k, kw in EYE_STATES.items():
            if (k.endswith('L') and k.startswith('blink') and e.sd < 0) or (k.endswith('R') and k.startswith('blink') and e.sd > 0): continue
            kw = dict(dict(lid=.05), **kw); g = kw.pop('gaze', None)
            if g is not None: kw['gaze'] = (g[0] * np.sign(e.u[0]) if e.u[0] else g[0], g[1])
            ST[k] = eye_pieces(e, sw, style=style, **kw)
        for i, (n, V, F, c, m) in enumerate(base):
            if n[:3] in ('whi', 'iri', 'pup', 'gli'): F = orient_out(V, F, lambda q, e=e: e.n)
            elif n[:3] == 'lid': F = orient_out(V, F, lambda q, e=e: e.n + (q - e.c) * 3)
            else: F = orient_out(V, F, lambda q, e=e: e.n)
            mo = {k: xf(S[i][1]) - xf(V) for k, S in ST.items()}; out.append(dict(name=f'eye_{n}_{"L" if e.sd > 0 else "R"}', V=xf(V), F=F, sw=c, mat=m, morphs={k: d for k, d in mo.items() if np.abs(d).max() > 1e-6}))
    return out

# ---------------------------------------------------------------- mouth: a patch hugging the face
MOUTH_STATES = dict(open=dict(o=1.15, w=.92), wide=dict(o=.55, w=1.18), round=dict(o=.95, w=.75, r=1.), closed=dict(o=.10, w=.86, c=.6), smile=dict(o=.95, w=1.14, c=1.35), frown=dict(o=.16, w=.90, c=-1.1), teeth=dict(o=.42, w=1.05, c=.15))
def mouth_patch(head, zc, W, sag, H, o=.42, w=1., c=1., r=0., lift=.0036):
    nx, nz = 22, 5; t = np.sin(np.linspace(-1, 1, nx + 1) * math.pi / 2); v = np.linspace(0, 1, nz + 1)
    a = zc + sag * c * (t * t - (.5 if c < 0 else 0)); b = a - H * o * np.maximum(0, 1 - np.abs(t) ** 2.2) ** .85; X = W * w * t; q = np.sqrt(1 - t * t); zo = zc - H * .30; a = a * (1 - r) + (zo + H * .55 * o * q) * r; b = b * (1 - r) + (zo - H * .55 * o * q) * r; X = X * (1 - r) + W * .50 * w * t * r; b = np.minimum(b, a - .0026)
    P = np.stack([np.repeat(X[:, None], nz + 1, 1), np.full((nx + 1, nz + 1), -1.5), a[:, None] + (b - a)[:, None] * v], -1).reshape(-1, 3); P = raycast(head, P, [0, 1, 0]); P = P + grad(head, P) * lift
    u0, v0, u1, v1 = MOUTH; uv = np.stack([np.repeat((u0 + (u1 - u0) * (t + 1) / 2)[:, None], nz + 1, 1), np.repeat((v1 + (v0 - v1) * v)[None], nx + 1, 0)], -1).reshape(-1, 2)
    return P, grid_faces(nx + 1, nz + 1), uv
def build_mouth(head, zc, W, sag, H, xf=lambda v: v, base=None, lift=.0036):
    b = dict(o=.42, w=1., c=1., r=0.); b.update(base or {}); P, F, uv = mouth_patch(head, zc, W, sag, H, lift=lift, **b); F = orient_out(P, F, lambda q: np.array([0, -1., 0])); mo = {}
    for k, s in MOUTH_STATES.items(): mo[k] = xf(mouth_patch(head, zc, W, sag, H, lift=lift, **dict(b, **s))[0]) - xf(P)
    return dict(name='mouth', V=xf(P), F=F, uvv=uv, mat=0, morphs=mo)
def mouth_painter(cols, W, sag, H):
    def f(t, w):
        x = W * t; a = sag * t * t; b = a - H * np.maximum(0, 1 - np.abs(t) ** 2.2) ** .85; z = a + (b - a) * w; c = np.tile(cols['mouth'], (len(t), 1)); r = np.hypot(x / (W * .55), (z + H * .92) / (H * .43)); c = mix(c, cols['tongue'], 1 - sstep(.95, 1.05, r)); return mix(c, np.array([1, .995, .98]), 1 - sstep(.31 * H, .345 * H, (a - z) + .35 * np.abs(x) ** 1.5 * W / .062))
    return f
def build_brow(head, sd, x, z, half, thick, xf=lambda v: v, bend=.011, amp=1.):
    def P(dz=0., rot=0.):
        t = np.linspace(-1, 1, 9); xx = sd * (x + half * t); zz = z - bend * t * t - .004 * t + dz + rot * t; q = raycast(head, np.stack([xx, np.full(9, -1.5), zz], 1), [0, 1, 0]); g = grad(head, q); return tube(q, g, thick * (1 - np.abs(t) ** 3 * .55) * (1 - .22 * t), thick * .48, 8, thick * .17)
    V, F = P(); s = half / .046 * amp
    m = dict(browUp=xf(P(.017 * s)[0]) - xf(V), browDown=xf(P(-.010 * s, .012 * s)[0]) - xf(V), browSad=xf(P(.006 * s, -.013 * s)[0]) - xf(V))
    if sd > 0: m['browUpL'] = xf(P(.020 * s, .004 * s)[0]) - xf(V)                # one raised eyebrow
    return dict(name='brow_' + 'LR'[sd < 0], V=xf(V), F=F, sw='brow', mat=0, morphs=m)
