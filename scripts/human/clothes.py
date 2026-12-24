"""Garments, shoes and accessories. Add an entry to TOPS / BOTTOMS / SHOES to create a new outfit piece."""
import math
import numpy as np
from core.geo import *
from human.body import torso_fn

#           sleeve: 0 none, .6 short, 2 long   loose: extra room   hem: height on the reference body (below .55 = skirt part, flares)
TOPS = dict(tshirt=dict(sleeve=.62, loose=.010, hem=.655, neck='crew'), hoodie=dict(sleeve=2, loose=.016, hem=.655, neck='hood', cuff=1, pocket=1), sweater=dict(sleeve=2, loose=.014, hem=.655, neck='crew', cuff=1),
            shirt=dict(sleeve=2, loose=.009, hem=.640, neck='collar', buttons=1, cuff=.5), polo=dict(sleeve=.62, loose=.009, hem=.650, neck='collar', placket=1), kurta=dict(sleeve=2, loose=.012, hem=.34, flare=.03, neck='band', placket=1, trim=1),
            blazer=dict(sleeve=2, loose=.018, hem=.600, flare=.0, neck='lapel', open=.052), coat=dict(sleeve=2, loose=.022, hem=.33, flare=.035, neck='lapel', open=.060), uniform=dict(sleeve=.66, loose=.009, hem=.655, neck='collar', buttons=1, badge=1, pockets=1),
            dress=dict(sleeve=.50, loose=.006, hem=.36, flare=.11, neck='crew', waist=1), tunic=dict(sleeve=2, loose=.010, hem=.47, flare=.05, neck='crew', trim=1))
BOTTOMS = dict(jeans=dict(r=(.090, .072, .066), end=.113, cuff=1, seam=1), trousers=dict(r=(.090, .072, .064), end=.090, crease=1), leggings=dict(r=(.082, .061, .046), end=.120), shorts=dict(r=(.094, .086, .080), end=.40), skirt=dict(skirt=.36, flare=.10), none=dict(r=(.082, .061, .046), end=.12))
SHOES = dict(sneakers=dict(top=.135), formal=dict(top=.120), boots=dict(top=.215), flats=dict(top=.095))
ACCESSORIES = ('backpack', 'id_card', 'glasses', 'sunglasses', 'cap', 'police_cap', 'tie', 'stethoscope', 'earrings', 'necklace', 'watch', 'belt', 'scarf', 'bindi')

def flare_fn(d, z0, z1, r0, flare):
    def f(p):
        t = np.clip((z0 - p[..., 2]) / (z0 - z1), 0, 1.1); R = r0 + flare * t; q = np.hypot(p[..., 0], (p[..., 1] - .004) * 1.30); return smax((q - R) * .93, np.maximum(z1 - p[..., 2], p[..., 2] - z0), .010)
    return f
