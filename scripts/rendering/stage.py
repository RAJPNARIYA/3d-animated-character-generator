"""Real-time style renderer for previews, stills and films (OpenGL through moderngl; software drivers are fine)."""
import json, math, os
import numpy as np
from core.geo import rgb, sphere as _sph, nrm
from rendering import shaders as S
ENV = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'environments')
FMT, AT = '3f 3f 3f 2f 1f', ('p', 'n', 'c', 'uv', 'k'); SUN = nrm([-.50, -.62, .80])

def tri(F): return np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)])
def corners(v, f, col=(1, 1, 1), k=0., uv=None, flat=False, weld=None):
    v = np.asarray(v, float); f = np.asarray(f); a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    fw = f if weld is None else weld[f]
    if flat: N = np.repeat(a, 3, 0)
    else: N = np.stack([np.bincount(fw.ravel(), np.repeat(a[:, i], 3), len(v)) for i in range(3)], 1)[fw.ravel()]
    o = np.zeros((len(f) * 3, 12), np.float32); o[:, :3] = v[f.ravel()]; o[:, 3:6] = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); o[:, 6:9] = col; o[:, 11] = k
    if uv is not None: o[:, 9:11] = uv[f.ravel()]
    return o
def cylinder(a, b, r0, r1, n=14):
    a, b = np.array(a, float), np.array(b, float); d = nrm(b - a); u = nrm(np.cross(d, [.3, .9, .1])); v = np.cross(d, u); th = np.linspace(0, 2 * math.pi, n + 1)[:-1]; R = [c + r * (np.outer(np.cos(th), u) + np.outer(np.sin(th), v)) for c, r in ((a, .001), (a, r0), (b, r1), (b, .001))]; out = []
    for i in range(3): out.append((np.vstack(R[i:i + 2]), np.array([t for j in range(n) for t in ((j, (j + 1) % n, n + (j + 1) % n), (j, n + (j + 1) % n, n + j))])))
    return out
