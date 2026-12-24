"""Big-cat behaviour shared by lions, tigers and leopards ('bigcat'), plus lion-only clips."""
from animations.animal.solver import *
Q = lambda name, dur, fam='bigcat', **k: clip(name, fam, dur, **k)
@Q('Roar', 3., loop=False, group='Voice')
def f(c, t): k = K(t, (.15, 0), (.75, 1), (2.2, 1), (2.85, 0)); r = S(t, .09) * k; return stand(c, t, 3., np=-16 * k, hp=-15 * k, jw=36 * k + 2 * r, bpit=-4 * k, bz=-.01 + .01 * k, ep=26 * k, ny=0, hy=7 * S(t, 1.) * k, tl=12 * k, fL=leg(0, -.06 * k, 0, 0), expr=dict(angryLids=k, browDown=k, squint=.55 * k))
@Q('Rest', 5., ground=True, group='Common')
def f(c, t): q = lie(c); b = S(t, 2.5); q.update(bz=q['bz'] + .005 * b, np=-16 + 2 * b, hy=22 * S(t, 5.), ty=18 * S(t, 2.5), jw=4 + 2 * b, expr=dict(c.mood, blink=max(.25, blink(t, 1.2, 3.6)))); return q
@Q('Hunt', 4.2, loop=False, group='Movement')
def f(c, t):                                                               # freeze low, creep, then burst forward and strike
    lo = K(t, (.1, 0), (.7, 1), (2.7, 1), (2.85, 0)); cr = K(t, (2.2, 0), (2.6, 1), (2.8, 0)); z = .50 * c.lg * arc(t, 2.80, 3.30); a = K(t, (2.78, 0), (2.93, 1), (3.12, 1), (3.29, 0)); ld = K(t, (3.26, 0), (3.36, 1), (3.95, 0)); st = K(t, (.8, 0), (1., 1), (2.1, 1), (2.3, 0)); g = gait(c, t, 1.6, .0001, .7, (0, .5, .72, .22), .10, 44, bob=0, roll=2); L = lambda k: {i: v * st for i, v in g[k].items()}; F, H = leg(0, -.26 * a, .22 * c.lg * a, -8 * a, 16 * a), leg(0, .20 * a, .06 * a, 22 * a, 36 * a); add = lambda p, q: {i: p[i] + q[i] for i in p}
    return dict(z=z, bz=-(.22 * lo + .08 * cr + .20 * ld) * c.lg, bpit=4 * cr - 13 * pulse(t, 2.76, 3.02) + 15 * pulse(t, 3.02, 3.44), np=26 * lo - 8 * a + 14 * ld, hp=-22 * lo + 4 * ld, jw=30 * a + 12 * ld, ep=18 * lo, tl=-12 * lo + 26 * a, ty=9 * S(t, .9) * lo, flex=-5 * a, fL=add(L('fL'), F), fR=add(L('fR'), F), hL=add(L('hL'), H), hR=add(L('hR'), H), expr=dict(angryLids=.8 * lo + .6 * a, browDown=lo, squint=.3 * lo, wideEyes=.4 * lo))
