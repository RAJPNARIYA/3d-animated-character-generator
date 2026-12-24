"""Story films from a storyboard file: reuse any generated characters, in any environment, with camera moves, subtitles and sound.
See references/storyboard.md for the format."""
import json, math, os, subprocess
import numpy as np
from export.glb import Reader, blend
from core.geo import nrm
ease = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x)))
def load(path):
    if os.path.isdir(path): c = json.load(open(os.path.join(path, 'config.json'))); return os.path.join(path, c['id'] + '.glb'), c, json.load(open(os.path.join(path, 'rig.json')))
    raise SystemExit(f'character folder not found: {path}')
class Actor:
    def __init__(s, a, base):
        g, s.cfg, s.rig = load(a['character'] if os.path.isabs(a['character']) else os.path.join(base, a['character'])); s.r = Reader(g); s.key = s.cfg['id']; s.meta = s.rig['clips']; s.seg = []; x, y = a.get('at', [0, 0]); h = a.get('facing', 0.); t = 0.; s.h = s.rig['height']
        for q in a.get('do', [dict(clip='Idle')]):                          # each action: {"clip":..., "for": seconds} or {"clip":"Walk","to":[x,y]}
            n = q['clip']
            if n not in s.r.clips: raise SystemExit(f'{s.cfg["name"]} has no clip "{n}". Add it with: character.py animate <folder> --add {n}')
            D = s.meta[n]['duration']; t0 = q.get('at', t)
            if 'to' in q:
                dx, dy = q['to'][0] - x, q['to'][1] - y; L = math.hypot(dx, dy); v = s.meta[n]['speed'] * q.get('rate', 1.)
                if v <= 0: raise SystemExit(f'"{n}" is not a travelling clip; use Walk, Run, Trot, Fly ...')
                d = L / v; hd = math.degrees(math.atan2(dx, -dy)); s.seg.append(dict(t=t0, d=d, clip=n, p0=(x, y), p1=tuple(q['to']), h=hd, rate=q.get('rate', 1.))); x, y = q['to']; h = hd
            else: d = q.get('for', D); h = q.get('facing', h); s.seg.append(dict(t=t0, d=d, clip=n, p0=(x, y), p1=(x, y), h=h, rate=q.get('rate', 1.)))
            t = t0 + d
        s.end = t
    def state(s, t):
        i = max([0] + [k for k, q in enumerate(s.seg) if q['t'] <= t]); q = s.seg[i]; u = t - q['t']; m = s.meta[q['clip']]; k = min(1, max(0, u / max(q['d'], 1e-6))); p = [a + (b - a) * k for a, b in zip(q['p0'], q['p1'])]; pose = s.r.sample(q['clip'], u * q['rate'], m['loop']); h = q['h']
        if i:
            o = s.seg[i - 1]; f = ease(u / .28)
            if f < 1: pose = blend(s.r.sample(o['clip'], (t - o['t']) * o['rate'], s.meta[o['clip']]['loop']), pose, f)
            g = ease(u / .45); dh = (h - o['h'] + 180) % 360 - 180; h = o['h'] + dh * g
        return pose, p, h, q['clip']
    def posed(s, t):
        pose, p, h, clip = s.state(t); a = math.radians(h); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); M = np.eye(4); M[:3, :3] = R; M[:2, 3] = p; return [(V @ R.T + M[:3, 3], I, uv, w) for V, I, uv, w in s.r.pose(*pose)], pose, clip, M
def cam(c, A, t, k):
    """camera: explicit {"eye","target"} (optionally "eye_to","target_to") or a framing {"shot":"wide|full|medium|close","on":0,"angle":25}"""
    if 'eye' in c: f = lambda a: np.array(c[a], float) + (np.array(c.get(a + '_to', c[a]), float) - np.array(c[a], float)) * ease(k); return f('eye'), f('target'), c.get('fov', 28)
    on = c.get('on'); L = A if on is None else [A[on]]; st = [a.state(t) for a in L]; xy = np.mean([s[1] for s in st], 0); spread = max([np.hypot(*(np.array(s[1]) - xy)) for s in st] + [0]); h = max(a.h for a in L); sh = c.get('shot', 'full'); d, z = dict(wide=(6.2, .52), full=(4.3, .52), medium=(2.5, .72), close=(1.45, .84))[sh]; a = math.radians(c.get('angle', 15) + c.get('orbit', 0) * (k - .5)); d = d * h * (1 - .08 * c.get('push', 1) * ease(k)) + spread * 2.6; g = np.array([xy[0], xy[1], h * z]); return g + np.array([-math.sin(a) * d, -math.cos(a) * d, h * c.get('up', .12) * 1.2]), g, c.get('fov', 26)
