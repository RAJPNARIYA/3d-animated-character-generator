"""Coat colours and markings. Add a pattern by writing a function (ctx, p, n, col) -> colours and registering it in PATTERNS."""
import numpy as np
from core.geo import *

def fbm(p, s): return .6 * noise3(p, s) + .3 * noise3(p, s * 2.1, 3) + .1 * noise3(p, s * 4.3, 5)
def under(a, p, n, c, amt=1., lim=.0):
    """light belly, throat, inner legs"""
    z = p[:, 2]; k = sstep(-.25, -.75, n[:, 2]) * (p[:, 1] > a.shY - .25); k = k * (1 - .85 * a.leg_mask(p) * sstep(a.wz * .42, a.wz * .30, z)); r = np.sqrt((p[:, 0] / (a.cw * .62)) ** 2 + ((z - a.zc + a.ch * .12) / (a.ch * .78)) ** 2) + .25 * (noise3(p, 18) - .5); k = np.maximum(k, sstep(1.05, .88, r) * (p[:, 1] < a.shY - .02) * sstep(-.05, -.35, n[:, 1]) * (1 - a.head_mask(p))); k = np.maximum(k, a.muzzle_mask(p)); return mix(c, a.col['light'], k * amt)
def belly(a, p, n, c): return under(a, p, n, c)
def solid(a, p, n, c): return mix(c, a.col['light'], .35 * a.muzzle_mask(p))
def saddle(a, p, n, c):
    c = under(a, p, n, c, .8); y, z = p[:, 1], p[:, 2]; e = .05 * (noise3(p, 14) - .5) * 2; k = sstep(a.zc - .06, a.zc + .05, z + e) * sstep(a.shY - .20, a.shY - .08, y + e); k = np.maximum(k, a.muzzle_mask(p, .92) * sstep(-.2, .4, n[:, 2])); k = np.maximum(k, sstep(a.hpY + .1, a.hpY + .22, y) * sstep(-.3, .3, n[:, 2])); return mix(c, a.col['dark'], k * (1 - a.leg_mask(p) * .9))
def stripes(a, p, n, c, freq, sharp, width):
    y, z, x = p[:, 1], p[:, 2], np.abs(p[:, 0]); L = a.leg_mask(p); H = a.head_mask(p); w = (fbm(p, 7) - .5) * 1.5; s = np.sin(y * freq + w * 2.4 + z * 3) * (1 - L) + np.sin(z * freq * 1.15 + w * 2) * L; k = sstep(width - sharp, width + sharp, s) * sstep(-.75, -.05, n[:, 2] + .25) * (1 - H) * (1 - .9 * sstep(-.45, -.85, n[:, 1]) * (p[:, 1] < a.shY)) * sstep(.09, .15, z / a.wz); hx = a.HC; d = p - hx; hs = np.sin((np.abs(d[:, 0]) * 1.6 + d[:, 2] * .8 - d[:, 1] * .4) / a.hr * 7 + w); k = np.maximum(k, sstep(.55, .75, hs) * H * (d[:, 2] > .15 * a.hr) * (1 - a.muzzle_mask(p))); return k
def tabby(a, p, n, c): c = under(a, p, n, c, .9); return mix(c, a.col['dark'], .75 * stripes(a, p, n, c, 21, .30, .45))
def tiger(a, p, n, c): c = under(a, p, n, c); return mix(c, a.col['dark'], stripes(a, p, n, c, 19, .10, .52))
def zebra(a, p, n, c): return mix(mix(c, a.col['dark'], stripes(a, p, n, c, 24, .10, .02)), a.col['dark'], a.muzzle_mask(p, .85) * .9)
def patches(a, p, n, c): return mix(mix(c, a.col['dark'], sstep(.505, .525, fbm(p * [1, .8, 1] + 4.7, 3.3))), a.col['light'], a.muzzle_mask(p) * .8)
def spots(a, p, n, c): c = under(a, p, n, c); q = fbm(p, 15); return mix(c, a.col['dark'], sstep(.60, .64, q) * (1 - a.muzzle_mask(p)))
def dapple(a, p, n, c): q = np.abs(noise3(p, 9) - .5) * 2; return mix(mix(c, a.col['light'], .45 * sstep(.35, .7, q)), a.col['dark'], .7 * sstep(.45, .12, p[:, 2] / a.wz))
def points(a, p, n, c): k = np.maximum(a.muzzle_mask(p, 1.25), sstep(.42, .20, p[:, 2] / a.wz)); k = np.maximum(k, sstep(a.hpY + .18, a.hpY + .35, p[:, 1])); return mix(c, a.col['dark'], np.maximum(k, a.ear_mask(p)))
def socks(a, p, n, c):
    c = mix(c, a.col['dark'], sstep(.42, .26, p[:, 2] / a.wz) * .85); c = mix(c, a.col['light'], sstep(.165, .150, p[:, 2] / a.wz)); d = p - a.HC; blaze = (np.abs(d[:, 0]) < a.hr * .16) * (d[:, 1] < 0) * (n[:, 1] * .7 + n[:, 2] > .0 - .9) * (d[:, 2] > -.2 * a.hr - np.abs(d[:, 1]) * .9); return mix(c, a.col['light'], sstep(a.hr * .17, a.hr * .13, np.abs(d[:, 0])) * a.head_mask(p) * (d[:, 1] < -.15 * a.hr) * (n[:, 2] > -.2))
def husky(a, p, n, c):
    c = under(a, p, n, c); d = p - a.HC; q = np.hypot(np.abs(d[:, 0]) / a.hr - .42, d[:, 2] / a.hr - .02) ; c = mix(c, a.col['light'], a.head_mask(p) * (d[:, 1] < 0) * sstep(.62, .50, q)); c = mix(c, a.col['dark'], a.head_mask(p) * (d[:, 1] < 0) * sstep(.14, .08, np.abs(d[:, 0]) / a.hr) * (d[:, 2] > .10 * a.hr)); return mix(c, a.col['light'], sstep(.36, .30, p[:, 2] / a.wz))
def mask(a, p, n, c): c = under(a, p, n, c, .7); return mix(mix(c, a.col['dark'], a.muzzle_mask(p, 1.1)), a.col['dark'], .8 * a.ear_mask(p))
PATTERNS = dict(solid=solid, belly=belly, saddle=saddle, tabby=tabby, tiger=tiger, zebra=zebra, patches=patches, spots=spots, dapple=dapple, points=points, socks=socks, husky=husky, mask=mask)
