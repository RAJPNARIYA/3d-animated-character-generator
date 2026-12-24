"""Human pose solver. A pose dict may contain (all optional):
root: x y z yaw pitch(tip over) | hips: hx hb hd (shift) hyaw hroll hpit | spine: sp sy sr | head: hp(nod down +) hy ht | shr shoulder lift
fL fR: foot dict(x y z pit yaw) | L R: arm pose (see ARM) | kn knees apart | expr face | hair ponytail swing"""
from animations.shared.engine import *

def P(w, pole, f, n, idx=.3, fin=.35, th=.2, at='body'): return dict(w=np.array(w, float), pole=np.array(pole, float), f=np.array(f, float), n=np.array(n, float), c=np.array([idx, fin, th], float), at=at)
# written for the left arm on the reference body; mirrored for the right. w wrist, pole elbow side, f finger direction, n palm direction, then curl of index, fingers, thumb
ARM = dict(hang=P((.270, -.030, .645), (.35, 1, 0), (.05, -.16, -1), (-1, -.2, 0)), wave=P((.385, -.12, 1.215), (.7, .3, -1), (.22, -.05, 1), (0, -1, 0), 0, 0, 0), high=P((.300, -.06, 1.44), (1, .4, 0), (.10, 0, 1), (0, -1, 0), .05, .05, 0),
           open=P((.405, -.190, .90), (.2, .8, -1), (.78, -.55, .18), (-.05, -.45, 1), .12, .2, 0), present=P((.330, -.270, .95), (.4, .8, -1), (.35, -.85, .25), (-.35, -.1, 1), .1, .15, .0), one=P((.235, -.265, 1.02), (.6, .25, -1), (-.05, -.20, 1), (-.1, -1, -.2), 0, 1, .9),
           point=P((.150, -.440, 1.03), (.7, .5, -1), (-.05, -1, .03), (-.4, 0, -1), 0, 1, .6), pointside=P((.440, -.165, 1.02), (.2, .6, -1), (1, -.25, .10), (0, -.55, -1), 0, 1, .6), chest=P((.120, -.215, .915), (1, .1, -.5), (-.9, -.12, .30), (-.1, 1, 0), .1, .12, .1), strap=P((.155, -.235, .985), (1, .2, -.8), (-.35, -.25, .9), (-.5, .85, .2), .9, .95, .6),
           lap=P((.165, -.170, .640), (1, .4, 0), (-.10, -1, -.30), (0, .28, -1), .12, .15, .1), back=P((.30, .10, .70), (.5, 1, .2), (.1, .1, -1), (-1, 0, 0), .2, .2, .2), hip=P((.215, .010, .745), (1, .5, .1), (-.75, -.6, -.35), (-.55, .3, -.75), .3, .35, .2), brow=P((.175, -.215, 1.462), (1, -.2, -.6), (-1, -.12, .22), (0, 1, .1), .15, .2, .1, 'head'),
           thumb=P((.250, -.285, .98), (.5, .4, -1), (-.55, -.80, .05), (-.80, .55, 0), 1, 1, -1), crossA=P((-.050, -.205, .900), (1, -.15, -.45), (-.95, .05, .22), (-.1, 1, 0), .25, .3, .1), crossB=P((-.010, -.245, .868), (1, -.15, -.45), (-.93, .22, .12), (-.1, 1, .1), .25, .3, .1),
           phone=P((.262, -.110, 1.275), (1, .1, -.7), (-.10, .20, 1), (-1, .25, 0), .55, .6, .35, 'head'), chin=P((.060, -.255, 1.170), (.8, .1, -1), (-.35, .15, 1), (.1, 1, .1), .45, .8, .3, 'head'), cheek=P((.168, -.235, 1.262), (1, .0, -1), (-.10, .25, 1), (-.45, 1, 0), .1, .12, .05, 'head'), eyes=P((.150, -.250, 1.375), (1, -.1, -.8), (-.80, .10, .55), (0, 1, 0), .15, .2, .1, 'head'), mouth=P((.120, -.265, 1.255), (1, .0, -.9), (-.85, .1, .45), (0, 1, 0), .1, .12, .1, 'head'), belly=P((.105, -.235, .790), (1, .3, -.2), (-.95, -.05, .05), (0, 1, 0), .15, .2, .1),
           runF=P((.190, -.250, .985), (.25, 1, -.45), (-.25, -.65, .75), (-1, .1, 0), .85, .9, .5), runB=P((.255, .130, .800), (.25, 1, .15), (-.05, -.70, -.35), (-1, .1, 0), .85, .9, .5), fist=P((.210, -.270, .930), (.4, .8, -1), (-.15, -.85, .45), (-1, .1, 0), 1, 1, .8), reach=P((.170, -.380, .62), (.6, .5, .3), (-.1, -.65, -.75), (-.7, 0, -.4), .2, .25, .1), carry=P((.140, -.330, .800), (.7, .6, -.6), (-.25, -.95, .05), (-.75, .3, .35), .3, .35, .2), clasp=P((.045, -.225, .770), (.9, .4, -.2), (-.55, -.45, -.65), (-.7, .6, 0), .45, .5, .2),
           grab=P((.150, -.260, 1.36), (.8, .5, -.6), (0, -.35, 1), (0, -1, .25), .75, .8, .4), shield=P((.150, -.330, 1.19), (.9, .3, -.7), (.10, -.15, 1), (0, -1, .1), .02, .04, .0))
