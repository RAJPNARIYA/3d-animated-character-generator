"""Pieces -> skinned, textured, morphable mesh ready for the GLB writer."""
import numpy as np

def assemble(b, name):
    S = b['scale']; sw = b['sw']; keys = []
    for p in b['pieces']:
        for k in p.get('morphs', {}):
            if k not in keys: keys.append(k)
    G = {}
    for p in b['pieces']:
        V = p['V'] * S; F = p['F']; T, L = [], []; k = 0
        for f in F:
            for i in range(1, len(f) - 1): T.append((f[0], f[i], f[i + 1])); L.append((k, k + i, k + i + 1))
            k += len(f)
        T, L = np.array(T), np.array(L); a = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.stack([np.bincount(T.ravel(), np.repeat(a[:, i], 3), len(V)) for i in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-15
        N[np.linalg.norm(N, axis=1) < .5] = [0, 0, 1]
        if 'uvl' in p: uv = p['uvl'][L.ravel()]
        elif p.get('uvv') is not None: uv = p['uvv'][T.ravel()]
        else: uv = np.tile(np.array(sw.uv(p['sw'])), (T.size, 1))
        q, ix, inv = np.unique(np.concatenate([T.reshape(-1, 1).astype(float), np.round(uv, 6)], 1), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); vi = q[:, 0].astype(int); W = p['W'][vi]; J = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, J, 1); w /= w.sum(1, keepdims=True) + 1e-12; J = np.where(w > 1e-4, J, 0); w = np.where(w > 1e-4, w, 0); w /= w.sum(1, keepdims=True) + 1e-12
        D = np.zeros((len(keys), len(vi), 3)) if p['mesh'] == 'Face' else np.zeros((0, len(vi), 3))
        if p['mesh'] == 'Face':
            for i, k in enumerate(keys):
                if k in p['morphs']: D[i] = p['morphs'][k][vi] * S
        g = G.setdefault((p['mesh'], p['mat']), dict(P=[], N=[], uv=[], J=[], W=[], I=[], D=[], n=0)); g['I'].append(inv.reshape(-1, 3) + g['n']); g['n'] += len(vi)
        for k, v in (('P', V[vi]), ('N', N[vi]), ('uv', q[:, 1:]), ('J', J), ('W', w)): g[k].append(v)
        g['D'].append(D)
    out = []
    for (m, mat), g in sorted(G.items(), key=lambda k: (k[0][0] != 'Body', k[0][1])): D = np.concatenate(g['D'], 1) if m == 'Face' else None; out.append(dict(mesh=m, mat=mat, P=np.concatenate(g['P']), N=np.concatenate(g['N']), uv=np.concatenate(g['uv']), J=np.concatenate(g['J']), W=np.concatenate(g['W']).astype(np.float32), I=np.concatenate(g['I']), D={k: D[i] for i, k in enumerate(keys)} if m == 'Face' else {}))
    import cv2
    im = (np.clip(b['image'][::-1], 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1]; png = cv2.imencode('.png', im, [cv2.IMWRITE_PNG_COMPRESSION, 6])[1].tobytes()
    return dict(name=name, bones=[(n, p, tuple(np.array(h) * S)) for n, p, h in b['bones']], groups=out, morphs=keys, png=png, triangles=int(sum(len(g['I']) for g in out)))
