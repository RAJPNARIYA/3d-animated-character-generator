"""Human gesture library: basics, body movement, conversation, emotions. Every clip works on every human configuration."""
from animations.human.solver import *
H = lambda name, dur, **k: clip(name, 'human', dur, **k)

EXPR = dict(neutral={}, happy=dict(smile=1, squint=.35, browUp=.35), sad=dict(frown=1, browSad=1, sadLids=.9, lookD=.6), angry=dict(frown=.75, browDown=1.1, angryLids=1), scared=dict(teeth=.8, wideEyes=1, browSad=1, browUp=.5), surprised=dict(round=.9, wideEyes=.6, browUp=1.1), confused=dict(frown=.45, browUpL=1.1, browDown=.35, lookU=.4), nervous=dict(teeth=.7, browSad=.8, lookL=.4), crying=dict(open=.35, frown=.9, browSad=1.1, sadLids=1, tears=1, blink=.35), laughing=dict(open=.75, smile=.7, happyEyes=1, browUp=.5), shocked=dict(open=.95, round=.35, wideEyes=1, browUp=1.4), suspicious=dict(closed=.7, squint=.9, browDown=.7, browUpL=1., lookL=.7), disappointed=dict(frown=.8, sadLids=.7, browSad=.6, lookD=.7), thinking=dict(closed=.5, lookU=.9, lookL=.5, browUpL=.7), shy=dict(smile=.35, closed=.3, lookD=.7, browSad=.4), evil=dict(smile=.9, browDown=1, angryLids=.9))
def stand(c, t, T, **k):
    """relaxed standing with breathing, a slow weight shift and blinks; T must be the clip length so that loops close"""
    n = max(1, round(T / 3.)); br = S(t, T / n); w = S(t, T); sh = .012 * w; q = dict(hx=sh, hd=-.010 - .004 * br, hroll=-55 * sh, sr=60 * sh, sp=-1. + .8 * br, shr=.10 * br, hy=2.5 * S(t, T, .2), ht=1.6 * S(t, T, .55), hp=.8 * S(t, T / n, .3), L=shift(arm(c, 'hang'), (.004 * br, .012 * w, .004 * br)), R=shift(arm(c, 'hang'), (.004 * br, -.012 * w, .004 * br)), expr=dict(c.mood, blink=blink(t, T * .32, T * .83)))
    po = c.info.get('posture', {}); q['sp'] += po.get('sp', 0); q['hp'] += po.get('hp', 0); q['shr'] += po.get('shr', 0); q.update(k); return q
def ex(c, t, name, w=1., blinks=(), **k): e = mixd(c.mood, EXPR[name], w); e['blink'] = max(e.get('blink', 0) * w, blink(t, *blinks)); e.update(k); return e

