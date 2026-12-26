# EQ profiles: tight, tone and mid

> Measured while the pedal still had level matching (`match`) and the trim,
> both removed on 2026-12-26 (c99536a). The drive taper and the filters are
> unchanged; the statements about output level no longer hold.

Frequency responses of the three EQ controls, measured one at a time on
2026-12-25 19:36-19:37 (firmware facb221, J7 connected) with
`scope.py response` (`flowerbox/tools/bench/`, method in
[flowerbox/docs/bench.md](../flowerbox/docs/bench.md#frequency-response)):
W1 plays a multitone (67 sines, 24 Hz-20 kHz, 150 mV peak, about 5.7 mV per tone) into J2,
and each curve is J3 with the effect on divided by J3 with the effect
off, which cancels the codec, the analog stages and the AD2. Drive 0
(0 dB into the clipper, so the path is linear at this level), mix 1
(wet only), level 0.5, and the other EQ controls flat (tight 0, tone 1,
mid 0.5), trim off, all set over J7 with SW2 on remote. Level matching is off
while measuring (`set match off`): with it on, its 10 Hz follower
tracks the multitone's 12.2 Hz envelope and corrupts strongly attenuated
tones ([flowerbox/docs/bench.md](../flowerbox/docs/bench.md#frequency-response)).
With guitar, level matching only adds a slowly varying overall gain on top of these
curves.

The model lines come from [eq_model.py](eq_model.py): DaisySP's filter
equations and `effect.cpp`'s knob mappings at 48 kHz. Plots by
[eq-profile.py](eq-profile.py).

## Tight (VR4)

Capture: `bench/2026-12-25-1936-j3-response-tight.csv`.

![Tight response at six settings, with the model](eq-tight.png)

| tight | nominal (`effect.cpp`) | -3 dB, model | -3 dB, measured | largest difference from model |
|------:|---------:|---------:|---------:|------:|
| 0.0 | 20 Hz | below 24 Hz | below 24 Hz | 0.04 dB |
| 0.2 | 42 Hz | 42 Hz | 43 Hz | 0.06 dB |
| 0.4 | 87 Hz | 89 Hz | 89 Hz | 0.03 dB |
| 0.6 | 183 Hz | 188 Hz | 188 Hz | 0.10 dB (24 Hz) |
| 0.8 | 383 Hz | 404 Hz | 405 Hz | 0.19 dB (37 Hz) |
| 1.0 | 800 Hz | 896 Hz | 903 Hz | 0.48 dB (37 Hz) |

(-3 dB points are tight's own, with tone's 12 kHz low-pass taken out.)

- **The tight control does exactly what the code says**, to within
  0.1 dB down to -20 dB and 0.48 dB below that. No offset was fitted:
  the curves match the model in absolute level.
- It is a **first-order high-pass, 6 dB per octave**. The -3 dB point
  sits above the knob's nominal frequency at the top of its range (903
  instead of 800 Hz at 1.0): Csound's atone coefficient formula only
  approximates the half-power point.
- On a guitar's low notes (model, filter alone):

  | tight | low E 82 Hz | A 110 Hz | G 196 Hz |
  |------:|------:|------:|------:|
  | 0.0 | -0.3 dB | -0.2 dB | -0.1 dB |
  | 0.2 | -1.0 | -0.6 | -0.2 |
  | 0.4 | -3.3 | -2.2 | -0.8 |
  | 0.6 | -7.8 | -5.9 | -2.8 |
  | 0.8 | -13.7 | -11.4 | -7.0 |
  | 1.0 | -20.2 | -17.8 | -12.9 |

- The fall above 3 kHz in every curve is the tone control at 1 (12 kHz):
  -0.8 dB at 5 kHz, -2.4 dB at 10 kHz, -4.6 dB at 20 kHz. "Fully
  bright" is not flat; see the tone section.

## Tone (VR6)

Capture: `bench/2026-12-25-1936-j3-response-tone.csv`. The fall below
60 Hz in every curve is tight at 0 (20 Hz).

![Tone response at six settings, with the model](eq-tone.png)

| tone | nominal (`effect.cpp`) | -3 dB, model | -3 dB, measured | 2 kHz | 4 kHz | 20 kHz | largest difference from model |
|-----:|-------:|-------:|-------:|------:|------:|------:|------:|
| 0.0 | 800 Hz | 798 Hz | 795 Hz | -8.6 dB | -14.1 dB | -25.4 dB | 0.13 dB |
| 0.2 | 1375 Hz | 1372 Hz | 1371 Hz | -4.9 | -9.7 | -20.7 | 0.08 dB |
| 0.4 | 2363 Hz | 2358 Hz | 2356 Hz | -2.4 | -5.8 | -16.1 | 0.06 dB |
| 0.6 | 4062 Hz | 4052 Hz | 4044 Hz | -1.0 | -3.0 | -11.7 | 0.05 dB |
| 0.8 | 6982 Hz | 6964 Hz | 6951 Hz | -0.4 | -1.3 | -7.6 | 0.03 dB |
| 1.0 | 12000 Hz | 11964 Hz | 11984 Hz | -0.2 | -0.6 | -4.6 | 0.06 dB |

(2, 4 and 20 kHz columns: measured, with tight's 20 Hz high-pass taken
out.)

- **The tone control does what the code says**, to within 0.13 dB
  everywhere, and its -3 dB points land on the nominal frequencies
  (DaisySP's Tone, unlike ATone, uses the coefficient formula that is
  exact for a one-pole low-pass).
- It is a **first-order low-pass, 6 dB per octave**, so even fully dark
  it is gentle: -8.6 dB at 2 kHz, where an overdrive's fizz lives. The
  knob is logarithmic in frequency (800 Hz to 12 kHz), so equal turns
  move the corner by equal musical intervals: about 0.2 per octave
  (0.256 exactly).
- **Fully bright is not flat:** -0.6 dB at 4 kHz, -2.4 dB at 10 kHz and
  -4.6 dB at 20 kHz. A guitar speaker rolls off above about 5 kHz
  anyway, so this matters little through an amp.

## Mid (VR5, SW1)

A peaking filter, ±12 dB, Q 1.4, at the frequency SW1 selects: 750 Hz (LED2
blue), 1160 Hz (green, the geometric middle) or 1800 Hz (red). Captures
(SW1's frequency set over J7):
`bench/2026-12-25-1937-j3-response-mid-750hz.csv`,
`bench/2026-12-25-1937-j3-response-mid-1160hz.csv`,
`bench/2026-12-25-1937-j3-response-mid-1800hz.csv`.

![Mid response at five settings for each SW1 frequency, with the model](eq-mid.png)

Measured, with tight's 20 Hz high-pass and tone's 12 kHz low-pass taken
out (the curves above include them):

| SW1 | mid | peak | at | half-gain band | at the other two positions | 250 Hz | 4 kHz | largest difference from model |
|----:|----:|-----:|---:|------:|------:|------:|------:|------:|
| 750 Hz | 0 | -11.81 dB | 781 Hz | 549-1025 Hz | -4.8 (1160), -1.7 (1800) | -1.0 | -0.3 | 0.06 dB |
| | 0.25 | -5.92 | 781 | 549-1025 | -2.4, -0.7 | -0.4 | -0.1 | 0.07 |
| | 0.75 | +5.92 | 781 | 549-1025 | +2.4, +0.7 | +0.4 | +0.1 | 0.07 |
| | 1 | +11.81 | 781 | 549-1025 | +4.8, +1.7 | +1.0 | +0.3 | 0.04 |
| 1160 Hz | 0 | -11.78 | 1111 | 854-1587 | -4.8 (750), -4.8 (1800) | -0.4 | -0.7 | 0.03 |
| | 0.25 | -5.90 | 1111 | 854-1587 | -2.3, -2.3 | -0.2 | -0.3 | 0.03 |
| | 0.75 | +5.91 | 1111 | 854-1587 | +2.4, +2.3 | +0.2 | +0.3 | 0.03 |
| | 1 | +11.77 | 1111 | 854-1587 | +4.8, +4.8 | +0.4 | +0.7 | 0.04 |
| 1800 Hz | 0 | -11.77 | 1733 | 1331-2454 | -1.7 (750), -4.8 (1160) | -0.2 | -1.9 | 0.05 |
| | 0.25 | -5.92 | 1733 | 1331-2454 | -0.7, -2.3 | -0.1 | -0.8 | 0.06 |
| | 0.75 | +5.93 | 1733 | 1331-2454 | +0.7, +2.3 | +0.1 | +0.8 | 0.02 |
| | 1 | +11.83 | 1733 | 1331-2454 | +1.7, +4.8 | +0.2 | +1.9 | 0.04 |

At mid 0.5 all three are flat to within 0.07 dB. "At" is the multitone
frequency with the largest gain (tones are about 0.1 octave apart there), and
"half-gain band" is where the curve is at least half its peak in dB, at the
multitone's resolution. The peaks read about 0.2 dB short of 12 because the
true peak falls between tones; the model peaks at exactly ±12 dB on 750,
1160 and 1800 Hz.

- **The mid control does what the code says**, to within 0.07 dB. Cut and
  boost are mirror images (the RBJ peaking filter is symmetric in dB).
- **The three positions are distinct:** each reaches its neighbours at
  4.8 dB of a 12 dB boost.

### Why Q 1.4

The SW1 frequencies are 0.63 octave apart, so the Q decides how far they
overlap. From the model (not measured), a +12 dB boost at 1160 Hz:

| Q | half-gain width | at 750 Hz | at 1800 Hz | at 250 Hz | at 4 kHz |
|--:|-------:|------:|------:|------:|------:|
| 0.7 | 1.9 octaves | +8.3 dB | +8.2 dB | +1.4 dB | +2.3 dB |
| 1.0 | 1.4 | +6.5 | +6.5 | +0.7 | +1.3 |
| **1.4 (used)** | **1.0** | **+4.8** | **+4.7** | **+0.4** | **+0.7** |
| 2.0 | 0.7 | +3.1 | +3.1 | +0.2 | +0.4 |

At Q 0.7, SW1 would shift the emphasis rather than pick separate bands.

## Summary

All three EQ controls behave as written, to within 0.48 dB (tight, deep
in its stop band), 0.13 dB (tone) and 0.07 dB (mid) of DaisySP's equations
and `effect.cpp`'s mappings, in absolute level. Tight's top corner at 903 Hz
and tone not flat at 1 are choices to revisit only if playing suggests it.