def top_fn(d, k):
    g = TOPS[k]; T = d.T; o = g['loose']; body = torso_fn(d, o); L = d.limb; a = nrm(d.WR - d.EL); hz = T(g['hem']) if g['hem'] > .55 else g['hem'] * d.ls; long = g['hem'] <= .55; hipr = .176 * d.w * d.hip + o + d.belly * .5; ru, re, rw = [(q + o * 1.1) * (.55 + .45 * L) for q in (.056, .049, .041)]
    sk = flare_fn(d, T(.74), hz, hipr, g.get('flare', 0)) if long else None
    def f(p):
        m = mirror(p); r = body(p); s = g['sleeve']
        if s:
            if s > 1: q = smin(capsule(m, d.SH, d.EL, ru, re), capsule(m, d.EL, d.WR, re, rw), .02); q = smax(q, (m - d.WR) @ a - .006, .010)
            else: e = d.SH + (d.EL - d.SH) * s; u = nrm(d.EL - d.SH); q = smax(capsule(m, d.SH, d.SH + (d.EL - d.SH) * (s + .2), ru, re * 1.22), (m - e) @ u, .006)
            if g.get('cuff') and s > 1: q = smin(q, capsule(m, d.WR - a * .030, d.WR - a * .012, rw + .002, rw), .006)
            r = smin(r, q, .034)
        n = g['neck']; nz = d.nz
        if n == 'hood': r = smin(r, smin(torus(m, (0, .022, nz - .008), .108, .035, .48), ellipsoid(m, (0, .125, nz - .010), (.130, .070, .085)), .03), .022)
        if long: r = smin(r, sk(p), .03)
        else:
            if n in ('hood', 'crew') and g.get('cuff'): r = smin(r, smax(ellipsoid(m, (0, .002, hz + .034), (hipr + .004, (hipr + .004) * .78, .10)), np.abs(p[..., 2] - hz - .034) - .030, .012), .008)
            r = smax(r, hz - p[..., 2], .010)
        if g.get('pocket'): r = smin(r, smax(ellipsoid(m, (0, -.120 - d.belly, T(.785)), (.112, .026 + d.belly * .3, .062)), hz - p[..., 2], .01), .02)
        if n == 'lapel' or n == 'collar': r = smax(r, -capsule(p, (0, -.20, nz + .02), (0, .0, nz + .06), .050, .060), .010)
        return r
    return f
def bottom_fn(d, k):
    g = BOTTOMS[k]; T = d.T; L = .6 + .4 * d.limb
    if 'skirt' in g: return flare_fn(d, T(.74), g['skirt'] * d.ls, .170 * d.w * d.hip + d.belly * .5, g['flare'])
    rt, rk, ra = [q * L for q in g['r']]; end = g['end'] * (d.ls if g['end'] > .2 else 1); A = d.ANK + [-.005, 0, .02]
    def f(p):
        m = mirror(p); r = ellipsoid(m, (0, .006, d.hz + .035), (.166 * d.w * d.hip + d.belly * .5, .124 * (d.w * .5 + .5) * d.hip + d.belly * .6, .118)); l = smin(capsule(m, d.HIP - [0, 0, .01], d.KNEE, rt, rk), capsule(m, d.KNEE, A, rk, ra), .02); r = smin(r, l, .045)
        if g.get('cuff'): c = A + [0, 0, .02]; r = smin(r, smax(capsule(m, c - [0, 0, .05], c + [0, 0, .05], ra + .0075, ra + .0075), np.abs(p[..., 2] - end - .030) - .024, .008), .004)
        return smax(r, end - p[..., 2], .008)
    return f
def shoe_fn(d, k):
    X = d.ANK[0] + .003; t = SHOES[k]['top']; s = 1. if not d.fem else .93; sl = dict(formal=.8, flats=.72).get(k, 1.); toe = 1.12 if k == 'formal' else 1.
    def f(p):
        q0 = (p - [X, 0, 0]) / s; r = ellipsoid(q0, (0, -.085 * toe, .052 * sl), (.062, .092 * toe, .052 * sl)); r = smin(r, ellipsoid(q0, (0, .022, .066 * sl), (.056, .070, .070 * sl)), .05)
        if k != 'flats': r = smin(r, capsule(q0, (0, .018, .09), (0, .016, t), .050, .052), .02)
        q = np.stack([q0[..., 0], (q0[..., 1] + .035 * toe) * .50 / toe ** .5, q0[..., 2] * 0], -1); r = smin(r, smax(np.linalg.norm(q, axis=-1) - .0725, np.abs(q0[..., 2] - .018 * sl) - .018 * sl, .010), .006); return smax(r, -q0[..., 2], .004) * s
    return f
