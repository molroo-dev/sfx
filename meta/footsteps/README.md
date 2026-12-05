# meta footsteps

Cue `footstep`: the local player's feet in world.molroo.com (H:/sites/meta `src/app/footsteps.ts`, called from `Players.tsx`).

- Trigger: distance walked, one step per stride (walk ~0.75 m, run ~1.1 m of travel); not while jumping, seated/riding, flying, swimming or diving.
- Position: the listener's own feet, played flat (no panning); volume and pitch jittered per step in the app.
- Materials: `stone` (brick, setts, paving, indoor hard floors), `grass`, `snow`, `sand`, `wood` (decks, jetties, boards). The scene picks one, or one per spot (`Place.ground`).
- Variants: 4 per material, `<material>_<1-4>.mp3`, listed in `manifest.json` with seed, length and level.

Made by `python make.py` (numpy, scipy, ffmpeg): synthesised, no recordings, no third-party samples. Each step is a heel strike plus a softer toe ~50 ms later, layered from a low thump, filtered noise bursts, filtered crackle grains and (wood) damped plank modes. Stone (v2, 2026-12-05) is a 또각 heel tap: a 2.5 ms high-passed snap, ringing modes at about 2.3/3.4/5.1 kHz, a short 160 Hz body and no grit tail, about 0.1 s.

Levels: foley target -25 dBFS RMS (66 Hz high-passed, active part only), sample peak <= -4 dBFS; measured values in `manifest.json` (all -25.0 RMS, peaks -4.5 to -14.1). 44.1 kHz mono, 96 kbps mp3, 0.10-0.44 s.

Checked: decoded length/channels, levels, spectrogram per material (distinct shapes: stone/wood double click, grass rustle, snow crackle, sand muffled hiss). Not yet judged by a human listener in a quiet room.
