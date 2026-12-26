"""Bench test for the "warble": does the output level move, and why?

Only for firmware and effect.cpp up to 7903211, which still had level matching.

Run from the repository's top, on the bench with no amp: standard setup, SW2
on remote. Takes about a minute. Other controls as the user played them on
2026-12-26 (tight 0.51, tone 0.49, midf 1160), wet only, vol matched.
  A  Two tones that beat, 150 mV peak: how far the output level swings over
     a beat, in bypass and with matching on and off.
  B  One steady tone stepped in pitch: how far its output level moves.
  C  One steady tone: energy that isn't at its harmonics (aliasing, noise).
Saves the waveforms of A, all figures and a plot in bench/; the manifest rows
are written by hand.
"""
import csv, sys, time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "flowerbox/tools/bench"))
import pedal_remote, scope  # noqa: E402

FS, N = 32000, 8192          # one W1 period, 0.256 s; bins 3.906 Hz apart
BIN = FS / N
SIGNALS = {                  # name: (bin, amplitude) pairs
    "beat 4 Hz": ((56, 1.0), (57, 0.7)),
    "beat 8 Hz": ((56, 1.0), (58, 0.7)),
    "beat 16 Hz": ((56, 1.0), (60, 0.7)),
    "fifth, 8 Hz off": ((56, 1.0), (85, 1.0)),
}
CONDS = [(d, m, k) for d in (0.5, 0.99) for m in (0.5, 0.85) for k in ("on", "off")]


def envelope_db(x):
    """RMS over one cycle of the lowest tone, sliding round the period."""
    w = round(FS / (56 * BIN)) * 1
    p = np.r_[x, x[:w]] - x.mean()
    c = np.r_[0, np.cumsum(p ** 2)]
    return 10 * np.log10((c[w:w + N] - c[:N]) / w)


def swing(x):
    e = envelope_db(x)
    return np.percentile(e, 98) - np.percentile(e, 2)


ped = pedal_remote.Pedal()
ped.require_remote()
ident = ped.id()
print(ident)
before = ped.state()
dev = scope.AD2()
figures, waves = [], {}
try:
    for k, v in dict(fx="on", match="on", vol="matched", midf="1160", mix=1, tight=0.514, tone=0.491).items():
        ped.set(k, v)
    t = np.arange(4096) / 4096
    for name, parts in SIGNALS.items():
        x = sum(a * np.sin(2 * np.pi * k * t) for k, a in parts)
        fs, n = dev.set_rate(FS, N)
        assert (round(fs), n) == (FS, N)
        dev.custom(x / np.abs(x).max(), BIN, 0.15)
        for cond in [None] + CONDS:
            if cond is None:
                ped.set("fx", "off")
                label = "bypass"
            else:
                ped.set("fx", "on")
                for k, v in zip(("drive", "mid", "match"), cond):
                    ped.set(k, v)
                label = "drive %g mid %g match %s" % cond
            time.sleep(0.45)
            y = dev.acquire(N)[0]
            waves[name, label] = y
            figures.append(("A", name, label, "level_swing_db", swing(y)))
    ped.set("drive", 0.99)
    for mid in (0.5, 0.85):
        ped.set("mid", mid)
        for match in ("on", "off"):
            ped.set("match", match)
            lv = []
            for f in (220, 262, 311, 370, 440, 523, 622):
                fs, n, f0 = scope.plan_rate(dev, f, 8192)
                dev.tone(f0, 0.15)
                time.sleep(0.4)
                lv.append(20 * np.log10(np.std(dev.acquire(n)[0])))
            figures.append(("B", "220-622 Hz", f"drive 0.99 mid {mid} match {match}", "rms_range_db", np.ptp(lv)))
    for f in (330, 660, 1318):
        fs, n, f0 = scope.plan_rate(dev, f, 8192)
        dev.tone(f0, 0.15)
        for label, sets in (("bypass", {"fx": "off"}), ("drive 0.99 mid 0.85 match on", {"fx": "on", "match": "on"}),
                            ("drive 0.99 mid 0.85 match off", {"match": "off"})):
            for k, v in sets.items():
                ped.set(k, v)
            time.sleep(0.45)
            P = 0
            for _ in range(4):
                y = dev.acquire(n)[0]
                P = P + np.abs(np.fft.rfft((y - y.mean()) * np.hanning(n))) ** 2
            fr = np.fft.rfftfreq(n, 1 / fs)
            h = np.abs(fr - np.round(fr / f0) * f0) < 3.5 * fs / n
            ok = (fr > 100) & (fr < 20000)
            fund = P[np.abs(fr - f0) < 3.5 * fs / n].sum()
            figures.append(("C", f"{f0:.0f} Hz", label, "inharmonic_dbc", 10 * np.log10(P[ok & ~h].sum() / fund)))
            figures.append(("C", f"{f0:.0f} Hz", label, "strongest_line_dbc", 10 * np.log10(P[ok & ~h].max() / P.max())))
finally:
    for k in ("fx", "match", "vol", "midf", "level", "mix", "drive", "tight", "mid", "tone"):
        if k in before:
            ped.set(k, "on" if k == "match" else before[k])
    dev.close()
    ped.close()

for r in figures:
    print("%s  %-16s %-32s %-20s %7.2f" % r)
stem = ROOT / "bench" / (time.strftime("%Y-%m-%d-%H%M") + "-j3-warble")
with open(f"{stem}-figures.csv", "w", newline="") as f:
    csv.writer(f).writerows([("test", "signal", "condition", "figure", "value"), *((*r[:4], f"{r[4]:.3f}") for r in figures)])
with open(f"{stem}-waveforms.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["t_s"] + [" / ".join(k) for k in waves])
    for i in range(N):
        w.writerow([f"{i / FS:.6f}"] + [f"{v[i]:.5f}" for v in waves.values()])
fig, axes = plt.subplots(2, 2, figsize=(11, 7), sharex=True)
for ax, name in zip(axes.flat, SIGNALS):
    def level(label):  # the captures aren't triggered: start each at its quietest point
        e = envelope_db(waves[name, label])
        return np.roll(e, -int(np.argmin(np.convolve(np.r_[e, e[:400]], np.ones(401) / 401, "valid")))) - e.mean()
    for label, c, tag in (("bypass", "0.45", "bypass"), ("drive 0.99 mid 0.85 match on", "C3", "matching on"),
                          ("drive 0.99 mid 0.85 match off", "C0", "matching off")):
        ax.plot(np.arange(N) / FS * 1000, level(label), c, label=tag)
    ax.set_title(name); ax.grid(alpha=0.3); ax.set_ylabel("level, dB re mean")
axes[0, 0].legend(); [a.set_xlabel("ms") for a in axes[1]]
fig.suptitle("J3 level over a beat, drive 0.99, mid 0.85"); fig.tight_layout(); fig.savefig(f"{stem}.png", dpi=110)
print("saved", stem)