def hat_fn(k):
    def f(p):
        m = mirror(p); r = smax(ellipsoid(m, (0, .026, 1.500), (.248, .244, .232 if k == 'cap' else .200)), 1.568 - p[..., 2] - .10 * np.clip(-p[..., 1], -.3, .3) * .0, .012)
        if k == 'cap': b = smax(ellipsoid(m, (0, -.235, 1.585), (.165, .165, .045)), np.abs(p[..., 2] - 1.585 + (p[..., 1] + .235) * -.22 + m[..., 0] ** 2 * 1.2) - .008, .004); return smin(r, b, .012)
        r = smin(r, smax(ellipsoid(m, (0, .0, 1.735), (.272, .268, .060)), 1.69 - p[..., 2], .02), .03); b = smax(ellipsoid(m, (0, -.215, 1.590), (.160, .115, .045)), np.abs(p[..., 2] - 1.588 + (p[..., 1] + .215) * -.35) - .007, .004); return smin(r, b, .010)
    return f

def garment_paint(d, k, C, pattern='plain', pc=None, inner=None):
    """colour of a top at surface points"""
    g = TOPS[k]; T = d.T; hz = T(g['hem']) if g['hem'] > .55 else g['hem'] * d.ls; dk = C * .82; a = nrm(d.WR - d.EL); pc = pc if pc is not None else np.array([1, 1, 1.]); inner = inner if inner is not None else np.array([1, 1, 1.])
    def f(p, n):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; m = mirror(p); c = np.tile(C, (len(p), 1)); u = (m - d.WR) @ a; arm = (x > d.SH[0] + .06) & (z < d.SH[2]) & (np.minimum(capsule(m, d.SH, d.EL, .07, .06), capsule(m, d.EL, d.WR, .06, .055)) < .03) & (z > d.WR[2] - .05)
        if pattern == 'stripes': c = mix(c, pc, sstep(-.1, .1, np.sin(z * 2 * math.pi / .075)))
        elif pattern == 'checks': c = mix(c, pc, .5 * sstep(-.1, .1, np.sin(z * 2 * math.pi / .07)) + .5 * sstep(-.1, .1, np.sin(np.where(arm, y, p[:, 0]) * 2 * math.pi / .07)))
        elif pattern == 'floral': q = np.stack([p[:, 0] + p[:, 1] * np.sign(p[:, 0]) * .8, z], 1) / .070; q[:, 0] += .5 * (np.floor(q[:, 1]) % 2); q = q - np.floor(q) - .5; r = np.hypot(q[:, 0], q[:, 1]); a5 = np.arctan2(q[:, 1], q[:, 0]); c = mix(c, pc, 1 - sstep(-.02, .02, r - .20 - .085 * np.cos(5 * a5))); c = mix(c, C * .6, 1 - sstep(.05, .08, r))
        elif pattern == 'dots': q = np.stack([p[:, 0], z], 1) / .055; q[:, 0] += .5 * (np.floor(q[:, 1]) % 2); c = mix(c, pc, 1 - sstep(.20, .25, np.linalg.norm(q - np.floor(q) - .5, axis=1)))
        elif pattern == 'chest_band': c = mix(c, pc, sstep(T(.955), T(.957), z) * (1 - sstep(T(1.005), T(1.007), z)))
        if g.get('cuff') and g['sleeve'] > 1: c = mix(c, dk, arm * sstep(-.044, -.041, u))
        if g.get('cuff') == 1: rib = .5 + .5 * np.sin(np.arctan2(y, x) * 110); c = mix(c, dk, 1 - sstep(hz + .064, hz + .067, z)) * (1 - .08 * ((z < hz + .065) * rib))[:, None]
        if g.get('pocket'): px = x - np.interp(z, [T(.735), T(.79), T(.845)], [.128, .128, .082]); s = np.minimum(np.where((z > T(.732)) & (z < T(.848)), np.abs(px), 9), np.where(px < 0, np.minimum(np.abs(z - T(.848)), np.abs(z - T(.733))), 9)); c = mix(c, dk * .9, (y < -.06) * (1 - sstep(.0018, .0042, s)))
        front = y < -.03
        if g.get('open'):
            wd = np.interp(z, [hz, T(.80), T(.90), d.nz], [g['open'] * .75, g['open'] * .22 if k == 'blazer' else g['open'] * .8, g['open'] * .55 if k == 'blazer' else g['open'], g['open'] * 1.15]); vv = wd - x; c = mix(c, inner, front * sstep(-.001, .001, vv)); lw = np.interp(z, [T(.82), T(.93), d.nz - .02], [0, .040, .030]); c = mix(c, dk, front * (z > T(.82)) * sstep(-.001, .001, lw + vv) * (1 - sstep(-.001, .001, vv)))
        if g.get('buttons') or g.get('placket'):
            lo = T(.90) if g.get('placket') else hz; c = mix(c, dk, front * (z > lo) * (1 - sstep(.0012, .003, np.abs(p[:, 0] - .016)))); q = np.hypot(p[:, 0], (z - lo) % .072 - .036); c = mix(c, C * .55 + .3, front * (z > lo) * (z < d.nz - .05) * (1 - sstep(.0052, .0066, q)))
        if g.get('pockets'):
            for zz in (T(.985),): q = np.maximum(np.abs(x - .078) - .034, np.abs(z - zz) - .036); c = mix(c, dk * .9, front * (1 - sstep(.001, .003, np.abs(q)))); c = mix(c, dk, front * (q < 0) * (z > zz + .016))
        if g.get('trim'): c = mix(c, pc, 1 - sstep(hz + .022, hz + .024, z)); c = mix(c, pc, arm * sstep(-.026, -.023, u) if g['sleeve'] > 1 else 0 * x)
        if g.get('waist'): c = mix(c, pc, sstep(T(.800), T(.802), z) * (1 - sstep(T(.830), T(.832), z)) * (x < .24))
        fold = noise3(p * [1, 1, .45], 16) - .5; return c * (1 + .05 * fold)[:, None]
    return f
