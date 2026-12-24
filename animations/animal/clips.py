"""Animations every four-legged animal can do."""
from animations.animal.solver import *
Q = lambda name, dur, fam='quadruped', **k: clip(name, fam, dur, **k)
@Q('Idle', 5.6, group='Common')
def f(c, t): return stand(c, t, 5.6)
@Q('Breathing', 2.8, group='Common')
def f(c, t): b = S(t, 2.8); return stand(c, t, 2.8, bz=-.010 + .012 * b, flex=1.2 * b, np=2 * b, ny=0, hy=0)
@Q('Blink', 2.8, group='Common')
def f(c, t): return stand(c, t, 2.8, expr=dict(c.mood, blink=blink(t, .4, 1.5, 1.75)))
@Q('Walk', 1.2, group='Movement', speed=.62)
def f(c, t): return gait(c, t, 1.2, .62, .64, (0, .5, .72, .22), .13, 46, nod=3.5, base=dict(expr=dict(c.mood, blink=blink(t, .5))))
@Q('Trot', .72, group='Movement', speed=1.35)
def f(c, t): return gait(c, t, .72, 1.35, .46, (0, .5, .5, 0), .20, 62, bob=.024, roll=1.2, nod=1.5, tail=6, base=dict(np=-6, tl=14))
@Q('Run', .56, group='Movement', speed=2.6)
def f(c, t): return gait(c, t, .56, 2.6, .30, (.10, .22, .62, .74), .24, 72, bob=.004, pitch=5, flex=9, roll=1, nod=5, tail=5, hop=.035, base=dict(np=8, hp=-6, tl=26, ep=22))
@Q('LookAround', 5., group='Common')
def f(c, t): h = K(t, (.3, 0), (.9, 1), (1.9, 1), (2.6, -1), (3.7, -1), (4.4, 0)); return stand(c, t, 5., ny=30 * h, hy=26 * h, ht=5 * h, np=-6 * abs(h), ep=-8 * abs(h), expr=dict(c.mood, blink=blink(t, .5, 2.2, 4.)))
@Q('HeadMove', 3., group='Common')
def f(c, t): return stand(c, t, 3., np=11 * S(t, 3.), hp=8 * S(t, 3., .1), ht=11 * S(t, 3., .25), hy=6 * S(t, 1.5))
@Q('Tail', 2., group='Common')
def f(c, t): return stand(c, t, 2., ty=30 * S(t, 1.), tl=10, tc=20 * S(t, 2.))
@Q('Ears', 2.4, group='Common')
def f(c, t): return stand(c, t, 2.4, earL=26 * pulse(t, .2, .6) + 18 * pulse(t, 1.4, 1.7), earR=26 * pulse(t, .7, 1.1) + 18 * pulse(t, 1.5, 1.8), ef=12 * pulse(t, 1.8, 2.2), ht=6 * S(t, 2.4))
@Q('Eat', 3.6, group='Common', prop='food')
def f(c, t): q = stand(c, t, 3.6); q.update(reach(c, .07 * c.wz)); ch = abs(S(t, .9)); q['hp'] += 6 * S(t, 1.8); q['jw'] = 15 * ch; q['expr'] = dict(c.mood, blink=blink(t, 1.6), lookD=.5); return q
@Q('Drink', 3., group='Common', prop='water')
def f(c, t): q = stand(c, t, 3.); q.update(reach(c, .055 * c.wz)); q['jw'] = 7 + 6 * S(t, .5); q['hp'] += 1.6 * S(t, .5); q['expr'] = dict(c.mood, blink=.45 + .3 * S(t, 3.)); return q
@Q('LieDown', 2.6, loop=False, hold=True, ground=True, group='Common')
def f(c, t):
    a, b = {}, lie(c); mid = dict(bz=b['bz'] * .45, bpit=13, fL=mixp(dict(a=leg()), dict(a=b['fL']), .7)['a'], fR=mixp(dict(a=leg()), dict(a=b['fR']), .7)['a'], np=-8); q = seqp(t, (0, 0, a), (.2, .95, mid), (1.0, 1.0, b)); q['ty'] = 8 * S(t, 1.3) * (1 - ss((t - 1.6) / .6)); q['expr'] = dict(c.mood, blink=blink(t, 1.1, 2.)); return q
