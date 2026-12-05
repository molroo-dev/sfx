# meta footsteps

Cue `footstep`: the local player's feet in world.molroo.com (H:/sites/meta `src/app/footsteps.ts`, called from `Players.tsx`).

- Trigger: distance walked, one step per stride (walk ~0.75 m, run ~1.1 m of travel); not while jumping, seated/riding, flying, swimming or diving.
- Position: the listener's own feet, played flat (no panning); volume and pitch jittered per step in the app.
- Materials: `stone` (brick, setts, paving, indoor hard floors), `grass`, `snow`, `sand`, `wood` (decks, jetties, boards). The scene picks one, or one per spot (`Place.ground`).
- Variants: 4 per material, `<material>_<1-4>.mp3`, listed in `manifest.json` with seed, length and level.

Made by `python make.py` (numpy, scipy, ffmpeg) for grass, snow, sand and wood: synthesised, no recordings, no third-party samples. Each step is a heel strike plus a softer toe ~50 ms later, layered from a low thump, filtered noise bursts, filtered crackle grains and (wood) damped plank modes.

Stone (v3, 2026-12-05) is leather dress shoes on paving, cut by `stone_from_sa3.py` from three 10 s Stable Audio 3 Small-SFX takes (local w8a8 TFLite, same-s decoder, 8 steps, cfg 1.0, seeds 20261205-07; prompt in the script; Stability AI Community License). It keeps the cleanest isolated step, at most two from a take: 4 ms before the heel to 0.34 s, with an 80 ms fade-out. Each manifest entry names its take and time. Replaces v1 (synthesised grit click) and v2 (synthesised ringing tap, which sounded artificial).
v1 -> v2 -> v3 on stone_1: spectral centroid 796 -> 5380 -> 1146 Hz. 500 Hz-2 kHz share -17 -> -20 -> -0.6 dB. v2's tonal ringing lines are gone, and a second sole contact comes 60-100 ms after the heel.

Levels: foley target -25 dBFS RMS (66 Hz high-passed, active part only), sample peak <= -4 dBFS; measured values in `manifest.json` (all -25.0 RMS, stone peaks -12.9 to -17.1, others -7.5 to -14.1). 44.1 kHz mono, 96 kbps mp3, 0.25-0.44 s.

Checked: decoded length/channels, levels, spectrogram per material (distinct shapes: stone/wood double click, grass rustle, snow crackle, sand muffled hiss). Not yet judged by a human listener in a quiet room; the stone takes keep a little of the model's room tone under the 80 ms fade.
