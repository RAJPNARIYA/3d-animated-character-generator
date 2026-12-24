"""Elephant behaviour: the trunk does the work, so eating and drinking replace the common versions."""
from animations.animal.solver import *
Q = lambda name, dur, **k: clip(name, 'elephant', dur, **k)
curl = lambda *a: list(a)
@Q('Walk', 1.8, group='Movement', speed=.52)
def f(c, t): q = gait(c, t, 1.8, .52, .68, (0, .5, .75, .25), .09, 30, bob=.008, roll=2.4, nod=2, tail=12, base=dict(expr=dict(c.mood, blink=blink(t, .8)))); s = S(t, 1.8); q.update(tk=[4 * s] * 5, ts=9 * s, ef=10 * S(t, .9)); return q
@Q('Run', 1.0, group='Movement', speed=1.15)
def f(c, t): q = gait(c, t, 1., 1.15, .54, (0, .5, .75, .25), .12, 38, bob=.014, roll=2.6, nod=3, tail=10, base=dict(tl=30)); s = S(t, 1.); q.update(tk=[14 + 6 * s, 12, 10, 8, 6], ts=10 * s, ef=18 + 12 * S(t, .5)); return q
@Q('TrunkWave', 3., group='Trunk')
def f(c, t): s = S(t, 1.); return stand(c, t, 3., np=-8, hp=-6, tk=curl(48, 34, 26, 18 + 12 * s, 14 + 14 * s), ts=22 * s, ef=12 * S(t, 1.5), expr=dict(browUp=.5, squint=.3))
@Q('EarFlap', 2., group='Common')
def f(c, t): return stand(c, t, 2., ef=20 + 26 * S(t, .5), tk=curl(3, 3, 3, 4, 6 * S(t, 2.)))
@Q('Trumpet', 2.6, loop=False, group='Voice')
def f(c, t): k = K(t, (.15, 0), (.8, 1), (1.9, 1), (2.5, 0)); r = S(t, .12) * k; return stand(c, t, 2.6, np=-13 * k, hp=-14 * k, bpit=-3 * k, tk=curl(66 * k + r, 48 * k, 36 * k, 26 * k, 18 * k + 2 * r), ef=34 * k + 6 * r, ny=0, hy=0, tl=22 * k, expr=dict(c.mood, squint=.4 * k, browUp=.4 * k))
def _drink(c, t): return K(t, (.1, 0), (.8, 1), (1.6, 1), (2.4, 0)), K(t, (1.7, 0), (2.5, 1), (3.5, 1), (4.2, 0))
@Q('DrinkTrunk', 4.4, loop=False, group='Trunk', prop='water')
def f(c, t): d, m = _drink(c, t); return stand(c, t, 4.4, np=10 * d - 6 * m, hp=4 * d - 12 * m, bpit=3 * d, tk=curl(6 * d + 10 * m, 4 * d + 28 * m, -2 * d - 62 * m, -4 * d - 78 * m, 16 * d - 66 * m), expr=dict(c.mood, blink=.5 * m))
@Q('Drink', 4.4, loop=False, group='Common', prop='water')
def f(c, t): d, m = _drink(c, t); return stand(c, t, 4.4, np=10 * d - 6 * m, hp=4 * d - 12 * m, bpit=3 * d, tk=curl(6 * d + 10 * m, 4 * d + 28 * m, -2 * d - 62 * m, -4 * d - 78 * m, 16 * d - 66 * m), expr=dict(c.mood, blink=.5 * m))
@Q('Eat', 4.4, loop=False, group='Common', prop='food')
def f(c, t): d, m = _drink(c, t); return stand(c, t, 4.4, np=10 * d - 4 * m, hp=4 * d - 10 * m, bpit=3 * d, tk=curl(8 * d + 8 * m, 4 * d + 26 * m, -60 * m, -78 * m, 30 * d - 70 * m), ef=8 * S(t, 2.2), expr=dict(c.mood, squint=.4 * m))
@Q('TrunkPickup', 3.6, loop=False, group='Trunk', prop='log')
def f(c, t): d = K(t, (.1, 0), (.8, 1), (1.3, 1), (2.1, 0)); u = K(t, (1.2, 0), (2.1, 1), (3.0, 1), (3.5, 0)); g = K(t, (.8, 0), (1.2, 1), (3.1, 1), (3.4, 0)); return stand(c, t, 3.6, np=10 * d - 8 * u, hp=4 * d - 8 * u, bpit=3 * d, tk=curl(8 * d + 44 * u, 6 * d + 32 * u, 4 * d + 20 * u, 24 * g, 62 * g), ef=10 * S(t, 1.8), expr=dict(c.mood, browUp=.4 * u))