@Q('Sleep', 4., ground=True, group='Common')
def f(c, t): q = lie(c); b = S(t, 4.); q.update(bz=q['bz'] + .006 * b, flex=1.5 * b, np=44 if c.foot == 'paw' else 30 if len(c.trunk) else 58, hp=-26 if c.foot == 'paw' else -34, ny=26, hy=16, ht=9, ep=14, ty=30, tl=q['tl'], expr=dict(blink=1)); return q
@Q('Jump', 1.5, loop=False, group='Movement')
def f(c, t):
    cr = K(t, (.05, 0), (.40, 1), (.54, 0)) + K(t, (.98, 0), (1.08, .8), (1.42, 0)); z = .55 * c.lg * arc(t, .50, 1.02); a = K(t, (.48, 0), (.66, 1), (.84, 1), (1.0, 0)); F, H = leg(0, -.16 * a, .16 * c.lg * a, 58 * a, 50 * a), leg(0, .20 * a, .08 * c.lg * a, 26 * a, 50 * a); return dict(z=z, bz=-.24 * c.lg * cr, bpit=-10 * pulse(t, .42, .78) + 12 * pulse(t, .76, 1.1) + 3 * cr, flex=-5 * a, fL=F, fR=F, hL=H, hR=H, np=-10 * a + 8 * cr, tl=24 * a, ep=20 * a, expr=dict(c.mood, blink=blink(t, 1.05)))
# ---------------------------------------------------------------- animals with paws
@Q('Sit', 1.6, 'pawed', loop=False, hold=True, group='Common')
def f(c, t): q = mixp({}, sit(c), ss((t - .1) / 1.0)); q['ty'] = 12 * S(t, .8) * ss(t / .4) * (1 - ss((t - 1.3) / .3)); q['expr'] = dict(c.mood, blink=blink(t, .9)); return q
@Q('SitIdle', 4., 'pawed', group='Common')
def f(c, t): b = S(t, 2.); q = sit(c); q.update(np=q['np'] + 1.5 * b, ty=16 * S(t, 1.), hy=8 * S(t, 4.), ht=6 * S(t, 4., .2), jw=5 + 4 * S(t, .5), expr=dict(c.mood, blink=blink(t, 1.2, 3.3))); return q
@Q('Sniff', 3., 'pawed', group='Common')
def f(c, t): q = stand(c, t, 3.); q.update(reach(c, .09 * c.wz)); q['ny'] = 13 * S(t, 3.); q['hp'] += 2.5 * S(t, .3); q['ty'] = 12 * S(t, .75); q['expr'] = dict(c.mood, blink=blink(t, 2.), lookD=.4); return q
@Q('Stretch', 3., 'pawed', loop=False, group='Common')
def f(c, t): k = K(t, (.15, 0), (1.05, 1), (2.0, 1), (2.8, 0)); return dict(bpit=23 * k, bz=-.12 * c.lg / .5 * k, by=.05 * k, flex=-6 * k, fL=leg(0, -.20 * k, 0, -34 * k), fR=leg(0, -.20 * k, 0, -34 * k), np=-22 * k, hp=-6 * k, tl=34 * k, jw=20 * pulse(t, 1., 2.1), expr=dict(c.mood, blink=k))
@Q('Scratch', 2., 'pawed', group='Common')
def f(c, t): q = sit(c); s = S(t, .2); q.update(hL=leg(.10, -.30, .30 * c.lg / .52 + .035 * s, 26 + 12 * s, 40), broll=-9, ny=26, hy=20, ht=22, np=24, expr=dict(c.mood, blink=.85)); return q
@Q('Stalk', 1.8, 'pawed', group='Movement', speed=.30)
def f(c, t): return gait(c, t, 1.8, .30, .70, (0, .5, .72, .22), .11, 50, bob=.004, pitch=.6, roll=2.6, nod=1, tail=5, base=dict(bz=-.22 * c.lg, np=26, hp=-22, tl=-14, ep=18, expr=dict(angryLids=.6, browDown=.7, squint=.3)))
@Q('Pounce', 1.7, 'pawed', loop=False, group='Movement')
def f(c, t):
    cr = K(t, (.05, 0), (.45, 1), (.74, 1), (.84, 0)); wg = S(t, .16) * K(t, (.35, 0), (.45, 1), (.7, 1), (.78, 0)); z = .60 * c.lg * arc(t, .80, 1.28); a = K(t, (.78, 0), (.93, 1), (1.12, 1), (1.27, 0)); ld = K(t, (1.24, 0), (1.34, 1), (1.65, 0)); F, H = leg(0, -.24 * a - .05 * ld, .20 * c.lg * a, -10 * a, 20 * a), leg(0, .22 * a, .06 * a, 24 * a, 40 * a)
    return dict(z=z, bz=-.26 * c.lg * cr - .22 * c.lg * ld, bpit=7 * cr - 14 * pulse(t, .76, 1.02) + 16 * pulse(t, 1.02, 1.42), byaw=4 * wg, ty=20 * wg, tl=10 * cr + 25 * a, flex=-5 * a, fL=F, fR=F, hL=H, hR=H, np=12 * cr - 6 * a + 12 * ld, hp=-10 * cr, jw=18 * a, ep=16 * cr, expr=dict(c.mood, wideEyes=.4 * cr, angryLids=.3 * a))
