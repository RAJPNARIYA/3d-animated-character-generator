"""Character configuration: options, sensible defaults, validation, stable IDs."""
import copy, difflib, glob, hashlib, json, os, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SKINS = dict(porcelain='#F6D3BD', fair='#F0C4A4', light='#E6B48C', wheatish='#D99B6C', tan='#C68756', brown='#A66A40', dark='#7C4A2C', deep='#57331F')
HAIRS = dict(black='#2A2230', dark_brown='#3A2418', brown='#6A4329', auburn='#8A3F24', blonde='#D9AE63', red='#B5502A', grey='#9A9CA3', white='#E6E6EA', blue='#3F6FC4', pink='#E07AA8')
EYES = dict(brown='#6B3F22', dark_brown='#432616', hazel='#8A6A32', amber='#B9772A', green='#4C8B4F', blue='#3F82C4', grey='#7D8A99')
COLORS = dict(red='#D9443F', coral='#F26B4E', orange='#F08A32', mustard='#F7B12F', yellow='#F5CE4B', green='#4FA35A', teal='#2F9E8F', blue='#4C74B0', navy='#2F4170', sky='#7DB9E8', purple='#7C5AA8', pink='#EE8FB0', maroon='#8C2F3C', brown='#7A5236', beige='#E2CFA9', cream='#F3E9D2', khaki='#B7A172', white='#F7F7F5', grey='#8D95A3', charcoal='#3C414D', black='#25272F')
POSTURE = dict(friendly={}, confident=dict(sp=-3, hp=-2), shy=dict(sp=5, hp=7, shr=.3), aggressive=dict(sp=6, hp=-3, shr=.25), nervous=dict(sp=5, hp=3, shr=.35), mysterious=dict(sp=1, hp=5), cheerful=dict(sp=-2, hp=-3), serious=dict(), calm=dict(sp=0, shr=-.1))
MOOD = dict(friendly=dict(smile=.25), confident=dict(smile=.2, browUp=.1), shy=dict(browSad=.4, sadLids=.25), aggressive=dict(browDown=.8, angryLids=.6), nervous=dict(browSad=.7), mysterious=dict(squint=.45, browUpL=.35), cheerful=dict(smile=.45, browUp=.3), serious=dict(browDown=.2), calm=dict(squint=.1), playful=dict(browUp=.4), scared=dict(browSad=.8, sadLids=.4), wild=dict(browDown=.6, angryLids=.4))
ROLES = dict(college_student=dict(outfit=dict(top='hoodie', bottom='jeans', shoes='sneakers', accessories=['backpack', 'id_card'], accent_color='coral'), colors=dict(top='mustard', bottom='blue', shoes='coral')), school_student=dict(outfit=dict(top='uniform', bottom='shorts', shoes='formal', accessories=['backpack', 'tie']), colors=dict(top='white', bottom='navy', shoes='black')),
    teacher=dict(outfit=dict(top='sweater', bottom='trousers', shoes='formal', accessories=['glasses']), colors=dict(top='teal', bottom='khaki', shoes='brown')), businessman=dict(outfit=dict(top='blazer', bottom='trousers', shoes='formal', accessories=['tie', 'watch'], inner_color='white', accent_color='red'), colors=dict(top='navy', bottom='navy', shoes='black')),
    police_officer=dict(outfit=dict(top='uniform', bottom='trousers', shoes='formal', accessories=['police_cap', 'belt'], hat_color='#8A6B42'), colors=dict(top='#B99A66', bottom='#A98A58', shoes='brown')), doctor=dict(outfit=dict(top='coat', bottom='trousers', shoes='formal', accessories=['stethoscope', 'id_card'], inner_color='sky', accent_color='teal'), colors=dict(top='white', bottom='charcoal', shoes='black')),
    villain=dict(outfit=dict(top='coat', bottom='trousers', shoes='boots', accessories=['belt'], inner_color='maroon'), colors=dict(top='black', bottom='charcoal', shoes='black')), farmer=dict(outfit=dict(top='shirt', bottom='jeans', shoes='boots', accessories=['cap'], pattern='checks', pattern_color='cream', hat_color='khaki'), colors=dict(top='red', bottom='navy', shoes='brown')),
    traditional=dict(outfit=dict(top='kurta', bottom='leggings', shoes='flats', accessories=[], pattern='plain', pattern_color='mustard'), colors=dict(top='teal', bottom='cream', shoes='brown')), casual=dict(outfit=dict(top='tshirt', bottom='jeans', shoes='sneakers', accessories=[]), colors=dict(top='sky', bottom='navy', shoes='white')), athlete=dict(outfit=dict(top='tshirt', bottom='shorts', shoes='sneakers', accessories=[], pattern='chest_band', pattern_color='white'), colors=dict(top='red', bottom='navy', shoes='white')))
