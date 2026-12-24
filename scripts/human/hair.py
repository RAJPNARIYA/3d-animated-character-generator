"""Hairstyles and beards, sculpted from tapering locks around a fitted cap (head reference space)."""
import numpy as np
from core.geo import *

def lock(L, a, b, c, r0, r1=None, r2=None): P = bez(a, b, c); t = np.linspace(0, 1, len(P)); L.append((P, np.interp(t, [0, .45, 1], [r0, r0 * .98 if r1 is None else r1, .018 if r2 is None else r2])))
def fringe(L, lift=1., drop=0.):
    for a, b, c, r in (((-.105, .00, 1.640), (-.160, -.165, 1.715), (-.196, -.105, 1.562), .044), ((-.095, -.03, 1.655), (-.120, -.235, 1.745), (-.128, -.182, 1.572), .048), ((-.085, -.03, 1.665), (-.075, -.262, 1.775), (-.040, -.206, 1.574), .052), ((-.050, -.03, 1.672), (.005, -.268, 1.790), (.052, -.204, 1.572), .054), ((-.005, -.03, 1.672), (.090, -.245, 1.775), (.122, -.180, 1.566), .052), ((.050, -.01, 1.660), (.170, -.165, 1.735), (.192, -.110, 1.548), .047)):
        lock(L, a, (b[0], b[1], 1.66 + (b[2] - 1.66) * lift), (c[0], c[1], c[2] - drop), r, None, .021)
def back(L, low=1.350, r=.047):
    for x in (-.10, -.035, .035, .10): lock(L, (x * .8, -.01, 1.665), (x * 1.3 + .02, .140, 1.712), (x * 1.5 + .02, .205, 1.580), .052, None, .016)
    for x in (-.140, -.075, 0, .075, .140): lock(L, (x, .140, 1.60), (x * 1.15, .246, 1.50), (x * .95, .190, low), r, None, .016)
    for s in (1, -1): lock(L, (s * .14, .03, 1.62), (s * .236, .07, 1.60), (s * .203, .090, 1.485), .044, None, .018); lock(L, (s * .14, -.04, 1.62), (s * .226, -.045, 1.59), (s * .200, -.040, 1.490), .038, .034, .014)
def sideswept(L):
    for x, dx, r in ((.09, .115, .044), (.06, -.05, .050), (.02, -.14, .052), (-.03, -.18, .048), (-.08, -.165, .042)): lock(L, (.085 if x > .07 else .07, -.03, 1.672), (x + dx * .35, -.215, 1.735), (x + dx, -.140 if abs(x + dx) > .15 else -.185, 1.545), r, None, .020)
def curtain(L, low, r=.050, n=9, front=True):
    for a in np.linspace(-1.95, 1.95, n): s, c = np.sin(a), np.cos(a); lock(L, (s * .13, .02 + c * .11, 1.60), (s * .245, .03 + c * .215, 1.47), (s * .205, .035 + c * .170, low), r, r, .022)
    if front:
        for s in (1, -1): lock(L, (s * .10, -.08, 1.64), (s * .235, -.120, 1.52), (s * .200, -.090, low + .05), .040, .038, .018)
def curls(L, r, n, low):
    g = np.pi * (3 - 5 ** .5); rng = np.random.default_rng(4)
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; q = (1 - z * z) ** .5; d = np.array([np.cos(i * g) * q, np.sin(i * g) * q, z]); p = np.array([0, .026, 1.490]) + d * [.205, .200, .200]
        if p[2] < low + max(0, -p[1]) * 1.15 or (p[1] < -.02 and p[2] < 1.52) or (abs(p[0]) > .15 and p[2] < 1.47): continue
        p = p + d * r * .25; k = r * rng.uniform(.88, 1.12); L.append((np.array([p, p + 1e-3]), np.array([k, k])))

