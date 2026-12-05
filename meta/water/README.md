# meta water

Water sounds for the local player in world.molroo.com (H:/sites/meta `src/app/water-sfx.ts`).

- Cue `stroke`: swimming in mojito, coral and cebu (any world whose body passes `swimming` to `Gamer.tsx`). `crawl_<1-4>.mp3` as each crawling hand goes in (both arms, one every 0.91 s at swim.ts `CRAWL` 0.55), `tread_<1-4>.mp3` once per slow scull (every 1.11 s) while treading water. One plays as the swimmer first gets in. Played flat, volume and pitch jittered per stroke, never the same file twice running; only the player's own body (`BodyProps.own`).
- Cue `hull`: `hull_loop.mp3`, the sea along the Earth dinghy (`Earth.tsx`, while afloat). Looped by Web Audio between 0.2 and 8.2 s (one 8 s cycle, 0.2 s of it repeated either side so mp3 decoder delay can't open a gap). Gain 0.2 sitting still, up to 0.7, and pitch 0.9 to 1.15, with boat speed (the wake's own 0.2-4 m/s ramp). Fades out over 1.5 s on landing or leaving Earth.

Made by `python make_from_sa3.py <takes dir>` from Stable Audio 3 Small-SFX takes: local w8a8 TFLite, same-s decoder, 8 steps, cfg 1.0; prompts and seeds in the script and `manifest.json`. Stability AI Community License. Crawl and tread: each splash's onset (10 ms envelope over 300 Hz, peaks at least 1.2 s apart and 10 dB prominent), cut from up to 60 ms before the peak, 5 ms fade-in, last 0.3 s faded out; the four standing furthest above the water before them, at most two a take for crawl. Hull: the 8 s stretch whose two ends sit at the closest level, with the 0.5 s after it equal-power crossfaded under its start.

Levels (dBFS RMS, 66 Hz high-passed, active part; sample peak): crawl and tread -25 / <= -4 (foley), hull -28 / <= -5 (detail bed; the app rides its gain). Measured values in `manifest.json`. 44.1 kHz mono, 96 kbps mp3. Crawl 0.85 s, tread 1.0 s, hull 8.4 s.

Checked (2026-12-06): decoded length and channels, levels, spectrograms (crawl: a sharp broadband slap within the first 0.1 s then a falling wash; tread: soft swishes with a few small bubble blips; hull: washes every ~2 s). Hull seam: three cycles tiled show no break at the joins; no sample jump (0.004 vs 0.0024 median step); 2 s windows 3 s apart correlate -0.006 (no short repeat inside the cycle). The level rises about 10 dB across the join because a new wash starts there, which is the take's own ~2 s rhythm. Not yet judged by a human listener in a quiet room.
