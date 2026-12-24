"""Four-legged pose solver. Pose dict (all optional):
root: x y z yaw | body: bx by bz bpit(nose down +) broll byaw flex(back arched +) | neck: np(down +) ny | head: hp hy ht jw(jaw open, degrees)
ears: ep(back +) ef(flap) earL earR | tail: tl(lift) ty(swing) tc(curl) tph(lag) | trunk: tk[5] forward curl, ts side
legs: fL fR hL hR = leg(x, y, z, cn, fp): foot offset, cannon tilt (knee/hock fold +), paw pitch. Feet stay where they are put; the solver bends the joints."""
from animations.shared.engine import *

def leg(x=0., y=0., z=0., cn=0., fp=0.): return dict(x=x, y=y, z=z, cn=cn, fp=fp)
def solve(c, q):
    g = lambda k, d=0.: q.get(k, d); pv = c.pivots; root = Tm(g('x'), g('y'), g('z')) @ Rm(2, g('yaw')); M = dict(root=root); B = root @ Tm(g('bx'), g('by'), g('bz')) @ about((0, 0, c.zc), Rm(2, g('byaw')), Rm(1, g('broll')), Rm(0, g('bpit'))); sp = pv['spine']; f = g('flex')
    M['hips'] = h = B @ about(sp, Rm(0, -f), Rm(2, -g('sway'))); M['spine'] = B; M['chest'] = ch = B @ about((0, sp[1] - .08, sp[2]), Rm(0, f), Rm(2, g('sway')))
    M['neck1'] = n1 = ch @ about(c.N0, Rm(2, g('ny') * .5), Rm(0, g('np') * .55)); M['neck2'] = n2 = n1 @ about(c.N1, Rm(2, g('ny') * .5), Rm(0, g('np') * .45)); M['head'] = hd = n2 @ about(c.N2, Rm(2, g('hy')), Rm(0, g('hp')), Rm(1, g('ht'))); M['jaw'] = hd @ about(pv['jaw'], Rm(0, g('jw')))
    for s, x in (('L', 1), ('R', -1)): M['ear' + s] = hd @ about(pv['ear' + s], Rm(0, -g('ep') - g('ear' + s)), Rm(2, x * g('ef')), Rm(1, x * g('er')))
    m = h
    for i in range(4): m = m @ about(pv[f'tail{i + 1}'], Rm(2, g('ty') * (.8 if i == 0 else .55) if not callable(g('ty')) else g('ty')(i)), Rm(0, g('tl') if i == 0 else g('tc') / 3)); M[f'tail{i + 1}'] = m
    if len(c.trunk):
        m = hd; tk = g('tk', [0] * 5)
        for i in range(5): m = m @ about(pv[f'trunk{i + 1}'], Rm(1, g('ts') * .4), Rm(0, -tk[i])); M[f'trunk{i + 1}'] = m
    ri = np.linalg.inv(root)
    for k, J, par, pole in (('f', c.F, ch, (0, 1, .1)), ('h', c.H, h, (0, -1, .1))):
        for s, mi in (('L', np.eye(4)), ('R', MIR)):
            l = q.get(k + s) or leg(); loc = mi @ ri @ par @ mi; A = app(loc, J[0]); D = J[3] + np.array([l['x'], l['y'], l['z']]); CR = Rm(0, l['cn']); C = D + CR[:3, :3] @ (J[2] - J[3]); up, lo, C2 = ik2(J[0], J[1], J[2], pole, A, C, np.array(pole) + [l['x'] * 1.5, 0, 0]); D2 = C2 + CR[:3, :3] @ (J[3] - J[2]); cn = Tm(C2) @ CR @ Tm(-J[2]); ft = Tm(D2) @ Rm(0, l['fp']) @ Tm(-J[3])
            for n, m in (('up', up), ('lo', lo), ('cn', cn), ('ft', ft)): M[k + n + s] = root @ mi @ m @ mi
    return [M[b[0]] for b in c.bones]
def lowest(c, M, names):
    """height of the lowest skin point that belongs to the named bones"""
    if not hasattr(c, 'parts'): c.parts = {}
    if names not in c.parts: ix = [c.ix[n] for n in names if n in c.ix]; v = c.full[1][:, ix].sum(1) > .6; c.parts[names] = (c.full[0][v], c.full[1][v])
    V, D = c.parts[names]; return float(((D @ np.asarray(M)[:, 2, :]) * V).sum(1).min()) if len(V) else 1.
