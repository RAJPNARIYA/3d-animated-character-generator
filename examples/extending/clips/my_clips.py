"""Example of adding gestures without touching the skill. Run any command with CHARACTER_CLIPS=<this folder>.
A clip is a function (character, seconds) -> pose. It must return the same pose at 0 and at its length when loop=True."""
from animations.human.clips import *

@clip('Clap', 'human', 2.4, loop=False, group='Conversation')
def f(c, t):
    w = win(t, 2.4, .35); k = .5 + .5 * math.cos(2 * math.pi * t / .3)          # 0 = hands together, 1 = apart
    a = arms(c, t, (0, 0, 'hang'), (.05, .4, 'clasp'), (1.95, .42, 'hang'))
    return stand(c, t, 2.4, L=shift(a, (.10 * k * w, -.03 * w, .05 * w)), R=shift(a, (.10 * k * w, -.03 * w, .05 * w)), hp=3 * k * w, expr=dict(c.mood, smile=w, squint=.4 * w, blink=blink(t, 1.2)))

import animations.animal.solver as A

@clip('HappySpin', 'canine', 1.6, loop=False, group='Play')                        # families: a species name, canine, bigcat, pawed, hoofed, quadruped, bird, human
def g(c, t):
    q = A.gait(c, t, .4, 1.2, .5, (0, .5, .5, 0), .2, 60, bob=.02); q.update(yaw=360 * ss(t / 1.6), ty=30 * S(t, .4), jw=16, expr=dict(c.mood, squint=.4)); return q
