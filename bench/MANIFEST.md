# Bench captures

Screenshots and instrument files from measurements of this pedal, one row
per file. Every capture is committed here with its row; see the policy in
[flowerbox/CLAUDE.md](../flowerbox/CLAUDE.md#bench-captures) and
[flowerbox/docs/bench.md](../flowerbox/docs/bench.md).

**File names:** `YYYY-MM-DD-HHMM-<what>-<condition>.<ext>`, using the time
the instrument shows on the capture (or the file time when there is none),
e.g. `2026-12-13-0920-j3-bypass-1khz-150mv-docked.png`.

**Each row says:** the firmware commit; the instrument and its settings;
what is connected where (probe tips and grounds, jumpers, ×1/×10); the
kit's and the laptop's power and USB state; the signal applied; what the
capture shows; and the user's or our reading of it, saying which. Mark
anything not recorded at the time as such.

`flowerbox/tools/bench/scope.py` appends its rows under "Script captures
(scope.py)" below. Add a hand-written section (date, common setup, then a
table) for screenshots and other instrument files.

The 2026-12-14 06:56 and 07:55 captures were taken in the first
daisy-driver repository (a clone of flowerbox 35d3b96); the commits their
rows name (4c22883) are not in this history.

## Script captures (scope.py)

Rows appended by the script. "Setup" refers to the standard setup in
docs/bench.md unless it says otherwise; the
firmware column is the repo HEAD at capture time, not a check of what
was flashed, unless it says "reported over J7". Add knob positions
and readings to "Note".

