"""Tiger-only clips. Shared big-cat clips (Roar, Rest, Hunt, Stalk, Pounce) come from the lion and 'pawed' libraries."""
from animations.animal.solver import *
@clip('Swipe', 'tiger', 1.5, loop=False, group='Movement')
def f(c, t): k = K(t, (.05, 0), (.45, 1), (.6, 1), (.78, 0)); s = K(t, (.5, 0), (.72, 1), (1.0, 1), (1.4, 0)); return dict(bpit=-9 * k + 4 * s, bz=-.03 * s, broll=-5 * k + 4 * s, fR=leg(.10 * k - .16 * s, -.16 * k - .22 * s, .34 * c.lg / .5 * k + .10 * s, 34 * k - 20 * s, 20 * k), np=-6 * k + 8 * s, hy=-12 * k + 16 * s, jw=24 * (k + s) * .6, ep=22 * max(k, s), tl=12, ty=14 * S(t, .75), expr=dict(angryLids=max(k, s), browDown=max(k, s)))
@clip('Prowl', 'tiger', 1.5, group='Movement', speed=.46)
def f(c, t): return gait(c, t, 1.5, .46, .66, (0, .5, .72, .22), .12, 48, bob=.008, roll=3.4, nod=2, tail=12, base=dict(bz=-.07 * c.lg, np=15, hp=-11, tl=-6, expr=dict(squint=.35, browDown=.3)))
