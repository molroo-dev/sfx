"""Footstep one-shots for meta (world.molroo.com), synthesised from noise and damped modes.

python make.py  ->  <material>_<n>.mp3 + manifest.json beside this file (needs numpy, scipy, ffmpeg).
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

def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lp(x, f, order=2):
    return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x)
def hp(x, f, order=2):
    return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)
def env(n, attack, decay):  # seconds; exponential decay after a short linear attack
    t = np.arange(n) / SR
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-np.maximum(0, t - attack) / decay)
def thump(n, f, decay, rng):
    t = np.arange(n) / SR
    f = f * rng.uniform(0.9, 1.1)
    return np.sin(2 * np.pi * f * t * (1 - 0.3 * t)) * env(n, 0.002, decay)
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
    if material == "stone":  # 또각: a hard heel tapping stone, a ringing click and a tiny toe tap, no grit
        for at, g in ((0.0, 1.0), (toe, rng.uniform(0.3, 0.4))):
            click = hp(noise(), 2500) * env(n, 0.0003, 0.0025)  # the snap of the heel tip
            ring = modes(n, [2300, 3400, 5100], [0.012, 0.008, 0.005], rng)  # hard heel and slab ringing
            hit = click + 0.35 * ring * env(n, 0.0003, 0.02) + 0.35 * thump(n, 160, 0.012, rng)
            place(out, hit, at, g)
    elif material == "wood":  # hollow knock off planks
        for at, g in ((0.0, 1.0), (toe, rng.uniform(0.4, 0.55))):
            hit = bp(noise(), 800, 4000) * env(n, 0.001, 0.008) + 0.5 * modes(n, [170, 410, 880], [0.06, 0.035, 0.018], rng) + 0.6 * thump(n, 85, 0.04, rng)
            place(out, hit, at, g)
    elif material == "grass":  # soft thud and a rustle of blades
        place(out, thump(n, 75, 0.05, rng), 0, 0.9)
        rustle = bp(noise(), 2500, 9000) * env(n, 0.02, 0.07) * (0.6 + 0.4 * np.abs(lp(noise(), 60)) * 4)
        place(out, rustle, rng.uniform(0, 0.01), 0.35)
        place(out, grains(n, 300, 0.15, rng, 3000, 10000), 0.01, 0.5)
    elif material == "snow":  # packed crunch: dense crackle, squeaky top
        place(out, thump(n, 70, 0.04, rng), 0, 0.6)
        crunch = grains(n, 2500, 0.18, rng, 900, 7000) * env(n, 0.015, 0.09)
        place(out, crunch, 0, 1.6)
        place(out, bp(noise(), 1200, 3500) * env(n, 0.01, 0.05), 0.005, 0.15)
    elif material == "sand":  # muffled shove and a fine hiss of grains
        place(out, thump(n, 65, 0.05, rng), 0, 0.7)
        place(out, lp(noise(), 1400) * env(n, 0.02, 0.08), 0, 0.5)
        place(out, grains(n, 1500, 0.14, rng, 4000, 12000) * env(n, 0.01, 0.1), 0.01, 0.6)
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

manifest = {"cue": "footstep", "trigger": "local player's feet, every stride of distance walked (Players.tsx)", "levels": {"rmsTarget": TARGET_RMS, "peakMax": PEAK}, "materials": {}}
for m_i, material in enumerate(["stone", "grass", "snow", "sand", "wood"]):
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
