"""Sculpting toolkit: smooth signed-distance shapes -> clean quad meshes.
Extracted from the Dino Buddy and College Boy builders. Units: metres, Z up, characters face -Y, +X is their left."""
import math
import numpy as np

# ---------------------------------------------------------------- distance shapes
def rgb(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def ellipsoid(p, c, r):
    q = p - np.asarray(c, float); r = np.asarray(r, float)
    k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def capsule(p, a, b, ra, rb):
    a, b = np.asarray(a, float), np.asarray(b, float); ab = b - a
    t = np.clip(((p - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
def chain(p, pts, rad, k=.02):
    d = None
    for i in range(len(pts) - 1):
        q = capsule(p, pts[i], pts[i + 1], rad[i], rad[i + 1]); d = q if d is None else smin(d, q, k)
    return d
def rbox(p, c, h, r):
    q = np.abs(p - np.asarray(c, float)) - np.asarray(h, float) + r
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def torus(p, c, R, r, tilt):
    q = p - np.asarray(c, float); co, s = math.cos(tilt), math.sin(tilt)
    y = q[..., 1] * co + q[..., 2] * s; z = -q[..., 1] * s + q[..., 2] * co
    return np.hypot(np.hypot(q[..., 0], y) - R, z) - r
def mirror(p): m = p.copy(); m[..., 0] = np.abs(m[..., 0]); return m
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): t = np.asarray(t, float)[..., None]; return a * (1 - t) + b * t
def nrm(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-12)
def bez(a, b, c, n=6): t = np.linspace(0, 1, n + 1)[:, None]; return (1 - t) ** 2 * np.array(a, float) + 2 * t * (1 - t) * np.array(b, float) + t * t * np.array(c, float)
def noise3(p, s, seed=0):
    """cheap smooth value noise in 0..1"""
    q = np.asarray(p) * s + seed * 17.3; i = np.floor(q).astype(np.int64); f = q - i; f = f * f * (3 - 2 * f)
    def h(o):
        n = (i[..., 0] + o[0]) * 374761393 + (i[..., 1] + o[1]) * 668265263 + (i[..., 2] + o[2]) * 2147483647; n = (n ^ (n >> 13)) * 1274126177
        return ((n ^ (n >> 16)) & 0xffff) / 65535.
    r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + h((a, b, c)) * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return r

def grad(fn, p, e=1e-3):
    g = np.stack([fn(p + e * v) - fn(p - e * v) for v in np.eye(3)], -1)
    return g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-9)
def project(fn, p, steps=6):
    for _ in range(steps): p = p - np.clip(fn(p), -.05, .05)[..., None] * grad(fn, p) * .9
    return p
def raycast(fn, o, d):
    o = np.atleast_2d(np.asarray(o, float)).copy(); d = np.broadcast_to(nrm(d), o.shape)
    for _ in range(90): o = o + d * (fn(o) * .7)[:, None]
    return o

# ---------------------------------------------------------------- volume -> manifold surface -> quads
def nets(fn, lo, hi, h):
    """Surface nets on a voxel grid. Pinched voxel patterns are filled first, so the result is always manifold."""
    ax = [np.arange(l, u + h, h) for l, u in zip(lo, hi)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); sh = P.shape[:3]
    I = np.concatenate([fn(c) for c in np.array_split(P.reshape(-1, 3), max(1, P.size // 1500000))]).reshape(sh) < 0
    for a in range(3): J = np.moveaxis(I, a, 0); J[0] = J[-1] = False
    corners = lambda: [I[i:sh[0] - 1 + i, j:sh[1] - 1 + j, k:sh[2] - 1 + k] for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for _ in range(40):
        ch = False
        for a in range(3):
            J = np.moveaxis(I, a, 0); A, B, C, D = J[:, :-1, :-1], J[:, 1:, :-1], J[:, :-1, 1:], J[:, 1:, 1:]
            m = ((A & D) & ~B & ~C) | ((B & C) & ~A & ~D)
            if m.any(): ch = True; m = m.copy(); J[:, :-1, :-1] |= m; J[:, 1:, :-1] |= m; J[:, :-1, 1:] |= m; J[:, 1:, 1:] |= m
        c = corners(); n = sum(q.astype(int) for q in c)
        for a in range(4):
            for bad in ((n == 2) & c[a] & c[7 - a], (n == 6) & ~c[a] & ~c[7 - a]):
                if bad.any():
                    ch = True; bad = bad.copy()
                    for q in corners(): q |= bad
        if not ch: break
    out = np.zeros_like(I); out[0] = out[-1] = True                      # fill sealed cavities
    while True:
        M = out.copy()
        for a in range(3):
            for s in (1, -1): M |= np.roll(out, s, a)
        M &= ~I
        if (M == out).all(): break
        out = M
    I = ~out; c = sum(q.astype(int) for q in corners()); act = (c > 0) & (c < 8); ix = np.full(act.shape, -1); ix[act] = np.arange(act.sum())
    V = project(fn, P[:-1, :-1, :-1][act] + h / 2, 4); F = []
    for a in range(3):
        b, d = (a + 1) % 3, (a + 2) % 3; X = np.moveaxis(I, (a, b, d), (0, 1, 2)); J = np.moveaxis(ix, (a, b, d), (0, 1, 2)); s0, s1 = X[:-1, 1:-1, 1:-1], X[1:, 1:-1, 1:-1]
        q = np.stack([J[:, :-1, :-1], J[:, 1:, :-1], J[:, 1:, 1:], J[:, :-1, 1:]], -1); F += [q[s0 & ~s1], q[~s0 & s1][:, ::-1]]
    return V, np.concatenate(F)

def _object(name, V, F):
    import bpy
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(int(i) for i in f) for f in F]); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    return ob

def retopo(fn, lo, hi, h, faces, mode='sym', relax=20):
    """Sculpt -> light, even quad mesh. mode: 'sym' (one part across x=0), 'pair' (left part, mirrored to the right), 'one' (asymmetric).
    Retries with other settings when the remesher refuses, and falls back to decimation, so a part is never missing."""
    import bpy, bmesh
    sym = mode == 'sym'; ok = False
    for k, hh in enumerate((h, h * .87, h * 1.13)):
        v, f = nets(fn, lo, hi, hh)
        jit = np.stack([noise3(mirror(v), 911., q) - .5 for q in (1, 2, 3)], 1) * hh * .02; jit[:, 0] *= np.sign(v[:, 0]) * (np.abs(v[:, 0]) > hh * .1); v = v + jit      # breaks up zero-length edges, symmetrically
        ob = _object('retopo', v * 10, f); ob.data.use_mirror_x = sym
        bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=sym, use_preserve_sharp=False, use_preserve_boundary=False, smooth_normals=False, mode='FACES', target_faces=int(faces), seed=3 + k)
        if faces * .4 < len(ob.data.polygons) < faces * 2: ok = True; break
        me = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    if not ok:
        ob = _object('retopo', v * 10, f); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, faces / len(f)); bpy.ops.object.modifier_apply(modifier='d')
    for q in ob.data.vertices: q.co = q.co / 10
    bm = bmesh.new(); bm.from_mesh(ob.data)
    if sym: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=h * .25, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True)
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES'); bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS')
    bm.verts.index_update(); n = len(bm.verts); E = np.array([[x.index for x in e.verts] for e in bm.edges]); be = np.array([e.is_boundary for e in bm.edges]); bv = np.array([x.is_boundary for x in bm.verts]); co = np.array([x.co[:] for x in bm.verts])
    a = np.concatenate([E, E[:, ::-1]]); a = a[~bv[a[:, 0]] | np.concatenate([be, be])]
    for _ in range(relax):
        s = np.zeros((n, 3)); np.add.at(s, a[:, 0], co[a[:, 1]]); c = np.bincount(a[:, 0], minlength=n); co = co * .6 + .4 * s / np.maximum(c, 1)[:, None]
        if sym: co[bv, 0] = 0
        co = project(fn, co, 2)
        if sym: co[bv, 0] = 0
    for x, c in zip(bm.verts, co): x.co = c
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); F = [[x.index for x in f.verts] for f in bm.faces]; bm.free(); me = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    V = co
    if mode != 'one':
        m = {}; W = V.tolist()
        for i in range(n):
            if sym and bv[i]: m[i] = i
            else: m[i] = len(W); W.append([-V[i][0], V[i][1], V[i][2]])
        F = F + [[m[i] for i in f[::-1]] for f in F]; V = np.array(W)
    q = V[[f[0] for f in F]]; vol = sum(np.dot(V[f[0]], np.cross(V[f[i]], V[f[i + 1]])) for f in F for i in range(1, len(f) - 1))
    return V, (F if vol > 0 else [f[::-1] for f in F])

