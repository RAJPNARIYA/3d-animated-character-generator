"""Horse gaits and habits (also used by zebras)."""
from animations.animal.solver import *
Q = lambda name, dur, **k: clip(name, 'horse', dur, **k)
@Q('Trot', .74, group='Movement', speed=1.45)
def f(c, t): return gait(c, t, .74, 1.45, .42, (0, .5, .5, 0), .24, 74, bob=.028, roll=1., nod=1.2, tail=6, base=dict(np=-12, hp=10, tl=22))
@Q('Canter', .78, group='Movement', speed=2.0)
def f(c, t): return gait(c, t, .78, 2.0, .36, (.0, .34, .34, .66), .24, 76, bob=.004, pitch=6, flex=5, roll=1, nod=7, tail=5, hop=.034, base=dict(np=-4, hp=4, tl=26))
@Q('Gallop', .56, group='Movement', speed=3.3)
def f(c, t): return gait(c, t, .56, 3.3, .24, (.06, .20, .56, .70), .28, 84, bob=.004, pitch=5, flex=8, roll=.8, nod=8, tail=4, hop=.040, base=dict(np=18, hp=-12, tl=40, ep=26))
@Q('Run', .56, group='Movement', speed=3.3)
def f(c, t): return gait(c, t, .56, 3.3, .24, (.06, .20, .56, .70), .28, 84, bob=.004, pitch=5, flex=8, roll=.8, nod=8, tail=4, hop=.040, base=dict(np=18, hp=-12, tl=40, ep=26))
@Q('Rear', 2.6, loop=False, group='Movement')
def f(c, t):
    k = K(t, (.25, 0), (.95, 1), (1.6, 1), (2.25, 0)); cr = pulse(t, .02, .5) + .7 * pulse(t, 2.1, 2.55); a = 40.; L = c.H[0][1]; p = S(t, .46) * k; q = dict(bpit=-a * k + 5 * cr, bz=L * math.sin(math.radians(a * k)) * .84 - .07 * cr, by=L * (1 - math.cos(math.radians(a * k))) + .10 * k, np=10 * k + 6 * cr, hp=16 * k, tl=-8 * k, ep=20 * k, jw=12 * k, expr=dict(c.mood, wideEyes=.8 * k))
    up = L * math.sin(math.radians(a * k)) * 1.86; q['fL'], q['fR'] = [leg(0, (-.18 + .10 * s * p) * k + .30 * k, up * 1.0 + .10 * k + .10 * s * p, 92 * k, 96 * k) for s in (1, -1)]; q['hL'] = q['hR'] = leg(0, 0, 0, 8 * k); return q