| File | Firmware | Mode / signal | Capture | Results | Setup | Note |
|------|----------|---------------|---------|---------|-------|------|
| `2026-12-14-0656-j3-param-drive-150mv.csv`<br>`2026-12-14-0656-j3-param-drive-150mv.png` | flashed: daisy-driver 4c22883 built Dec 14 2026 06:54:06 (reported over J7) | param; drive 0..1 in 21 steps; W1 sine 1001.0 Hz 150 mV pk | 8192 samples at 100000 Hz per step, 0.5 s settle, range 5 V, DC, avg filter | THD 48.51% to 114.63% | standard (docs/bench.md) | First Daisy Driver drive sweep, same settings as Pedal-Overdrive 19bcd91's 150 mV run (notes/drive-curve.md): wet only, EQ flat, level matching on. Seed3 USB-C unplugged and RESET pressed after flashing (user, 2026-12-14 06:5x); J7 connected. Pedal state t=51863 mode=remote fx=on midf=750 match=on level=0.500 mix=1.000 drive=1.000 tight=0.000 mid=0.500 tone=1.000 \| phys fx=off midf=750 knobs=0.504,0.758,0.583,0.171,0.824,0.915 **No signal at J3 at any step** (0.3 mV rms, fundamental 0.1 mV, DC -5.8 mV; Pedal-Overdrive's J3 sat at +35 to +57 mV DC). Unsaved checks right after (06:57): the same with fx=off, so bypass is silent too, and CH2 with --ch2-ref also read about 0.3 mV. So W1 is not reaching the scope through the kit. Cause (user, 2026-12-14, before the 07:55 rerun): the probes were on backwards. Not a measurement of the drive; see the 07:55 row. |
| `2026-12-14-0755-j3-param-drive-150mv.csv`<br>`2026-12-14-0755-j3-param-drive-150mv.png` | flashed: daisy-driver 4c22883 built Dec 14 2026 06:54:06 (reported over J7) | param; drive 0..1 in 21 steps; W1 sine 1001.0 Hz 150 mV pk | 8192 samples at 100000 Hz per step, 0.5 s settle, range 5 V, DC, avg filter | THD 0.07% to 40.09% | standard (docs/bench.md) | Rerun of the 06:56 sweep after the user found the probes had been on backwards and checked the setup in WaveForms (user, 2026-12-14). Same settings as Pedal-Overdrive 19bcd91's 150 mV run (notes/drive-curve.md): wet only, EQ flat, level matching on. Seed3 USB-C unplugged; J7 connected. Pedal state t=76254 mode=remote fx=on midf=750 match=on level=0.500 mix=1.000 drive=1.000 tight=0.000 mid=0.500 tone=1.000 \| phys fx=off midf=750 knobs=0.504,0.758,0.583,0.171,0.824,0.915 |
| `2026-12-14-2002-j3-param-drive-150mv.csv`<br>`2026-12-14-2002-j3-param-drive-150mv.png` | flashed: daisy-driver 1eb5907 built Dec 14 2026 20:00:54 (reported over J7) | param; drive 0..1 in 21 steps; W1 sine 1001.0 Hz 150 mV pk | 8192 samples at 100000 Hz per step, 0.5 s settle, range 5 V, DC, avg filter | THD 0.07% to 40.11% | standard (docs/bench.md) | Repeat of the 07:55 sweep on the restarted repository (flowerbox 00fc206 submodule, settings in effect.cpp). Same settings: wet only, EQ flat, level matching on. J7 connected; Seed3 USB-C state not recorded. Pedal state t=59526 mode=remote fx=on midf=750 match=on level=0.500 mix=1.000 drive=1.000 tight=0.000 mid=0.500 tone=1.000 \| phys fx=off midf=1800 knobs=0.499,0.758,0.583,0.171,0.824,0.915 |
| `2026-12-14-2002-j3-mid-max-midf750-1khz-150mv.csv`<br>`2026-12-14-2002-j3-mid-max-midf750-1khz-150mv.png` | flashed: daisy-driver 1eb5907 built Dec 14 2026 20:00:54 (reported over J7) | capture; W1 sine 1001.0 Hz 150 mV pk | 8192 samples at 100000 Hz, range 5 V, DC, avg filter | DC +5.9 mV, pk +339/-340 mV, gain +7.07 dB, THD 0.03%, H2 -77 H3 -78 H4 -81 dBc | standard (docs/bench.md) | Setting check: mid +12 dB at midf=750, level matching off (set match off), drive 0, 1 kHz tone. Pedal state t=69600 mode=remote fx=on midf=750 match=off level=0.500 mix=1.000 drive=0.000 tight=0.000 mid=1.000 tone=1.000 \| phys fx=off midf=1800 knobs=0.499,0.758,0.583,0.171,0.824,0.915 |
| `2026-12-14-2002-j3-mid-max-midf1160-1khz-150mv.csv`<br>`2026-12-14-2002-j3-mid-max-midf1160-1khz-150mv.png` | flashed: daisy-driver 1eb5907 built Dec 14 2026 20:00:54 (reported over J7) | capture; W1 sine 1001.0 Hz 150 mV pk | 8192 samples at 100000 Hz, range 5 V, DC, avg filter | DC +5.9 mV, pk +473/-473 mV, gain +9.96 dB, THD 0.02%, H2 -82 H3 -77 H4 -83 dBc | standard (docs/bench.md) | Setting check: mid +12 dB at midf=1160, level matching off (set match off), drive 0, 1 kHz tone. Pedal state t=73395 mode=remote fx=on midf=1160 match=off level=0.500 mix=1.000 drive=0.000 tight=0.000 mid=1.000 tone=1.000 \| phys fx=off midf=1800 knobs=0.499,0.758,0.583,0.171,0.824,0.915 |
| `2026-12-14-2003-j3-mid-max-midf1800-1khz-150mv.csv`<br>`2026-12-14-2003-j3-mid-max-midf1800-1khz-150mv.png` | flashed: daisy-driver 1eb5907 built Dec 14 2026 20:00:54 (reported over J7) | capture; W1 sine 1001.0 Hz 150 mV pk | 8192 samples at 100000 Hz, range 5 V, DC, avg filter | DC +5.9 mV, pk +221/-221 mV, gain +3.33 dB, THD 0.08%, H2 -64 H3 -72 H4 -74 dBc | standard (docs/bench.md) | Setting check: mid +12 dB at midf=1800, level matching off (set match off), drive 0, 1 kHz tone. Pedal state t=77130 mode=remote fx=on midf=1800 match=off level=0.500 mix=1.000 drive=0.000 tight=0.000 mid=1.000 tone=1.000 \| phys fx=off midf=1800 knobs=0.499,0.758,0.583,0.171,0.824,0.915 |
| `2026-12-14-2003-j3-mid-max-midf1160-match-on-1khz-150mv.csv`<br>`2026-12-14-2003-j3-mid-max-midf1160-match-on-1khz-150mv.png` | flashed: daisy-driver 1eb5907 built Dec 14 2026 20:00:54 (reported over J7) | capture; W1 sine 1001.0 Hz 150 mV pk | 8192 samples at 100000 Hz, range 5 V, DC, avg filter | DC +6.1 mV, pk +152/-152 mV, gain +0.11 dB, THD 0.10%, H2 -76 H3 -61 H4 -80 dBc | standard (docs/bench.md) | Setting check: as the match=off midf=1160 capture but level matching on. Pedal state t=80879 mode=remote fx=on midf=1160 match=on level=0.500 mix=1.000 drive=0.000 tight=0.000 mid=1.000 tone=1.000 \| phys fx=off midf=1800 knobs=0.499,0.758,0.583,0.171,0.824,0.915 |