BOXF = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]); CUBE = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
def primitive(q, c='#FFFFFF', x=0, y=0, z=0, s=1.):
    """one shape from the environment/prop vocabulary -> vertex rows"""
    col = rgb(c if q['c'] == '@' else q['c']); T = np.array([x, y, z], float); k = 5. if q.get('k') == 'sky' else 0.
    if q['p'] == 'ball': V, F = _sph(np.array(q['o'], float) * s + T, np.array(q['r'], float) * s, q.get('n', 14), max(8, q.get('n', 14) // 2)); return corners(V, tri(F), col, k)
    if q['p'] == 'cyl': return np.concatenate([corners(v, f, col, k) for v, f in cylinder(np.array(q['a']) * s + T, np.array(q['b']) * s + T, q['r'][0] * s, q['r'][1] * s, q.get('n', 14))])
    if q['p'] == 'box': return corners(CUBE * np.array(q['h']) * s + np.array(q['o']) * s + T, BOXF, col, k, flat=True)
    if q['p'] == 'gable': h = np.array(q['h']) * s; o = np.array(q['o']) * s + T; V = np.array([(-h[0], -h[1], 0), (h[0], -h[1], 0), (0, -h[1], h[2]), (-h[0], h[1], 0), (h[0], h[1], 0), (0, h[1], h[2])]) + o; return corners(V, np.array([(0, 1, 2), (3, 5, 4), (0, 2, 5), (0, 5, 3), (1, 4, 5), (1, 5, 2)]), col, k, flat=True)
def env_list(): return sorted(f[:-5] for f in os.listdir(ENV) if f.endswith('.json') and f[0] != '_')
def env_data(name):
    """environment with every scattered object resolved, shared by this renderer and the browser preview"""
    E = json.load(open(os.path.join(ENV, name + '.json'))); r = np.random.default_rng(7); items = [dict(q) for q in E['props']]
    for c in E['scatter']:
        for i in range(c['n']): items.append(dict(t=c['t'], x=round(r.uniform(*c['x']), 2), y=round(r.uniform(*c['y']), 2), s=round(r.uniform(*c['s']), 2), c=c['c'][i % len(c['c'])]))
    E['items'] = items; E['prefabs'] = {k: v for k, v in json.load(open(os.path.join(ENV, '_prefabs.json'))).items() if k in {q['t'] for q in items}}; return E

class Stage:
    def __init__(s, w=1280, h=720, env='studio', clear=((0, 0, .7),), blur=True):
        import moderngl; s.gl = moderngl; c = s.c = moderngl.create_context(standalone=True, backend='egl'); s.w, s.h, s.blur = w, h, blur; P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f); E = s.E = env_data(env); g0, g1 = [np.array(rgb(q)) ** 2.2 for q in E['ground']]; v3 = lambda q: 'vec3(%.4f,%.4f,%.4f)' % tuple(q); lin = lambda h: v3(rgb(h) ** 2.2)
        MF = S.MF.replace('+sky*.62);', '+sky*.62);if(farlight<.5)c=a*(w*vec3(1.14,1.05,.92)+sky*.82);')
        com = lambda t: t.replace('vec3(.60,.80,.93)', lin(E['fog']) if 'fog' in E else 'vec3(.60,.80,.93)')
        i = S.FF.index(' vec3 c=mix('); j = S.FF.index('c*=mix(.5,1.,shadow(P))'); ff = S.FF[:i] + f' vec3 c=mix({v3(g0 * .75)},mix({v3(g0)},{v3(g1)},n),max(far,{".12+.1*n" if E["grass"] else ".5+.5*n"}));'
        if env == 'studio' or env == 'indoor': ff = ff.replace('float n=N2(P.xy*.9)*.6+N2(P.xy*3.1)*.4;', 'float n=.5;')
        if E.get('planks'): ff += f'vec2 pk=vec2(P.x/2.2+.5*mod(floor(P.y/.24),2.),P.y/.24);vec2 fp=fract(pk);c=mix({v3(g0)},{v3(g1)},h(floor(pk)))*(1.-.35*(step(fp.y,.03)+step(fp.x,.004)));'
        if 'path' in E: ff += f'float e=min(P.y+1.30,.62-P.y);if(e>0.){{vec2 g=vec2(P.x/.62,(P.y+3.)/.367);g.x+=.5*mod(floor(g.y),2.);vec2 f=fract(g),ip=floor(g);vec2 fw=fwidth(g);vec2 b=smoothstep(vec2(.012,.022)-fw*.5,vec2(.022,.036)+fw,min(f,1.-f));c=mix({lin(E["path"][0])}*.7,mix({lin(E["path"][0])},{lin(E["path"][1])},h(ip)),mix(b.x*b.y,.93,smoothstep(6.,14.,distance(P,eye))));}}'
        ff += S.FF[j:]; sf = S.SF.replace('vec3(.80,.94,.98)', v3(rgb(E['sky'][0]))).replace('vec3(.36,.70,.95)', v3(rgb(E['sky'][1])))
        if env in ('studio', 'indoor'): sf = sf.replace('*.30*exp', '*.0*exp')
        s.pm, s.pg, s.pf, s.ps, s.pz = P(com(S.MV), com(MF)), P(com(S.GV), com(S.GF)), P(com(S.FV), com(ff)), P(S.SV, sf), P(S.ZV, S.ZF)
        R = []; prng = np.random.default_rng(5)
        for q in E['items']:
            for pr in E['prefabs'][q['t']]: R.append(primitive(pr, q.get('c', '#FFFFFF'), q['x'], q['y'], q.get('z', 0), q['s']))
        keep = lambda x, y, m=0.: all(math.hypot(x - a, y - b) > r + m for a, b, r in clear) and not ('path' in E and -1.42 < y < .74)
        for i in range(E.get('flowers', 0)):
            x, y = prng.uniform(-5, 6), prng.uniform(-2.7, 6)
            if not keep(x, y, .1) or (y < -1 and prng.random() < .6): continue
            h = prng.uniform(.10, .17); col = rgb(['#FFFFFF', '#FFD9EA', '#FFE27A', '#FFFFFF'][i % 4]); c0 = np.array([x, y, h]); a = nrm([prng.uniform(-.3, .3), -.75, .75]); u = nrm(np.cross([0, 0, 1], a)); w_ = np.cross(a, u); R.append(corners([[x - .004, y, 0], [x + .004, y, 0], [x, y, h]], [[0, 1, 2]], rgb('#4C9A3C'), 3.))
            for j in range(7): g = j * 2 * math.pi / 7; d = u * math.cos(g) + w_ * math.sin(g); e = np.cross(a, d); R.append(corners(np.array([c0 + d * .033 * q + e * .033 * t + a * .033 * l for q, t, l in ((.15, 0, 0), (.7, .36, .12), (1.15, .26, .05), (1.28, 0, 0), (1.15, -.26, .05), (.7, -.36, .12))]), [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]], col, 3., flat=True))
            V, F = _sph(c0 + a * .004, (.014,) * 3, 8, 5); R.append(corners(V, tri(F), rgb('#F6A623')))
        s.nst = 0
        if R: R = np.concatenate(R); s.nst = len(R); s.vst = c.vertex_array(s.pm, [(c.buffer(R.tobytes()), FMT, *AT)])
        s.vg = c.vertex_array(s.pf, [(c.buffer(np.array([[-200, -30], [200, -30], [-200, 200], [200, 200]], 'f4').tobytes()), '2f', 'v')]); s.vs = c.vertex_array(s.ps, [(c.buffer(np.array([[-1, -1], [1, -1], [-1, 1], [1, 1]], 'f4').tobytes()), '2f', 'v')]); s.GR = None
        if E['grass']:
            def patch(n, x0, x1, y0, y1, h0, h1, w):
                a = np.zeros((n, 7), np.float32); a[:, 0] = prng.uniform(x0, x1, n); a[:, 1] = prng.uniform(y0, y1, n); cl = .5 + .5 * np.sin(a[:, 0] * 2.3 + 1.2 * np.sin(a[:, 1] * 1.9)) * np.cos(a[:, 1] * 2.1); a[:, 2] = (h0 + (h1 - h0) * prng.random(n) ** 1.5) * (.8 + .4 * cl); a[:, 3] = prng.uniform(0, 6.28, n); a[:, 4] = np.clip(cl * .6 + prng.random(n) * .4, 0, 1); a[:, 5] = w * prng.uniform(.7, 1.3, n); a[:, 6] = prng.random(n) ** 3; return a
            A = np.concatenate([patch(95000, -4.5, 6, -3.0, 3.0, .045, .105, .0072), patch(34000, -8, 11, 3, 9, .07, .15, .015)]); A = A[~((A[:, 1] > -1.31) & (A[:, 1] < .63))] if 'path' in E else A; s.GR = A; s.gb = c.buffer(reserve=A.nbytes); s.vgr = c.vertex_array(s.pg, [(c.buffer(np.array([[-1, 0], [1, 0], [-.9, .45], [.9, .45], [0, 1]], 'f4').tobytes()), '2f', 'v'), (s.gb, '4f 3f/i', 'b', 'h')], c.buffer(np.array([0, 1, 2, 2, 1, 3, 2, 3, 4], 'i4').tobytes()))
        w, h = s.w, s.h
        s.dt = c.depth_texture((2048, 2048)); s.dt.compare_func = '<='; s.sf = c.framebuffer([], s.dt); s.ms = c.framebuffer([c.renderbuffer((w, h), 4, samples=4)], c.depth_renderbuffer((w, h), samples=4)); s.rs = c.framebuffer([c.texture((w, h), 4)]); s.dyn = c.buffer(reserve=48 * 600000, dynamic=True); s.vd = c.vertex_array(s.pm, [(s.dyn, FMT, *AT)]); s.vz = c.vertex_array(s.pz, [(s.dyn, '3f 36x', 'p')]); s.tex = {}
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); s.vig = (1 - .18 * np.clip((((xx / w - .5) / .72) ** 2 + ((yy / h - .5) / .66) ** 2) - .18, 0, 1))[..., None]
    def texture(s, key, png):
        if key not in s.tex: import cv2; im = cv2.cvtColor(cv2.imdecode(np.frombuffer(png, np.uint8), 1), cv2.COLOR_BGR2RGB); t = s.c.texture((im.shape[1], im.shape[0]), 3, im.tobytes(), alignment=1); t.build_mipmaps(); t.filter = (s.gl.LINEAR_MIPMAP_LINEAR, s.gl.LINEAR); t.anisotropy = 4.; s.tex[key] = t
        return s.tex[key]
    def render(s, actors, eye, target, fov=30, t=0., props=(), focus=None, size=1.):
        """actors: list of (key, png, posed groups [(V, I, uv)], ). props: vertex rows. Returns HxWx3 uint8 BGR"""
        import cv2; gl, c = s.gl, s.c; eye, target = np.array(eye, float), np.array(target, float); lk = lambda e, g: (lambda f, r: np.block([[np.stack([r, np.cross(r, f), -f]), -(np.stack([r, np.cross(r, f), -f]) @ e)[:, None]], [np.zeros(3), 1]]))(nrm(g - e), nrm(np.cross(nrm(g - e), [0, 0, 1.]))); q = 1 / math.tan(math.radians(fov) / 2); n, r = .05, 200; pr = np.array([[q * s.h / s.w, 0, 0, 0], [0, q, 0, 0], [0, 0, (r + n) / (n - r), 2 * r * n / (n - r)], [0, 0, -1, 0]]); VP = pr @ lk(eye, target); rows, rng = [], []
        for key, png, groups in actors:
            a0 = sum(map(len, rows))
            for i, (V, I, uv, wd) in enumerate(groups): rows.append(corners(V, I, (1, 1, 1), 1. if i < len(groups) - 1 else 2., uv, weld=wd))
            rng.append((key, png, a0, sum(map(len, rows))))
        a0 = sum(map(len, rows)); rows += [p for p in props]; D = np.concatenate(rows) if rows else np.zeros((0, 12), np.float32); s.dyn.write(D.tobytes()); al = np.concatenate([g[0] for a in actors for g in a[2]]) if actors else np.zeros((1, 3)); mid = (al.min(0) + al.max(0)) / 2; ext = max(1.0, np.linalg.norm(al.max(0) - al.min(0)) * .62 + .25); ce = np.array([mid[0], mid[1], mid[2]]); lv = lk(ce + SUN * 12, ce); o = np.diag([1 / ext, 1 / ext, -2 / 24., 1.]); o[2, 3] = -1.; o[2, 2] = -2 / 24.; LVP = o @ lv; ctr = (mid[0], mid[1], max(0., al[:, 2].min())); foc = focus or float(np.linalg.norm(mid - eye)); U = dict(VP=VP, LVP=LVP, eye=tuple(eye), sun=tuple(SUN), ctr=ctr, t=t, focus=foc, shm=1, tex=0, IVP=np.linalg.inv(VP), farlight=0., rng=float(ext))
        for p in (s.pm, s.pg, s.pf, s.ps, s.pz):
            for k, v in U.items():
                if k in p: p[k].value = tuple(np.asarray(v).T.ravel()) if isinstance(v, np.ndarray) else v
        c.disable(gl.BLEND); c.enable(gl.DEPTH_TEST); s.sf.use(); c.viewport = (0, 0, 2048, 2048); s.sf.clear(depth=1.)
        if len(D): s.vz.render(vertices=len(D))
        s.ms.use(); c.viewport = (0, 0, s.w, s.h); s.ms.clear(0, 0, 0, 1, depth=1.); s.dt.use(1)
        for key, png, a, b in rng:
            s.texture(key, png).use(0); s.vd.render(vertices=b - a, first=a)
        if len(D) > a0: s.vd.render(vertices=len(D) - a0, first=a0)
        if s.GR is not None: k = np.c_[s.GR[:, :2], np.full(len(s.GR), .05), np.ones(len(s.GR))] @ VP.T; w = k[:, 3]; g = s.GR[(w > .2) & (np.abs(k[:, 0]) < w * 1.06 + .1) & (np.abs(k[:, 1]) < w * 1.05 + .25)]; s.gb.write(g.tobytes()); s.vgr.render(instances=len(g))
        s.vg.render(gl.TRIANGLE_STRIP)
        if 'farlight' in s.pm: s.pm['farlight'].value = 1.
        if s.nst: s.vst.render(vertices=s.nst)
        c.depth_func = '<='; s.vs.render(gl.TRIANGLE_STRIP); c.depth_func = '<'; c.copy_framebuffer(s.rs, s.ms); a = np.frombuffer(s.rs.read(components=4), np.uint8).reshape(s.h, s.w, 4)[::-1]; bgr = cv2.cvtColor(a, cv2.COLOR_RGBA2BGR); f = bgr.astype(np.float32); sm = cv2.resize(bgr, None, fx=.25, fy=.25, interpolation=3).astype(np.float32)
        if s.blur: k = cv2.resize(a[..., 3], (sm.shape[1], sm.shape[0]), interpolation=3).astype(np.float32) / 255 + 1e-3; sg = 2.6 * s.h / 1080; bl = cv2.GaussianBlur(sm * k[..., None], (0, 0), sg) / cv2.GaussianBlur(k, (0, 0), sg)[..., None]; bl = cv2.resize(bl, (s.w, s.h)); f += (bl - f) * np.clip(a[..., 3:].astype(np.float32) / 255 * 1.5, 0, 1)
        f += cv2.resize(cv2.GaussianBlur(np.maximum(sm - 210, 0), (0, 0), 9 * s.h / 1080), (s.w, s.h)) * .3; return cv2.convertScaleAbs(np.clip(f * s.vig, 0, 255))
