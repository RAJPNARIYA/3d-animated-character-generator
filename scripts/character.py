#!/usr/bin/env python3
"""Command line for the character generator.
  options human|animal [species]      list every choice and the animations that suit it
  summary  request.json               fill in defaults and show the full configuration (nothing is built)
  build    request.json -o OUT        sculpt, texture, rig, animate, export and preview a character
  animate  OUT/<id> --add A B | --remove A | --package standard | --clips A B C     change clips without rebuilding the model
  restyle  OUT/<id> change.json       same character, new clothes / colours / hair (keeps its ID)
  speak    OUT/<id> voice.wav [--name Hello] [--gesture TalkWithHands]    lip-synced clip from a recording
  film     storyboard.json -o film.mp4     several characters, shots, subtitles and sound
  preview  OUT/<id> [--env farm]      rebuild preview.html and the pictures
  export   OUT/<id> [--formats glb gltf fbx blend]
  validate OUT/<id>                   check rig, clips, foot contact, loops and files"""
import argparse, json, os, shutil, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path[:0] = [ROOT, os.path.join(ROOT, 'scripts')]
import numpy as np
from core import config as C

def load_json(p): return json.load(open(p)) if os.path.exists(p) else json.loads(p)
def solver_for(cfg):
    if cfg['kind'] == 'human': from animations.human.solver import solve
    elif cfg['family'] == 'bird': from animations.animal.bird.solver import solve
    else: from animations.animal.solver import solve
    return solve
def context(cfg, rig, ch):
    from animations.shared.engine import Ctx
    S = rig['scale']; P = np.concatenate([g['P'] for g in ch['groups']]); J = np.concatenate([g['J'] for g in ch['groups']]); W = np.concatenate([g['W'] for g in ch['groups']]); i = np.linspace(0, len(P) - 1, 2600).astype(int); low = np.argsort(P[:, 2])[:400]; i = np.unique(np.concatenate([i, low])); D = np.zeros((len(i), len(ch['bones']))); np.add.at(D, (np.arange(len(i))[:, None], J[i]), W[i]); V = np.c_[P[i] / S, np.ones(len(i))]; soft = [k for k, b in enumerate(ch['bones']) if b[0][:4] in ('tail', 'hair', 'trun') or b[0][:3] == 'ear']; ok = D[:, soft].sum(1) < .2; full = (V, D); V, D = V[ok], D[ok]
    c = Ctx(rig['measures'], [(n, p, np.array(h) / S) for n, p, h in ch['bones']], (V, D), cfg['mood'], dict(posture=cfg['posture'], cfg=cfg)); c.full = full
    if cfg['kind'] == 'animal' and cfg.get('family') != 'bird': from animations.animal.solver import settle; c.settle = settle
    return c
def bake_clips(cfg, rig, ch, names, d=None):
    from animations.library import available; from animations.shared.engine import bake
    from animations.shared.lipsync import speech_clips
    A = {**available(cfg), **speech_clips(cfg, d)}; c = context(cfg, rig, ch); f = solver_for(cfg); S = rig['scale']; out = []; meta = {}
    for n in names: b = bake(c, A[n], f, ch['morphs']); b['M'][..., :3, 3] *= S; out.append(b); a = A[n]; meta[n] = dict(duration=a['dur'], loop=a['loop'], group=a['group'], speed=round(a['speed'] * S * (rig['measures'].get('ls', 1.) if cfg['kind'] == 'human' else rig['measures'].get('stride', 1.)), 4), prop=a['prop'], hold=a['hold'])
    return out, meta
def ch_from_glb(path):
    """recover the model from its own .glb, so clips can be changed without Blender or a rebuild"""
    from export.glb import Reader
    r = Reader(path); z = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1); H = {}; B = []
    for i in r.joints: p = r.par[i]; H[i] = (H[p] if p >= 0 else 0) + z(np.array(r.nodes[i]['translation'])); B.append((r.nodes[i]['name'], r.nodes[p]['name'] if p >= 0 else None, tuple(H[i])))
    G = [dict(mesh='Face' if len(p['D']) else 'Body', mat=p['mat'], P=z(p['P']), N=z(p['N']), uv=p['uv'] * [1, -1] + [0, 1], J=p['J'], W=p['W'].astype(np.float32), I=p['I'], D={k: z(p['D'][i]) for i, k in enumerate(r.keys)} if len(p['D']) else {}) for p in r.prims]
    return dict(name=r.j['meshes'][0]['name'][:-5], bones=B, groups=G, morphs=r.keys, png=r.png, triangles=int(sum(len(g['I']) for g in G)))