TRUNK, HEAD, BODY = tuple(f'trunk{i}' for i in range(1, 6)), ('head', 'jaw'), ('hips', 'spine', 'chest')
def settle(c, q, M):
    """last touch on every frame: lift body, muzzle and trunk just enough that nothing goes through the floor"""
    def fix(q, make, top, names, gap):
        lo, hi = 0., top
        for _ in range(9):
            m = (lo + hi) / 2
            if lowest(c, solve(c, make(q, m)), names) < gap: lo = m
            else: hi = m
        q = make(q, hi); return q, solve(c, q)
    b = lowest(c, M, BODY)
    if b < 0: q = dict(q, bz=q.get('bz', 0.) - b); M = solve(c, q)
    if lowest(c, M, HEAD) < .006: q, M = fix(q, lambda p, d: dict(p, np=p.get('np', 0.) - d, hp=p.get('hp', 0.) - .25 * d), 70., HEAD, .006)
    if len(c.trunk) and lowest(c, M, TRUNK) < .006: q, M = fix(q, lambda p, d: dict(p, tk=[x + d * w for x, w in zip(p.get('tk', [0] * 5), (.35, .5, .8, 1.1, 1.3))]), 75., TRUNK, .006)
    return M
def mouth(c, q): M = solve(c, q); return app(M[c.ix['head']], c.mouth)
def reach(c, z, **k):
    """how far to lower neck and chest so that the muzzle arrives at height z -> pose fragment (cached per character)"""
    z = z + .10 * c.hr
    key = ('reach', round(z, 3), tuple(sorted(k.items())))
    if not hasattr(c, 'cache'): c.cache = {}
    if key not in c.cache:
        def P(u): d = dict(np=min(118, 135 * u), hp=-46 * u * k.get('level', 1), bz=-c.lg * .10 * u, bpit=9 * u, by=0.); e = max(0, u - .62) / .38; d['bz'] -= c.lg * .20 * e; d['bpit'] += 13 * e; return d
        lo, hi = 0., 1.
        for _ in range(16):
            u = (lo + hi) / 2
            if mouth(c, P(u))[2] > z: lo = u
            else: hi = u
        c.cache[key] = P(hi)
    return dict(c.cache[key])
def mixp(a, b, f):
    """blend two pose dicts (numbers, legs, lists)"""
    o = {}
    for k in {*a, *b}:
        x, y = a.get(k), b.get(k); v = x if x is not None else y
        if isinstance(v, dict): z = leg() if k != 'expr' else {}; x, y = x or z, y or z; o[k] = {i: x.get(i, 0) * (1 - f) + y.get(i, 0) * f for i in {*x, *y}}
        elif isinstance(v, (list, tuple)): x = x if x is not None else [0] * len(v); y = y if y is not None else [0] * len(v); o[k] = [i * (1 - f) + j * f for i, j in zip(x, y)]
        elif isinstance(v, (int, float, np.floating)) and not isinstance(v, bool): o[k] = (x or 0) * (1 - f) + (y or 0) * f
        else: o[k] = v
    return o
def seqp(t, *k):
    """k: (start, duration, pose): moves through poses, holding each"""
    o = k[0][2]
    for t0, d, p in k[1:]: o = mixp(o, p, ss((t - t0) / d))
    return o
# ---------------------------------------------------------------- base postures
def stand(c, t, T, **k):
    n = max(1, round(T / 2.8)); b = S(t, T / n); q = dict(bz=-.006 * c.lg + .006 * b, bpit=.5 * b, np=1.5 * S(t, T, .2), ny=2 * S(t, T), hy=2 * S(t, T, .1), ty=7 * S(t, T / max(1, round(T / 2.))), tl=2 * b, expr=dict(c.mood, blink=blink(t, T * .3, T * .78)), earL=7 * pulse(t, T * .45, T * .45 + .35), earR=7 * pulse(t, T * .62, T * .62 + .35)); q.update(k); return q
