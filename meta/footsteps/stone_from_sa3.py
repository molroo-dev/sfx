"""stone_1-4.mp3 (v4): rubber-soled sneakers on smooth pavement, cut from Stable Audio 3 Small-SFX takes.

Generate the takes (H:/tools/stable-audio-3, w8a8 DiT, same-s decoder, 8 steps, cfg 1.0, 10 s, seeds in SEEDS):
  sa3-quiet.bat --prompt PROMPT --dit sm-sfx --decoder same-s --seconds 10 --steps 8 --seed <seed> --out <dir>/steps_<seed>.wav
then: python stone_from_sa3.py <dir>   (updates stone_* in manifest.json; levels as make.py)
Model licence: Stability AI Community License.
"""
import json, os, subprocess, sys, numpy as np
from scipy.io import wavfile
from make import SR, TARGET_RMS, PEAK, measure, hp, lp

PROMPT = "Footsteps of rubber-soled sneakers walking at a relaxed pace on smooth asphalt pavement, soft short rubber thud with a light scuff, distinct single steps, dry close recording, no heels, no gravel, no music, no voices"
SEEDS = [20261208, 20261209, 20261210, 20261211]  # v3 (leather shoes): 20261205-07, its own prompt in git history
HERE = os.path.dirname(os.path.abspath(__file__))
PRE, LEN = 0.004, 0.34  # s kept before the heel and after it (heel, sole, decay)

def steps(path, seed):
    sr, x = wavfile.read(path)
    assert sr == SR
    x = x.astype(np.float64).mean(axis=1) / 32768 if x.ndim > 1 else x / 32768
    e = np.convolve(np.abs(hp(x, 300)), np.ones(64) / 64, "same")
    floor = np.median(e)
    onsets, i = [], int(0.3 * SR)
    while i < len(x) - int(1.0 * SR):  # skip the take's first 0.3 s and last second, where it frays
        if e[i] > 12 * floor:
            onsets.append(i); i += int(0.3 * SR)
        else: i += 1
    out = []
    for k, o in enumerate(onsets):
        nxt = onsets[k + 1] if k + 1 < len(onsets) else len(x)
        if nxt - o < (LEN + 0.05) * SR: continue  # another step too close: it would bleed in
        a = o - int(PRE * SR)
        seg = x[a:a + int(LEN * SR)].copy()
        tail = int(0.08 * SR); seg[-tail:] *= np.linspace(1, 0, tail) ** 2
        seg[: int(PRE * SR)] *= np.linspace(0, 1, int(PRE * SR))
        late = seg[int(0.2 * SR): int(0.26 * SR)]
        if 20 * np.log10(np.sqrt(np.mean(late ** 2)) / np.abs(seg).max()) > -45: continue  # hiss or a scuff still going at 0.2 s
        clean = e[o: o + int(LEN * SR)].max() / (np.median(e[o + int(LEN * SR): nxt]) + 1e-9) if nxt - o > (LEN + 0.1) * SR else 0
        out.append((clean, seed, round(o / SR, 3), seg))
    return out

if __name__ == "__main__":
    takes = sys.argv[1]
    cands = [s for seed in SEEDS for s in steps(os.path.join(takes, f"steps_{seed}.wav"), seed)]
    cands.sort(key=lambda c: -c[0])
    # the cleanest four, at most two from one take
    picked, per = [], {}
    for c in cands:
        if per.get(c[1], 0) < 2: picked.append(c); per[c[1]] = per.get(c[1], 0) + 1
        if len(picked) == 4: break
    manifest = json.load(open(os.path.join(HERE, "manifest.json")))
    files = []
    for v, (clean, seed, at, seg) in enumerate(picked, 1):
        rms, peak = measure(seg); seg = seg * 10 ** ((TARGET_RMS - rms) / 20)
        rms, peak = measure(seg)
        if peak > PEAK: seg *= 10 ** ((PEAK - peak) / 20); rms, peak = measure(seg)
        name = f"stone_{v}"; wav = os.path.join(HERE, name + ".wav")
        wavfile.write(wav, SR, (seg * 32767).astype(np.int16))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1", "-b:a", "96k", os.path.join(HERE, name + ".mp3")], check=True)
        os.remove(wav)
        files.append({"file": name + ".mp3", "source": f"sa3 sm-sfx seed {seed} at {at}s", "seconds": round(len(seg) / SR, 3), "rms": round(rms, 1), "peak": round(peak, 1)})
    manifest["materials"]["stone"] = files
    json.dump(manifest, open(os.path.join(HERE, "manifest.json"), "w"), indent=2)
    print(json.dumps(files, indent=1))
