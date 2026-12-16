# Jabbed Up 3D render kit

Everything needed to render Jabbed Up videos: two Mixamo mannequins in three.js, rendered headless in Chrome, with captions and sound drawn on top by the 2D engine. 1080 x 1920, 30 fps.

The three example videos are the reference for the look and the code shape:

| Script | Scene | Video |
| --- | --- | --- |
| `j1_liver3d.py` | `scenes/liver3d.js` | The liver shot: body rip, real hit detection, physics fold, x-ray liver |
| `j2_jab3d.py` | `scenes/jab3d.js` | The jab: jabs and a 1-2 blended on one rig, head snap and Head Hit reaction |
| `j3_ring3d.py` | `scenes/ring3d.js` | The squared circle: a ring that morphs, a crowd, posts and ropes |

## Setup (fresh workspace)

1. Fonts: run the font part of the setup in the Behind the Hitbox playbook's "Render kit" tab (https://claude.ai/artifact/LWjyHx6QVC1BznYSrmEjhX). Fonts must end up in `/home/claude/fonts`.
2. Kit and engine (the paths are fixed in the scripts, so use them exactly):

```bash
pip install skia-python playwright --break-system-packages
mkdir -p /home/claude/three/check /home/claude/vids
K=/home/claude/behindthehitbox-media/jabbedup/render3d
cp -r $K/kit.js $K/rig.js $K/bodyhook.js $K/fold.js $K/hitphys.js $K/scene.html $K/r3d.py $K/j*_*.py $K/scenes $K/assets /home/claude/three/
cp $K/engine.py $K/bx_parts.py /home/claude/vids/
cd /home/claude/three && npm init -y >/dev/null && npm install three@0.170.0
ls /usr/bin/google-chrome   # r3d.py launches this Chrome; if it is missing, install google-chrome-stable
```

`engine.py` here is the Behind the Hitbox engine plus the brand system (`BTH_BRAND=boxing` gives the plum palette, `BTH_HANDLE=@jabbedup`). With no BTH_BRAND it draws Behind the Hitbox exactly as before, so it is safe for both pages.

## Making a video

Each video is two files: a scene in `scenes/name.js` and a script `jN_name.py`.

- The scene's `init(THREE, K, ctx, q)` builds the world and returns `renderAt(t)`, which poses everything for time t and returns info for the overlay (screen positions of things to label, hit times). Screen positions come from projecting 3D points with the camera, see `scr()` in the examples.
- The script's `overlay(c, t, info)` draws captions, labels and effects with the engine helpers only (`caption`, `pill`, `text_at`, `burst` from bx_parts), and `EVENTS` holds the sounds.
- Check frames first: `cd /home/claude/three && python3 -I jN_name.py frames 0,5,10,15,20,25` writes `check/vN_*.png`. Look at them, fix anything clipped, overlapping or hard to read.
- Full render: `python3 -I jN_name.py /path/out.mp4`. About 8 to 10 minutes for 27 seconds on 2 cores, so run it in the background and poll the log.
- Always `python3 -I` (a file named like a stdlib module in the folder breaks playwright otherwise).

## Building blocks

- `assets/anims/`: Mixamo clips on the same mannequin. `47942b26-Boxing.fbx` jab (lead hand, impact at 0.40 s), `b5d47f35-Boxing_4.fbx` cross (impact 0.70 s), `27648683-Boxing_3.fbx` lead hook (with `bodyhook.js` it becomes the body rip), `46ae37eb-Boxing_5.fbx` lead uppercut, `d947920c-Idle.fbx` guard, `0f8f295c-Head_Hit.fbx` big head reaction, `60c847e0-Short_Step_Forward.fbx`, `3d7be538-Short_Right_Side_Step.fbx`. The mannequin stands orthodox: left hand is the lead. Idle, Head Hit and the steps share one stance; the punch clips need the stance lock shown in `jab3d.js`.
- `rig.js`: `clipPlayer` and `poseMixer` (blend clips), `rig(obj)` with flip proof two bone IK for legs and arms, `rotWorld`, `setWorldPos`.
- `bodyhook.js`: turns the hook into the body rip (feet planted with `step: 0`).
- `fold.js`: the body shot fold reaction, driven by the hit physics.
- `hitphys.js`: hit detection against the real skinned body mesh (`makeSkinSampler`, `gloveContact`, `sphereContact`).

## Rules that keep it from glitching

- Never use three's `AnimationMixer` with procedural layers on top: it skips rewriting unchanged values, so layers stack and a frame pops. Use `clipPlayer` or `poseMixer`.
- Physics and hit detection step forward from 0 at 120 Hz; render frames in time order (the scripts do).
- The query parameter `h` is the canvas height. Do not reuse it for anything else.
- Scan for jumps after changes: sample bone positions every frame and look for one frame spikes, as in the liver scene work.

## TikTok cut (61 to 65 seconds)

Every video also gets a TikTok cut that runs just over a minute. Examples: `j1_liver3d_long.py`, `j2_jab3d_long.py`, `j3_ring3d_long.py`.

- The scene takes `long=1` (pass it in the script's `EXTRA`). Up to 23.5 s the cut is the same as the short video; the short video's question card and closing hook move to the end.
- Slow motion replay: map output time `t` to scene time with `tauOf` (for example 23.5 to 31.5 plays scene time 19.0 to 21.0 at x0.25, then the scene runs 8 s behind the clock). The scene returns `tau` in its info so overlays can time bursts and tags in scene time. Physics resets itself when time goes back, so render frames in order.
- Camera keys for the long part are keyed by output time (`CKL`). Put the camera side on to the fighters (check which way they face after any turns), and move it in two seconds or more between beats.
- New action in the long part goes in the same `jabs`, `crosses` (or `HITS`) lists, in scene time. A double jab's second shot goes in `jabs2`: it starts late in the wind up so the arm goes back out from half way instead of snapping back to guard.
- In `long=1` the jab scene holds the right glove at the chin while the jab is out (`holdHome`), and lets go for crosses.
- Four or five new beats, each with a sourced fact checked against two sources, then the question card (about 4 to 7 s), then the hook for the last 0.7 s.
- Check frames at the join (23.3 and 23.7), at every hit and at every new tag before the full render. A 63 s 3D render takes about 40 minutes on two cores.

## Look

- Our fighter: plum `#4C3A5C` body, gold joints, red gloves. Opponent: grey `#7A8296`, teal gloves. Floor `#3A2B4B`.
- Captions at `cy=500`; the action between y 700 and 1700. The hook is readable on frame 0 and the last 0.7 s returns to the opening so it loops.
- No real fighters' faces, likenesses or logos: the mannequins stand in for everyone, and names go in text only.
- 25 to 30 seconds (the TikTok cut 61 to 65). Copy: no em dashes, en dashes or hyphens, Australian spelling, honest and light.
