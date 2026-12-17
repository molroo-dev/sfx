"""Footstep one-shots for meta (world.molroo.com), synthesised from noise and damped modes.

python make.py  ->  <material>_<n>.mp3 + manifest.json beside this file (needs numpy, scipy, ffmpeg).
Stone is not made here: stone_from_sa3.py cuts it from Stable Audio 3 takes.
Each material: a heel strike and a softer toe/roll ~50 ms later, layered from the parts below.
Levels: foley target -25 dBFS RMS (66 Hz high-passed, active part only), sample peak <= -4 dBFS.
"""
import json, os, subprocess, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
VARIANTS = 4
TARGET_RMS, PEAK = -25.0, -4.0
SNOW_THUD, SAND_THUD = 2.6, 2.0  # weight of the untuned press against the crunch / hiss
WOOD_THUD, WOOD_DECAYS = 1.0, [0.03, 0.022, 0.012]  # v1 rang: 85 Hz sine thump, plank modes 0.06 / 0.035 / 0.018 s

def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lp(x, f, order=2):
    return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x)
def hp(x, f, order=2):
    return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)
def env(n, attack, decay):  # seconds; exponential decay after a short linear attack
    t = np.arange(n) / SR
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-np.maximum(0, t - attack) / decay)
def grains(n, rate, span, rng, lo, hi):  # crackle: sparse impulses inside `span` s, filtered
    x = np.zeros(n)
    k = int(rate * span)
    at = np.sort(rng.beta(1.3, 2.5, k) * span * SR).astype(int)
    x[at[at < n]] = rng.uniform(-1, 1, (at < n).sum())
    return bp(x, lo, hi)
def modes(n, freqs, decays, rng):
    t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * rng.uniform(0.95, 1.05) * t + rng.uniform(0, 6.3)) * np.exp(-t / d) for f, d in zip(freqs, decays))

def place(out, x, at, gain):
    i = int(at * SR)
    out[i:i + len(x)] += gain * x[: len(out) - i]

def step(material, rng):
    n = int(0.45 * SR)
    out = np.zeros(n)
    noise = lambda: rng.standard_normal(n)
    toe = rng.uniform(0.045, 0.065)
    if material == "wood":  # v2: hollow knock off planks, untuned press, plank modes damped sooner
        thud = hp(lp(noise(), 500, 4), 80) * env(n, 0.002, 0.015)
        for at, g in ((0.0, 1.0), (toe, rng.uniform(0.4, 0.55))):
            hit = bp(noise(), 800, 4000) * env(n, 0.001, 0.008) + 0.5 * modes(n, [170, 410, 880], WOOD_DECAYS, rng) + WOOD_THUD * thud
            place(out, hit, at, g)
    elif material == "grass":  # v2: untuned soft press + blade swish, no sine boom
        thud = hp(lp(noise(), 450, 4), 80) * env(n, 0.003, 0.022)  # noise thud: weight without a pitch to ring
        for at, g in ((0.0, 1.0), (toe, rng.uniform(0.45, 0.6))):
            place(out, thud, at, 2.2 * g)
            swish = bp(noise(), 1000, 6500) * env(n, 0.012, 0.04) * (0.6 + 0.4 * np.abs(lp(noise(), 60)) * 4)
            place(out, swish, at + rng.uniform(0, 0.008), 0.5 * g)
            place(out, grains(n, 350, 0.1, rng, 2500, 10000), at + 0.005, 0.6 * g)
    elif material == "snow":  # v2: untuned press + packed crunch at heel and toe, no sine boom
        thud = hp(lp(noise(), 400, 4), 80) * env(n, 0.003, 0.018)
        for at, g in ((0.0, 1.0), (toe, rng.uniform(0.45, 0.6))):
            place(out, thud, at, SNOW_THUD * g)
            place(out, grains(n, 2500, 0.12, rng, 900, 7000) * env(n, 0.012, 0.07), at, 1.6 * g)
            place(out, bp(noise(), 1200, 3500) * env(n, 0.01, 0.04), at + 0.005, 0.15 * g)
    elif material == "sand":  # v2: untuned muffled shove + fine grain hiss at heel and toe
        thud = hp(lp(noise(), 350, 4), 70) * env(n, 0.004, 0.028)
        for at, g in ((0.0, 1.0), (toe, rng.uniform(0.45, 0.6))):
            place(out, thud, at, SAND_THUD * g)
            place(out, bp(noise(), 300, 1400) * env(n, 0.015, 0.06), at, 0.5 * g)
            place(out, grains(n, 1500, 0.1, rng, 4000, 12000) * env(n, 0.01, 0.07), at + 0.01, 0.6 * g)
    fade = int(0.03 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    # trim the silent tail
    a = np.abs(out); last = np.nonzero(a > a.max() * 0.002)[0][-1]
    return out[: last + int(0.01 * SR)]

def measure(x):
    y = hp(x, 66, 4)
    frame = int(0.01 * SR)
    rms = np.sqrt(np.array([np.mean(y[i:i + frame] ** 2) for i in range(0, len(y) - frame, frame)]))
    active = rms[rms > rms.max() * 0.1]  # -20 dB under the loudest 10 ms
    return 20 * np.log10(np.sqrt(np.mean(active ** 2))), 20 * np.log10(np.abs(x).max())

if __name__ == "__main__":
    manifest = json.load(open(os.path.join(HERE, "manifest.json")))  # stone is cut from recordings by stone_from_sa3.py
    for m_i, material in enumerate(["stone", "grass", "snow", "sand", "wood"]):
        if material == "stone": continue  # seeds keep their old numbers
        files = []
        for v in range(VARIANTS):
            seed = 1000 * (m_i + 1) + v
            x = step(material, np.random.default_rng(seed))
            rms, peak = measure(x)
            x *= 10 ** ((TARGET_RMS - rms) / 20)
            rms, peak = measure(x)
            if peak > PEAK:
                x *= 10 ** ((PEAK - peak) / 20)
                rms, peak = measure(x)
            name = f"{material}_{v + 1}"
            wav = os.path.join(HERE, name + ".wav")
            wavfile.write(wav, SR, (x * 32767).astype(np.int16))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ac", "1", "-b:a", "96k", os.path.join(HERE, name + ".mp3")], check=True)
            os.remove(wav)
            files.append({"file": name + ".mp3", "seed": seed, "seconds": round(len(x) / SR, 3), "rms": round(rms, 1), "peak": round(peak, 1)})
        manifest["materials"][material] = files
    json.dump(manifest, open(os.path.join(HERE, "manifest.json"), "w"), indent=2)
    print(json.dumps(manifest["materials"], indent=1))