HAIR = ('short_wavy', 'side_part', 'spiky', 'buzz', 'curly', 'afro', 'bald', 'long_straight', 'bob', 'ponytail', 'bun', 'shoulder_wavy')
def hair_fn(style, head, thick=.014):
    """-> (main sculpt or None, tail sculpt or None, lower z bound, tail joints)"""
    L, TL = [], []; k = .006; low = 1.28; tail = None; hl = [1.625, 1.612, 1.570, 1.440, 1.485, 1.335, 1.300]; cap = thick; mass = None
    if style == 'bald': return None, None, 0, None
    if style == 'short_wavy': fringe(L); back(L)
    elif style == 'side_part': sideswept(L); back(L, 1.375, .040); k = .012
    elif style == 'spiky':
        g = np.pi * (3 - 5 ** .5)
        for i in range(34):
            z = 1 - .85 * (i + .5) / 34; q = (1 - z * z) ** .5; d = np.array([np.cos(i * g) * q, np.sin(i * g) * q, z]); p = np.array([0, .02, 1.48]) + d * .185
            if not (p[1] < -.1 and p[2] < 1.58): lock(L, p, p + d * .055 + [0, .0, .03], p + d * .085 + [0, -.03, .055], .046, .036, .010)
        back(L, 1.375, .036)
    elif style == 'buzz': cap = .007; hl = [1.605, 1.595, 1.555, 1.430, 1.480, 1.350, 1.320]
    elif style == 'curly': curls(L, .050, 95, 1.36); k = .010
    elif style == 'afro': curls(L, .088, 85, 1.36); k = .02
    elif style == 'long_straight': sideswept(L); curtain(L, 1.05, .034, 15); mass = (1.07, .205); k = .016
    elif style == 'shoulder_wavy':
        sideswept(L); mass = (1.20, .215); k = .014
        for a in np.linspace(-1.9, 1.9, 13): s, c = np.sin(a), np.cos(a); lock(L, (s * .14, .03 + c * .12, 1.57), (s * .285, .035 + c * .235, 1.36), (s * .205, .04 + c * .180, 1.165), .042, .044, .026)
    elif style == 'bob': fringe(L, .8); curtain(L, 1.215, .034, 15); mass = (1.235, .215); k = .016
    elif style in ('ponytail', 'bun'):
        sideswept(L); cap = .018; hl = [1.610, 1.600, 1.565, 1.470, 1.480, 1.36, 1.33]
        if style == 'bun': L.append((np.array([[0, .235, 1.60], [0, .236, 1.601]]), np.array([.078, .078]))); k = .012
        else:
            tail = [(0, .215, 1.585), (0, .315, 1.47), (0, .325, 1.28)]; L.append((np.array([[0, .195, 1.585], [0, .225, 1.590]]), np.array([.034, .034])))
            for x, y in ((0, 0), (.026, .01), (-.026, .01), (0, .028), (0, -.018)): lock(TL, (x * .4, .215 + y * .3, 1.585), (x * 1.5, .345 + y, 1.50), (x * .6, .325 + y, 1.20), .030, .042, .012)
    def f(p):
        d = np.minimum(head(p), ellipsoid(p, (0, .026, 1.488), (.205, .198, .200))) - cap; line = np.interp(p[..., 1], [-.22, -.13, -.085, -.045, .055, .11, .21], hl); d = smax(d, line - p[..., 2], .016); d = smax(d, np.abs(p[..., 0]) - (.212 + cap), .01)
        if mass:
            z = p[..., 2]; r = mass[1] * np.interp(z, [mass[0], mass[0] + .10, 1.50, 1.60], [.90, 1.0, 1.02, .85]); q = np.hypot(p[..., 0], (p[..., 1] - .045) * 1.12) - r; q = smax(q, smax(mass[0] - z, z - 1.60, .02), .03); q = smax(q, -(p[..., 1] + np.interp(np.abs(p[..., 0]), [0, .13, .17, .21], [-.09, -.05, .055, .075])), .02); d = smin(d, q, .02)
        for P, R in L: d = smin(d, chain(p, P, R, 1e-6) if len(P) > 2 else capsule(p, P[0], P[1], R[0], R[1]), k)
        return smax(d, -(head(p) + (.004 if style == 'buzz' else .010)), .004)
    lo = min([1.27] + [P[:, 2].min() - .06 for P, _ in L]); tf = (lambda p: np.min([chain(p, P, R, 1e-6) for P, R in TL], 0) if len(TL) < 2 else _u(p, TL, .010)) if TL else None
    return f, tf, lo, tail
def _u(p, L, k):
    d = chain(p, *L[0], 1e-6)
    for P, R in L[1:]: d = smin(d, chain(p, P, R, 1e-6), k)
    return d
BEARDS = ('none', 'stubble', 'moustache', 'goatee', 'short_beard', 'full_beard')
def beard_fn(style, head, zc):
    """-> sculpt or None. zc: mouth height; a gap is always left for the lips"""
    if style in ('none', 'stubble'): return None
    t = dict(moustache=0, goatee=.016, short_beard=.013, full_beard=.030)[style]
    def f(p):
        m = mirror(p); r = 9 * np.ones(p.shape[:-1])
        if t:
            top = np.interp(m[..., 0], [0, .06, .115, .16, .21], [zc - .026, zc - .012, zc + .02, zc + .075, zc + .16]); r = smax(head(p) - t * (1 + .25 * np.sin(p[..., 0] * 120) * (style == 'full_beard') * .4), p[..., 2] - top, .012); r = smax(r, p[..., 1] - .012, .012)
            if style == 'goatee': r = smax(r, m[..., 0] - .055, .012)
            r = smax(r, -ellipsoid(p, (0, -.22, zc - .008), (.066, .09, .026)), .008)
            if style == 'full_beard': r = smin(r, ellipsoid(m, (0, -.150, zc - .135), (.075, .055, .060)), .04)
        if style != 'goatee' or True:
            q = project(head, np.array([[.006, -.235, zc + .027], [.040, -.22, zc + .024], [.074, -.19, zc + .004]]), 10); r = smin(r, chain(m, q, [.0165, .0175, .010] if style in ('short_beard', 'full_beard') else [.0125, .0135, .005], .006), .004)
        return smax(r, -(head(p) + (.034 if t else .008)), .003)      # beards reach well under the skin: a thicker body remeshes without holes
    return f
