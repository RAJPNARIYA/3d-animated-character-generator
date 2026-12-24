"""Human sculpt: proportions from the configuration, then body, hands, clothes. Canonical height is 1.75; the exporter scales to real height."""
import math
import numpy as np
from core.geo import *

AGES = dict(child=dict(hs=1.20, leg=.93, w=.96, limb=.95, hand=.90), teenager=dict(hs=1.05, leg=1., w=.95, limb=.95, hand=.97), young_adult=dict(hs=1., leg=1., w=1., limb=1., hand=1.), adult=dict(hs=.95, leg=1.02, w=1.04, limb=1.04, hand=1.02), elderly=dict(hs=.98, leg=.96, w=1.02, limb=.94, hand=1.))
BODIES = dict(slim=dict(w=.89, belly=0, limb=.88, chest=.97), average=dict(w=1., belly=0, limb=1., chest=1.), muscular=dict(w=1.05, belly=-.006, limb=1.14, chest=1.13), heavy=dict(w=1.16, belly=.045, limb=1.16, chest=1.06))
class Dims:
    def __init__(d, c):
        a, b = AGES[c['age_group']], BODIES[c['body_type']]; fem = c['gender'] == 'female'; d.fem = fem; d.hs = a['hs']; d.w = a['w'] * b['w']; d.limb = a['limb'] * b['limb'] * (.90 if fem else 1); d.belly = b['belly']; d.chest = b['chest']; d.sw = (.90 if fem else 1) * (b['chest'] * .5 + .5) * a['w'] * (b['w'] * .4 + .6); d.hip = 1.05 if fem else 1.; d.waist = .88 if fem else 1.; d.hand = a['hand'] * (.92 if fem else 1)
        d.HO = 1.75 - .50 * d.hs; k = d.HO / 1.25; d.hz = .62 * k * a['leg']; d.nz = d.HO - .10 * d.hs; d.sz = d.nz - .082 * k; d.ts = (d.sz - d.hz) / (1.068 - .62); d.ls = d.hz / .62; d.al = d.ts * .55 + d.ls * .45
        d.SH = np.array([.150 * d.sw, .012, d.sz]); d.EL = d.SH + np.array([.188, .006, -.183]) * d.al; d.WR = d.EL + np.array([.114, -.048, -.163]) * d.al
        d.HIP = np.array([.086 * d.w * d.hip * .5 + .043, .006, d.hz]); d.KNEE = np.array([d.HIP[0] + .014, -.008, .375 * d.ls]); d.ANK = np.array([d.HIP[0] + .025, .014, .100]); f = nrm(d.WR - d.EL); d.HF = f; t = np.array([-.1, -1., 0]); d.HT = nrm(t - f * (t @ f)); n = np.cross(f, d.HT); d.HN = n * -np.sign(n[0]); d.hk = 1.12 * d.hand
    def T(d, z): return d.hz + (z - .62) * d.ts                          # torso heights of the reference body
    def h2w(d, v): return (np.asarray(v) - [0, 0, 1.25]) * d.hs + [0, 0, d.HO]
    def w2h(d, p): return (p - [0, 0, d.HO]) / d.hs + [0, 0, 1.25]
    def hp(d, f, t, n): return d.WR + (d.HF * f + d.HT * t + d.HN * n) * d.hk

# ---------------------------------------------------------------- head (reference space: chin about 1.22, crown 1.68)
FACE = dict(oval=(1, 1, 1), round=(1.05, .93, 1.10), square=(1.02, 1.0, 1.14), long=(.95, 1.10, .98), heart=(1.03, 1.0, .88))
def head_fn(c):
    f = c['face']; W, L, J = FACE[f['shape']]; fem = c['gender'] == 'female'; kid = c['age_group'] == 'child'; J = J * (.94 if fem or kid else 1); ns = dict(small=.80, medium=1., large=1.25)[f['nose']] * (.82 if fem or kid else 1); es = dict(small=.85, medium=1., large=1.2)[f['ears']]; heavy = .012 if c['body_type'] == 'heavy' else 0; ch = 1.2 if (not fem and not kid and f['shape'] in ('square', 'long')) else 1.
    def head(p):
        m = mirror(p); jz = 1.352 - .10 * (L - 1); d = ellipsoid(m, (0, .012, 1.475), (.205 * W, .200, .205)); d = smin(d, ellipsoid(m, (0, -.030, jz), (.146 * W * J + heavy, .156, .134 * L)), .10); d = smin(d, ellipsoid(m, (.088 * W, -.088, 1.372), (.080 + heavy, .080, .070)), .06)
        d = smin(d, ellipsoid(m, (0, -.146, jz - .100 * L), (.054 * J * ch, .042, .036)), .05); d = smin(d, ellipsoid(m, (0, -.212 - .004 * ns, 1.384), (.031 * ns, .040 * ns, .026 * ns)), .022); d = smin(d, capsule(m, (0, -.196, 1.455), (0, -.212, 1.398), .012, .020 * ns), .022)
        x = .213 * W; e = ellipsoid(m, (x, .020, 1.412), (.030 * es, .046 * es, .060 * es)); e = smax(e, -ellipsoid(m, (x + .033 * es, .004, 1.414), (.018, .027, .038)), .012); return smin(d, e, .020)
    return head
