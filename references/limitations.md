# Supported, limited, untested

**Works and was tested** (numbers in `tests/RESULTS.md`): human and animal generation, all listed clips, packages and custom selection, preview, re-dressing with the same ID, adding clips later, lip-sync from WAV, multi-character films, GLB, GLTF, FBX and .blend export, own species and gestures.

**Limits**
- Cartoon style only. No photorealistic skin, no strand hair, no fur simulation (fur is painted and sculpted).
- Clothes, hair, tails and ears move with bones. There is no cloth or hair physics, so long skirts and long hair can touch the body in extreme poses.
- Reference images are read by Claude and turned into settings. There is no automatic photo-to-3D reconstruction, so expect "clearly inspired by", not an exact copy.
- Lip-sync follows loudness and tone of the recording: mouth opening, width, rounding and closing. It is not phoneme-exact. Lines recorded with loud background music will confuse it.
- ElevenLabs is not called by this skill. Any voice tool's audio works once it is a WAV file.
- Clips play in place. A game engine must move the character, using the speeds in `rig.json`.
- Interaction between characters (a handshake, riding a horse, holding another character) is not included.
- Chairs, food, phones and other props appear in the preview and films, but are not inside the exported model.
- Four-legged animals and birds only. No snakes, fish, monkeys or insects.
- The preview page needs the internet the first time, to load three.js.
- Films render on the processor and are slow at full HD.

**Not tested**
- Importing into Unity, Unreal, Maya or Godot. Files were re-imported into Blender only. Check face shapes first if an engine reads the FBX differently, and prefer GLB.
- Windows and macOS. Python versions other than 3.13.
- Safari and Firefox, and real phones.
- Every combination of clothing, hair, body type and gesture. Look at `gestures.jpg` for each new character.
