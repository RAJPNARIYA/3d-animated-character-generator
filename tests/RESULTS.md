# Test results

Machine: Linux, 2 CPU cores, no graphics card, Python 3.13, bpy 5.3.1. Date: 23 December 2026. Repeat with `python3 tests/run_all.py`.

What the measured checks accept:
- **Feet planted:** the speed of the skin points touching the ground is compared with the travel speed, limit 12%. The single landing frame of each step is left out, because the foot is still coming down between two frames.
- **Ground:** no point lower than 3.5% of the character's height below the floor.
- **Skin:** 99.9% of edges stay under 3.2 times their rest length in every frame.
- **Loops:** first and last frame agree to 0.001.
- **Not measured:** whether an arm brushes clothing or hair. That was checked by eye on contact sheets only.

## The four required characters

```
male college student (Aarav, 46 clips), woman (Meera, 10), horse (Bijli, 21), German Shepherd (Bruno, 28)
build, 12 validation checks each, export to GLB, GLTF, FBX and .blend, FBX re-import: all passed
add and remove gestures, change clothes with same ID, lip-sync from WAV, new environment,
wrong-species clips refused, static package: all passed
```

| Character | Triangles | Bones | Face shapes | Average foot slip | Worst clip |
|---|---|---|---|---|---|
| Aarav | 25,700 | 28 | 25 | 0.1% | 0% |
| Meera | 26,240 | 28 | 25 | 0.1% | 0% |
| Bijli (horse) | 15,356 | 30 | 13 | 0.4% | 2% Canter |
| Bruno (dog) | 11,832 | 30 | 17 | 0.7% | 1% Stalk |

## Also validated with every clip they have

Cat, lion, tiger, wolf, elephant, sparrow, cow, zebra, bear, fox, leopard; parrot (10 clips) and the example goat (5 clips). Highest foot slip: elephant, 6% while running.

## Preview page

`tests/preview_test.js` in Google Chrome: 32 of 32 checks passed on Meera and on Bruno with no console errors. It covers play, pause, resume, restart, loop, every clip, speed, all views, skeleton, wireframe, four light controls, nine environments, expressions, drag, zoom, turntable and fullscreen. The phone-width layout was looked at in a 390 px window, not on a real phone.

## Looked at in pictures only

- 14 further human setups: child, teen, elderly, doctor, police officer, businessman, villain, farmer, teacher, athlete, dress, skirt, caps, beards
- Every breed in `options.md`, plus baby and old variants of a few species, standing still
- A 6 second, two-character film with speech, subtitles and sound
