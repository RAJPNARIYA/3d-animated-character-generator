"""Self-contained binary glTF writer and reader: skinned mesh, morph targets, clips. One file holds the whole character."""
import io, json, struct
import numpy as np

def yup(v): v = np.asarray(v, float); return np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)
_Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])
def quat(R):
    """rotation matrices (n,3,3) -> quaternions xyzw with continuous signs"""
    R = np.asarray(R); n = len(R); q = np.empty((n, 4)); K = np.empty((n, 4, 4)); m = R
    K[:, 0, 0] = m[:, 0, 0] - m[:, 1, 1] - m[:, 2, 2]; K[:, 1, 1] = m[:, 1, 1] - m[:, 0, 0] - m[:, 2, 2]; K[:, 2, 2] = m[:, 2, 2] - m[:, 0, 0] - m[:, 1, 1]; K[:, 3, 3] = m[:, 0, 0] + m[:, 1, 1] + m[:, 2, 2]
    K[:, 0, 1] = K[:, 1, 0] = m[:, 0, 1] + m[:, 1, 0]; K[:, 0, 2] = K[:, 2, 0] = m[:, 0, 2] + m[:, 2, 0]; K[:, 1, 2] = K[:, 2, 1] = m[:, 1, 2] + m[:, 2, 1]
    K[:, 0, 3] = K[:, 3, 0] = m[:, 2, 1] - m[:, 1, 2]; K[:, 1, 3] = K[:, 3, 1] = m[:, 0, 2] - m[:, 2, 0]; K[:, 2, 3] = K[:, 3, 2] = m[:, 1, 0] - m[:, 0, 1]
    w, v = np.linalg.eigh(K / 3); q = v[:, :, 3]
    if q[0, 3] < 0: q[0] *= -1
    for i in range(1, n):
        if q[i] @ q[i - 1] < 0: q[i] *= -1
    return q

class Writer:
    def __init__(s): s.b = bytearray(); s.v = []; s.a = []
    def view(s, d, target=None):
        while len(s.b) % 4: s.b.append(0)
        v = dict(buffer=0, byteOffset=len(s.b), byteLength=len(d)); s.b += d
        if target: v['target'] = target
        s.v.append(v); return len(s.v) - 1
    def acc(s, x, typ, ct=5126, target=None, mm=False):
        x = np.asarray(x); dt = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[ct]; x = x.astype(dt); a = dict(bufferView=s.view(x.tobytes(), target), componentType=ct, count=len(x), type=typ)
        if mm: y = x.reshape(len(x), -1); a['min'] = [float(q) for q in y.min(0)]; a['max'] = [float(q) for q in y.max(0)]
        s.a.append(a); return len(s.a) - 1