# ---------------------------------------------------------------- basic
@H('Idle', 6., group='Basic')
def f(c, t): return stand(c, t, 6.)
@H('Breathing', 3., group='Basic')
def f(c, t): b = S(t, 3.); return stand(c, t, 3., hx=0, hroll=0, sr=0, sp=-1.5 + 2.4 * b, shr=.05 + .30 * b, hp=1.6 * S(t, 3., .1), hd=-.012 - .006 * b, L=shift(arm(c, 'hang'), (.012 * b, 0, .010 * b)), R=shift(arm(c, 'hang'), (.012 * b, 0, .010 * b)), hy=0, ht=0)
@H('Blink', 3., group='Basic')
def f(c, t): return stand(c, t, 3., expr=dict(c.mood, blink=blink(t, .5, 1.6, 1.85)))
@H('HeadRotation', 4., group='Basic')
def f(c, t): return stand(c, t, 4., hp=14 * S(t, 4., .25), ht=16 * S(t, 4.), hy=8 * S(t, 4.))
@H('LookAround', 5., group='Basic')
def f(c, t): h = K(t, (.3, 0), (.9, 1), (1.9, 1), (2.6, -1), (3.7, -1), (4.4, 0)); e = K(t, (.15, 0), (.5, 1), (1.5, 1), (2.1, -1), (3.4, -1), (4.1, 0)); return stand(c, t, 5., hy=42 * h, sy=9 * h, hp=-2 * abs(h), expr=dict(c.mood, lookL=max(0, e) * .9, lookR=max(0, -e) * .9, blink=blink(t, .45, 2.1, 3.95)))
@H('Nod', 2., loop=False, group='Basic')
def f(c, t): w = win(t, 2., .25); return stand(c, t, 2., hp=w * (7 + 11 * math.cos(2 * math.pi * (t - .45) / .55)) if .1 < t < 1.9 else 0, hy=0, ht=0, expr=dict(c.mood, smile=.4 * w, blink=blink(t, .9)))
@H('ShakeHead', 2., loop=False, group='Basic')
def f(c, t): w = win(t, 2., .3); return stand(c, t, 2., hy=26 * w * S(t, .62), hp=3 * w, ht=0, sy=3 * w * S(t, .62), expr=dict(c.mood, closed=.6 * w, browDown=.3 * w))
@H('Wave', 3., loop=False, group='Basic')
def f(c, t): w = K(t, (.1, 0), (.5, 1), (2.4, 1), (2.85, 0)); k = S(t, .44) * w; return stand(c, t, 3., R=shift(arms(c, t, (0, 0, 'hang'), (.1, .42, 'wave'), (2.42, .45, 'hang')), (.035 * k, 0, 0), (.42 * k, 0, 0)), ht=-7 * w, sr=-3 * w, shr=.1 * w, expr=ex(c, t, 'happy', w, (1.5,)))
# ---------------------------------------------------------------- body movement
def step(c, ph, amp, spd, T, st=.58, lift=.055, toe=38, heel=18, kick=0.):
    u = ph % 1; A = spd * T * st / 2
    if u < st: y = -A + 2 * A * u / st; z = 0.
    else: k = (u - st) / (1 - st); y = A - 2 * A * (k + math.sin(2 * math.pi * k) * -.10); z = lift * math.sin(math.pi * k) + kick * math.sin(math.pi * min(1, k * 1.25)) ** 2
    p = K(u, (0, -heel), (st * .17, 0), (st * .58, 0), (st + .02, toe), (st + (1 - st) * .45, toe * (.25 if not kick else 1.3)), (1., -heel)); r = math.radians(abs(p)); g = (.165 * math.sin(r) - .10 * (1 - math.cos(r))) if p > 0 else .07 * math.sin(r); k1 = 1 if u < st + .02 else max(0, 1 - (u - st - .02) / .2) if u < .9 else 1; r = math.radians(p); y -= k1 * ((.150 * (1 - math.cos(r)) + .100 * math.sin(r)) if p > 0 else (-.060 * (1 - math.cos(r)) + .100 * math.sin(r)))      # roll over the toe or heel, not around the ankle
    return foot(0, y * amp, (g + z) * amp, p * amp)
def gait(c, t, T, spd, st, lean, bob, hd, a_sw, run=False, **k):
    ph = t / T; w = 2 * math.pi * ph; L, R = step(c, ph, 1, spd, T, st, **k), step(c, ph + .5, 1, spd, T, st, **k); cs, sn = math.cos(w), math.sin(w)
    if run: e = .5 + .5 * math.cos(w); aL, aR = armix(arm(c, 'runF'), arm(c, 'runB'), e), armix(arm(c, 'runF'), arm(c, 'runB'), 1 - e); aL['w'] = aL['w'] + [0, 0, 0]
    else: aL, aR = [shift(arm(c, 'hang'), (0, q * a_sw * cs, .030 * abs(cs)), (0, q * a_sw * 1.5 * cs, 0)) for q in (1, -1)]
    return dict(hd=hd + bob * math.cos(2 * w - 4 * math.pi * (st / 2 if not run else st + (.5 - st) / 2)), hyaw=8 * cs, hroll=2.6 * sn, sp=lean, sy=-10 * cs * (1.5 if run else 1), hp=-lean * .75 + 1.2 * math.cos(2 * w), hy=2 * cs, fL=L, fR=R, L=aL, R=aR, hair=6 * math.cos(2 * w), hairs=5 * sn, expr=dict(c.mood, blink=blink(t, T * .3) if not run else 0))