HEIGHT = dict(child=(122, 120), teenager=(165, 158), young_adult=(176, 163), adult=(175, 162), elderly=(170, 157))
H_DEFAULT = dict(kind='human', name='Character', gender='male', age='young adult', role='casual', height_cm=None, body_type='average', skin_tone='wheatish', face=dict(shape='oval', nose='medium', ears='medium', eye_size='medium', brows='medium', mouth='medium'), eye_color='brown', hair=dict(style=None, color=None), beard='none', colors={}, outfit={}, personality='friendly', visual_style='cartoon', reference_images=[], environment='campus', detail=1.0, texture_size=1024, animations=dict(package='basic'))
A_DEFAULT = dict(kind='animal', name='Animal', species='dog', breed=None, gender='unspecified', age='adult', size=1.0, proportions={}, colors={}, pattern=None, features=[], personality='friendly', visual_style='cartoon', reference_images=[], environment='grassland', detail=1.0, texture_size=1024, animations=dict(package='basic'))

class ConfigError(ValueError): pass
def pick(v, opts, what):
    k = str(v).strip().lower().replace(' ', '_').replace('-', '_')
    if k in opts: return k
    m = difflib.get_close_matches(k, list(opts), 1, .72) or [o for o in opts if k and (k in o or o in k)]
    if m: return m[0]
    raise ConfigError(f'{what}: "{v}" is not available. Choose one of: {", ".join(opts)}')
def color(v, table, what):
    if re.fullmatch(r'#?[0-9a-fA-F]{6}', str(v)): return '#' + str(v).lstrip('#').upper()
    t = {**COLORS, **table}; return t[pick(v, t, what)]
def merge(a, b):
    o = copy.deepcopy(a)
    for k, v in (b or {}).items():
        if v is None: continue
        o[k] = merge(o[k], v) if isinstance(v, dict) and isinstance(o.get(k), dict) else copy.deepcopy(v)
    return o
def age_group(a):
    s = str(a).lower()
    m = re.search(r'\d+', s)
    if m: n = int(m.group()); return 'child' if n < 13 else 'teenager' if n < 19 else 'young_adult' if n < 30 else 'adult' if n < 60 else 'elderly'
    if s in ('baby', 'kid', 'toddler'): return 'child'
    if s in ('old', 'senior', 'aged'): return 'elderly'
    return pick(a, HEIGHT, 'age')

def human(raw):
    """raw (partial) request -> complete, buildable configuration"""
    from human.hair import HAIR, BEARDS; from human.clothes import TOPS, BOTTOMS, SHOES, ACCESSORIES; from human.body import BODIES, FACE
    c = merge(H_DEFAULT, {k: v for k, v in raw.items() if k not in ('outfit', 'colors')}); alias = {'student': 'college_student', 'business': 'businessman', 'businesswoman': 'businessman', 'police': 'police_officer', 'cop': 'police_officer', 'nurse': 'doctor'}; r = str(c['role']).lower().replace(' ', '_')
    try: rk = pick(alias.get(r, r), ROLES, 'role')
    except ConfigError: rk = 'casual'; c.setdefault('notes', []).append(f'role "{c["role"]}" has no ready outfit, so casual clothes were used; set outfit pieces to match it')
    R = ROLES[rk]; c['gender'] = pick(c['gender'], ('male', 'female'), 'gender'); c['age_group'] = age_group(c['age']); fem = c['gender'] == 'female'
    c['outfit'] = merge(merge(dict(pattern='plain', pattern_color='white', inner_color='white', accent_color='coral', bag_color='navy', accessories=[]), R['outfit']), raw.get('outfit')); o = c['outfit']; o['top'] = pick(o['top'], TOPS, 'top'); o['bottom'] = pick(o['bottom'], BOTTOMS, 'bottom'); o['shoes'] = pick(o['shoes'], SHOES, 'shoes'); o['accessories'] = [pick(a, ACCESSORIES, 'accessory') for a in o['accessories']]; o['pattern'] = pick(o['pattern'], ('plain', 'stripes', 'checks', 'floral', 'dots', 'chest_band'), 'pattern')
    for k in ('pattern_color', 'inner_color', 'accent_color', 'bag_color', 'hat_color'):
        if o.get(k): o[k] = color(o[k], {}, k)
    c['body_type'] = pick(c['body_type'], BODIES, 'body type'); f = c['face']
    for k, v in dict(shape=FACE, nose=('small', 'medium', 'large'), ears=('small', 'medium', 'large'), eye_size=('small', 'medium', 'large'), brows=('thin', 'medium', 'thick'), mouth=('small', 'medium', 'wide')).items(): f[k] = pick(f[k], v, 'face ' + k)
    if fem and 'brows' not in (raw.get('face') or {}): f['brows'] = 'thin'
    h = c['hair']; h['style'] = pick(h['style'] or ('long_straight' if fem else 'short_wavy'), HAIR, 'hair style'); c['beard'] = pick(c['beard'] or 'none', BEARDS, 'beard'); hc = h['color'] or ('grey' if c['age_group'] == 'elderly' else 'black'); c['personality'] = pick(c['personality'], POSTURE, 'personality')
    q = merge(R['colors'], raw.get('colors')); cc = dict(skin=color(q.get('skin') or c['skin_tone'], SKINS, 'skin tone'), hair=color(q.get('hair') or hc, HAIRS, 'hair colour'), eyes=color(q.get('eyes') or c['eye_color'], EYES, 'eye colour')); cc.update({k: color(q[k], {}, k + ' colour') for k in ('top', 'bottom', 'shoes')})
    if fem: cc['lips'] = color(q.get('lips') or '#C4586A', {}, 'lip colour')
    c['colors'] = cc; c['height_cm'] = float(c['height_cm'] or HEIGHT[c['age_group']][fem])
    if not 60 <= c['height_cm'] <= 260: raise ConfigError('height_cm must be between 60 and 260')
    c['posture'] = merge(POSTURE[c['personality']], dict(sp=POSTURE[c['personality']].get('sp', 0) + 9, hp=POSTURE[c['personality']].get('hp', 0) + 2) if c['age_group'] == 'elderly' else {}); c['mood'] = MOOD.get(c['personality'], {}); return finish(c)