def write(path, ch, clips, extras):
    """ch: bones[(name,parent,head)], tris (dict of arrays), morphs{name:(idx,delta)}, image png bytes; clips: list of dicts name,times,M (T,B,4,4 rest->pose), morph (T,K)"""
    w = Writer(); B = ch['bones']; ix = {b[0]: i for i, b in enumerate(B)}; H = np.array([b[2] for b in B], float); K = list(ch['morphs'])
    nodes = [dict(name=b[0], translation=[float(q) for q in yup(H[i] - (H[ix[b[1]]] if b[1] else 0))]) for i, b in enumerate(B)]
    for i, b in enumerate(B):
        if b[1]: nodes[ix[b[1]]].setdefault('children', []).append(i)
    ibm = np.tile(np.eye(4), (len(B), 1, 1)); ibm[:, :3, 3] = -yup(H); skin = dict(joints=list(range(len(B))), inverseBindMatrices=w.acc(ibm.transpose(0, 2, 1).reshape(-1, 16), 'MAT4'), skeleton=0)
    prims = dict(Body=[], Face=[])                                        # morph targets live on the small face mesh only
    for g in ch['groups']:
        P = yup(g['P']); at = dict(POSITION=w.acc(P, 'VEC3', target=34962, mm=True), NORMAL=w.acc(yup(g['N']), 'VEC3', target=34962), TEXCOORD_0=w.acc(g['uv'] * [1, -1] + [0, 1], 'VEC2', target=34962), JOINTS_0=w.acc(g['J'], 'VEC4', 5121, 34962), WEIGHTS_0=w.acc(g['W'], 'VEC4', target=34962))
        tg = [dict(POSITION=w.acc(yup(g['D'][k]), 'VEC3', target=34962, mm=True)) for k in K] if g['mesh'] == 'Face' else []
        pr = dict(attributes=at, indices=w.acc(g['I'].ravel(), 'SCALAR', 5125, 34963), material=g['mat'], mode=4)
        if tg: pr['targets'] = tg
        prims[g['mesh']].append(pr)
    meshes = [dict(name=ch['name'] + '_' + k, primitives=v) for k, v in prims.items()]; mn = len(nodes) + 1; an = []
    if K: meshes[1]['weights'] = [0.] * len(K); meshes[1]['extras'] = dict(targetNames=K)
    nodes += [dict(name=m['name'], mesh=i, skin=0) for i, m in enumerate(meshes)]
    for c in clips:
        T = np.asarray(c['times'], float); ti = w.acc(T, 'SCALAR', mm=True); sa, chn = [], []; G = np.asarray(c['M']) @ np.array([np.block([[np.eye(3), h[:, None]], [np.zeros(3), 1]]) for h in H])[None]
        for i, b in enumerate(B):
            L = np.linalg.inv(G[:, ix[b[1]]]) @ G[:, i] if b[1] else G[:, i]; L = _Q @ L @ _Q.T; sc = np.linalg.norm(L[:, :3, :3], axis=1); q = quat(L[:, :3, :3] / sc[:, None]); t = L[:, :3, 3]
            def add(x, typ, pth):
                sa.append(dict(input=ti, output=w.acc(x, typ), interpolation='LINEAR')); chn.append(dict(sampler=len(sa) - 1, target=dict(node=i, path=pth)))
            add(q, 'VEC4', 'rotation')
            if np.ptp(t, 0).max() > 1e-5 or np.abs(t[0] - nodes[i]['translation']).max() > 1e-5: add(t, 'VEC3', 'translation')
            if np.abs(sc - 1).max() > 1e-3: add(sc, 'VEC3', 'scale')
        if K: sa.append(dict(input=ti, output=w.acc(np.asarray(c['morph']).reshape(-1), 'SCALAR'), interpolation='LINEAR')); chn.append(dict(sampler=len(sa) - 1, target=dict(node=mn, path='weights')))
        an.append(dict(name=c['name'], samplers=sa, channels=chn))
    im = w.view(ch['png']); mats = [dict(name=n, pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=r), doubleSided=False) for n, r in (('Body', .62), ('Eyes', .16))]
    J = dict(asset=dict(version='2.0', generator='3d-animated-character-generator'), scene=0, scenes=[dict(nodes=[0, mn - 1, mn], extras=extras)], nodes=nodes, meshes=meshes, skins=[skin], materials=mats, textures=[dict(source=0, sampler=0)], samplers=[dict(magFilter=9729, minFilter=9987)], images=[dict(bufferView=im, mimeType='image/png')], accessors=w.a, bufferViews=w.v)
    if an: J['animations'] = an
    while len(w.b) % 4: w.b.append(0)
    J['buffers'] = [dict(byteLength=len(w.b))]; j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(w.b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(w.b), b'BIN\0') + bytes(w.b))

