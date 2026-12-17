# meta footsteps

Cue `footstep`: the local player's feet in world.molroo.com (H:/sites/meta `src/app/footsteps.ts`, called from `Players.tsx`).

- Trigger: distance walked, one step per stride (walk ~0.75 m, run ~1.1 m of travel); not while jumping, seated/riding, flying, swimming or diving.
- Position: the listener's own feet, played flat (no panning); volume and pitch jittered per step in the app.
- Materials: `stone` (brick, setts, paving, indoor hard floors), `grass`, `snow`, `sand`, `wood` (decks, jetties, boards). The scene picks one, or one per spot (`Place.ground`).
- Variants: 4 per material, `<material>_<1-4>.mp3`, listed in `manifest.json` with seed, length and level.

Made by `python make.py` (numpy, scipy, ffmpeg) for grass, snow, sand and wood: synthesised, no recordings, no third-party samples. Each step is a heel strike plus a softer toe ~50 ms later, layered from an untuned noise press, filtered noise bursts, filtered crackle grains and (wood) damped plank modes.

Stone (v4, 2026-12-05) is rubber-soled sneakers on smooth pavement, for the town's paved streets. `stone_from_sa3.py` cuts it from four 10 s Stable Audio 3 Small-SFX takes: local w8a8 TFLite, same-s decoder, 8 steps, cfg 1.0, seeds 20261208-11, prompt in the script, Stability AI Community License. It skips each take's first 0.3 s and last second, where takes fray. It drops any cut still sounding 0.2 s in (hiss, or the next step) and keeps the cleanest isolated steps, at most two from a take. Each file runs from 4 ms before the contact to 0.34 s, with an 80 ms fade-out. Each manifest entry names its take and time.
Grass (v2, 2026-12-17) drops the 75 Hz sine thump, which rang like a drum (93-94% of energy under 200 Hz, ringing ~120 ms). It is now an untuned low-passed noise press (80-450 Hz, 22 ms decay) with a blade swish and crackle at heel and toe. Under 200 Hz: 9-24%; spectral centroid 2.0-2.4 kHz (was 0.43-0.48 kHz). Source and QA: H:/handmade-assets/assets/audio/meta-footsteps/v001.
Snow and sand (v2, 2026-12-17) get the same fix: the 70 / 65 Hz sine thump becomes an untuned noise press, with crunch (snow) or muffled shove and grain hiss (sand) at heel and toe. Under 200 Hz: snow 77-80% -> 6-21%, sand 89-90% -> 17-37%; centroid snow 0.9-1.1 -> 1.8-2.8 kHz, sand 0.26-0.28 -> 0.87-1.02 kHz. Source and QA: H:/handmade-assets/assets/audio/meta-footsteps/v002.
Wood (v2, 2026-12-17): the 85 Hz sine thump becomes an untuned noise press and the plank modes die sooner (0.06/0.035/0.018 -> 0.03/0.022/0.012 s). Under 200 Hz 59-64% -> 40-42% (mostly the 170 Hz plank mode, kept for hollowness); ringing above -20 dB 96-150 -> 77-90 ms. Source and QA: H:/handmade-assets/assets/audio/meta-footsteps/v003.
Stone history: v1 synthesised grit click; v2 synthesised ringing tap (sounded artificial); v3 leather dress shoes from SA3 (seeds 20261205-07); v4 sneakers, asked for instead of a hard heel.
v3 -> v4: v3 was one hard heel click (6-12 ms above -20 dB, centroid ~1.1 kHz). v4 is a soft rubber thud with a light scuff (36-120 ms above -20 dB, centroid 2.4-4.5 kHz, energy shifted into 2-6 kHz scuff). Level 0.2 s in: v4 -47 to -61 dB under peak.

Levels: foley target -25 dBFS RMS (66 Hz high-passed, active part only), sample peak <= -4 dBFS; measured values in `manifest.json` (all -25.0 RMS, stone peaks -9.0 to -12.2, others -7.5 to -14.1). 44.1 kHz mono, 96 kbps mp3, 0.25-0.44 s.

Checked: decoded length/channels, levels, spectrogram per material (distinct shapes: stone/wood double click, grass rustle, snow crackle, sand muffled hiss). Not yet judged by a human listener in a quiet room; the stone takes keep a little of the model's room tone under the 80 ms fade.