@H('Walk', 1., group='Movement', speed=.66)
def f(c, t): return gait(c, t, 1., .66 * c.ls, .58, 3, .017, -.034, .17)
@H('Run', .64, group='Movement', speed=1.9)
def f(c, t): q = gait(c, t, .64, 1.9 * c.ls, .36, 13, .024, -.062, 0, True, lift=.05, toe=48, heel=8, kick=.16); return q
@H('Sprint', .48, group='Movement', speed=3.)
def f(c, t): q = gait(c, t, .48, 3. * c.ls, .29, 22, .026, -.075, 0, True, lift=.07, toe=55, heel=2, kick=.22); q['expr'] = ex(c, t, 'angry', .35, teeth=.6); return q
@H('Jump', 1.7, loop=False, group='Movement')
def f(c, t):
    cr = K(t, (.05, 0), (.42, 1), (.56, 0)) + K(t, (1.02, 0), (1.14, .85), (1.5, 0)); z = .34 * arc(t, .54, 1.04); fl = K(t, (.5, 0), (.62, 1), (.9, 1), (1.03, 0)); up = K(t, (.42, 0), (.62, 1), (.95, 1), (1.3, 0)); a = arms(c, t, (0, 0, 'hang'), (.08, .3, 'back'), (.42, .2, 'high'), (.95, .5, 'hang')); f = foot(0, .02 * fl, .03 * fl, 30 * fl)
    return stand(c, t, 1.7, z=z, hx=0, hroll=0, sr=0, hd=-.012 - .15 * cr, hb=.05 * cr, sp=26 * cr - 4 * up, hp=-14 * cr - 6 * up, fL=f, fR=f, L=a, R=a, hair=-25 * fl, expr=ex(c, t, 'happy', K(t, (.2, 0), (.6, 1), (1.2, 1), (1.65, 0))))
def sit_pose(c, k): return dict(hd=-.012 - (c.HIP[2] - c.KNEE[2]) * .50 * k, hb=.245 * c.ls * k, kn=.03 * k)
@H('SitDown', 1.8, loop=False, hold=True, group='Movement', prop='seat')
def f(c, t): k = ss((t - .35) / .85); ln = pulse(t, .1, 1.45); a = arms(c, t, (0, 0, 'hang'), (.15, .4, 'back'), (.95, .5, 'lap')); b = spring(t, 1.18, 3, 6); return stand(c, t, 1.8, **dict(sit_pose(c, k), hx=0, hroll=0, sr=0, sp=34 * ln - 3 * k, hpit=10 * ln - 4 * k, hp=-20 * ln + 5 * b * k * .6, L=a, R=a, expr=dict(c.mood, blink=blink(t, 1.15))))
@H('SitIdle', 5., group='Movement', prop='seat')
def f(c, t): b = S(t, 2.5); return stand(c, t, 5., **dict(sit_pose(c, 1), hx=0, hroll=0, hpit=-4, sp=-3 + 1.5 * b, sr=1.5 * S(t, 5.), L=shift(arm(c, 'lap'), (0, 0, .004 * b)), R=shift(arm(c, 'lap'), (0, 0, .004 * b))))
@H('StandUp', 1.6, loop=False, group='Movement', prop='seat')
def f(c, t): k = 1 - ss((t - .40) / .75); ln = pulse(t, .05, 1.35); a = arms(c, t, (0, 0, 'lap'), (.15, .45, 'back'), (.8, .5, 'hang')); return stand(c, t, 1.6, **dict(sit_pose(c, k), hx=0, hroll=0, sr=0, sp=36 * ln - 3 * k, hpit=12 * ln - 4 * k, hp=-20 * ln, L=a, R=a))
@H('TurnAround', 1.8, loop=False, group='Movement')
def f(c, t):
    y = 180 * ss((t - .15) / 1.35); q = stand(c, t, 1.8, yaw=y, hy=26 * pulse(t, .02, 1.1), sy=12 * pulse(t, .05, 1.2), hx=.02 * S(t, .9)); q['fL'] = foot(0, 0, .05 * pulse(t, .15, .55) + .05 * pulse(t, .95, 1.3)); q['fR'] = foot(0, 0, .05 * pulse(t, .55, .95) + .04 * pulse(t, 1.25, 1.55)); return q