def species_dirs(): return [x for x in (os.environ.get('CHARACTER_SPECIES'), os.path.join(ROOT, 'scripts', 'animal', 'species')) if x]      # the user's own folder first
def species_list(): return sorted({os.path.basename(f)[:-5] for d in species_dirs() for f in glob.glob(os.path.join(d, '*.json'))})
def species_file(n): return json.load(open(next(p for p in (os.path.join(d, n + '.json') for d in species_dirs()) if os.path.exists(p))))
def animal(raw):
    c = merge(A_DEFAULT, raw); sp = pick(c['species'], species_list() + ['german_shepherd', 'puppy', 'kitten', 'pony'], 'species')
    if sp == 'german_shepherd': sp, c['breed'] = 'dog', 'german_shepherd'
    if sp in ('puppy', 'kitten', 'pony'): c['age'] = 'baby' if sp != 'pony' else c['age']; sp = dict(puppy='dog', kitten='cat', pony='horse')[sp]
    P = species_file(sp)
    while 'extends' in P: b = species_file(P.pop('extends')); b.pop('breeds', None); P = merge(b, P)          # breeds belong to one species only
    c['species'] = sp; br = P.pop('breeds', {})
    if c['breed']:
        try: P = merge(P, br[pick(c['breed'], br, 'breed')]) if br else P; c['breed'] = pick(c['breed'], br, 'breed') if br else c['breed']
        except ConfigError as e: c.setdefault('notes', []).append(str(e) + '. The general look was used; adjust colours and proportions to match it')
    c['age'] = pick({'child': 'baby', 'kid': 'baby', 'puppy': 'baby', 'elderly': 'old', 'senior': 'old'}.get(str(c['age']).lower(), c['age']), ('baby', 'young', 'adult', 'old'), 'age'); 
    if P['shape'].get('mane') == 'lion' and (c['age'] == 'baby' or str(c['gender']).lower() in ('female', 'f', 'lioness')): P['shape']['mane'] = 'none'      # cubs and lionesses
    P = merge(P, dict(shape=c['proportions'], colors={k: v for k, v in c['colors'].items()})); P['colors'] = {k: color(v, {}, k + ' colour') for k, v in P['colors'].items()}
    if c['pattern']: P['pattern'] = pick(c['pattern'], ('solid', 'belly', 'saddle', 'tabby', 'tiger', 'patches', 'points', 'socks', 'spots', 'dapple', 'husky', 'mask'), 'pattern')
    for f in c['features']: P.setdefault('features', []).append(f)
    c['build'] = P; c['colors'] = P['colors']; c['personality'] = pick(c['personality'], MOOD, 'personality'); c['mood'] = MOOD[c['personality']]; c['posture'] = {}; c['family'] = P['family']; c['size'] = float(c['size'])
    if not .3 <= c['size'] <= 3: raise ConfigError('size is a multiplier between 0.3 and 3'); 
    return finish(c)
def finish(c):
    vs = str(c['visual_style']).lower()
    if 'cartoon' not in vs: c.setdefault('notes', []).append(f'visual style "{c["visual_style"]}" is not supported; characters are built in the stylised cartoon look')
    c['visual_style'] = 'cartoon'; keep = {k: v for k, v in c.items() if k not in ('id', 'animations', 'environment', 'notes', 'reference_images')}; c['id'] = c.get('id') or re.sub(r'[^a-z0-9]+', '-', c['name'].lower()).strip('-') + '-' + hashlib.sha1(json.dumps(keep, sort_keys=True).encode()).hexdigest()[:6]; return c
def resolve(raw):
    k = str(raw.get('kind') or ('animal' if 'species' in raw else 'human')).lower(); return animal(raw) if k == 'animal' else human(raw)
