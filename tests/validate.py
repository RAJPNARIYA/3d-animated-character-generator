"""Quality checks on a finished character folder. Everything is measured on the exported .glb itself."""
import json, os, sys
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); sys.path[:0] = [ROOT, os.path.join(ROOT, 'scripts')]
FEET = dict(human=('footL', 'footR'), quadruped=('fftL', 'fftR', 'hftL', 'hftR'), bird=('footL', 'footR'))
def validate(d, log=print, blender=True):
    from export.glb import Reader; from core import config as C
    cfg = json.load(open(os.path.join(d, 'config.json'))); rig = json.load(open(os.path.join(d, 'rig.json'))); g = os.path.join(d, cfg['id'] + '.glb'); r = Reader(g); H = rig['height']; res = []; ck = lambda n, ok, info='': res.append((n, bool(ok), info))
    W = np.concatenate([p['W'] for p in r.prims]); P = np.concatenate([p['P'] for p in r.prims]); ck('geometry is finite and textured', np.isfinite(P).all() and len(r.png) > 1000, f'{sum(len(p["I"]) for p in r.prims)} triangles'); ck('skin weights add up to 1, at most 4 bones', np.abs(W.sum(1) - 1).max() < 1e-3); ck('one skeleton, unique bone names', len(set(r.names)) == len(r.names), f'{len(r.names)} bones')
    J = np.concatenate([p['J'] for p in r.prims]); used = {r.names[i] for i in np.unique(J[W > .05])}; ck('face shape keys present', len(r.keys) >= 10, f'{len(r.keys)} shapes'); E = []; k = 0
    for p in r.prims: I = p['I']; E.append(np.unique(np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1), axis=0) + k); k += len(p['P'])
    E = np.concatenate(E); body = np.concatenate([np.full(len(p['P']), len(p['D']) == 0) for p in r.prims]); E = E[body[E[:, 0]]]; L0 = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); ok = L0 > H * .004; E, L0 = E[ok], L0[ok]; fam = cfg.get('family', 'human'); FI = [r.names.index(f) for f in FEET['human' if cfg['kind'] == 'human' else 'bird' if fam == 'bird' else 'quadruped']]; loop, pen, slip, st, jump = [], [], [], [], []
    for n, m in rig['clips'].items():
        T = r.clips[n][0]; a, b = r.sample(n, 0, False), r.sample(n, T[-1], False)
        if m['loop']: ga, gb = r.globals(a[0]), r.globals(b[0]); e = np.abs(ga - gb).max(); loop.append((n, e)) if e > 1e-3 else None
        prev = None; lo = 9; X = []
        for t in T:
            q = r.sample(n, t, False); V = np.concatenate([x[0] for x in r.pose(*q)]); lo = min(lo, V[:, 2].min()); X.append(V[::1]); G = r.globals(q[0])
            if prev is not None:
                d_ = np.linalg.norm(G[:, :3, 3] - prev, axis=1).max() * 30
                if d_ > H * 16: jump.append((n, round(float(t), 2)))
            prev = G[:, :3, 3]
        if lo < -.035 * H: pen.append((n, round(float(-lo / H * 100), 1)))
        X = np.array(X); s = np.linalg.norm(X[:, E[:, 0]] - X[:, E[:, 1]], axis=2) / L0; q = np.percentile(s, 99.9); 
        if q > 3.2: st.append((n, round(float(q), 1)))
        if m['speed'] > 0 and n not in ('Fly', 'Glide'):
            a = []
            for f in FI:                                                   # speed of the very points that touch the ground, against the travel speed
                w = ((J == f) * W).sum(1); v = np.where((w > .45) & (P[:, 2] < P[w > .45][:, 2].min() + .03 * H))[0]; Z = X[:, v]; g0 = .005 * H
                near = Z[..., 2].min(1) < g0
                for i in range(len(T) - 1):
                    if not near[i - 1 if i else (-2 if m['loop'] else 0)]: continue          # the landing frame itself, when the foot is still coming down
                    on = (Z[i, :, 2] < g0) & (Z[i + 1, :, 2] < g0)
                    if on.sum() > 1: a.append(abs(float(np.median(Z[i + 1, on, 1] - Z[i, on, 1])) / (T[1] - T[0]) / m['speed'] - 1))
            slip.append((n, float(np.mean(a)) if len(a) >= 2 else 9.99))   # 9.99: no ground contact was found, which is a fault too
    ck('looping clips close exactly', not loop, ', '.join(n for n, _ in loop)); ck('nothing sinks into the ground', not pen, str(pen[:6]) if pen else ''); w = max([s for _, s in slip] + [0]); ck('feet stay planted while travelling', w < .12, f'average slip {100 * np.mean([s for _, s in slip] + [0]):.1f}% of travel, worst {100 * w:.0f}%' + (f' ({max(slip, key=lambda x: x[1])[0]})' if slip else '')); ck('no torn or over-stretched skin', not st, str(st[:6]) if st else ''); ck('no sudden jumps between frames', not jump, str(jump[:5]) if jump else '')
    c2 = C.resolve({k: v for k, v in cfg.items() if k not in ('id', 'build', 'posture', 'mood', 'notes', 'age_group', 'family')}) if cfg['kind'] == 'human' else cfg; ck('saved configuration can be reused', c2['colors'] == cfg['colors'] and bool(cfg['id']), cfg['id']); ck('interactive preview written', os.path.exists(os.path.join(d, 'preview.html')))
    if blender:
        try: import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(g)); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); na = len({a.name.split('_' + cfg['name'])[0] for a in bpy.data.actions}); sk = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]; ck('re-imports into Blender', len(arm.data.bones) == len(r.names) and na >= len(rig['clips']) and bool(sk), f'{len(arm.data.bones)} bones, {na} actions, {len(sk[0].data.shape_keys.key_blocks) - 1 if sk else 0} shape keys')
        except ImportError: log('  (Blender module not installed: re-import check skipped)')
    log(f'{cfg["name"]} ({cfg["id"]}), {len(rig["clips"])} animations, {os.path.getsize(g) / 1e6:.1f} MB')
    for n, ok, i in res: log(f'  {"PASS" if ok else "FAIL"}  {n}' + (f'  [{i}]' if i else ''))
    json.dump([dict(check=n, passed=ok, detail=i) for n, ok, i in res], open(os.path.join(d, 'validation.json'), 'w'), indent=1); return all(ok for _, ok, _ in res)
if __name__ == '__main__': sys.exit(0 if all([validate(p) for p in sys.argv[1:]]) else 1)