def arm(c, name):
    """arm pose fitted to this character's proportions"""
    q = ARM[name]; o = {k: (v.copy() if hasattr(v, 'copy') else v) for k, v in q.items()}; o['w'] = (q['w'] - [0, 0, 1.25]) * c.hs + [0, 0, c.HO] if q['at'] == 'head' else c.SH + (q['w'] - [.150, .012, 1.068]) * c.al; o['w'] = o['w'] + ([0, -c.belly * 1.3, 0] if name in ('chest', 'crossA', 'crossB', 'belly', 'clasp', 'strap', 'lap') else 0); return o
def armix(a, b, e):
    o = {k: a[k] * (1 - e) + b[k] * e for k in ('w', 'pole', 'f', 'n', 'c')}
    if 0 < e < 1: o['w'] = o['w'] + np.array([.05, -.05, 0]) * math.sin(math.pi * e)
    return o
def arms(c, t, *k):
    """k: (start, duration, pose): eases from pose to pose, holding each one"""
    o = arm(c, k[0][2])
    for t0, d, n in k[1:]: o = armix(o, arm(c, n), ss((t - t0) / d))
    return o
def shift(a, dw=(0, 0, 0), df=(0, 0, 0), curl=None):
    a = dict(a); a['w'] = a['w'] + np.array(dw, float); a['f'] = a['f'] + np.array(df, float)
    if curl is not None: a['c'] = np.array(curl, float)
    return a
def _arm(c, a, shr):
    A = c.SH + np.array([0, 0, .035 * shr]); U, F, w = ik2(c.SH, c.EL, c.WR, (0, 1, 0), A, a['w'], a['pole']); f = unit(a['f']); n = a['n'] - f * (a['n'] @ f); n = unit(n); R = np.stack([f, np.cross(n, f), n], 1); R0 = np.stack([c.HF, np.cross(c.HN, c.HF), c.HN], 1); H = np.eye(4); H[:3, :3] = R @ R0.T; H[:3, 3] = w - H[:3, :3] @ c.WR; k = a['c']; hp = lambda x, y, z: c.WR + (c.HF * x + c.HT * y + c.HN * z) * c.hk; ax = -c.HT
    i1 = H @ axis_rot(hp(.070, .034, 0), ax, 75 * k[0]); f1 = H @ axis_rot(hp(.070, -.011, 0), ax, 75 * k[1]); th = hp(.018, .026, .004)
    return dict(uarm=U, farm=F, hand=H, idx1=i1, idx2=i1 @ axis_rot(hp(.099, .037, 0), ax, 88 * k[0]), fin1=f1, fin2=f1 @ axis_rot(hp(.099, -.013, 0), ax, 88 * k[1]), thumb=H @ (axis_rot(th, c.HF, 50 * k[2]) if k[2] >= 0 else axis_rot(th, c.HN, -62 * k[2])))
def foot(x=0., y=0., z=0., pit=0., yaw=0.): return dict(x=x, y=y, z=z, pit=pit, yaw=yaw)
def solve(c, q):
    g = lambda k, d=0.: q.get(k, d); piv = (0, 0, g('py', 0.)); root = Tm(g('x'), g('y'), g('z')) @ Rm(2, g('yaw')) @ about(piv, Rm(0, g('pitch')), Rm(1, g('roll'))); M = dict(root=root); hz = c.hz
    M['hips'] = h = root @ Tm(g('hx'), g('hb'), g('hd')) @ about((0, .006, hz), Rm(2, g('hyaw')), Rm(1, g('hroll')), Rm(0, g('hpit'))); M['spine'] = s = h @ about(c.spine, Rm(2, g('sy') * .4), Rm(1, g('sr') * .5), Rm(0, g('sp') * .5)); M['chest'] = ch = s @ about(c.chest, Rm(2, g('sy') * .6), Rm(1, g('sr') * .5), Rm(0, g('sp') * .5)); M['neck'] = nk = ch @ about((0, .028, c.nz), Rm(2, g('hy') * .35), Rm(0, g('hp') * .35), Rm(1, g('ht') * .35)); M['head'] = hd = nk @ about((0, .025, c.HO), Rm(2, g('hy') * .65), Rm(0, g('hp') * .65), Rm(1, g('ht') * .65)); ri = np.linalg.inv(root)
    for sd, mi in (('L', np.eye(4)), ('R', MIR)):
        for b, m in _arm(c, q.get(sd) or arm(c, 'hang'), g('shr')).items(): M[b + sd] = ch @ mi @ m @ mi
        f = q.get('f' + sd) or foot(); loc = mi @ ri @ h @ mi; A = app(loc, c.HIP); kn = g('kn'); tg = c.ANK + np.array([f['x'] + kn, f['y'], f['z']]); th, sn, an = ik2(c.HIP, c.KNEE, c.ANK, (0, -1, 0), A, tg, np.array([.12 + 2.2 * kn, -1, .15]) if 'legpole' not in q else q['legpole']); ft = Tm(an - c.ANK) @ about(c.ANK, Rm(2, 8 + f['yaw']), Rm(0, f['pit']))
        for b, m in (('thigh', th), ('shin', sn), ('foot', ft)): M[b + sd] = root @ mi @ m @ mi
    if 'hair1' in c.ix: p1, p2 = c.bones[c.ix['hair1']][2], c.bones[c.ix['hair2']][2]; w = g('hair') - g('hp') * .8 - g('sp') * .5; M['hair1'] = hd @ about(p1, Rm(0, w), Rm(1, -g('ht') * .7 + g('hairs'))); M['hair2'] = M['hair1'] @ about(p2, Rm(0, w * .5), Rm(1, g('hairs') * .8))
    return [M[b[0]] for b in c.bones]