def save(cfg, rig, ch, d, names, log=print):
    from export.glb import write
    clips, meta = bake_clips(cfg, rig, ch, names, d); ex = dict(character_id=cfg['id'], name=cfg['name'], kind=cfg['kind'], clips=meta, environment=cfg['environment'], props=rig['props'], height=rig['height'], generator='3d-animated-character-generator'); write(os.path.join(d, cfg['id'] + '.glb'), ch, clips, ex); cfg['animations'] = dict(clips=names); json.dump(cfg, open(os.path.join(d, 'config.json'), 'w'), indent=1); json.dump(dict(rig, bones=[[n, p, [round(float(q), 5) for q in h]] for n, p, h in ch['bones']], shape_keys=ch['morphs'], clips=meta, triangles=ch['triangles']), open(os.path.join(d, 'rig.json'), 'w'), indent=1); return meta
def build(raw, out, preview=True, formats=(), log=print):
    import bpy
    from core.assemble import assemble; from animations.library import choose
    cfg = C.resolve(raw); names, bad = choose(cfg); t = time.time(); d = os.path.join(out, cfg['id']); os.makedirs(d, exist_ok=True); say = [n for n in bad if os.path.exists(os.path.join(d, 'speech', f'{n}.json'))]; names, bad = names + say, [n for n in bad if n not in say]
    for n in cfg.get('notes', []): log('note:', n)
    if bad: log('note: no such animation for this character:', ', '.join(map(str, bad)))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if cfg['kind'] == 'human': from human.build import build as mk
    elif cfg['family'] == 'bird': from animal.bird import build as mk
    else: from animal.quadruped import build as mk
    b = mk(cfg, cfg['detail']); ch = assemble(b, cfg['name']); top = max(float(g['P'][:, 2].max()) for g in ch['groups']); rig = dict(character_id=cfg['id'], scale=b['scale'], height=round(top, 4), measures=b['rig'], props=b.get('props', {})); meta = save(cfg, rig, ch, d, names); open(os.path.join(d, 'texture.png'), 'wb').write(ch['png'])
    if cfg['reference_images']:
        os.makedirs(os.path.join(d, 'references'), exist_ok=True); [shutil.copy(p, os.path.join(d, 'references')) for p in cfg['reference_images'] if os.path.exists(p)]
    log(f"{cfg['name']} ({cfg['id']}): {ch['triangles']} triangles, {len(ch['bones'])} bones, {len(ch['morphs'])} face shapes, {len(names)} animations, {time.time() - t:.0f} s")
    if preview: from preview.make import make; make(d, log=log)
    if formats: from export.convert import convert; convert(d, formats, log=log)
    return d
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('cmd', choices=['options', 'summary', 'build', 'animate', 'restyle', 'speak', 'film', 'preview', 'export', 'validate']); p.add_argument('args', nargs='*'); p.add_argument('-o', '--out', default='characters'); p.add_argument('--add', nargs='+', default=[]); p.add_argument('--remove', nargs='+', default=[]); p.add_argument('--clips', nargs='+'); p.add_argument('--package'); p.add_argument('--env'); p.add_argument('--name'); p.add_argument('--gesture'); p.add_argument('--formats', nargs='+', default=['glb', 'gltf', 'fbx', 'blend']); p.add_argument('--no-preview', action='store_true'); a = p.parse_args()
    try: run(a)
    except C.ConfigError as e: sys.exit('Configuration problem: ' + str(e))