@H('Bend', 2.4, loop=False, group='Movement')
def f(c, t): k = K(t, (.1, 0), (.95, 1), (1.4, 1), (2.25, 0)); a = armix(arm(c, 'hang'), arm(c, 'reach'), k); a['w'] = a['w'] + np.array([0, 0, -.12]) * k; return stand(c, t, 2.4, hx=0, hroll=0, hpit=34 * k, sp=52 * k, hb=.10 * k, hd=-.012 - .05 * k, hp=10 * k, L=a, R=a)
@H('PickUp', 2.6, loop=False, group='Movement', prop='crate')
def f(c, t): k = K(t, (.1, 0), (.95, 1), (1.25, 1), (2.1, 0)); a = arms(c, t, (0, 0, 'hang'), (.2, .7, 'reach'), (1.2, .85, 'carry')); a['w'] = a['w'] + np.array([0, -.02, -.02]) * k; return stand(c, t, 2.6, hx=0, hroll=0, sr=0, hd=-.012 - .235 * k * c.ls, hb=.10 * k, hpit=14 * k, sp=40 * k, hp=-6 * k, L=a, R=a, kn=.02 * k, expr=ex(c, t, 'angry', .25 * pulse(t, 1.1, 2.), teeth=.5 * pulse(t, 1.1, 2.)))
@H('Climb', 1.4, group='Movement', prop='ladder')
def f(c, t):
    u = t / 1.4; q = dict(hd=-.03 + .012 * S(t, .7), hx=.018 * S(t, 1.4), hroll=5 * S(t, 1.4), sp=4, hp=-16, hy=0, expr=dict(c.mood, blink=blink(t, .9)))
    for s, o in (('L', 0.), ('R', .5)):
        p = (u + o) % 1; g = 1 - 2 * p / .6 if p < .6 else -1 + 2 * ss((p - .6) / .4); lf = 0 if p < .6 else math.sin(math.pi * (p - .6) / .4); q[s] = shift(arm(c, 'grab'), (0, .05 * lf, .13 * g)); p2 = (p + .5) % 1; g2 = 1 - 2 * p2 / .6 if p2 < .6 else -1 + 2 * ss((p2 - .6) / .4); l2 = 0 if p2 < .6 else math.sin(math.pi * (p2 - .6) / .4); q['f' + s] = foot(0, -.16 + .07 * l2, .16 + .12 * g2, 12 * l2)
    return q
