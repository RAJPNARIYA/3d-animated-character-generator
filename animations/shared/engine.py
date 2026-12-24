"""Animation engine: easing, joint solvers, and the clip registry shared by every character type.
A clip is a function f(ctx, t) -> pose dict. The rig-specific solver turns that dict into bone matrices, so any clip works on any
compatible character, whatever its proportions. Humans and each animal family have separate solvers and separate clip lists."""
import math
import numpy as np
FPS = 30
REG = {}                                                                    # family -> {name: clip}

def clip(name, family, dur, loop=True, group='General', speed=0., prop=None, hold=False, ground=False):
    """register a clip. speed: travel in metres per second for a 1.75 m human or a 1 m tall animal, used to keep feet planted when the character is moved.
    hold: a one-shot that ends in its final pose. ground: body rests on the floor, so the lowest skin point is kept at ground level."""
    def deco(f): REG.setdefault(family, {})[name] = dict(name=name, f=f, dur=dur, loop=loop, group=group, speed=speed, prop=prop, hold=hold, ground=ground); return f
    return deco
# ---------------------------------------------------------------- time helpers
def ss(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def K(t, *k):
    if t <= k[0][0]: return k[0][1]
    for (a, u), (b, v) in zip(k[:-1], k[1:]):
        if t < b: return u + (v - u) * ss((t - a) / (b - a))
    return k[-1][1]
def S(t, period, phase=0.): return math.sin(2 * math.pi * (t / period + phase))
def pulse(t, a, b): return 0. if not a < t < b else math.sin(math.pi * (t - a) / (b - a))
def arc(t, a, b): return 0. if not a < t < b else 4 * (t - a) * (b - t) / (b - a) ** 2
def spring(t, t0, f=3., d=6.): return 0. if t < t0 else math.exp(-d * (t - t0)) * math.cos(2 * math.pi * f * (t - t0))
def blink(t, *at): return max([0.] + [pulse(t, a, a + .2) for a in at])
def win(t, dur, edge=.35): return ss(t / edge) * ss((dur - t) / edge)       # eases in and out, so one-shots start and end neutral
# ---------------------------------------------------------------- matrices (rest space -> posed space)
def Tm(x, y=0., z=0.):
    m = np.eye(4); m[:3, 3] = (x, y, z) if np.isscalar(x) else x; return m
def Rm(ax, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); m = np.eye(4); i, j = ((1, 2), (2, 0), (0, 1))[ax]; m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
def about(p, *ms):
    m = Tm(np.asarray(p, float))
    for q in ms: m = m @ q
    return m @ Tm(-np.asarray(p, float))
def axis_rot(p, ax, deg):
    ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax); a = math.radians(deg); X = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); R = np.eye(3) + math.sin(a) * X + (1 - math.cos(a)) * X @ X; M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.asarray(p) - R @ np.asarray(p); return M
def app(m, v): return m[:3, :3] @ np.asarray(v, float) + m[:3, 3]
MIR = np.diag([-1., 1, 1, 1])
def unit(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-12)
def _frame(d, h): d = unit(d); h = np.asarray(h, float); h = unit(h - d * (h @ d)); return np.stack([d, h, np.cross(d, h)], 1)
def seg(A0, B0, h0, A, B, h): M = np.eye(4); M[:3, :3] = _frame(B - A, h) @ _frame(np.asarray(B0) - A0, h0).T; M[:3, 3] = A - M[:3, :3] @ np.asarray(A0); return M
def ik2(A0, B0, C0, pole0, A, C, pole):
    """two-bone solver: rest joints A0-B0-C0, posed root A, target C; pole = side the middle joint bends towards. -> (M upper, M lower, reached end)"""
    A0, B0, C0, A, C = [np.asarray(q, float) for q in (A0, B0, C0, A, C)]; l1, l2 = np.linalg.norm(B0 - A0), np.linalg.norm(C0 - B0); d = C - A; r = np.linalg.norm(d); m = (l1 + l2) * .9985; lo = abs(l1 - l2) * 1.02 + 1e-6
    if r > m: C = A + d * m / r; r = m
    if r < lo: C = A + d * lo / max(r, 1e-9); r = lo
    d = unit(C - A); a = (l1 * l1 - l2 * l2 + r * r) / (2 * r); h = math.sqrt(max(1e-10, l1 * l1 - a * a)); p = np.asarray(pole, float); p = unit(p - d * (p @ d)); B = A + d * a + p * h; hg = np.cross(d, -p); d0 = unit(C0 - A0); p0 = np.asarray(pole0, float); p0 = unit(p0 - d0 * (p0 @ d0)); hg0 = np.cross(d0, -p0)
    return seg(A0, B0, hg0, A, B, hg), seg(B0, C0, hg0, B, C, hg), C
