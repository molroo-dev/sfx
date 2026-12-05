"""Water cues for meta (world.molroo.com), cut from Stable Audio 3 Small-SFX takes.

Generate the takes (H:/tools/stable-audio-3, w8a8 DiT, same-s decoder, 8 steps, cfg 1.0; prompts, seconds and seeds in TAKES):
  sa3-quiet.bat --prompt PROMPT --dit sm-sfx --decoder same-s --seconds S --steps 8 --seed <seed> --out <dir>/<cue>_<seed>.wav
then: python make_from_sa3.py <dir>   (writes crawl_1-4, tread_1-4, hull_loop .mp3 and manifest.json here; needs numpy, scipy, ffmpeg)
Model licence: Stability AI Community License.
"""
import json, os, subprocess, sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, find_peaks

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
TAKES = {
    "crawl": (10, [20261220, 20261221, 20261222], "Swimmer doing front crawl freestyle strokes in a calm pool, hands slicing into the water with distinct separate splashes about one second apart, light kicking, close dry recording, no music, no voices, no crowd"),
    "tread": (10, [20261223, 20261224], "Person treading water in calm sea, gentle hand sculling and soft slow water swishes and small laps, quiet close recording, no music, no voices"),
    "hull": (20, [20261226], "Small wooden rowing boat gliding over calm sea, steady water rushing and lapping against the wooden hull, gentle continuous bow wash, close recording, no motor, no oars, no music, no voices, no wind"),
}  # hull seeds 20261225 and 20261227 were made too: sparser laps with silent gaps, not used
# One-shot lengths match the game's beat (swim.ts CRAWL: a hand in every 0.91 s; treading: a scull every 1.11 s), so cuts barely overlap.
CUT = {"crawl": 0.85, "tread": 1.0}
LEVEL = {"crawl": (-25.0, -4.0), "tread": (-25.0, -4.0), "hull": (-28.0, -5.0)}  # foley; the hull as a detail bed, the app rides its gain with speed
LOOP, PAD, XF = 8.0, 0.2, 0.5  # hull: one 8 s cycle, 0.2 s of it repeated either side (water-sfx.ts LOOP), 0.5 s crossfade at the seam

def hp(x, f): return sosfilt(butter(4, f, "highpass", fs=SR, output="sos"), x)
def read(path):
    sr, x = wavfile.read(path)
    assert sr == SR
    return x.astype(np.float64).mean(axis=1) / 32768 if x.ndim > 1 else x / 32768
def measure(x):  # dBFS RMS of the active part, 66 Hz high-passed, -20 dB under the loudest 10 ms; and sample peak
    y = hp(x, 66); fr = int(0.01 * SR)
    rms = np.sqrt(np.array([np.mean(y[i:i + fr] ** 2) for i in range(0, len(y) - fr, fr)]))
    active = rms[rms > rms.max() * 0.1]
    return round(20 * np.log10(np.sqrt(np.mean(active ** 2))), 1), round(20 * np.log10(np.abs(x).max()), 1)
def level(x, cue):
    target, peak = LEVEL[cue]
    x = x * 10 ** ((target - measure(x)[0]) / 20)
    if measure(x)[1] > peak: x = x * 10 ** ((peak - measure(x)[1]) / 20)
    return x
