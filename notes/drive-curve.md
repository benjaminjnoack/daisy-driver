# Drive knob: measured curve and a proposed taper

*Measured on Pedal-Overdrive, the project Daisy Driver was ported from
(d3c2255), with the same DSP and libraries. Commits and `bench/` paths
below are Pedal-Overdrive's; its captures are not in this repository.
Daisy Driver's drive is the 0 to +60 dB taper of the last section.*

Measured 2026-12-13 with the drive set over the remote-control port (J7)
and `scope.py param`: drive 0-1 in 21 steps at seven 1 kHz input levels,
20 mV to 1 V peak into J2, output at J3. Build e64de6b. All other
controls set over J7: effect on, mix 1 (wet only), level 0.5, tight 0,
mid 0.5 (flat), tone 1, mid frequency 750 Hz. Laptop docked, J7
connected (adds a line near 30 kHz;
[flowerbox/docs/remote-control.md](../flowerbox/docs/remote-control.md#usb-noise-test)).
Captures: `bench/2026-12-13-1401-*` and `bench/2026-12-13-1402-j3-param-drive-*mv.csv`
(rows in Pedal-Overdrive's `bench/MANIFEST.md`).

![THD vs drive at five input levels, before and after the new taper](drive-vs-level.png)

THD (%) at J3 with the original curve (e64de6b):

| drive | 20 mV | 50 mV | 100 mV | 150 mV | 300 mV | 600 mV | 1000 mV |
|-------|------:|------:|-------:|-------:|-------:|-------:|--------:|
| 0.00 | 1.00 | 0.36 | 0.12 | 0.09 | 0.04 | 0.03 | 0.05 |
| 0.25 | 0.81 | 0.38 | 0.12 | 0.09 | 0.04 | 0.08 | 0.21 |
| 0.30 | 0.90 | 0.36 | 0.11 | 0.08 | 0.09 | 0.37 | 1.01 |
| 0.35 | 1.00 | 0.38 | 0.14 | 0.16 | 0.52 | 2.04 | 5.17 |
| 0.40 | 0.77 | 0.44 | 0.33 | 0.72 | 2.67 | 8.88 | 17.73 |
| 0.45 | 0.70 | 0.64 | 1.44 | 3.11 | 10.00 | 22.97 | 31.38 |
| 0.50 | 0.70 | 1.72 | 5.25 | 10.17 | 23.11 | 33.54 | 37.25 |
| 0.55 | 0.77 | 5.00 | 14.01 | 22.02 | 33.00 | 37.82 | 39.17 |
| 0.60 | 2.23 | 12.40 | 25.51 | 31.73 | 37.37 | 39.24 | 39.80 |
| 0.65 | 6.44 | 22.76 | 33.25 | 36.57 | 39.00 | 39.68 | 40.07 |
| 0.70 | 14.12 | 31.13 | 37.06 | 38.60 | 39.72 | 39.90 | 40.12 |
| 0.75 | 23.56 | 35.75 | 38.69 | 39.38 | 40.05 | 40.04 | 40.14 |
| 0.80 | 30.89 | 37.98 | 39.27 | 39.65 | 40.21 | 40.12 | 40.16 |
| 0.90 | 37.54 | 39.66 | 39.84 | 40.03 | 40.30 | 40.19 | 40.22 |
| 1.00 | 39.46 | 39.96 | 40.17 | 40.15 | 40.32 | 40.22 | 40.31 |

(Every 0.05 step is in the CSVs. The ~1% at 20 mV and low drive is the
noise floor in the THD figure, not distortion: harmonics near -80 dBV
against a -34 dBV tone.) Gain stayed within -0.63 to +0.12 dB
throughout: level matching works at every level.

Drive at which THD reaches 1%, 10% and 30% (interpolated):

| input | 1% | 10% | 30% |
|-------|---:|----:|----:|
| 20 mV | 0.56 | 0.67 | 0.79 |
| 50 mV | 0.47 | 0.58 | 0.69 |
| 100 mV | 0.43 | 0.53 | 0.63 |
| 150 mV | 0.41 | 0.50 | 0.59 |
| 300 mV | 0.36 | 0.45 | 0.53 |
| 600 mV | 0.32 | 0.40 | 0.48 |
| 1000 mV | 0.30 | 0.37 | 0.44 |

## What it shows

- **Below 0.3 the knob does nothing** at any level up to 1 V; above about
  0.8 everything is saturated (THD about 40%). From clean to saturated
  takes only 0.13-0.23 of the travel, and where that band sits moves by
  about 0.045 per doubling of the input.
- **The clipper responds to pre-gain × input only.** DaisySP's
  `Overdrive::SetDrive` (599511b, `Source/Effects/overdrive.cpp`) sets
  the pre-gain to `a + (b - a)·d²` with `d = 2·drive`, `a = d/2`,
  `b = 24·d⁵`. With this firmware's `drive = 0.02 + 0.98·knob`, that is
  -34 dB at 0, +0.9 dB at 0.3, +28.8 dB at 0.5, +56.5 dB at 0.8 and
  +69.7 dB at 1. Adding the input level in dBV to the pre-gain at each
  crossing gives the same sum at every level: 1% THD at about +1 dB,
  30% at about +21 dB (e.g. 1 V: 0.30 → +0.9 dB; 20 mV = -34 dBV: 0.56 →
  +35.4 dB). So the useful drive is a window of about 20 dB of pre-gain,
  and the knob maps 0-0.3 to 35 dB of pre-gain that never clips and
  0.3-1 to 69 dB at about 10 dB per 0.1.
- The output level after `Overdrive` doesn't matter here: `Balance`
  rescales it to the dry level, so its post-gain can be ignored.

## Proposed taper

Set the pre-gain directly, linear in dB, and skip `SetDrive`'s curve:

```
pre_gain_db = 60 * knob          // 0 dB .. +60 dB, 6 dB per 0.1
out         = SoftClip(pre_gain * in)   // the clipper Overdrive uses
```

With 1% THD at about +1 dB and 30% at +21 dB of (pre-gain + input dBV),
the drive then goes from clean to saturated over about a third of the
travel at any input level, and that third sits at:

| input | 1% | 30% |
|-------|---:|----:|
| 20 mV (-34 dBV) | 0.58 | 0.92 |
| 150 mV (-16.5 dBV) | 0.29 | 0.63 |
| 1 V (0 dBV) | 0.02 | 0.35 |

The range end points are a choice: +60 dB reaches full saturation for
inputs down to about 30 mV. These positions are predicted from the
measurements above, not measured; the sweep should be repeated after the
change.

## Result with the new taper (19bcd91)

Implemented in 19bcd91 and measured the same way on 2026-12-13
14:24-14:25 (same settings, all set over J7; J7 connected, Seed3 USB-C
unplugged; captures `bench/2026-12-13-1424-*` and
`bench/2026-12-13-1425-j3-param-drive-db-*mv.csv`).

| input | 1% | 10% | 30% | 1% → 30% width | before: 1% / 30% / width | predicted 1% / 30% |
|-------|---:|----:|----:|---:|---|---|
| 20 mV | 0.59 | 0.77 | 0.93 | 0.35 | 0.56 / 0.79 / 0.24 | 0.58 / 0.92 |
| 50 mV | 0.43 | 0.63 | 0.80 | 0.37 | 0.47 / 0.69 / 0.23 | |
| 100 mV | 0.35 | 0.54 | 0.70 | 0.35 | 0.43 / 0.63 / 0.20 | |
| 150 mV | 0.29 | 0.48 | 0.64 | 0.35 | 0.41 / 0.59 / 0.19 | 0.29 / 0.63 |
| 300 mV | 0.19 | 0.38 | 0.54 | 0.35 | 0.36 / 0.53 / 0.17 | |
| 600 mV | 0.09 | 0.28 | 0.44 | 0.35 | 0.32 / 0.48 / 0.16 | |
| 1000 mV | 0.01 | 0.20 | 0.37 | 0.35 | 0.30 / 0.44 / 0.15 | 0.02 / 0.35 |

- **The predictions held** to within 0.01-0.02 of the knob.
- **Clean to saturated now takes 0.35 of the travel at every level**
  (0.15-0.24 before), and the onset moves by about 0.1 per doubling of
  the input (6 dB at 6 dB per 0.1), so input level and drive trade off
  evenly.
- **Drive 0 is clean only up to about 300 mV** (0.08% THD); at 600 mV it
  is 0.30% and at 1 V 0.82%, because 0 dB of gain already reaches the
  clipper's knee. The old curve started at -34 dB, so it stayed clean
  at 0.3 even at 1 V.
- **At 20 mV the drive tops out at 35% THD** (40% at the other levels),
  as expected from +60 dB reaching full saturation only down to about
  30 mV.
- Level matching still holds: gain -0.63 to +0.11 dB everywhere.
