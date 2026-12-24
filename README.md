# 3D Animated Character Generator

Cartoon-style 3D humans and animals with a skeleton, face, gestures, an interactive preview and export, driven by a small settings file.

## Install

**In Claude:** upload the `.skill` file where you manage your skills (it is a ZIP), if your plan or organisation allows it. Then ask, for example: *"Generate a 21-year-old male college student named Aarav with 10 gestures."*

**On your own computer:** unzip it, then
```bash
pip install -r requirements.txt        # needs a Python version that bpy supports (tested with 3.13)
```
Films also need `ffmpeg`.

## Use

```bash
python3 scripts/character.py options human
python3 scripts/character.py summary examples/horse.json
python3 scripts/character.py build examples/horse.json -o characters
python3 scripts/character.py animate characters/<id> --add Rear Graze
python3 scripts/character.py restyle characters/<id> examples/change_clothes.json
python3 scripts/character.py speak characters/<id> line.wav --name Hello
python3 scripts/character.py film story.json -o film.mp4
python3 scripts/character.py export characters/<id> --formats glb gltf fbx blend
python3 scripts/character.py validate characters/<id>
```

A character folder holds the model (`<id>.glb`), `config.json`, `rig.json`, the texture, `preview.html`, and pictures. Keep the first three to reuse the character later. Open `preview.html` in a browser to play every gesture.

## Requests it understands

- Generate a 21-year-old male college student named Aarav with 10 gestures
- Create an Indian female teacher character
- Generate a horse with walking, running, and galloping animations
- Generate a German Shepherd using my reference image
- Create a lion character with roaring and hunting animations
- Add five new gestures to my existing character
- Change the clothing of an existing human character
- Reuse an existing character in a new environment
- Export my character with all selected animations

## More

Settings: `references/options.md`. Gestures: `references/animations.md`. Films: `references/storyboard.md`. Adding species, breeds, clothes and gestures: `references/extending.md`. Limits: `references/limitations.md`. Test results: `tests/RESULTS.md`.

## Install as a Claude skill

**Claude Code:**

```bash
git clone https://github.com/RAJPNARIYA/3d-animated-character-generator.git ~/.claude/skills/3d-animated-character-generator
```

**Claude app:** download this repository as a ZIP, and upload it as a skill in your settings.

## License

MIT License, Copyright (c) 2026 RAJPNARIYA. See [`LICENSE`](LICENSE).
