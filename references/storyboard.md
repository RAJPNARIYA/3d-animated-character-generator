# Storyboards

`python3 scripts/character.py film story.json -o film.mp4`. Paths are relative to the storyboard file. See `examples/storyboard.json`.

```json
{"size": [1920, 1080], "fps": 30, "environment": "campus", "music": "tune.wav", "music_volume": 0.3,
 "shots": [
  {"duration": 5, "environment": "street",
   "actors": [
    {"character": "characters/aarav-f135e6", "at": [-1.6, 0], "facing": 90,
     "do": [{"clip": "Walk", "to": [-0.5, 0]}, {"clip": "SayHello", "facing": 30}, {"clip": "Idle", "for": 2}]}],
   "camera": {"shot": "full", "angle": 15, "push": 1},
   "audio": [{"file": "hello.wav", "at": 1.8}],
   "subtitles": [{"at": 1.8, "for": 2, "text": "Hello!"}]}]}
```

- Units are metres. The camera looks from the front, `at` is [right, away from camera] and `facing` is in degrees: 0 towards the camera, 90 to the viewer's right, -90 to the left.
- An action with `to` moves the actor at the clip's own speed, so feet don't slide. `rate` changes speed. Actions follow each other unless `at` gives a start time. Neighbouring actions blend by themselves.
- A one-shot clip holds its last pose. For sitting, use SitDown, then SitIdle, then StandUp.
- `shot`: wide, full, medium, close. `on`: index of the actor to frame (all of them if left out). `angle`, `orbit` (degrees moved during the shot), `up`, `push`. Or give `eye`, `target`, `eye_to`, `target_to`, `fov` for full control.
- Spoken lines: run `speak` first, then use the `Say...` clip and put the same WAV in `audio`. Mouth movement starts 0.1 s into the clip, so set the audio `at` to the clip's start + 0.1.
- Speed: about 5 to 7 seconds of computing per second of film at 960x540 on two CPU cores without a graphics card, more at full HD. Try `"size": [640, 360]` first and look at stills.