@H('Fall', 1.8, loop=False, hold=True, ground=True, group='Movement')
def f(c, t):
    k = ss((t - .30) / .55) ; k = min(1, ((max(0, t - .25)) / .62) ** 2) if t < .87 else 1; b = pulse(t, .87, 1.12); a = arms(c, t, (0, 0, 'hang'), (.05, .3, 'high'), (.75, .35, 'open')); w = K(t, (.05, 0), (.25, 1)); fl = 26 * S(t, .25) * w * (1 - k)
    return dict(pitch=-86 * k, py=.06, air=.05 * b, hx=0, sp=-10 * pulse(t, 0, .5) + 14 * pulse(t, .4, .9), hp=26 * k - 8 * w * (1 - k), L=shift(a, (0, 0, .001 * fl)), R=shift(a, (0, 0, -.001 * fl)), fL=foot(.02 * k, -.05 * k - .14 * pulse(t, .25, 1.), .10 * k + .10 * pulse(t, .25, 1.)), fR=foot(.02 * k, .0, .02 * k + .05 * pulse(t, .4, 1.)), expr=ex(c, t, 'shocked', w * (1 - .4 * ss((t - 1) / .4)), blink=.9 * K(t, (.85, 0), (.95, 1), (1.4, .4))))
@H('Dance', 4., group='Movement')
def f(c, t):
    b = S(t, 1.); d = abs(S(t, 2.)); k = K(t, (1.7, 0), (2.05, 1), (3.7, 1), (4., 0)); up = armix(arm(c, 'fist'), arm(c, 'high'), k); L = shift(up, (.03 * b, 0, .07 * b)); R = shift(up, (-.03 * b, 0, -.07 * b)); st = S(t, 2.)
    return dict(hx=.05 * S(t, 2.), hd=-.045 - .030 * math.cos(2 * math.pi * t * 2), hroll=8 * S(t, 2.), hyaw=12 * S(t, 2., .25), sr=-9 * S(t, 2.), sy=-10 * S(t, 2., .25), hp=5 * math.cos(2 * math.pi * t * 2), ht=9 * S(t, 2.), L=L, R=R, fL=foot(0, 0, .05 * max(0, -st) ** 2, 14 * max(0, -st)), fR=foot(0, 0, .05 * max(0, st) ** 2, 14 * max(0, st)), hair=10 * math.cos(2 * math.pi * t * 2), hairs=14 * S(t, 2.), expr=ex(c, t, 'laughing', .8, happyEyes=k))
# ---------------------------------------------------------------- conversation
def speak(c, t, T, rest=(), energy=1., mood=None, w=.6, **k):
    e = mixd({a: b * .5 for a, b in c.mood.items()}, EXPR[mood], w) if mood else {a: b * .5 for a, b in c.mood.items()}; e = {a: v for a, v in e.items() if a not in ('open', 'round', 'wide', 'closed', 'teeth')}; m = babble(t, T, rate=5.5, energy=energy, rest=rest); e.update({a: e.get(a, 0) + v for a, v in m.items()}); e['blink'] = blink(t, T * .22, T * .61); q = stand(c, t, T, hp=2.5 * S(t, T / 6) + 1.5 * S(t, T / 4), hy=5 * S(t, T) + 2 * S(t, T / 3), ht=3 * S(t, T / 2), expr=e); q.update(k); return q
@H('Talk', 4., group='Conversation')
def f(c, t): return speak(c, t, 4.)
@H('LipSyncTest', 4., group='Conversation')
def f(c, t):                                                               # steps through the mouth shapes used by the lip-sync tool
    ks = ['A', 'E', 'I', 'O', 'U', 'M', 'F', 'L']; x = t / .5; i = int(x) % 8; f = ss((x - int(x)) * 2.2); return stand(c, t, 4., hx=0, expr=mixd(VIS[ks[i - 1]], VIS[ks[i]], f))
