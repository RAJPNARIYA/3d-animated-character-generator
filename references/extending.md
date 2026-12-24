# Extending

The installed skill may be read-only. Keep additions in your own folder and point to it:

```bash
export CHARACTER_SPECIES=/path/my_species   # *.json, one per animal
export CHARACTER_CLIPS=/path/my_clips       # *clips.py, new gestures
```
Working examples are in `examples/extending/` (a goat, a clap for humans, a happy spin for dogs). Set the variables again whenever you re-bake or re-dress a character that uses them.

## How the code is organised

| Folder | Holds |
|---|---|
| `scripts/character.py` | all commands |
| `scripts/core/` | sculpting tools (`geo.py`), face and expressions (`face.py`), configuration and defaults (`config.py`), joining parts (`assemble.py`) |
| `scripts/human/`, `scripts/animal/` | bodies and their skeletons, built together so weights always fit the shape. Animals: `quadruped.py`, `bird.py`, `coat.py`, `species/*.json` |
| `animations/shared/` | clip registry, easing, inverse kinematics, baking, lip-sync |
| `animations/human/`, `animations/animal/` | a `solver.py` (pose to bones) and `clips.py` per family |
| `scripts/materials/atlas.py` | paints the texture |
| `scripts/rendering/` | pictures and films. `scripts/preview/` the interactive page. `scripts/export/` GLB, GLTF, FBX, Blender |
| `assets/environments/` | scenes used by both preview and films |

There is no separate rigging folder, and no stock textures or materials: each body module defines its own bones next to the shape, and all textures are painted per character. Shape comes from formulas, so the only outside tool is Blender's Python module for clean topology and FBX.

## New species

Copy the closest file and change what differs. `extends` inherits everything except breeds. `clip_sets` picks the animation families: horse, dog, cat, tiger, elephant, or shared sets hoofed, pawed, canine, bigcat. `exclude` drops clips that don't suit. Four-legged animals and birds only: snakes, fish, monkeys and insects need a new body module.

## New breed

Add an entry under `breeds` with the `colors`, `pattern` and `shape` values that differ.

## New gesture

A clip is a function `(character, seconds) -> pose`, registered with `@clip(name, family, length, loop=, group=, speed=, prop=)`. Poses are described in words at the top of each `solver.py`. Rules that keep it clean: a looping clip returns the same pose at 0 and at its end; feet are placed by position so they stay planted; blend in and out with `K`, `win`, `ss`; `speed` is the ground speed of travelling clips. Then `animate DIR --add Name`, and look at the pictures.

## New clothes, hair, accessories, human types

- Role: one entry in `ROLES` in `core/config.py` (outfit and colours).
- Garment: an entry in `TOPS`, `BOTTOMS` or `SHOES` in `human/clothes.py` (sleeve, hem, collar, looseness), painted by `garment_paint`.
- Hair or beard: a branch in `hair_fn` or `beard_fn` in `human/hair.py`, made of tapering locks.
- Accessory: a `piece(...)` in `human/build.py`, attached to a bone.
- Body or face type: `BODIES` and `FACE` in `human/body.py`.

## New environment

A JSON file in `assets/environments/` listing sky, ground, light and objects from `_prefabs.json`.

After any change run `python3 tests/run_all.py`.