def neck_fn(d):
    r = (.058 if d.fem else .068) * (.6 + .4 * d.w); return lambda p: capsule(mirror(p), (0, .030, d.nz - .06), (0, .020, d.HO + .06 * d.hs), r * 1.04, r)
def hand_fn(d):
    def f(p):
        q = (p - d.WR) / d.hk; L = np.stack([q @ d.HF, q @ d.HT, q @ d.HN], -1); r = smin(ellipsoid(L, (.044, .001, 0), (.044, .043, .0205)), capsule(L, (-.045, 0, 0), (.02, 0, 0), .030, .031), .02)
        for a, m, e in finger_bones(): r = smin(r, np.minimum(capsule(L, a, m, .0112, .0108), capsule(L, m, e, .0108, .0094)), .006)
        return smin(r, smin(capsule(L, *THUMB[:2], .0165, .0135), capsule(L, *THUMB[1:], .0135, .0112), .004), .012) * d.hk
    return f
FG = ((.0345, .0425, .055, .000), (.0118, .0140, .064, -.001), (-.0112, -.0148, .059, .000), (-.0335, -.0425, .045, .002)); THUMB = ((.018, .026, .004), (.046, .054, .010), (.074, .063, .014))
def finger_bones(): return [((.070, t0, 0), (.070 + l * .5, (t0 + t1) / 2, .004 + b), (.070 + l * .95, t1, .016 + b)) for t0, t1, l, b in FG]

# ---------------------------------------------------------------- bare body (visible under short sleeves, shorts and skirts)
def torso_fn(d, off=0.):
    def f(p):
        m = mirror(p); z = d.T; r = ellipsoid(m, (0, .008, z(1.0)), (.206 * d.sw * d.chest + off, .130 * (d.chest * .5 + .5) + off, .165 * d.ts + off)); r = smin(r, ellipsoid(m, (0, .002, z(.83)), (.176 * d.w * d.waist + d.belly * .6 + off, .128 * d.waist + d.belly * .4 + off, .17 * d.ts + off)), .08); r = smin(r, ellipsoid(m, (0, .006, z(.70)), (.170 * d.w * d.hip + off, .128 * d.hip + off, .11 * d.ts + off)), .07)
        if d.belly > 0: r = smin(r, ellipsoid(m, (0, -.075, z(.80)), (.150 + d.belly + off, .085 + d.belly * 1.4 + off, .12 * d.ts + off)), .06)
        if d.fem: r = smin(r, ellipsoid(m, (.070 * d.sw, -.085, z(.985)), (.066 + off, .052 + off, .060 + off)), .045)
        return r
    return f
def arm_fn(d, ru=.052, re=.045, rw=.036, upto=1.):
    E2 = d.EL + (d.WR - d.EL) * max(0, upto - 1) if upto > 1 else d.SH + (d.EL - d.SH) * upto; mid = d.SH + (d.EL - d.SH) * .45
    def f(p):
        m = mirror(p)
        if upto <= 1: return capsule(m, d.SH, E2, ru, ru + (re - ru) * upto)
        r = smin(capsule(m, d.SH, d.EL, ru, re), capsule(m, d.EL, d.WR, re, rw), .02); return r
    return f
def leg_fn(d, rt=.080, rk=.060, ra=.042):
    return lambda p: smin(capsule(mirror(p), d.HIP - [0, 0, .01], d.KNEE, rt * d.limb, rk * d.limb), capsule(mirror(p), d.KNEE, d.ANK + [-.005, 0, .02], rk * d.limb, ra * d.limb), .02)
