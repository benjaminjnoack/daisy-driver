# EQ profiles: tight, tone and mid

*Measured on Pedal-Overdrive, the project Daisy Driver was ported from
(d3c2255), with the same DSP and libraries. Commits and `bench/` paths
below are Pedal-Overdrive's; its captures are not in this repository.
"main.cpp" below is Pedal-Overdrive's; the same code is in Daisy
Driver's `effect.cpp`. Daisy Driver's mid is the Q 1.4, 750/1160/1800 Hz
version.*

Frequency responses of the three EQ controls, measured one at a time
with `scope.py response` (`flowerbox/tools/bench/`, method in
[flowerbox/docs/bench.md](../flowerbox/docs/bench.md#frequency-response)): W1 plays a multitone
(67 sines, 24 Hz-20 kHz, 150 mV peak, about 5.7 mV per tone) into J2,
and each curve is J3 with the effect on divided by J3 with the effect
off, which cancels the codec, the analog stages and the AD2. Drive 0
(0 dB into the clipper, so the path is linear at this level), mix 1
(wet only), level 0.5, and the other EQ controls flat (tight 0, tone 1,
mid 0.5), all set over J7 with SW2 on remote. Level matching is off
while measuring (`set match off`): with it on, its 10 Hz follower
tracks the multitone's 12.2 Hz envelope and corrupts strongly attenuated
tones (first tight run, `bench/2026-12-13-1546-j3-response-tight.csv`:
up to 11 dB off, different with each stimulus). With guitar, level
matching only adds a slowly varying overall gain on top of these
curves.

The model lines come from [eq_model.py](eq_model.py): DaisySP's filter
equations and main.cpp's knob mappings at 48 kHz. Plots by
[eq-profile.py](eq-profile.py).

## Tight (VR4)

Capture: `bench/2026-12-13-1611-j3-response-tight-nomatch.csv`
(firmware 00ff34e; laptop docked, J7 connected, Seed3 USB-C unplugged).

![Tight response at six settings, with the model](eq-tight.png)

| tight | nominal (main.cpp) | -3 dB, model | -3 dB, measured | largest difference from model |
|------:|---------:|---------:|---------:|------:|
| 0.0 | 20 Hz | below 24 Hz | below 24 Hz | 0.06 dB |
| 0.2 | 42 Hz | 43 Hz | 43 Hz | 0.08 dB |
| 0.4 | 87 Hz | 89 Hz | 89 Hz | 0.10 dB |
| 0.6 | 183 Hz | 188 Hz | 189 Hz | 0.24 dB (24 Hz) |
| 0.8 | 383 Hz | 405 Hz | 405 Hz | 0.39 dB (61 Hz) |
| 1.0 | 800 Hz | 904 Hz | 907 Hz | 0.59 dB (24 Hz) |

- **The tight control does exactly what the code says**, to within
  0.1 dB in the passband and 0.6 dB 30 dB down. No offset was fitted:
  the curves match the model in absolute level.
- It is a **first-order high-pass, 6 dB per octave**. The -3 dB point
  sits above the knob's nominal frequency at the top of its range (907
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

Capture: `bench/2026-12-13-1616-j3-response-tone-nomatch.csv`
(firmware d2d645f; same setup as tight). The fall below 60 Hz in every
curve is tight at 0 (20 Hz).

![Tone response at six settings, with the model](eq-tone.png)

| tone | nominal (main.cpp) | -3 dB, model | -3 dB, measured | 2 kHz | 4 kHz | 20 kHz | largest difference from model |
|-----:|-------:|-------:|-------:|------:|------:|------:|------:|
| 0.0 | 800 Hz | 798 Hz | 798 Hz | -8.6 dB | -14.1 dB | -25.6 dB | 0.26 dB |
| 0.2 | 1375 Hz | 1371 Hz | 1367 Hz | -4.9 | -9.7 | -20.6 | 0.10 dB |
| 0.4 | 2363 Hz | 2355 Hz | 2347 Hz | -2.3 | -5.8 | -16.0 | 0.08 dB |
| 0.6 | 4062 Hz | 4049 Hz | 4052 Hz | -1.0 | -2.9 | -11.6 | 0.06 dB |
| 0.8 | 6982 Hz | 6962 Hz | 6932 Hz | -0.4 | -1.3 | -7.6 | 0.06 dB |
| 1.0 | 12000 Hz | 11963 Hz | 11991 Hz | -0.1 | -0.5 | -4.6 | 0.07 dB |

(2, 4 and 20 kHz columns: measured, with tight's 20 Hz high-pass taken
out.)

- **The tone control does what the code says**, to within 0.26 dB
  everywhere, and its -3 dB points land on the nominal frequencies
  (DaisySP's Tone, unlike ATone, uses the coefficient formula that is
  exact for a one-pole low-pass).
- It is a **first-order low-pass, 6 dB per octave**, so even fully dark
  it is gentle: -8.6 dB at 2 kHz, where an overdrive's fizz lives. The
  knob is logarithmic in frequency (800 Hz to 12 kHz), so equal turns
  move the corner by equal musical intervals: about 0.2 per octave
  (0.256 exactly).
- **Fully bright is not flat:** -0.5 dB at 4 kHz, -2.4 dB at 10 kHz and
  -4.6 dB at 20 kHz. A guitar speaker rolls off above about 5 kHz
  anyway, so this matters little through an amp.

## Mid (VR5, SW1)

Captures (firmware d2d645f; same setup; SW1's frequency set over J7):
`bench/2026-12-13-1617-j3-response-mid-500hz-nomatch.csv`,
`bench/2026-12-13-1617-j3-response-mid-750hz-nomatch.csv`,
`bench/2026-12-13-1618-j3-response-mid-1200hz-nomatch.csv`.

![Mid response at five settings for each SW1 frequency, with the model](eq-mid.png)

Measured, with tight's 20 Hz high-pass and tone's 12 kHz low-pass taken
out (the curves above include them):

| SW1 | mid | peak | at | half-gain band | 250 Hz | 2 kHz | 4 kHz | largest difference from model |
|----:|----:|-----:|---:|------:|------:|------:|------:|------:|
| 500 Hz | 0 | -12.00 dB | 513 Hz | 256-940 Hz | -5.8 | -1.8 | -0.5 | 0.06 dB |
| | 0.25 | -6.02 | 513 | 256-940 | -2.9 | -0.8 | -0.2 | 0.07 |
| | 0.75 | +6.00 | 513 | 281-940 | +2.8 | +0.8 | +0.2 | 0.07 |
| | 1 | +11.99 | 513 | 281-940 | +5.7 | +1.8 | +0.5 | 0.10 |
| 750 Hz | 0 | -12.01 | 781 | 391-1453 | -3.0 | -3.6 | -1.0 | 0.07 |
| | 0.25 | -6.00 | 781 | 391-1331 | -1.4 | -1.7 | -0.4 | 0.07 |
| | 0.75 | +6.00 | 720 | 391-1453 | +1.4 | +1.7 | +0.4 | 0.12 |
| | 1 | +11.97 | 720 | 391-1453 | +3.0 | +3.6 | +1.0 | 0.11 |
| 1200 Hz | 0 | -12.02 | 1221 | 659-2246 | -1.3 | -7.5 | -2.4 | 0.09 |
| | 0.25 | -6.01 | 1221 | 659-2246 | -0.6 | -3.8 | -1.1 | 0.09 |
| | 0.75 | +6.00 | 1221 | 659-2246 | +0.6 | +3.8 | +1.1 | 0.09 |
| | 1 | +12.00 | 1221 | 659-2246 | +1.3 | +7.5 | +2.4 | 0.07 |

At mid 0.5 all three are flat to within 0.09 dB. "At" is the nearest
multitone frequency to the peak (tones are about 0.1 octave apart there);
the model peaks exactly at 500, 750 and 1200 Hz. "Half-gain band" is
where the curve is at least half its peak in dB, at the multitone's
resolution.

- **The mid control does what the code says**, to within 0.12 dB:
  peaks of exactly ±6 and ±12 dB, cut and boost mirror images (the RBJ
  peaking filter is symmetric in dB), flat at the centre.
- **It is broad.** With Q 0.7 the half-gain band spans about 1.9
  octaves (the model gives 386-1453 Hz at 750 Hz). The three SW1
  frequencies are only 0.6-0.7 octave apart, so neighbouring settings
  overlap heavily: a +12 dB boost at 750 Hz is still +3.0 dB at 250 Hz
  and +3.6 dB at 2 kHz. SW1 shifts the emphasis rather than picking
  separate bands. A narrower Q or wider-spaced frequencies would make
  the positions more distinct, if that's wanted.

### Change: narrower and higher

On the user's request, SW1 now selects 750 Hz (blue), 1160 Hz (green,
the geometric middle) and 1800 Hz (red), and the Q is 1.4 instead of
0.7. The new frequencies keep the same ratio as before (2.4x, 0.63
octave between neighbours) and move the band up; the narrower Q is what
separates them. Predicted from the model for a +12 dB boost at 1160 Hz:

| Q | half-gain width | at 750 Hz | at 1800 Hz | at 250 Hz | at 4 kHz |
|--:|-------:|------:|------:|------:|------:|
| 0.7 (old) | 1.9 octaves | +8.3 dB | +8.2 dB | +1.4 dB | +2.3 dB |
| 1.0 | 1.4 | +6.5 | +6.5 | +0.7 | +1.3 |
| **1.4 (new)** | **1.0** | **+4.8** | **+4.7** | **+0.4** | **+0.7** |
| 2.0 | 0.7 | +3.1 | +3.1 | +0.2 | +0.4 |

Measured after the change (firmware c60d93a, 2026-12-13 16:30-16:31,
same setup; SW1's frequency set over J7):
`bench/2026-12-13-1630-j3-response-mid-q14-750hz-nomatch.csv`,
`bench/2026-12-13-1631-j3-response-mid-q14-1160hz-nomatch.csv`,
`bench/2026-12-13-1631-j3-response-mid-q14-1800hz-nomatch.csv`.

![Mid response at Q 1.4 for 750, 1160 and 1800 Hz, with the model](eq-mid-q14.png)

| SW1 | +12 dB peak (nearest tone) | half-gain band | at the other two positions | 250 Hz | 4 kHz | largest difference from model |
|----:|------:|------:|------:|------:|------:|------:|
| 750 Hz | +11.80 dB at 720 Hz | 549-1025 Hz | +4.9 (1160), +1.7 (1800) | +1.0 | +0.3 | 0.10 dB |
| 1160 Hz | +11.79 dB at 1111 Hz | 854-1587 Hz | +4.8 (750), +4.8 (1800) | +0.4 | +0.7 | 0.12 dB |
| 1800 Hz | +11.82 dB at 1733 Hz | 1331-2454 Hz | +1.7 (750), +4.8 (1160) | +0.2 | +1.9 | 0.10 dB |

Cuts mirror the boosts (-11.8 dB). The peaks read about 0.2 dB short
of 12 because the narrower peak falls between multitone frequencies;
the model, which matches every measured point to within 0.12 dB, peaks
at exactly ±12 dB on 750, 1160 and 1800 Hz. Each position now reaches
its neighbours at +4.8 dB instead of about +8 dB, as predicted.

## Summary

All three EQ controls behave as written, to within 0.6 dB (tight, deep
in its stop band), 0.26 dB (tone) and 0.12 dB (mid) of DaisySP's
equations and main.cpp's mappings, in absolute level. The mid's broad
Q was then narrowed to 1.4 and its frequencies moved to 750/1160/1800
Hz (measured, matches to 0.12 dB). Tight's top corner at 907 Hz and tone
not flat at 1 are choices to revisit only if playing suggests it.