@Q('Growl', 2.4, 'canine', group='Voice')
def f(c, t): r = S(t, .08); return stand(c, t, 2.4, bz=-.05 * c.lg, np=16, hp=-12, jw=9 + 1.2 * r, ep=30, tl=10, ty=3 * S(t, 1.2), ny=0, hy=0, expr=dict(angryLids=1, browDown=1, squint=.35))
@Q('Howl', 3.2, 'canine', loop=False, group='Voice')
def f(c, t): k = K(t, (.1, 0), (.8, 1), (2.6, 1), (3.1, 0)); return stand(c, t, 3.2, np=-34 * k, hp=-38 * k, jw=17 * K(t, (.7, 0), (.95, 1), (2.5, 1), (2.7, 0)) + 1.5 * S(t, .25) * k, ep=26 * k, ny=0, hy=4 * S(t, 1.6) * k, expr=dict(blink=k))
# ---------------------------------------------------------------- hoofed animals
@Q('Graze', 4., 'hoofed', group='Common')
def f(c, t): q = stand(c, t, 4.); q.update(reach(c, .06 * c.wz)); q['jw'] = 11 * abs(S(t, 1.)); q['ny'] = 7 * S(t, 4.); q['hp'] += 5 * pulse(t, 1.6, 2.); q['ty'] = 18 * S(t, 2.); q['expr'] = dict(c.mood, blink=blink(t, .8, 2.9), lookD=.3); return q
@Q('HeadShake', 1.8, 'hoofed', loop=False, group='Common')
def f(c, t): w = win(t, 1.8, .3); s = S(t, .32); return stand(c, t, 1.8, ht=20 * s * w, hy=10 * s * w, ny=6 * s * w, np=6 * w, ep=18 * w + 10 * s * w, expr=dict(c.mood, blink=.8 * w))
@Q('TailSwish', 2., 'hoofed', group='Common')
def f(c, t): return stand(c, t, 2., ty=34 * S(t, 1.), tl=14 + 8 * S(t, 2.))
@Q('Roar', 2.6, 'bear', loop=False, group='Voice')
def f(c, t): k = K(t, (.1, 0), (.6, 1), (1.9, 1), (2.5, 0)); return stand(c, t, 2.6, np=-14 * k, hp=-12 * k, jw=30 * k + 2 * S(t, .1) * k, bpit=-4 * k, ep=22 * k, ny=0, hy=5 * S(t, .6) * k, expr=dict(angryLids=k, browDown=k, squint=.5 * k))