# ---------------------------------------------------------------- hand-made pieces
def grid_faces(n, m, wrap=False):
    r = []
    for i in range(n - 1):
        for j in range(m if wrap else m - 1): k = (j + 1) % m; r.append((i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j))
    return r
def orient_out(V, F, out):
    """flip the whole patch if it faces away from direction/centre function `out(centre)`"""
    V = np.asarray(V); s = 0
    for f in F: q = V[list(f)]; s += np.cross(q[1] - q[0], q[2] - q[0]) @ out(q.mean(0))
    return F if s > 0 else [f[::-1] for f in F]
def tube(P, N, w, h, seg=8, lift=0., close=True):
    """sweep an ellipse (half-width w across, half-height h along N) down path P"""
    P, N = np.array(P, float), np.array(N, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; N = N - T * (N * T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; S = np.cross(T, N); P = P + N * lift; n = len(P)
    A = np.linspace(0, 2 * math.pi, seg + 1)[:-1]; w = np.broadcast_to(w, n); h = np.broadcast_to(h, n)
    V = [P[i] + S[i] * w[i] * math.cos(a) + N[i] * h[i] * math.sin(a) for i in range(n) for a in A]; F = grid_faces(n, seg, True)
    if close:
        V += [P[0], P[-1]]
        for j in range(seg): k = (j + 1) % seg; F += [(n * seg, k, j), (n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + k)]
    V = np.array(V); vol = sum(np.dot(V[f[0]] - P[0], np.cross(V[f[i]] - P[0], V[f[i + 1]] - P[0])) for f in F for i in range(1, len(f) - 1))
    return V, (F if vol > 0 else [f[::-1] for f in F])
def sphere(c, r, n=12, m=7):
    th = np.linspace(0, math.pi, m + 1); ph = np.linspace(0, 2 * math.pi, n + 1)[:-1]
    V = np.stack([np.outer(np.sin(th), np.cos(ph)), np.outer(np.sin(th), np.sin(ph)), np.repeat(np.cos(th)[:, None], n, 1)], -1).reshape(-1, 3) * np.asarray(r) + np.asarray(c)
    return V, [f[::-1] for f in grid_faces(m + 1, n, True)]
def box(c, h, R=np.eye(3)):
    V = np.array([np.asarray(c) + R @ (np.asarray(h) * s) for s in np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])])
    return V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def smoothpath(P, n):
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for u in np.linspace(0, len(P) - 1 - 1e-9, n): i = int(u); t = u - i; a, b, c, d = Q[i:i + 4]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)
def snap(fn, pts): q = project(fn, np.array(pts, float), 14); return q, grad(fn, q)
def smooth_weights(V, F, W, it=8):
    E = np.unique(np.sort(np.array([(f[i], f[(i + 1) % len(f)]) for f in F for i in range(len(f))]), 1), axis=0)
    for _ in range(it):
        S = W.copy(); n = np.ones(len(V)); np.add.at(S, E[:, 0], W[E[:, 1]]); np.add.at(S, E[:, 1], W[E[:, 0]]); np.add.at(n, E[:, 0], 1); np.add.at(n, E[:, 1], 1); W = S / n[:, None]
    return W
