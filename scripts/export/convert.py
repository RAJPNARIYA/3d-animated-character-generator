"""Extra formats made from the master .glb with Blender's own importer, which also proves the file is valid."""
import json, os
def convert(d, formats, log=print):
    cfg = json.load(open(os.path.join(d, 'config.json'))); g = os.path.join(d, cfg['id'] + '.glb'); out = {}
    if 'gltf' in formats: to_gltf(g, g[:-4] + '.gltf'); out['gltf'] = g[:-4] + '.gltf'
    if {'fbx', 'blend'} & set(formats):
        import bpy
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(g)); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
        for b in arm.pose.bones: b.custom_shape = None
        for o in [o for o in bpy.data.objects if o.type == 'MESH' and 'cosphere' in o.name]: bpy.data.objects.remove(o, do_unlink=True)
        if 'blend' in formats: bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(g[:-4] + '.blend')); out['blend'] = g[:-4] + '.blend'
        if 'fbx' in formats: bpy.ops.export_scene.fbx(filepath=os.path.abspath(g[:-4] + '.fbx'), add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_simplify_factor=.5, path_mode='COPY', embed_textures=True, object_types={'ARMATURE', 'MESH'}); out['fbx'] = g[:-4] + '.fbx'
    for k, v in out.items(): log(f'{k}: {v} ({os.path.getsize(v) / 1e6:.1f} MB)')
    return out
def to_gltf(src, dst):
    import base64, struct
    b = open(src, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); j['buffers'][0]['uri'] = 'data:application/octet-stream;base64,' + base64.b64encode(b[28 + n:]).decode(); json.dump(j, open(dst, 'w'), separators=(',', ':'))