class Reader:
    """Loads a character .glb and plays its clips in numpy (used by the validator and the film renderer). Positions are Z-up again."""
    def __init__(s, path):
        d = open(path, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; s.j = json.loads(d[20:20 + n]); s.bin = d[28 + n:]; J = s.j; s.extras = J['scenes'][0].get('extras', {}); s.nodes = J['nodes']; s.joints = J['skins'][0]['joints']; s.names = [s.nodes[i]['name'] for i in s.joints]
        s.par = [-1] * len(s.nodes)
        for i, q in enumerate(s.nodes):
            for c in q.get('children', []): s.par[c] = i
        s.keys = J['meshes'][1].get('extras', {}).get('targetNames', []); s.ibm = s.acc(J['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); s.prims = []
        for p in [q for m in J['meshes'] for q in m['primitives']]: a = p['attributes']; s.prims.append(dict(P=s.acc(a['POSITION']), N=s.acc(a['NORMAL']), uv=s.acc(a['TEXCOORD_0']), J=s.acc(a['JOINTS_0']).astype(int), W=s.acc(a['WEIGHTS_0']), I=s.acc(p['indices']).astype(int).reshape(-1, 3), weld=np.unique(np.round(s.acc(a['POSITION']), 6), axis=0, return_inverse=True)[1].ravel(), mat=p['material'], D=np.array([s.acc(t['POSITION']) for t in p.get('targets', [])])))
        s.clips = {}
        for A in J.get('animations', []):
            t = s.acc(A['samplers'][0]['input']); ch = {}
            for c in A['channels']: ch[(c['target']['node'], c['target']['path'])] = s.acc(A['samplers'][c['sampler']]['output'])
            s.clips[A['name']] = (t, ch)
        v = J['bufferViews'][J['images'][0]['bufferView']]; s.png = s.bin[v['byteOffset']:v['byteOffset'] + v['byteLength']]
    def acc(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; n = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)[a['type']]; x = np.frombuffer(s.bin, {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[a['componentType']], a['count'] * n, v['byteOffset']); return x.astype(float).reshape(-1, n) if n > 1 else x.astype(float)
    def sample(s, clip, t, loop=True):
        T, ch = s.clips[clip]; t = t % T[-1] if loop else min(max(t, 0), T[-1]); i = min(int(np.searchsorted(T, t, 'right')) - 1, len(T) - 2); f = (t - T[i]) / (T[i + 1] - T[i]); L = []
        for n in s.joints:
            q = ch.get((n, 'rotation')); p = ch.get((n, 'translation')); sc = ch.get((n, 'scale')); q = np.array([0, 0, 0, 1.]) if q is None else q[i] * (1 - f) + q[i + 1] * f; q = q / np.linalg.norm(q); p = np.array(s.nodes[n]['translation']) if p is None else p[i] * (1 - f) + p[i + 1] * f; sc = np.ones(3) if sc is None else sc[i] * (1 - f) + sc[i + 1] * f; L.append((p, q, sc))
        w = ch.get((len(s.joints) + 1, 'weights')); k = len(s.keys); w = np.zeros(k) if w is None else w.reshape(-1, k)[i] * (1 - f) + w.reshape(-1, k)[i + 1] * f
        return L, w
    def globals(s, L):
        G = [None] * len(s.nodes)
        for n, (p, q, sc) in zip(s.joints, L):
            x, y, z, w = q; R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); m = np.eye(4); m[:3, :3] = R * sc; m[:3, 3] = p; G[n] = m if s.par[n] < 0 else G[s.par[n]] @ m
        return np.array([G[n] for n in s.joints])
    def pose(s, L, w):
        """-> list of (positions Z-up, faces, uv, welded vertex ids) per material"""
        G = s.globals(L) @ s.ibm; out = []
        for p in s.prims:
            P = p['P'] + (np.tensordot(w, p['D'], 1) if len(w) and len(p['D']) else 0); B = np.einsum('vk,vkij->vij', p['W'], G[p['J']]); X = np.einsum('vij,vj->vi', B[:, :3, :3], P) + B[:, :3, 3]; out.append((np.stack([X[:, 0], -X[:, 2], X[:, 1]], 1), p['I'], p['uv'], p['weld']))
        return out
def blend(A, B, f):
    """cross-fade two sampled poses"""
    (L, w), (M, v) = A, B; o = []
    for (p, q, s), (p2, q2, s2) in zip(L, M):
        q2 = q2 if q @ q2 > 0 else -q2; r = q * (1 - f) + q2 * f; o.append((p * (1 - f) + p2 * f, r / np.linalg.norm(r), s * (1 - f) + s2 * f))
    return o, w * (1 - f) + v * f
