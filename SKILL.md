---
name: 3d-animated-character-generator
description: Generates cartoon-style 3D characters, both HUMANS and ANIMALS (horse, dog, cat, lion, tiger, elephant, wolf, bird, cow, bear, fox, zebra, leopard), with a skeleton, facial expressions, lip-sync and ready-made gestures, an interactive 3D preview, and GLB/GLTF/FBX/Blender export, then reuses them across story videos. Use it whenever the user wants to create, configure, re-dress, animate, preview, export or reuse a 3D cartoon character or animal, add gestures or spoken lines to one, use an animal reference image for a character, or make a consistent cast or short film, even if they only say "make me a character", "generate a German Shepherd" or "add five gestures to Aarav".
---

# 3D Animated Character Generator

Real geometry, rig, texture and animation are produced by the scripts here. You choose the configuration with the user and run commands. Do not write new modelling code for an ordinary request, and do not touch the scripts to make one character: everything about a character lives in its JSON.

The look is a polished 3D cartoon (big head, large glossy eyes, soft shapes). It does not make photorealistic people or fur. If the user asks for that, say so before starting.

## Setup (once per session)

```bash
pip install --break-system-packages bpy moderngl opencv-python-headless numpy pillow   # Python 3.13 for current bpy
python3 scripts/character.py options human      # should print a list of choices
```
`ffmpeg` is needed only for films. Run commands from this folder, and write characters to the user's working folder with `-o`, never into the skill.

## Guided workflow

A build takes under a minute, but the user has to live with the result across many videos. So settle the configuration first, and **do not build until the user has confirmed the summary**. Skip questions the request already answers: "Generate a 21-year-old male college student named Aarav with 10 gestures" needs only the summary and a yes.

1. **Ask first:** "Which type of character would you like to generate?" 1. Human  2. Animal. Skip it if the request makes it obvious.
2. **Collect the details**, only for that type. Use the question tool if there is one (at most 4 questions with 4 options each, so split into rounds), and always allow a free answer. Offer defaults, and let "you decide" be an answer.
   - Human, round 1: name; gender and age; role; personality. Round 2: body type and height; skin tone, face shape, eye colour; hairstyle, hair colour, beard; clothes, colours, accessories.
   - Animal, round 1: name; species; breed; age and gender. Round 2: size and proportions; colours and markings; personality; environment.
   - `options human` and `options animal horse` print every valid choice. `references/options.md` explains them.
3. **Reference images.** Ask whether they have any (front, side, back, face are most useful). See "Reference images" below.
4. **Ask for the animation package**: Static (0), Basic (5), Standard (10), Advanced (20), Professional (30), Complete (all), or Custom.
5. **Show the animations that suit this character** from `options`, grouped, and let the user add or remove by name. Never offer a clip that `options` does not list for that species.
6. **Write `request.json`** (start from `templates/`), run `summary request.json`, and show the user a short readable summary: identity, look, outfit, environment, the exact animation list, and any `notes` or `unknown_animations`. If the package is bigger than what exists, say the real number.
7. **Ask for confirmation.** Wait for a clear yes.
8. **Build:** `python3 scripts/character.py build request.json -o characters`
9. **Look at the result yourself** before showing it: open `turnaround.jpg`, `portrait.jpg` and `gestures.jpg`. Fix anything wrong by changing the JSON and building again.
10. **Validate:** `python3 scripts/character.py validate characters/<id>`. A FAIL is worth fixing or telling the user about, never hiding.
11. **Deliver** `preview.html` (interactive) with the pictures, using the file-sending tool. Mention that they can play every gesture, change expression, light and background, and turn on the skeleton.
12. **Ask for changes** and apply them with `restyle` or `animate`.
13. **Export** what they need: `export characters/<id> --formats glb gltf fbx blend`, and send the files. Tell them to keep `config.json`, `rig.json` and the `.glb`, because those three are what a later session needs to reuse the character.

If nobody is there to answer (a scheduled run), use defaults, say which, and continue.

## Commands

| User says | Run |
|---|---|
| Create an Indian female teacher character / Generate a horse with walking, running and galloping | workflow above, then `build` |
| Add five new gestures to my existing character | suggest five that are not in its list, then `animate DIR --add Dance Laugh ...` |
| Remove / replace gestures, change package | `animate DIR --remove X`, `--clips A B C`, `--package advanced` |
| Change the clothing, hair, colours | write only the changes, e.g. `{"outfit":{"top":"kurta"},"colors":{"top":"#2F9E8F"}}`, then `restyle DIR change.json`. The ID and animations stay the same |
| Reuse the character in a new environment | `preview DIR --env farm`, or `"environment"` in a storyboard |
| Make him say this line | `speak DIR line.wav --name Hello --gesture TalkWithHands` adds a lip-synced `SayHello` clip |
| Make a story with these characters | write a storyboard, `film story.json -o film.mp4` (`references/storyboard.md`) |
| Export with all selected animations | `export DIR --formats glb gltf fbx blend` |
| Animals: give the lion a hunting animation | `animate DIR --add Hunt Stalk Pounce` |

If the user brings a character from an earlier session, ask for its folder (or the three files above) and put them in `characters/<id>/`.

## Reference images

There is no automatic photo-to-3D step: you are the one who looks. Open each image and note what makes this animal recognisable: head to body ratio, leg length, neck angle, muzzle length, ear type and size, tail, coat pattern, and the actual colours (sample them). Then express that in the JSON through `breed`, `colors`, `pattern` and `proportions` (`references/options.md` lists the numbers and what they do). After building, compare the turnaround with the reference side by side, adjust once or twice, and tell the user what could not be matched. List the files in `reference_images` so they are stored with the character.

If they have none, offer to search the web for a few, show what you picked, and get agreement before using them as a guide. If they don't want that, the species and breed presets already hold sensible anatomy. For a real person's photo, use it only for general traits (hair, clothes, colouring). The result is a cartoon, not a likeness.

## Quality habits

- A species that is not on the list: use the nearest one with `proportions`, or add a species file (15 lines, `references/extending.md`). Tell the user which you did.
- Humans and animals have separate skeletons and libraries. `options` and `build` filter clips by species, so a human gesture can never land on an animal.
- For films, keep each character folder unchanged between episodes. The same `.glb` is what makes it look the same.
- Voices: the mouth follows any WAV, in any language. If a voice tool is available, generate the line there, convert to WAV, then `speak`.

## Files to read when needed

- `references/options.md`: every setting for humans and animals, with proportions
- `references/animations.md`: all clips by family, what they show, packages
- `references/storyboard.md`: film format
- `references/extending.md`: new species, breeds, clothes, hairstyles, gestures, environments; how the code is organised
- `references/limitations.md`: what is and isn't supported, tested versus untested
- `tests/RESULTS.md`: measured results on the sample characters
