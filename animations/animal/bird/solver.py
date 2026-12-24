"""Bird pose solver. Pose: x y z yaw | body: bx by bz pit(nose down +) roll | neck: np ny | head: hp hy ht jw | tail: tl fan ty
wings: fold 0 spread..1 closed, flap (degrees up +), tip (wing-tip lag), sweep | legs: fL fR = dict(x y z), tuck 0..1 (legs pulled up in flight)"""
from animations.shared.engine import *
def solve(c, q):
    g = lambda k, d=0.: q.get(k, d); pv = c.pivots; root = Tm(g('x'), g('y'), g('z')) @ Rm(2, g('yaw')); M = dict(root=root); B = root @ Tm(g('bx'), g('by'), g('bz')) @ about((0, 0, c.zc), Rm(2, g('byaw')), Rm(1, g('roll')), Rm(0, g('pit'))); M['body'] = B; M['neck'] = n = B @ about(pv['neck'], Rm(2, g('ny')), Rm(0, g('np'))); M['head'] = h = n @ about(pv['head'], Rm(2, g('hy')), Rm(0, g('hp')), Rm(1, g('ht'))); M['jaw'] = h @ about(pv['jaw'], Rm(0, g('jw'))); M['tail'] = B @ about(pv['tail'], Rm(0, g('tl')), Rm(2, g('ty'))); f = g('fold', 1.); fl = g('flap'); ri = np.linalg.inv(root)
    for s, mi in (('L', np.eye(4)), ('R', MIR)):
        fo = min(1, max(0, f)); W1 = about(pv['wing1L'], Tm(.013 * fo, 0, -.004 * fo), Rm(0, -30 * fo), Rm(1, -fl * (1 - fo)), Rm(2, 86 * fo + g('sweep')), Rm(0, 80 * fo), np.diag([1 - .22 * fo, 1, 1, 1])); W2 = W1 @ about(pv['wing2L'], Rm(1, -(g('tip')) * (1 - fo)), Rm(2, 5 * fo)); W3 = W2 @ about(pv['wing3L'], Rm(1, -(g('tip') * 1.2) * (1 - fo)), Rm(2, 4 * fo))
        for n_, m in (('wing1', W1), ('wing2', W2), ('wing3', W3)): M[n_ + s] = B @ mi @ m @ mi
        l = q.get('f' + s) or {}; loc = mi @ ri @ B @ mi; tu = g('tuck'); A = app(loc, c.HIP); T = c.ANK + np.array([l.get('x', 0), l.get('y', 0), l.get('z', 0)]); T = T * (1 - tu) + (A + np.array([0, .10, -.075])) * tu; th, sn, an = ik2(c.HIP, c.KNEE, c.ANK, (0, -1, 0), A, T, (0, -1, .1)); ft = Tm(an - c.ANK) @ about(c.ANK, Rm(0, l.get('pit', 0) + 62 * tu))
        for n_, m in (('thigh', th), ('shin', sn), ('foot', ft)): M[n_ + s] = root @ mi @ m @ mi
    return [M[b[0]] for b in c.bones]
