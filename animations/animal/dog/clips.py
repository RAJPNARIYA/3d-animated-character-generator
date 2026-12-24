"""Dog behaviour."""
from animations.animal.solver import *
Q = lambda name, dur, **k: clip(name, 'dog', dur, **k)
@Q('Bark', 1.6, group='Voice')
def f(c, t): b = pulse(t, .15, .37) + pulse(t, .55, .77) + .8 * pulse(t, 1.05, 1.25); return stand(c, t, 1.6, bpit=-3 * b, bz=.012 * b, np=-9 * b - 4, hp=-9 * b, jw=27 * b, ty=22 * S(t, .4), tl=18, ny=0, hy=0, ep=-6 + 14 * b, expr=dict(c.mood, browUp=.6 * b))
@Q('TailWag', 1.2, group='Common')
def f(c, t): w = S(t, .3); return stand(c, t, 1.2, ty=40 * w, tl=14, byaw=3.5 * w, sway=-3 * w, jw=9 + 3 * S(t, .3), ep=6, ny=0, hy=0, expr=dict(browUp=.5, squint=.25))
@Q('PlayBow', 2.4, group='Common')
def f(c, t): b = abs(S(t, 1.2)); return dict(bpit=25, bz=-.16 * c.lg / .52 + .02 * b, by=.03, fL=leg(.02, -.20, 0, -40), fR=leg(.02, -.20, 0, -40), np=-28, hp=-6 + 4 * b, ty=42 * S(t, .3), tl=34, jw=13 + 3 * S(t, .3), ht=8 * S(t, 2.4), expr=dict(browUp=.8, blink=blink(t, 1.3)))
@Q('Fetch', .72, group='Movement', speed=1.35, prop='ball')
def f(c, t): return gait(c, t, .72, 1.35, .46, (0, .5, .5, 0), .20, 62, bob=.026, roll=1.2, nod=2, tail=22, base=dict(np=-12, hp=-2, tl=26, jw=14, expr=dict(browUp=.5, squint=.2)))