@H('TalkWithHands', 5., group='Conversation')
def f(c, t): b = S(t, .625) * win(t, 5., .6); return speak(c, t, 5., L=shift(arms(c, t, (0, 0, 'hang'), (.3, .5, 'present'), (1.9, .5, 'open'), (3.0, .45, 'present'), (4.3, .6, 'hang')), (0, 0, .018 * b)), R=shift(arms(c, t, (0, 0, 'hang'), (.7, .5, 'present'), (1.8, .5, 'open'), (3.1, .5, 'chest'), (4.2, .65, 'hang')), (0, 0, -.018 * b)))
@H('Point', 2.4, loop=False, group='Conversation')
def f(c, t): w = K(t, (.1, 0), (.5, 1), (1.8, 1), (2.3, 0)); return stand(c, t, 2.4, R=shift(arms(c, t, (0, 0, 'hang'), (.1, .4, 'point'), (1.8, .5, 'hang')), (0, -.03 * pulse(t, .5, .75), 0)), sy=9 * w, sp=5 * w, hp=-2 * w, expr=ex(c, t, 'surprised', .35 * w, (1.3,)))
@H('Listen', 4., group='Conversation')
def f(c, t): n = pulse(t, 1., 1.4) + pulse(t, 1.4, 1.8) + pulse(t, 3., 3.4); return stand(c, t, 4., ht=9 + 1.5 * S(t, 4.), hp=2 + 6 * n, sp=5, L=arm(c, 'clasp'), R=shift(arm(c, 'clasp'), (.012, -.030, .012)), expr=ex(c, t, 'happy', .4, (.6, 2.4), browUp=.4))
@H('Explain', 5., group='Conversation')
def f(c, t): b = pulse(t, 1., 1.3) + pulse(t, 1.6, 1.9) + pulse(t, 2.2, 2.5); return speak(c, t, 5., R=shift(arms(c, t, (0, 0, 'hang'), (.3, .5, 'one'), (2.7, .5, 'open'), (4.2, .65, 'hang')), (0, -.02 * b, -.04 * b)), L=arms(c, t, (0, 0, 'hang'), (.4, .5, 'present'), (2.7, .5, 'open'), (4.2, .65, 'hang')), sp=2 + 3 * b, expr=dict(speak(c, t, 5.)['expr'], browUp=.5))
@H('Think', 5., group='Conversation')
def f(c, t): w = 1; return stand(c, t, 5., R=shift(arm(c, 'chin'), (0, 0, .006 * S(t, 1.25))), L=shift(arm(c, 'crossB'), (.02, .0, .0)), ht=-7 + 2 * S(t, 5.), hy=8 + 5 * S(t, 5., .3), hp=-4, expr=ex(c, t, 'thinking', 1., (1.6, 3.9)))
@H('CrossArms', 4., group='Conversation')
def f(c, t): b = S(t, 2.); return stand(c, t, 4., L=shift(arm(c, 'crossA'), (0, 0, .004 * b)), R=shift(arm(c, 'crossB'), (0, 0, .004 * b)), sp=-4, hp=-2, shr=.15 + .05 * b, expr=dict(c.mood, closed=.4, browDown=.3, blink=blink(t, 1.3, 3.2)))
@H('Greet', 2.8, loop=False, group='Conversation')
def f(c, t): w = K(t, (.1, 0), (.5, 1), (2., 1), (2.6, 0)); b = pulse(t, .7, 1.9); q = arms(c, t, (0, 0, 'hang'), (.1, .5, 'chest'), (2., .6, 'hang')); return stand(c, t, 2.8, L=arm(c, 'hang'), R=q, sp=16 * b, hpit=6 * b, hp=8 * b, expr=ex(c, t, 'happy', w, (1.2,)))
@H('Namaste', 2.8, loop=False, group='Conversation')
def f(c, t):
    w = K(t, (.1, 0), (.6, 1), (2.1, 1), (2.7, 0)); b = pulse(t, .7, 2.); j = P((.030, -.250, .930), (1, .1, -.55), (-.03, -.30, 1), (-1, 0, 0), .02, .02, .0); a = arm(c, 'hang'); g = {k: (v if not hasattr(v, 'copy') else v.copy()) for k, v in j.items()}; g['w'] = np.array([.024 * c.hk, -.255 - c.belly * 1.2, c.SH[2] - .150]); a = armix(a, g, w); return stand(c, t, 2.8, L=a, R=a, sp=9 * b, hp=14 * b, hy=0, ht=0, hx=0, sr=0, hroll=0, expr=ex(c, t, 'happy', w, (1.1,)))