def run(a):
    from animations.library import available, choose, PACKS
    if a.cmd == 'options':
        k = a.args[0] if a.args else 'human'
        if k == 'human':
            from human.hair import HAIR, BEARDS; from human.clothes import TOPS, BOTTOMS, SHOES, ACCESSORIES; from human.body import BODIES, FACE
            o = dict(role=list(C.ROLES), body_type=list(BODIES), skin_tone=list(C.SKINS), face_shape=list(FACE), eye_color=list(C.EYES), hair_style=list(HAIR), hair_color=list(C.HAIRS), beard=list(BEARDS), top=list(TOPS), bottom=list(BOTTOMS), shoes=list(SHOES), accessories=list(ACCESSORIES), pattern=['plain', 'stripes', 'checks', 'floral', 'dots', 'chest_band'], clothing_colors=list(C.COLORS), personality=list(C.POSTURE)); cfg = C.human({})
        else:
            sp = a.args[1] if len(a.args) > 1 else None
            if not sp: print(json.dumps(dict(species=C.species_list()), indent=1)); return
            cfg = C.animal(dict(species=sp)); raw = C.species_file(cfg['species']); o = dict(species=cfg['species'], breeds=list(raw.get('breeds', {})), age=['baby', 'young', 'adult', 'old'], colors=cfg['colors'], shape=cfg['build']['shape'], personality=list(C.MOOD))
        A = available(cfg); g = {}
        for n, c in A.items(): g.setdefault(c['group'], []).append(n)
        from rendering.stage import env_list
        print(json.dumps(dict(o, environments=env_list(), packages={k: min(v, len(A)) for k, v in PACKS.items()}, animations=g), indent=1)); return
    if a.cmd == 'summary': cfg = C.resolve(load_json(a.args[0])); n, bad = choose(cfg); print(json.dumps(dict({k: v for k, v in cfg.items() if k not in ('build', 'posture', 'mood')}, animations=n, unknown_animations=bad), indent=1)); return
    if a.cmd == 'build': print(build(load_json(a.args[0]), a.out, not a.no_preview, [f for f in a.formats if f != 'glb'])); return
    if a.cmd == 'film': from rendering.film import film; print(film(a.args[0], a.out if a.out.endswith('.mp4') else 'film.mp4')); return
    d = a.args[0].rstrip('/'); cfg = json.load(open(os.path.join(d, 'config.json')))
    speech = [n for n in cfg['animations'].get('clips', []) if n.startswith('Say')]
    if a.cmd == 'speak': from animations.shared.lipsync import add_speech; a.add = [add_speech(cfg, d, a.args[1], a.name, a.gesture)]; speech = [n for n in speech if n != a.add[0]] + a.add; a.add = []; a.cmd = 'animate'
    if a.cmd == 'animate':
        cfg['animations']['clips'] = [n for n in cfg['animations'].get('clips', []) if not n.startswith('Say')]; rig = json.load(open(os.path.join(d, 'rig.json'))); cur = cfg['animations'].get('clips', []); q = dict(clips=a.clips) if a.clips else dict(package=a.package) if a.package else dict(clips=cur) if cur else dict(package='static'); q.update(add=a.add, remove=a.remove); names, bad = choose(dict(cfg, animations=q)); names += [n for n in speech if n not in a.remove]; bad = [b for b in bad if not str(b).startswith('Say')]; [print('note: no such animation for this character:', b) for b in bad]; g = os.path.join(d, cfg['id'] + '.glb'); save(cfg, {k: rig[k] for k in ('character_id', 'scale', 'height', 'measures', 'props')}, ch_from_glb(g), d, names); print(f'{cfg["id"]} now has {len(names)} animations: ' + ', '.join(names))
        if not a.no_preview: from preview.make import make; make(d)
    elif a.cmd == 'restyle':
        ch = load_json(a.args[1]); raw = {k: v for k, v in cfg.items() if k not in ('age_group', 'posture', 'mood', 'notes', 'build', 'family')}
        if cfg['kind'] == 'animal' and {'breed', 'species'} & set(ch): raw['colors'] = {}
        if 'role' in ch: raw.pop('outfit', None); raw['colors'] = {k: v for k, v in raw['colors'].items() if k in ('skin', 'hair', 'eyes', 'lips')}
        if isinstance(ch.get('hair'), dict) and 'color' in ch['hair']: raw['colors'].pop('hair', None)
        for k, m in (('skin_tone', 'skin'), ('eye_color', 'eyes')):
            if k in ch: raw['colors'].pop(m, None)
        print(build(C.merge(raw, ch), os.path.dirname(d) or '.', not a.no_preview))
    elif a.cmd == 'preview': from preview.make import make; make(d, env=a.env)
    elif a.cmd == 'export': from export.convert import convert; convert(d, a.formats)
    elif a.cmd == 'validate': sys.path.insert(0, os.path.join(ROOT, 'tests')); from validate import validate; sys.exit(0 if validate(d) else 1)
if __name__ == '__main__': main()
