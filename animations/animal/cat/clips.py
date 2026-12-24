"""Cat behaviour."""
from animations.animal.solver import *
Q = lambda name, dur, **k: clip(name, 'cat', dur, **k)
@Q('Meow', 1.8, loop=False, group='Voice')
def f(c, t): k = K(t, (.15, 0), (.5, 1), (1.2, 1), (1.6, 0)); return stand(c, t, 1.8, np=-8 * k, hp=-10 * k, jw=21 * k, ht=6 * k, tl=14 * k, ny=0, hy=0, expr=dict(c.mood, blink=.35 * k, browUp=.5 * k))
@Q('Groom', 3., group='Common')
def f(c, t): q = sit(c); l = S(t, .6); q.update(fL=leg(-.055, -.10, .36 * c.lg / .46 + .025 * l, 60, 50), np=30 + 5 * l, hp=20 + 7 * l, hy=12, jw=7 + 5 * l, ty=14 * S(t, 3.), expr=dict(blink=.92)); return q
@Q('TailSwish', 2., group='Common')
def f(c, t): return stand(c, t, 2., ty=24 * S(t, 2.), tc=36 * S(t, 2., .25), tl=6 * S(t, 1.))
@Q('Scratch', 2., group='Common')
def f(c, t):                                                               # front paws raking, back end up
    s = S(t, .5); return dict(bpit=-14, bz=.03, fL=leg(0, -.17 + .05 * s, .26 + .06 * s, 26), fR=leg(0, -.17 - .05 * s, .26 - .06 * s, 26), np=2, hp=8, tl=30, ty=8 * S(t, 1.), ep=16, flex=-3, expr=dict(squint=.5))