def write(name, x):
    wav = os.path.join(HERE, name + ".wav")
    wavfile.write(wav, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1", "-b:a", "96k", os.path.join(HERE, name + ".mp3")], check=True)
    os.remove(wav)

def splashes(x, seed, cue):
    """Each splash's onset, scored by how far it stands over the water before it."""
    e = np.convolve(np.abs(hp(x, 300)), np.ones(441) / 441, "same")  # 10 ms
    db = 20 * np.log10(e + 1e-9)
    peaks, _ = find_peaks(db, distance=int(1.2 * SR), prominence=10)
    n = int(CUT[cue] * SR)
    out = []
    for p in peaks:
        o = p - int(0.06 * SR) + np.argmax(db[p - int(0.06 * SR):p] > db[p] - 12) if p > 0.3 * SR else p
        if o < 0.3 * SR or o + n > len(x) - 0.5 * SR: continue  # takes fray at the start and the end
        before = np.median(db[o - int(0.25 * SR):o])
        a = o - int(0.005 * SR)
        seg = x[a:a + n].copy()
        seg[:int(0.005 * SR)] *= np.linspace(0, 1, int(0.005 * SR))
        tail = int(0.3 * SR); seg[-tail:] *= np.linspace(1, 0, tail) ** 2
        out.append((db[p] - before, seed, round(o / SR, 3), seg))
    return out

def hull_loop(x):
    """An 8 s stretch whose end runs into its start: the next 0.5 s after it is faded under its opening."""
    n, f = int(LOOP * SR), int(XF * SR)
    env = np.convolve(x ** 2, np.ones(4410) / 4410, "same")
    # where the seam joins the closest levels, away from the take's ragged ends
    starts = range(int(1.0 * SR), len(x) - n - f - int(1.0 * SR), int(0.05 * SR))
    s = min(starts, key=lambda s: abs(np.log(env[s] + 1e-12) - np.log(env[s + n] + 1e-12)))
    y = x[s:s + n].copy()
    w = np.sin(np.linspace(0, np.pi / 2, f)) ** 2
    y[:f] = x[s:s + f] * np.sqrt(w) + x[s + n:s + n + f] * np.sqrt(1 - w)  # equal power; at t=0 it is x[s+n], where the end left off
    p = int(PAD * SR)
    return np.concatenate([y[-p:], y, y[:p]]), round(s / SR, 2)

if __name__ == "__main__":
    takes = sys.argv[1]
    manifest = {"cues": {
        "stroke": "local swimmer (Gamer.tsx, water-sfx.ts stroke): crawl as each hand goes in, tread each slow scull; mojito, coral, cebu",
        "hull": "local player's Earth dinghy (Earth.tsx, water-sfx.ts setHull): loop, gain and pitch rise with boat speed",
    }, "levels": {k: {"rmsTarget": t, "peakMax": p} for k, (t, p) in LEVEL.items()}, "takes": {k: {"seconds": s, "seeds": seeds, "prompt": pr} for k, (s, seeds, pr) in TAKES.items()}, "files": {}}
    for cue in ("crawl", "tread"):
        cands = sorted((c for seed in TAKES[cue][1] for c in splashes(read(os.path.join(takes, f"{cue}_{seed}.wav")), seed, cue)), key=lambda c: -c[0])
        picked, per = [], {}
        for c in cands:  # the four that stand out most, at most two from a take when there are three takes
            if per.get(c[1], 0) < (2 if len(TAKES[cue][1]) > 2 else 3): picked.append(c); per[c[1]] = per.get(c[1], 0) + 1
            if len(picked) == 4: break
        assert len(picked) == 4, (cue, len(cands))
        for v, (score, seed, at, seg) in enumerate(picked, 1):
            seg = level(seg, cue); rms, peak = measure(seg)
            write(f"{cue}_{v}", seg)
            manifest["files"][f"{cue}_{v}.mp3"] = {"source": f"sa3 sm-sfx seed {seed} at {at}s", "standsOut": round(float(score), 1), "seconds": CUT[cue], "rms": rms, "peak": peak}
    x, start = hull_loop(read(os.path.join(takes, f"hull_{TAKES['hull'][1][0]}.wav")))
    x = level(x, "hull"); rms, peak = measure(x)
    write("hull_loop", x)
    manifest["files"]["hull_loop.mp3"] = {"source": f"sa3 sm-sfx seed {TAKES['hull'][1][0]} from {start}s", "seconds": LOOP + 2 * PAD, "loop": {"start": PAD, "end": PAD + LOOP}, "rms": rms, "peak": peak}
    json.dump(manifest, open(os.path.join(HERE, "manifest.json"), "w"), indent=2)
    print(json.dumps(manifest["files"], indent=1))
