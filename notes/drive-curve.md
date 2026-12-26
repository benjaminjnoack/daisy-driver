# Drive knob: the taper and what it measures

> Measured while the pedal still had level matching (`match`) and the trim,
> both removed on 2026-12-26 (c99536a). The drive taper and the filters are
> unchanged; the statements about output level no longer hold.

The drive knob sets the gain into DaisySP's soft clipper from 0 to +60 dB,
linear in dB (`SetParams` in [effect.cpp](../effect.cpp)):

```
gain_db = 60 * knob                  // 6 dB per 0.1 of the knob
out     = SoftClip(gain * in)        // the clipper DaisySP's Overdrive uses
```

From clean to saturated takes about a third of the knob's travel at any
input level from 20 mV to 1 V.

## Measured

2026-12-25 19:35-19:36, firmware facb221, with `scope.py param`: drive 0-1
in 21 steps at seven 1 kHz input levels, 20 mV to 1 V peak into J2, output
at J3. All other controls set over J7: effect on, mix 1 (wet only), tight 0,
mid 0.5 (flat), tone 1, mid frequency 750 Hz, level matching on, trim off.
J7 connected. Captures: `bench/2026-12-25-1935-j3-param-drive-*mv.csv` and
`bench/2026-12-25-1936-j3-param-drive-*mv.csv` (rows in
[bench/MANIFEST.md](../bench/MANIFEST.md)). Plot by
[drive-curve.py](drive-curve.py).

![THD against drive at seven input levels](drive-vs-level.png)

THD (%) at J3:

| drive | 20 mV | 50 mV | 100 mV | 150 mV | 300 mV | 600 mV | 1000 mV |
|-------|------:|------:|-------:|-------:|-------:|-------:|--------:|
| 0.00 | 0.79 | 0.28 | 0.12 | 0.06 | 0.08 | 0.30 | 0.83 |
| 0.05 | 0.77 | 0.31 | 0.12 | 0.07 | 0.15 | 0.59 | 1.60 |
| 0.10 | 0.79 | 0.30 | 0.13 | 0.07 | 0.30 | 1.15 | 3.03 |
| 0.15 | 0.85 | 0.28 | 0.14 | 0.12 | 0.58 | 2.21 | 5.58 |
| 0.20 | 0.82 | 0.30 | 0.21 | 0.27 | 1.13 | 4.16 | 9.72 |
| 0.25 | 0.83 | 0.29 | 0.31 | 0.54 | 2.20 | 7.50 | 15.62 |
| 0.30 | 0.83 | 0.29 | 0.56 | 1.08 | 4.15 | 12.59 | 22.54 |
| 0.35 | 0.72 | 0.37 | 1.04 | 2.15 | 7.47 | 19.19 | 28.75 |
| 0.40 | 0.71 | 0.55 | 1.98 | 4.07 | 12.54 | 25.96 | 33.21 |
| 0.45 | 0.70 | 0.95 | 3.73 | 7.40 | 19.13 | 31.28 | 36.14 |
| 0.50 | 0.84 | 1.92 | 6.74 | 12.48 | 25.91 | 34.90 | 37.88 |
| 0.55 | 0.94 | 3.67 | 11.47 | 19.06 | 31.24 | 37.15 | 38.87 |
| 0.60 | 1.31 | 6.69 | 17.88 | 25.89 | 34.89 | 38.43 | 39.45 |
| 0.65 | 2.43 | 11.42 | 24.79 | 31.23 | 37.15 | 39.08 | 39.73 |
| 0.70 | 4.51 | 17.81 | 30.43 | 34.86 | 38.42 | 39.44 | 39.90 |
| 0.75 | 8.03 | 24.76 | 34.36 | 37.12 | 39.10 | 39.79 | 40.08 |
| 0.80 | 13.45 | 30.38 | 36.85 | 38.42 | 39.48 | 39.96 | 40.23 |
| 0.85 | 20.14 | 34.31 | 38.28 | 39.15 | 39.63 | 40.06 | 40.25 |
| 0.90 | 26.90 | 36.85 | 39.04 | 39.64 | 39.83 | 40.14 | 40.28 |
| 0.95 | 31.94 | 38.30 | 39.42 | 39.92 | 40.08 | 40.25 | 40.27 |
| 1.00 | 35.26 | 39.10 | 39.75 | 40.08 | 40.14 | 40.29 | 40.22 |

The 0.7-0.9% at 20 mV and low drive is the noise floor in the THD figure,
not distortion.

Drive at which THD reaches 1%, 10% and 30% (interpolated):

| input | 1% | 10% | 30% | 1% to 30% width |
|-------|---:|----:|----:|---:|
| 20 mV | 0.56 | 0.77 | 0.93 | 0.37 |
| 50 mV | 0.45 | 0.63 | 0.80 | 0.34 |
| 100 mV | 0.35 | 0.53 | 0.70 | 0.35 |
| 150 mV | 0.29 | 0.48 | 0.64 | 0.35 |
| 300 mV | 0.19 | 0.37 | 0.54 | 0.35 |
| 600 mV | 0.09 | 0.27 | 0.44 | 0.35 |
| 1000 mV | 0.01 | 0.20 | 0.36 | 0.35 |

(The 1% point at 20 mV includes the noise floor, so it reads a little early.)

- **The distortion depends only on gain × input.** Adding the input level in
  dBV to the gain at each crossing gives nearly the same sum at every level:
  1% THD at about +1 dB, 30% at about +22 dB. So the useful drive is a window
  of about 21 dB, which this taper spreads over 0.35 of the knob.
- **Input level and drive trade off evenly:** the window moves by about 0.1
  per doubling of the input (6 dB at 6 dB per 0.1).
- **Drive 0 is clean up to about 300 mV** (0.08% THD). At 600 mV it is 0.30%
  and at 1 V 0.83%, because 0 dB of gain already reaches the clipper's knee.
- **At 20 mV the drive tops out at 35% THD** (39-40% at the other levels):
  +60 dB reaches full saturation only down to about 30 mV.
- **Level matching holds:** gain -0.53 to +0.20 dB everywhere, where bypass
  reads +0.20 dB.

## Why not DaisySP's `SetDrive`

`Overdrive::SetDrive` (DaisySP 599511b, `Source/Effects/overdrive.cpp:18-30`)
sets the gain to `a + (b - a)·d²` with `d = 2·drive`, `a = d/2`, `b = 24·d⁵`.
That is -34 dB at 0.02, -1.3 dB at 0.3, +27.6 dB at 0.5, +56.2 dB at 0.8 and
+69.7 dB at 1. Putting the window above (+1 to +22 dB of gain + input) on
that curve gives, computed rather than measured:

| input | 1% | 30% | width |
|-------|---:|----:|---:|
| 20 mV | 0.56 | 0.79 | 0.23 |
| 150 mV | 0.42 | 0.60 | 0.18 |
| 1000 mV | 0.31 | 0.45 | 0.14 |

So below 0.3 the knob would do nothing at any level up to 1 V, above about
0.8 everything would be saturated, and all the change would sit in a narrow
band between. Its output gain isn't needed either: `Balance` rescales the
result to the dry level.