def film(story, out='film.mp4', log=print):
    import cv2; from rendering.stage import Stage; from preview.make import prop_rows
    base = os.path.dirname(os.path.abspath(story)); S = json.load(open(story)); w, h = S.get('size', [1920, 1080]); fps = S.get('fps', 30); cache = {}; tmp = out[:-4] + '.silent.mp4'; ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE); T0 = 0.; au = []
    for si, sh in enumerate(S['shots']):
        A = [Actor(a, base) for a in sh['actors']]; D = sh.get('duration') or max(a.end for a in A); env = sh.get('environment', S.get('environment', 'grassland')); st = cache.get(env) or Stage(w, h, env); cache[env] = st; n = int(round(D * fps))
        for q in sh.get('audio', []): au.append((os.path.join(base, q['file']), T0 + q.get('at', 0), q.get('volume', 1.)))
        for i in range(n):
            t = i / fps; act, props = [], []
            for a in A: g, pose, clip, M = a.posed(t); act.append((a.key, a.r.png, g)); props += prop_rows(a.cfg, a.rig, a.r, clip, pose, M)
            e, g, fv = cam(sh.get('camera', {}), A, t, t / D); im = st.render(act, e, g, fv, t + T0, props)
            for s in sh.get('subtitles', []):
                if s['at'] <= t < s['at'] + s['for']: im = caption(im, s['text'], h)
            if i < fps * .3 and si == 0: im = (im * ease(i / (fps * .3))).astype(np.uint8)
            if si == len(S['shots']) - 1 and i > n - fps * .4: im = (im * ease((n - i) / (fps * .4))).astype(np.uint8)
            ff.stdin.write(im.tobytes())
        T0 += n / fps; log(f'shot {si + 1}/{len(S["shots"])}: {n / fps:.1f} s')
    ff.stdin.close(); assert ff.wait() == 0
    if S.get('music'): au.append((os.path.join(base, S['music']), 0, S.get('music_volume', .35)))
    if au: cmd = ['ffmpeg', '-y', '-v', 'error', '-i', tmp]; [cmd.extend(['-i', f]) for f, _, _ in au]; fl = ''.join(f'[{i + 1}:a]adelay={int(t * 1000)}:all=1,volume={v}[a{i}];' for i, (_, t, v) in enumerate(au)) + ''.join(f'[a{i}]' for i in range(len(au))) + f'amix=inputs={len(au)}:normalize=0,alimiter=limit=.95,apad[o]'; subprocess.run(cmd + ['-filter_complex', fl, '-map', '0:v', '-map', '[o]', '-t', f'{T0:.3f}', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True); os.remove(tmp)
    else: os.replace(tmp, out)
    return out
def caption(im, text, h):
    from PIL import Image, ImageDraw, ImageFont
    k = h / 1080; f = None
    for p in ('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(p) and (text.isascii() or 'Noto' in p): f = ImageFont.truetype(p, int(46 * k)); break
    f = f or ImageFont.load_default(int(46 * k)); I = Image.fromarray(im[..., ::-1]); d = ImageDraw.Draw(I, 'RGBA'); W = d.textlength(text, font=f); x, y = I.width / 2, h - 110 * k; d.rounded_rectangle((x - W / 2 - 40 * k, y - 44 * k, x + W / 2 + 40 * k, y + 44 * k), 42 * k, fill=(24, 32, 52, 205)); d.text((x, y), text, font=f, fill=(255, 255, 255, 255), anchor='mm'); return np.array(I)[..., ::-1].copy()
