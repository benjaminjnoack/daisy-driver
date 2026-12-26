"""Run dry guitar recordings through effect.cpp on the computer, as it is and
with two possible fixes for the "warble", and write WAVs to compare by ear.

Only for firmware and effect.cpp up to 7903211, which still had level matching.

  python notes/render.py bench/2026-12-26-093[78]-j3-guitar-*.wav

Input: bypass recordings from notes/record.py. Output, in build/warble-audio/:
  1-now          effect.cpp unchanged
  2-oversampled  the clipper at 8 times the rate (linear-phase FIRs)
  3-steadier     level matching's followers at 1 Hz instead of 10 Hz
  4-both
  5-no-matching  level matching off, a fixed gain: how steady the clipper is alone
The versions of a take share one RMS level, so none wins by loudness.
Controls as the user played them on 2026-12-26. Needs g++.
"""
import subprocess, sys, wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build/warble-audio"
OUT.mkdir(parents=True, exist_ok=True)
SP = ROOT / "flowerbox/lib/DaisySP"
FULL = 2.94  # volts peak at J2/J3 for full scale, flowerbox/docs/pedal-kit.md

(OUT / "pedal_devkit.h").write_text("""#pragma once
namespace daisy { namespace pedal_devkit {
struct Led { void Set(float, float, float) {} void Update() {} };
struct Hardware { Led led2; }; }
struct System { static unsigned GetNow() { return 0; } }; }
""")
(OUT / "main.cpp").write_text(r"""
#include <cmath>
#include <cstdio>
#include <vector>
#include "daisysp.h"
#include "effect.h"
#ifdef OVERSAMPLE
float ClipOversampled(float x) {
    constexpr int R = 8, T = 64, L = R * T;            // 8x, 64 taps a phase
    static float h[L], in[T], up[L]; static bool ready = false; static int p = 0;
    if(!ready) { double s = 0;
        for(int i = 0; i < L; i++) { double t = i - (L - 1) / 2.0, a = 2 * M_PI * i / (L - 1);
            double fc = 21500.0 / (48000.0 * R);
            h[i] = 2 * fc * (t == 0 ? 1 : sin(2 * M_PI * fc * t) / (2 * M_PI * fc * t))
                   * (0.42 - 0.5 * cos(a) + 0.08 * cos(2 * a)); s += h[i]; }
        for(float& v : h) v /= s;
        ready = true; }
    for(int i = T - 1; i > 0; i--) in[i] = in[i - 1];
    in[0] = x;
    for(int k = 0; k < R; k++) { float y = 0;
        for(int i = 0; i < T; i++) y += h[i * R + k] * in[i];
        up[p] = daisysp::SoftClip(y * R); p = (p + 1) % L; }
    float y = 0;
    for(int i = 0; i < L; i++) y += h[i] * up[(p - 1 - i + 2 * L) % L];
    return y; }
#endif
int main(int argc, char**) {
    effect::Init(48000);
    effect::Params q{};
    const float k[] = {0.5f, 1.0f, 0.993f, 0.514f, 0.847f, 0.491f}; // level mix drive tight mid tone
    for(int i = 0; i < 6; i++) q.knob[i] = k[i];
    q.setting[0] = 1; q.setting[1] = argc < 2; q.setting[2] = 0; // 1160 Hz, matching on (off with an argument), vol matched
    float x; long n = 0;
    while(fread(&x, 4, 1, stdin) == 1) { if(n++ % 48 == 0) effect::SetParams(q);
        x = effect::Process(x); fwrite(&x, 4, 1, stdout); } }
""")
effect = (ROOT / "effect.cpp").read_text()
call = "SoftClip(drive_gain * pre)"
assert effect.count(call) == 1
(OUT / "over.cpp").write_text(effect.replace("namespace effect\n{", "float ClipOversampled(float);\nnamespace effect\n{", 1)
                              .replace(call, "ClipOversampled(drive_gain * pre)"))
