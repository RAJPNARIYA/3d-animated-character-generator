"""One texture atlas per character: flat colour swatches + analytically painted surfaces with soft baked occlusion."""
import math
import numpy as np
from core.geo import sstep, _object

STRIP = .085
class Swatches:
    def __init__(self, cols): self.names = list(cols); self.cols = cols; self.w = min(.045, .60 / max(1, len(cols)))
    def uv(self, n): return ((self.names.index(n) + .5) * self.w, STRIP * .45)
MOUTH = (.62, .008, .97, .075)

def _raster(uv3, R):
    a, b, c = t = uv3 * R - .5; lo = np.maximum(np.floor(t.min(0)).astype(int), 0); hi = np.minimum(np.ceil(t.max(0)).astype(int) + 1, R)
    gx, gy = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1])); det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
    if abs(det) < 1e-9: return None
    w1 = ((gx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (gy - a[1])) / det; w2 = ((b[0] - a[0]) * (gy - a[1]) - (gx - a[0]) * (b[1] - a[1])) / det
    return gx, gy, w1, w2

def unwrap(V, F, tex):
    import bpy
    ob = _object('uv', V, F); me = ob.data; me.uv_layers.new(name='UVMap'); best = None
    for ang in (66, 58, 50, 42):                                        # first layout whose islands never overlap
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(ang), island_margin=.004, area_weight=.3, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        U = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', U); U = U.reshape(-1, 2).astype(float); U = (U - U.min(0)) / (U.max(0) - U.min(0)); U = np.stack([.004 + .992 * U[:, 0], STRIP + .006 + (1 - STRIP - .010) * U[:, 1]], 1)
        cnt = np.zeros((tex, tex), np.int16); k = 0
        for f in F:
            for j in range(1, len(f) - 1):
                r = _raster(U[[k, k + j, k + j + 1]], tex)
                if r: cnt[r[1], r[0]] += (r[2] > .001) & (r[3] > .001) & (r[2] + r[3] < .999)
            k += len(f)
        o = int((cnt > 1).sum())
        if best is None or o < best[0]: best = (o, U)
        if o < 15: break
    N = np.zeros(len(V) * 3, np.float32); me.vertices.foreach_get('normal', N) if hasattr(me.vertices[0], 'normal') else None
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return best[1], N.reshape(-1, 3).astype(float), best[0]

def bake(parts, sw, mouth_colour, occluders, tex=1024):
    """parts: dicts with V, F, paint(p, n)->rgb. Returns (image HxWx3 bottom-up, list of per-part loop uvs)"""
    SS = 2; R = tex * SS; off = 0; V, F, own = [], [], []
    for i, p in enumerate(parts): V.append(p['V']); F += [tuple(q + off for q in f) for f in p['F']]; own += [i] * len(p['F']); off += len(p['V'])
    V = np.concatenate(V); U, N, ov = unwrap(V, F, tex); img = np.zeros((R, R, 3), np.float32); cov = np.zeros((R, R), bool); G = {}; k = 0
    for f, o in zip(F, own):
        for j in range(1, len(f) - 1):
            r = _raster(U[[k, k + j, k + j + 1]], R)
            if r is None: continue
            gx, gy, w1, w2 = r; ok = (w1 >= -.02) & (w2 >= -.02) & (w1 + w2 <= 1.02); W = np.stack([1 - w1 - w2, w1, w2], -1)[ok]; i = [f[0], f[j], f[j + 1]]; G.setdefault(o, []).append((W @ V[i], W @ N[i], gx[ok], gy[ok]))
        k += len(f)
    for o, L in G.items():
        P, n, x, y = [np.concatenate(q) for q in zip(*L)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        for s in np.array_split(np.arange(len(P)), max(1, len(P) // 250000)):
            c = parts[o]['paint'](P[s], n[s]); ao = np.ones(len(s))
            for h, w in ((.015, 2.4), (.04, 1.6), (.08, .8)): q = P[s] + n[s] * h; ao -= w * np.maximum(0, h - np.min([g(q) for g in occluders], 0))
            sh = .76 + .24 * sstep(.5, 1, np.clip(ao, .4, 1)); img[y[s], x[s]] = np.clip(c * sh[:, None] * (1 + .03 * n[s][:, 2:3]), 0, 1); cov[y[s], x[s]] = True
    Y, X = np.mgrid[0:R, 0:R]; u, v = (X + .5) / R, (Y + .5) / R; st = v < STRIP - .002
    for i, s in enumerate(sw.names): m = st & (u >= i * sw.w) & (u < (i + 1) * sw.w); img[m] = sw.cols[s]; cov[m] = True
    m = st & (u >= len(sw.names) * sw.w)
    if mouth_colour is not None: a, b, c_, d = MOUTH; img[m] = mouth_colour(np.clip((u[m] - a) / (c_ - a) * 2 - 1, -.999, .999), np.clip((d - v[m]) / (d - b), 0, 1))
    cov[m] = True
    c = cov.reshape(tex, SS, tex, SS).sum((1, 3)).astype(float); o = (img * cov[..., None]).reshape(tex, SS, tex, SS, 3).sum((1, 3)) / np.maximum(c, 1)[..., None]; h = c > 0
    for _ in range(8):
        acc = np.zeros_like(o); cnt = np.zeros(h.shape)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1): q = np.roll(h, (dy, dx), (0, 1)); acc += np.roll(o, (dy, dx), (0, 1)) * q[..., None]; cnt += q
        nw = ~h & (cnt > 0); o[nw] = acc[nw] / cnt[nw][:, None]; h |= nw
    L = []; k = 0
    for i, p in enumerate(parts): n = sum(len(f) for f in p['F']); L.append(U[k:k + n]); k += n
    return o, L, ov
