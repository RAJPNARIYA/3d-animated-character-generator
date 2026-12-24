"""Lip-sync: measures mouth opening, width and rounding from any 16-bit or float WAV (ElevenLabs, Kokoro, your own voice) and bakes it as a clip.
The numbers come from the sound itself, so it works in every language."""
import json, os, re
import numpy as np
RATE = 60
def read_wav(p):
    import struct
    b = open(p, 'rb').read()
    if b[:4] != b'RIFF': raise SystemExit('Please give a .wav file (convert others with: ffmpeg -i voice.mp3 voice.wav)')
    i = 12; fmt = data = None
    while i + 8 <= len(b):
        k, n = b[i:i + 4], struct.unpack('<I', b[i + 4:i + 8])[0]
        if k == b'fmt ': fmt = struct.unpack('<HHIIHH', b[i + 8:i + 24])
        if k == b'data': data = b[i + 8:i + 8 + n]; break
        i += 8 + n + n % 2
    _, ch, sr, _, _, bits = fmt; data = data[:len(data) // (bits // 8 * ch) * (bits // 8 * ch)]
    x = np.frombuffer(data, '<i2').astype(float) / 32768 if bits == 16 else np.frombuffer(data, '<f4').astype(float) if fmt[0] == 3 or bits == 32 and fmt[0] == 65534 else np.frombuffer(data, '<i4').astype(float) / 2 ** 31 if bits == 32 else (np.frombuffer(data, 'u1').astype(float) - 128) / 128
    return x.reshape(-1, ch).mean(1), sr
def analyse(path):
    """-> duration, open, wide, round, closed curves (RATE per second)"""
    x, sr = read_wav(path); d = len(x) / sr; n = int(d * RATE) + 1; w = int(sr * .028); win = np.hanning(2 * w); f = np.fft.rfftfreq(2 * w, 1 / sr); F = np.zeros((n, 4)); P = np.pad(x, (w, 2 * w))
    for j in range(n): c = int(j * sr / RATE); S = np.abs(np.fft.rfft(P[c:c + 2 * w] * win)) ** 2; F[j] = S[(f > 200) & (f < 1000)].sum(), S[(f >= 1000) & (f < 1700)].sum(), S[(f >= 1700) & (f < 3300)].sum(), S[f >= 4000].sum()
    v = np.sqrt(F[:, :3].sum(1)); ref = np.percentile(v[v > v.max() * .05], 90) if v.max() > 0 else 1; e = np.clip(v / ref, 0, 1.15) ** .75; T = F.sum(1) + 1e-12; hiss = np.clip(F[:, 3] / T * 1.8, 0, 1); front = np.clip((F[:, 2] / (F[:, :3].sum(1) + 1e-12) - .06) / .22, 0, 1); rnd = np.clip((F[:, 0] / (F[:, :3].sum(1) + 1e-12) - .90) / .08, 0, 1) * (1 - front)
    k = np.hanning(7)[1:-1]; sm = lambda a, m=1: np.convolve(a, np.hanning(2 * m + 3)[1:-1] / np.hanning(2 * m + 3)[1:-1].sum(), 'same'); e = sm(e * (1 - .7 * hiss), 2); on = sm((v > ref * .06).astype(float), 5)
    return d, dict(open=e * (1 - .55 * rnd), wide=.55 * front * np.minimum(1, e * 1.5) + .35 * hiss * on, round=sm(rnd, 3) * e, closed=np.clip(.65 - e * 2.2, 0, .65) * on, teeth=.5 * sm(hiss, 1) * on)
def add_speech(cfg, d, wav, name=None, gesture=None):
    """store the mouth track in the character's folder -> clip name"""
    n = 'Say' + re.sub(r'\W+', '', (name or os.path.splitext(os.path.basename(wav))[0]).title()); dur, t = analyse(wav); os.makedirs(os.path.join(d, 'speech'), exist_ok=True); json.dump(dict(duration=dur, rate=RATE, gesture=gesture, source=os.path.basename(wav), track={k: [round(float(q), 3) for q in v] for k, v in t.items()}), open(os.path.join(d, 'speech', n + '.json'), 'w')); return n
def speech_clips(cfg, d):
    from animations.library import available; from animations.shared.engine import blink, ss
    p = os.path.join(d or '', 'speech'); out = {}
    if not d or not os.path.isdir(p): return out
    A = available(cfg)
    for f in sorted(os.listdir(p)):
        s = json.load(open(os.path.join(p, f))); D = s['duration'] + .5; g = s.get('gesture') or ('Talk' if cfg['kind'] == 'human' else 'Idle'); base = A[g if g in A else ('Talk' if 'Talk' in A else 'Idle')]; T = {k: np.array(v) for k, v in s['track'].items()}
        def fn(c, t, base=base, T=T, D=D):
            q = dict(base['f'](c, t % base['dur'])); x = max(0, t - .1) * RATE; m = {k: float(np.interp(x, np.arange(len(v)), v, right=0)) for k, v in T.items()}; e = {k: v for k, v in (q.get('expr') or c.mood).items() if k not in ('open', 'wide', 'round', 'closed', 'teeth')}
            for k in ('smile', 'frown'):
                if k in e: e[k] *= .5
            e.update(m); e['blink'] = blink(t, *np.arange(1.1, D, 2.7)); q['expr'] = e
            if cfg['kind'] != 'human': q['jw'] = 24 * m['open'] + 10 * m['round'] + 4 * m['wide']
            return q
        out[f[:-5]] = dict(name=f[:-5], f=fn, dur=round(D, 3), loop=False, group='Speech', speed=0., prop=base['prop'], hold=False, ground=base['ground'])
    return out
