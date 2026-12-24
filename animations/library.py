"""Loads every clip module and answers: which animations suit this character?"""
import glob, importlib, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
for q in (ROOT, os.path.join(ROOT, 'scripts')):
    if q not in sys.path: sys.path.insert(0, q)
from animations.shared.engine import REG
_done = False
def load():
    global _done
    if not _done:
        _done = True
        for f in sorted(glob.glob(os.path.join(ROOT, 'animations', '**', '*clips.py'), recursive=True)): importlib.import_module(os.path.relpath(f, ROOT)[:-3].replace(os.sep, '.'))
        extra = os.environ.get('CHARACTER_CLIPS')                          # optional folder with the user's own *clips.py files
        if extra:
            sys.path.insert(0, extra); [importlib.import_module(os.path.basename(f)[:-3]) for f in glob.glob(os.path.join(extra, '*clips.py'))]
    return REG
def families(cfg):
    if cfg['kind'] == 'human': return ['human']
    P = cfg['build']; return list(dict.fromkeys([cfg['species']] + P.get('clip_sets', []) + [P['family']]))
def available(cfg):
    """clip name -> clip, species-specific clips first; clips that need a missing body part are left out"""
    load(); out = {}; no = set(cfg.get('build', {}).get('exclude', []))
    for f in families(cfg):
        for n, c in REG.get(f, {}).items():
            if n not in no: out.setdefault(n, c)
    return out
PACKS = dict(static=0, basic=5, standard=10, advanced=20, professional=30, complete=10 ** 6)
PACK_ALIAS = dict(all='complete', everything='complete', full='complete', pro='professional', none='static', custom='static')
def pack_size(p):
    if isinstance(p, int) or str(p).isdigit(): return int(p)
    k = PACK_ALIAS.get(str(p).lower().split()[0], str(p).lower().split()[0])
    if k not in PACKS: raise SystemExit(f'Unknown animation package "{p}". Choose: ' + ', '.join(PACKS) + ', or a number.')
    return PACKS[k]
ORDER = dict(human=['Idle', 'Walk', 'Talk', 'Wave', 'SitDown', 'Run', 'Happy', 'Sad', 'Angry', 'Point', 'SitIdle', 'StandUp', 'Nod', 'ShakeHead', 'TalkWithHands', 'Think', 'Surprised', 'Laugh', 'Jump', 'LookAround', 'Listen', 'Explain', 'CrossArms', 'Greet', 'Scared', 'Confused', 'PickUp', 'Dance', 'PhoneCall', 'TurnAround'])
def choose(cfg):
    """the clips asked for by the configuration: a package name, a number, or an explicit list (plus 'add' / 'remove')"""
    A = available(cfg); q = cfg.get('animations') or {}; q = dict(clips=q) if isinstance(q, list) else dict(package=q) if isinstance(q, (str, int)) else dict(q); bad = []
    def find(n):
        k = str(n).lower().replace(' ', '').replace('_', '').replace('-', ''); m = {a.lower(): a for a in A}; al = dict(idlestanding='idle', naturalbreathing='breathing', eyeblinking='blink', lookingleftandright='lookaround', lookingaround='lookaround', nodding='nod', shakinghead='shakehead', handwaving='wave', waving='wave', walking='walk', running='run', sprinting='sprint', jumping='jump', sitting='sitdown', standingup='standup', turningaround='turnaround', bending='bend', pickingupobjects='pickup', climbing='climb', falling='fall', dancing='dance', naturaltalking='talk', talking='talk', pointing='point', listening='listen', explaining='explain', thinking='think', crossingarms='crossarms', greeting='greet', arguing='argue', talkingonaphone='phonecall', crying='cry', laughing='laugh', sleeping='sleep', eating='eat', drinkingwater='drink', drinking='drink', lyingdown='liedown', tailmovement='tail', earmovement='ears', headmovement='lookaround')
        k = al.get(k, k); k = k if k in m else next((x for x in m if k and (x.startswith(k[:5]) and len(k) > 4)), None)
        if k is None: bad.append(n)
        return m.get(k)
    if q.get('clips'): names = [find(n) for n in q['clips']]
    else:
        p = q.get('package', 'basic'); n = pack_size(p); own = [x for x, c in A.items() if c.get('fam') == cfg.get('species')]; pr = ORDER['human'] if cfg['kind'] == 'human' else [x for x in ('Idle', 'Walk', 'Run') if x in A] + cfg['build'].get('signature', []) + ['Trot', 'Tail', 'LookAround', 'Eat', 'Sit', 'Sleep', 'LieDown', 'Drink', 'Jump', 'Ears']; names = list(dict.fromkeys([x for x in pr if x in A] + list(A)))[:n]
    names += [find(n) for n in q.get('add', [])]; rm = {find(n) for n in q.get('remove', [])}; return [n for n in dict.fromkeys(names) if n and n not in rm], bad
