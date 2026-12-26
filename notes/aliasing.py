"""Bench test: how much aliasing the clipper makes, against drive, mid and pitch.

Only for firmware and effect.cpp up to 7903211, which still had level matching.

Run from the repository's top, on the bench with no amp: standard setup, SW2
on remote; about 45 s. Matching on, wet only, tight 0.51, tone 0.49, midf
1160, 150 mV peak in. The clipper runs at the audio rate, so harmonic k of a
tone f0 above half that rate comes out at |k f0 - m fs|. Each condition: all
energy off the harmonics, the strongest line there and the nearest predicted
fold-back (odd k up to 151). fs = 48014.3 Hz (16 MHz / 6 x 295 / 16 / 1024).
Saves the figures and mean spectra in bench/.
"""
import csv, sys, time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "flowerbox/tools/bench"))
import pedal_remote, scope  # noqa: E402

FS_DSP = 16e6 / 6 * 295 / 16 / 1024
ped = pedal_remote.Pedal()
ped.require_remote()
print(ped.id())
before = ped.state()
dev = scope.AD2()
rows, spectra = [], {}
try:
    for k, v in dict(fx="on", match="on", vol="matched", midf="1160", mix=1, tight=0.514, tone=0.491).items():
        ped.set(k, v)
    for f in (330, 659, 880, 1318):
        fs, n, f0 = scope.plan_rate(dev, f, 8192)
        dev.tone(f0, 0.15)
        fr, res = np.fft.rfftfreq(n, 1 / fs), fs / n
        ks = np.arange(1, 152, 2)
        fold = np.array([(abs(k * f0 - m * FS_DSP), k) for k in ks for m in range(1, 6)])
        for drive, mid in ((0, 0.5), (0.3, 0.5), (0.5, 0.5), (0.7, 0.5), (0.99, 0.0), (0.99, 0.5), (0.99, 0.85), (0.99, 1.0)):
            ped.set("drive", drive)
            ped.set("mid", mid)
            time.sleep(0.4)
            P = 0
            for _ in range(4):
                y = dev.acquire(n)[0]
                P = P + (np.abs(np.fft.rfft((y - y.mean()) * np.hanning(n))) * 4 / n) ** 2 / 4
            near = np.abs(fr - np.round(fr / f0) * f0) < 3.5 * res
            off = (fr > 100) & (fr < 20000) & ~near
            i = np.flatnonzero(off)[np.argmax(P[off])]
            j = np.argmin(np.abs(fold[:, 0] - fr[i]))
            rows.append((round(f0, 1), drive, mid, 10 * np.log10(P[off].sum() / 1.5 / P.max()),
                         10 * np.log10(P[i] / P.max()), fr[i], fold[j, 0], int(fold[j, 1])))
            spectra[f0, drive, mid] = (fr, P)
            print("%7.1f Hz drive %.2f mid %.2f  off-harmonic %6.1f dBc  strongest %6.1f dBc at %7.0f Hz (fold-back %7.0f Hz, k=%d)" % rows[-1])
finally:
    for k in ("fx", "match", "vol", "midf", "level", "mix", "drive", "tight", "mid", "tone"):
        if k in before:
            ped.set(k, "on" if k == "match" else before[k])
    dev.close()
    ped.close()
stem = ROOT / "bench" / (time.strftime("%Y-%m-%d-%H%M") + "-j3-aliasing")
with open(f"{stem}-figures.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow("f0_hz drive mid off_harmonic_dbc strongest_dbc strongest_hz foldback_hz foldback_k".split())
    w.writerows([[f"{v:.2f}" if isinstance(v, float) else v for v in r] for r in rows])
with open(f"{stem}-spectra.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["f_hz"] + ["%.0f Hz drive %g mid %g, dBV peak" % k for k in spectra])
    fr = next(iter(spectra.values()))[0]
    assert all(np.array_equal(fr, s[0]) for s in spectra.values())
    for i in np.flatnonzero(fr < 24000):
        w.writerow([f"{fr[i]:.2f}"] + [f"{10 * np.log10(s[1][i] + 1e-20):.1f}" for s in spectra.values()])
print("saved", stem)