# ---------------------------------------------------------------- face
def face_weights(expr, keys):
    """expression dict -> shape key vector. 'blink' and 'happyEyes' travel around the eyeball through a half-closed in-between."""
    e = dict(expr); b = e.pop('blink', 0.); bl, br = max(b, e.pop('blinkL', 0.)), max(b, e.pop('blinkR', 0.)); h = e.get('happyEyes', 0.); w = dict(e); tri = lambda x: 2 * x if x < .5 else 2 * (1 - x); up = lambda x: max(0., 2 * x - 1); k = 1 - .8 * min(1, h) - .5 * e.get('squint', 0) * 0
    w['blinkL'], w['blinkR'] = up(bl) * k, up(br) * k; w['blinkMidL'], w['blinkMidR'] = tri(bl) * k + tri(h) * (1 - max(bl, 0)), tri(br) * k + tri(h) * (1 - max(br, 0)); w['happyEyes'] = up(h)
    for q in ('angryLids', 'sadLids', 'squint'):
        if q in w: w[q] *= (1 - max(bl, br)) * (1 - h)
    return np.array([float(w.get(q, 0.)) for q in keys])
def mixd(a, b, f):
    """blend two expression dicts"""
    return {k: a.get(k, 0.) * (1 - f) + b.get(k, 0.) * f for k in {*a, *b}}
VIS = dict(A=dict(open=.95), E=dict(wide=.8, open=.2), I=dict(wide=.9), O=dict(round=1.), U=dict(round=.65), M=dict(closed=1.), F=dict(teeth=.7), L=dict(open=.45))
def babble(t, dur, seq='AEMOLIAFUEMAIOLE', rate=6., energy=1., rest=()):
    """loopable speech-like mouth movement for silent previews (real speech: see animations/shared/lipsync.py)"""
    n = max(2, int(round(dur * rate))); x = t / dur * n; i = int(x) % n; f = ss(x - int(x)); g = energy
    for a, b in rest: g *= 1 - K(t, (a - .12, 0), (a, 1), (b, 1), (b + .12, 0))
    r = mixd(VIS[seq[i % len(seq)]], VIS[seq[((i + 1) % n) % len(seq)]], f); return {k: v * g for k, v in r.items()}
# ---------------------------------------------------------------- sampling
def bake(ctx, c, solver, keys):
    """-> dict(name, times, M, morph) at 30 frames per second"""
    n = max(2, int(round(c['dur'] * FPS))) + 1; T = np.linspace(0, c['dur'], n); M, W = [], []
    for i, t in enumerate(T):
        q = c['f'](ctx, 0. if (c['loop'] and i == n - 1) else float(t)); m = solver(ctx, q)
        if c['ground'] or q.get('ground'):
            dz = q.get('air', 0.) - ((ctx.pW @ np.asarray(m)[:, 2, :]) * ctx.pV).sum(1).min(); q = dict(q, z=q.get('z', 0.) + dz); m = [Tm(0, 0, dz) @ x for x in m]
        if ctx.settle: m = ctx.settle(ctx, q, m)
        M.append(m); W.append(face_weights(mixd(ctx.mood, q.get('expr', {}), 1.) if q.get('expr') is not None else ctx.mood, keys))
    return dict(name=c['name'], times=T, M=np.array(M), morph=np.array(W))
class Ctx:
    """what a clip can read: rig measurements (rest space), personality, and a light probe mesh for ground contact"""
    def __init__(s, rig, bones, probe, mood=None, info=None): s.rig = rig; s.bones = bones; s.ix = {b[0]: i for i, b in enumerate(bones)}; s.pV, s.pW = probe; s.mood = mood or {}; s.info = info or {}; s.settle = None; s.full = None; [setattr(s, k, np.array(v) if isinstance(v, list) else v) for k, v in rig.items()]