@H('Argue', 3.6, group='Conversation')
def f(c, t): b = S(t, .6); return speak(c, t, 3.6, energy=1.25, mood='angry', w=1., R=shift(arm(c, 'point'), (0, -.03 * max(0, b), .05 * b)), L=shift(arm(c, 'hip'), (0, 0, 0)), sp=8 + 2 * b, sy=8, hp=-3 + 4 * b, shr=.2)
@H('PhoneCall', 5., group='Conversation', prop='phone')
def f(c, t): return speak(c, t, 5., rest=((1.9, 3.1),), R=arm(c, 'phone'), L=shift(arms(c, t, (0, 0, 'hang'), (.4, .5, 'present'), (1.7, .5, 'hip'), (3.2, .5, 'present'), (4.3, .6, 'hang')), (0, 0, .012 * S(t, .625))), ht=-6, hy=6 * S(t, 5.))
@H('ThumbsUp', 2.2, loop=False, group='Conversation')
def f(c, t): w = K(t, (.1, 0), (.45, 1), (1.6, 1), (2.1, 0)); return stand(c, t, 2.2, R=shift(arms(c, t, (0, 0, 'hang'), (.1, .4, 'thumb'), (1.6, .5, 'hang')), (0, -.02 * pulse(t, .5, .8), .035 * pulse(t, .5, .8))), ht=6 * w, expr=ex(c, t, 'happy', w, (), blinkR=K(t, (.8, 0), (.9, 1), (1.15, 1), (1.28, 0))))
# ---------------------------------------------------------------- emotions
@H('Happy', 3., group='Emotion')
def f(c, t): b = abs(S(t, 1.5)); return stand(c, t, 3., hx=.02 * S(t, 1.5), hd=-.02 + .012 * b, ht=6 * S(t, 1.5), sr=-3 * S(t, 1.5), L=shift(arm(c, 'fist'), (.02, 0, .03 * b)), R=shift(arm(c, 'fist'), (.02, 0, .03 * b)), expr=ex(c, t, 'happy', 1., (1.1,)))
@H('Sad', 4., group='Emotion')
def f(c, t): b = S(t, 4.); return stand(c, t, 4., sp=13 + 1.5 * b, hp=20 + 1.5 * b, ht=4, shr=-.45, L=shift(arm(c, 'hang'), (-.02, -.05, 0)), R=shift(arm(c, 'hang'), (-.02, -.05, 0)), expr=ex(c, t, 'sad', 1., (1.5, 3.1)))
@H('Angry', 2.4, group='Emotion')
def f(c, t): b = S(t, 1.2); tr = .003 * S(t, .12); a = shift(arm(c, 'hang'), (.045 + tr, -.04, .05), (0, 0, 0), (1, 1, .8)); return stand(c, t, 2.4, sp=7 + 1.5 * b, hp=-2 + 1.5 * b, shr=.55 + .15 * b, L=a, R=a, hy=3 * S(t, 2.4), ht=0, expr=ex(c, t, 'angry', 1., (1.6,), teeth=.4))
@H('Scared', 2., group='Emotion')
def f(c, t): tr = S(t, .1); return stand(c, t, 2., sp=-9, hb=.03, hp=4, shr=.8, hx=.002 * tr, hy=1.2 * tr, L=shift(arm(c, 'shield'), (.002 * tr, 0, -.05)), R=shift(arm(c, 'shield'), (-.002 * tr, 0, -.02)), kn=-.012, hd=-.045, expr=ex(c, t, 'scared', 1., (.9,), lookL=.5 * S(t, 2.)))
@H('Surprised', 2.4, loop=False, group='Emotion')
def f(c, t): w = K(t, (.1, 0), (.28, 1), (1.7, 1), (2.3, 0)); j = pulse(t, .1, .4); a = armix(arm(c, 'hang'), arm(c, 'open'), w); return stand(c, t, 2.4, z=.05 * j, fL=foot(0, 0, 0, 0), sp=-7 * w, hp=-6 * w, shr=.6 * w, L=a, R=a, expr=ex(c, t, 'surprised', w, (1.4,)))
@H('Confused', 4., group='Emotion')
def f(c, t): w = K(t, (.1, 0), (.5, 1), (3.4, 1), (3.95, 0)); sc = S(t, .4) * win(t, 4., .7); return stand(c, t, 4., ht=11 * w, hy=-6 * w, R=shift(armix(arm(c, 'hang'), arm(c, 'brow'), w), np.array([.075, .06, .05]) * w + np.array([.012 * sc, 0, .010 * sc])), expr=ex(c, t, 'confused', 1., (1.2, 2.9)))
@H('Nervous', 3., group='Emotion')
def f(c, t): r = S(t, .5); e = S(t, 3.); return stand(c, t, 3., sp=6, shr=.45, hp=5, hy=12 * e, L=shift(arm(c, 'clasp'), (.008 * r, 0, .10 + .008 * r)), R=shift(arm(c, 'clasp'), (.012 - .008 * r, -.028, .112 - .008 * r)), hx=.010 * S(t, 1.), expr=ex(c, t, 'nervous', 1., (.7, 1.5, 2.2), lookL=.7 * max(0, e), lookR=.7 * max(0, -e)))
@H('Cry', 3., group='Emotion')
def f(c, t): b = S(t, .5); g = S(t, 3.); return stand(c, t, 3., sp=16 + 2 * b, hp=20 + 3 * b, shr=.3 + .35 * max(0, b), L=shift(arm(c, 'eyes'), (.02, .04, -.095 + .008 * b)), R=shift(arm(c, 'eyes'), (.02, .04, -.095 + .008 * b)), hy=3 * g, expr=ex(c, t, 'crying', 1.))
@H('Laugh', 2.4, group='Emotion')
def f(c, t): b = S(t, .3); g = S(t, 2.4); return stand(c, t, 2.4, sp=8 + 9 * g + 2 * b, hp=-14 - 5 * g + 2.5 * b, shr=.25 + .3 * b, hd=-.03 + .008 * b, L=shift(arm(c, 'belly'), (0, 0, .008 * b)), R=shift(arm(c, 'belly'), (.01, -.02, .02 + .008 * b)), expr=ex(c, t, 'laughing', 1.))
@H('Shocked', 3., group='Emotion')
def f(c, t): tr = S(t, .15); return stand(c, t, 3., sp=-8, hp=-5, hb=.03, shr=.5, L=shift(arm(c, 'cheek'), (.012, -.01, .0)), R=shift(arm(c, 'cheek'), (.012, -.01, .0)), hx=.0015 * tr, expr=ex(c, t, 'shocked', 1., (1.7,)))
@H('Suspicious', 4., group='Emotion')
def f(c, t): g = S(t, 4.); return stand(c, t, 4., hy=20 + 6 * g, hp=5, ht=-5, sp=7, L=arm(c, 'crossA'), R=arm(c, 'crossB'), expr=dict(ex(c, t, 'suspicious', 1., (2.8,)), lookL=0, lookR=.8))
@H('Disappointed', 3.6, loop=False, group='Emotion')
def f(c, t): w = K(t, (.1, 0), (.8, 1), (2.9, 1), (3.5, 0)); s = pulse(t, .3, 1.5); return stand(c, t, 3.6, sp=11 * w - 6 * s, hp=17 * w - 8 * s, shr=-.4 * w + .9 * s, hy=9 * S(t, .9) * K(t, (1.4, 0), (1.7, 1), (2.6, 1), (2.9, 0)), expr=ex(c, t, 'disappointed', w, (.9, 2.3)))