def bottom_paint(d, k, C):
    g = BOTTOMS[k]
    def f(p, n):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; c = np.tile(C, (len(p), 1))
        if k == 'jeans': lt = np.minimum(C * 1.35 + .05, 1); c = mix(c, lt, .40 * (1 - sstep(.4, 1.2, np.linalg.norm((np.stack([x, y, z], 1) - [d.HIP[0] + .01, -.08, .44 * d.ls]) / [.05, .06, .13], axis=1)))); c = mix(c, np.minimum(C * 1.5 + .12, 1), 1 - sstep(g['end'] + .053, g['end'] + .056, z)); s = np.where((np.abs(y - .004) < .02) & (x > d.HIP[0]), np.abs(y - .004), 9); c = mix(c, C * .72, (1 - sstep(.0015, .0035, s)) * (z > g['end'] + .06))
        if g.get('crease'): c = mix(c, C * 1.18 + .02, (y < 0) * (1 - sstep(.001, .004, np.abs(x - np.interp(z, [.1, d.KNEE[2], d.hz], [d.ANK[0], d.KNEE[0], d.HIP[0]])))) * (z < d.hz) * .7)
        return c * (1 + .05 * (noise3(p, 14) - .5))[:, None]
    return f
def shoe_paint(d, k, C):
    X = d.ANK[0] + .003
    def f(p, n):
        x, y, z = np.abs(p[:, 0]) - X, p[:, 1], p[:, 2]; c = np.tile(C, (len(p), 1)); w = np.array([1, 1, 1.])
        if k == 'sneakers': c = mix(c, w, np.maximum(1 - sstep(.036, .039, z), 1 - sstep(-.128, -.124, y))); s = np.abs((z - .050) - (y - .01) * -.55); c = mix(c, w, (np.abs(x) > .025) * (y > -.055) * (y < .045) * (1 - sstep(.006, .0085, s))); c = mix(c, C * .72, sstep(.118, .121, z)); c = mix(c, w * .65, (1 - sstep(.0012, .0028, np.abs(z - .021))) * .7)
        else: c = mix(c, C * .45, 1 - sstep(.022, .025, z)); c = mix(c, C * .7, (1 - sstep(.001, .003, np.abs(y + .105 + .5 * x * x / .06))) * (k != 'flats'))
        if k == 'boots': c = mix(c, C * .7, sstep(.196, .199, z))
        return c
    return f