balance = (SP / "DaisySP-LGPL/Source/Dynamics/balance.cpp").read_text()
coef = "b - sqrtf(b * b - 1.0f)"  # rounds to 1, a dead follower, at 1 Hz in single precision
assert balance.count(coef) == 1
(OUT / "slow.cpp").write_text(balance.replace(coef, "expf(-TWOPI_F * 1.0f / sample_rate_)"))
inc = [f"-I{p}" for p in (OUT, ROOT / "flowerbox/core", SP / "Source", SP / "DaisySP-LGPL/Source",
                          SP / "Source/Utility", SP / "DaisySP-LGPL/Source/Dynamics")]
common = [SP / "DaisySP-LGPL/Source/Filters/atone.cpp", SP / "DaisySP-LGPL/Source/Filters/tone.cpp",
          *SP.glob("Source/**/crossfade.cpp"), OUT / "main.cpp"]
fast = SP / "DaisySP-LGPL/Source/Dynamics/balance.cpp"
VERSIONS = {"1-now": (ROOT / "effect.cpp", fast, []), "2-oversampled": (OUT / "over.cpp", fast, ["-DOVERSAMPLE"]),
            "3-steadier": (ROOT / "effect.cpp", OUT / "slow.cpp", []), "4-both": (OUT / "over.cpp", OUT / "slow.cpp", ["-DOVERSAMPLE"])}
builds = [subprocess.Popen(["g++", "-O2", "-std=gnu++17", "-DUSE_DAISYSP_LGPL", *flags, *inc, *map(str, (eff, bal, *common)),
                            "-o", str(OUT / name)]) for name, (eff, bal, flags) in VERSIONS.items()]
assert all(b.wait() == 0 for b in builds)


def resample(x, a, b):
    X = np.fft.rfft(x)
    n = round(len(x) * b / a)
    Y = np.zeros(n // 2 + 1, complex)
    m = min(len(X), len(Y))
    Y[:m] = X[:m]
    return np.fft.irfft(Y, n) * n / len(x)


def level_db(x):  # RMS in 20 ms steps
    m = len(x) // 960
    return 10 * np.log10((x[:m * 960].reshape(m, 960) ** 2).mean(1) + 1e-12)


def wobble_db(v, loud):
    """RMS of the level's movement faster than about 2 Hz, while playing."""
    lv = level_db(v)
    slow = np.convolve(np.pad(lv, 12, "edge"), np.ones(25) / 25, "valid")
    return np.sqrt(np.mean((lv - slow)[loud] ** 2))


def removed_db(now, over):
    """What oversampling took away, 100 Hz-18 kHz, relative to the sound, with
    matching off (its gain would follow the delayed signal differently).
    Its FIRs delay by 511 samples at 8 times the rate; the output is taken
    7 of those later, so 63 samples in all."""
    now, over = now[:-63], over[63:]
    f = np.fft.rfftfreq(len(now), 1 / 48000)
    w = np.hanning(len(now))
    A, B = np.fft.rfft(now * w), np.fft.rfft(over * w)
    b = (f > 100) & (f < 18000)
    return 10 * np.log10((np.abs(A - B)[b] ** 2).sum() / (np.abs(A)[b] ** 2).sum())


for path in map(Path, sys.argv[1:]):
    with wave.open(str(path)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2") * 2.5 / 32768
        x = resample(x, w.getframerate(), 48000)
    dry = (x / FULL).astype("<f4")

    def run(name, *args):
        r = subprocess.run([str(OUT / name), *args], input=dry.tobytes(), capture_output=True, check=True)
        return np.frombuffer(r.stdout, "<f4").astype(float)

    y = {}
    for name in [*VERSIONS, "5-no-matching"]:
        y[name] = run(name) if name in VERSIONS else run("1-now", "off")
        assert len(y[name]) == len(dry) and np.isfinite(y[name]).all() and y[name].std() > 1e-4, name
    take = path.stem.split("guitar-")[-1]
    y = {k: v / v.std() for k, v in y.items()}
    scale = 0.5 / max(np.abs(v).max() for v in y.values())
    loud = level_db(dry) > level_db(dry).max() - 25
    for name, v in y.items():
        with wave.open(str(OUT / f"{take}--{name}.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
            w.writeframes((v * scale * 32767).astype("<i2").tobytes())
        print(f"{take:20} {name:14} level wobble {wobble_db(v, loud):.2f} dB")
    print(f"{take:20} aliasing removed by oversampling: {removed_db(run('1-now', 'off'), run('2-oversampled', 'off')):.1f} dB")