def tail_angle(c): a, b = np.array(c.pivots['tail1']), np.array(c.pivots['tail3']); return math.degrees(math.atan2(b[2] - a[2], b[1] - a[1]))
def sit(c): a = 33.; L = abs(c.F[0][1]); return dict(bpit=-a, bz=-L * math.sin(math.radians(a)) * 1.0 - .02, by=-L * .10, np=16, hp=16, hL=leg(.05, -.22 * c.lg / .52 - .02, .0, -46), hR=leg(.05, -.22 * c.lg / .52 - .02, .0, -46), fL=leg(0, .03, 0, 4), fR=leg(0, .03, 0, 4), tl=43. - tail_angle(c))
def lie(c):
    dz = -(c.zc - c.ch * .98)
    if c.foot == 'paw': f = leg(.02, -.22, .0, -76, 0); h = leg(.10, -.24, 0, -66, 0)
    elif c.foot == 'pad': f = leg(.02, -.34, .02, -70, -60); h = leg(.10, -.20, .02, -60, -50)
    else: f = leg(.03, .10, .02, 104, 104); h = leg(.10, -.26, .02, -74, -64)
    return dict(bz=dz, fL=f, fR=f, hL=h, hR=h, np=-6, tl=max(0., 6. - tail_angle(c)) if tail_angle(c) < 12 else -10.)
# ---------------------------------------------------------------- gaits
def toe_roll(c, hind, a):
    """ankle shift (y, z) that lets the foot roll over its toe tip by a degrees while the tip stays exactly where it is on the ground"""
    if not hasattr(c, 'tip'):
        c.tip = []
        for n, J in (('fftL', c.F), ('hftL', c.H)): v = c.full[0][c.full[1][:, c.ix[n]] > .35]; v = v[v[:, 2] < v[:, 2].min() + .02]; c.tip.append((v[:, 1].min() * .85 + v[:, 1].mean() * .15 - J[3][1], v[:, 2].min() - J[3][2]))
    y, z = c.tip[int(hind)]; r = math.radians(a); return y - (y * math.cos(r) - z * math.sin(r)), z - (y * math.sin(r) + z * math.cos(r))
def track(c, ph, spd, T, st, lift, fold, hind):
    """one foot through a stride: planted (moving back at exactly the travel speed), then lifted and folded forward"""
    u = ph % 1; A = spd * T * st / 2; hoof = c.foot != 'paw'
    if u < st: k = u / st; y = -A + 2 * A * k; roll = K(k, (.62, 0), (1., 1)); dy, dz = toe_roll(c, hind, 34 * roll); return leg(0, y + dy, dz, 24 * roll, 34 * roll)
    k = (u - st) / (1 - st); e = k - .10 * math.sin(2 * math.pi * k); y = A - 2 * A * e; b = math.sin(math.pi * min(1, k * 1.06)) ** 1.15; pre = K(k, (0, 1), (.45, 0)); dy, dz = toe_roll(c, hind, 34); return leg(0, y + dy * pre, lift * c.lg * b + dz * pre, fold * b + 24 * pre * (1 - b) - 9 * pulse(k, .55, 1.), (fold * 1.15 if hoof else 62) * b * K(k, (0, 1), (.75, .6), (1, 0)) + 34 * pre * (1 - b))
def gait(c, t, T, spd, st, ph, lift, fold, bob=.012, pitch=1., flex=0., roll=2., nod=3., tail=8., base=None, hop=0.):
    """ph: phase offsets of (front L, front R, hind L, hind R)"""
    u = t / T; w = 2 * math.pi * u; v = spd * c.stride; q = dict(zip(('fL', 'fR', 'hL', 'hR'), [track(c, u + p, v, T, st, lift, fold, i > 1) for i, p in enumerate(ph)])); q.update(bz=-.022 * c.lg / .52 + bob * math.cos(2 * w) + hop * math.sin(w), bpit=pitch * math.sin(w), flex=flex * math.cos(w), broll=roll * math.sin(w), sway=roll * .9 * math.cos(w), np=nod * math.sin(2 * w if not flex else w), ty=tail * math.sin(w), tl=2 * math.cos(2 * w), expr=dict(c.mood))
    if base: q.update({k: q.get(k, 0) + v for k, v in base.items() if k != 'expr'})
    if base and 'expr' in base: q['expr'] = base['expr']
    return q
