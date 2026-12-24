"""Builds the four reference characters from examples/ from scratch, then tests build, rig, clips, reuse, re-dressing, lip-sync and every export. Usage: python3 tests/run_all.py [output folder]"""
import json, math, os, struct, subprocess, sys, tempfile, wave
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); C = os.path.join(R, 'scripts', 'character.py'); OUT = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(); bad = []
def run(*a):
    p = subprocess.run([sys.executable, C, *a], capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
def ck(n, ok, info=''): print(('PASS  ' if ok else 'FAIL  ') + n + (f'  [{info}]' if info else ''), flush=True); bad.append(n) if not ok else None
def cfg(d): return json.load(open(os.path.join(d, 'config.json')))
D = {}
for e in ('male_college_student', 'female_character', 'horse', 'dog_german_shepherd'):
    c, o = run('build', os.path.join(R, 'examples', e + '.json'), '-o', OUT); d = o.strip().splitlines()[-1]; ck(f'{e}: build', c == 0 and os.path.isdir(d)); D[e] = d
    if c: print(o[-1500:]); continue
    c, o = run('validate', d); print('\n'.join('      ' + l for l in o.splitlines() if 'PASS' in l or 'FAIL' in l)); ck(f'{e}: validation', c == 0)
    c, o = run('export', d, '--formats', 'glb', 'gltf', 'fbx', 'blend'); ck(f'{e}: export', all(os.path.exists(os.path.join(d, cfg(d)['id'] + x)) for x in ('.glb', '.gltf', '.fbx', '.blend')))
    q = subprocess.run([sys.executable, '-c', f'''
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath={os.path.join(d, cfg(d)['id'] + '.fbx')!r})
a=[o for o in bpy.data.objects if o.type=="ARMATURE"]; m=[o for o in bpy.data.objects if o.type=="MESH"]; print("OK",len(a),len(m),len(a[0].data.bones),sum(1 for x in m if x.data.shape_keys))'''], capture_output=True, text=True).stdout; l = [x for x in q.splitlines() if x.startswith('OK')]; ck(f'{e}: FBX re-imports with skeleton and face shapes', bool(l) and l[0].split()[1] == '1' and l[0].split()[4] == '1', l[0] if l else 'failed')
f = D['female_character']; a = cfg(f)
c, o = run('animate', f, '--add', 'Dance', 'Namaste', '--remove', 'Sad', '--no-preview'); n = cfg(f)['animations']['clips']; ck('add and remove gestures', c == 0 and 'Dance' in n and 'Sad' not in n)
c, o = run('restyle', f, os.path.join(R, 'examples', 'change_clothes.json'), '--no-preview'); b = cfg(f); ck('change clothes: same ID, same face, same gestures', c == 0 and b['id'] == a['id'] and b['face'] == a['face'] and b['colors']['skin'] == a['colors']['skin'] and b['outfit']['top'] != a['outfit']['top'] and b['animations']['clips'] == n)
w = os.path.join(OUT, 'tone.wav'); h = wave.open(w, 'wb'); h.setnchannels(1); h.setsampwidth(2); h.setframerate(24000); h.writeframes(b''.join(struct.pack('<h', int(9000 * max(0, math.sin(i / 24000 * 12)) * math.sin(i / 24000 * 2 * math.pi * (300 + 900 * (i // 6000 % 2))))) for i in range(36000))); h.close()
c, o = run('speak', f, w, '--name', 'Test', '--no-preview'); ck('lip-sync clip from a WAV', c == 0 and 'SayTest' in cfg(f)['animations']['clips'])
c, o = run('preview', f, '--env', 'farm'); ck('new environment', c == 0 and os.path.exists(os.path.join(f, 'preview.html')))
c, o = run('animate', D['horse'], '--add', 'Wave', 'Bark', '--no-preview'); ck('human and dog clips are refused on a horse', 'Wave' not in cfg(D['horse'])['animations']['clips'] and 'no such animation' in o)
c, o = run('animate', D['dog_german_shepherd'], '--package', 'static', '--no-preview'); ck('static package leaves a still model', c == 0 and cfg(D['dog_german_shepherd'])['animations']['clips'] == [])
print('\n' + ('ALL PASSED' if not bad else f'{len(bad)} FAILED: ' + '; '.join(bad))); print('characters are in', OUT); sys.exit(1 if bad else 0)
