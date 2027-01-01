# daisy-driver status

The dated log of what was tried on hardware, oldest first: the firmware
commit, what was tried and what happened, with links to the captures in
[bench/](bench/MANIFEST.md).

The first three entries are from the first daisy-driver repository, a
clone of flowerbox 35d3b96; its commits (57f22f8, 4c22883) are not in this
history. This repository restarted it on flowerbox as a submodule.

- 2026-12-14: started from flowerbox 35d3b96 with the overdrive
  DSP in `effect.cpp` (57f22f8). Builds; FLASH 106352 B (81%).
- 2026-12-14 06:54: 4c22883 flashed over DFU; after RESET, J7 enumerated
  and `id` reported `daisy-driver 4c22883`. The `get` line carries
  `midf=` and `match=`, and every `set` (knobs, fx, midf) was accepted.
- 2026-12-14 07:55, first drive sweep (`scope.py param`, drive 0-1 in 21
  steps, 1 kHz 150 mV into J2, wet only, EQ flat, level matching on, all
  set over J7): 1% THD at drive 0.30, 10% at 0.48, 30% at 0.64,
  saturating at 40%; gain -0.59 to +0.13 dB. J3 sat at +7.5 mV DC,
  against +40 to +57 mV on the same
  [kit](https://daisy.audio/products/seed3-development-kit-pedal) the day before
  ([flowerbox/docs/pedal-kit.md](flowerbox/docs/pedal-kit.md#on-the-bench));
  cause not known.
  [`bench/2026-12-14-0755-j3-param-drive-150mv.csv`](bench/2026-12-14-0755-j3-param-drive-150mv.csv)
  ([plot](bench/2026-12-14-0755-j3-param-drive-150mv.png),
  [manifest](bench/MANIFEST.md)). An earlier run at 06:56 read no
  signal because the probes were on backwards (user); kept in the
  manifest.
- 2026-12-14: restarted on flowerbox 00fc206 as its submodule. The DSP in
  `effect.cpp` is unchanged; SW1's mid frequency and the `match` test
  switch became flowerbox settings, LED2 moved into `UpdateUi`. Builds;
  FLASH 107236 B (82%).
- 2026-12-14 20:00: 1eb5907 (FLASH 107228 B) flashed over ROM DFU (usual
  `Error 74`), RESET (user). Over J7, SW2 already on remote: `id` reports
  `daisy-driver 1eb5907`; the `state` line has the same form as on 4c22883
  (`midf=`, `match=` before the knobs, `midf=` in the physical part);
  `help` lists `set midf 750|1160|1800` and `set match off|on`; `set midf`,
  `set match`, `set fx` and the knobs work, and a bad `midf` or `match`
  value or an unknown name gets `err`.
- 2026-12-14 20:02, drive sweep repeated with the 07:55 settings (1 kHz
  150 mV, wet only, EQ flat, matching on): 1% THD at drive 0.30, 10% at
  about 0.48, 30% at about 0.64, 40.1% at full drive; gain -0.60 to
  +0.12 dB. The same as 07:55.
  [`bench/2026-12-14-2002-j3-param-drive-150mv.csv`](bench/2026-12-14-2002-j3-param-drive-150mv.csv)
  ([plot](bench/2026-12-14-2002-j3-param-drive-150mv.png)).
- 2026-12-14 20:02-20:03, the settings reach the DSP: mid +12 dB, drive 0,
  1 kHz 150 mV, `match off`: gain +7.07 dB at `midf 750`, +9.96 dB at
  1160, +3.33 dB at 1800, against +7.03 / +9.89 / +3.27 dB from the RBJ
  peaking filter at Q 1.4 plus the +0.11 dB bypass gain. With `match on`
  at 1160 the gain is +0.11 dB: Balance restores the dry level.
  [`…midf750…`](bench/2026-12-14-2002-j3-mid-max-midf750-1khz-150mv.csv),
  [`…midf1160…`](bench/2026-12-14-2002-j3-mid-max-midf1160-1khz-150mv.csv),
  [`…midf1800…`](bench/2026-12-14-2003-j3-mid-max-midf1800-1khz-150mv.csv),
  [`…midf1160-match-on…`](bench/2026-12-14-2003-j3-mid-max-midf1160-match-on-1khz-150mv.csv),
  [manifest](bench/MANIFEST.md).
- 2026-12-14, user, after the 20:03 captures: with SW2 on local, LED1
  follows SW3. (In remote mode it follows `set fx`, as designed; that is
  what looked like SW3 no longer driving it.) A `get` at t=209 s, back in
  remote, read `phys midf=750` where every earlier one read 1800, so SW1
  had been moved; which lever direction that was is not recorded.
- 2026-12-14, user: in local mode LED2 follows SW1 through its three
  positions. The colour at each position and SW1's lever directions were
  not recorded; the mapping (blue 750 Hz, green 1160 Hz, red 1800 Hz) is
  the same code as on 4c22883.
- 2026-12-14 20:39-20:41: cad2e41 (FLASH 107284 B) flashed, RESET, SW2
  on remote (user). SW4 now gates VR1: a `trim` setting, off after
  reset (0 dB, VR1 ignored), toggled by each SW4 press. Over J7: `id`
  reports `daisy-driver cad2e41`, `get` reads `trim=off` after reset in
  both the values in effect and the physical part, `help` lists
  `set trim off|on`, and `set trim` works. Level stepped 0, 0.25, 0.5,
  0.75, 1 (1 kHz 150 mV, wet only, drive 0, EQ flat, matching on): with
  `trim off` the gain stays at +0.11 to +0.12 dB at every step; with
  `trim on` it is -11.91, -5.89, +0.11, +6.11, +12.11 dB, i.e.
  -12/-6/0/+6/+12 dB plus the usual +0.11 dB.
  [`…trim-off…`](bench/2026-12-14-2040-j3-param-level-trim-off-150mv.csv),
  [`…trim-on…`](bench/2026-12-14-2041-j3-param-level-trim-on-150mv.csv),
  [manifest](bench/MANIFEST.md). A first run at 20:39 read no signal
  until the wiring was fixed (user); kept in the manifest. Pressing SW4
  by hand is not yet checked.
- 2026-12-15 07:48: 851b1db (flowerbox cc0bf75, control reading moved
  into `ReadControls()`) flashed, board in remote mode (user). `id`
  reports `daisy-driver 851b1db`. Drive sweep with the 20:02 settings
  (1 kHz 150 mV, wet only, EQ flat, matching on, trim off; drive 0-1 in
  21 steps over J7): 1.09% THD at drive 0.30, 12.5% at 0.50, 31.2% at
  0.65, 39.9% at full drive, within 0.3 points of 20:02 at every step.
  Gain +0.20 to -0.52 dB, 0.08-0.09 dB above 20:02 at every step, the
  same shift as the flowerbox passthrough that morning: the probes now
  go to the wires of cut guitar-cable ends in J2/J3 instead of being
  clipped to the jacks (changed late on 2026-12-14, after the 20:41
  captures; user). Gain is comparable only within one setup
  (flowerbox docs/bench.md "Standard setup").
  [`bench/2026-12-15-0748-j3-param-drive-150mv.csv`](bench/2026-12-15-0748-j3-param-drive-150mv.csv)
  ([plot](bench/2026-12-15-0748-j3-param-drive-150mv.png)),
  [manifest](bench/MANIFEST.md).
- 2026-12-15 16:53: 17d68f3 (flowerbox 0ffe7cd: the `cpu` command)
  flashed over ROM DFU after BOOT+RESET (user; usual `Error 74`), J7 back
  after RESET (user), board in remote mode. `id` reports
  `daisy-driver cfea9ac-dirty`: `update.sh` built the binary before it
  committed the move, so the code is 17d68f3's but the id is the parent's
  (fixed in flowerbox a466565). **CPU load**, `cpu` after `cpu reset` and
  2 s, wet only, EQ flat, matching on, trim off: drive 1, fx on: mean
  15,893 cycles per block (3.31%), max 16,831, the effect's share 14,353;
  drive 0: 15,713 (3.28%); fx off at drive 1: 15,864 (3.31%), the same as
  on, since the effect runs in bypass too. `period` 479,820-479,934. So
  the overdrive uses about 3.3% of the block, the effect itself about
  3.0%. Drive sweep with the 07:48 settings (1 kHz 150 mV, drive 0-1 in
  21 steps over J7): THD 1.09% at drive 0.30, 12.46% at 0.50, 31.22% at
  0.65, 39.92% at full drive; gain +0.21 to -0.50 dB. The same as 07:48
  within 0.07 points of THD and 0.02 dB at every step. The manifest row carries the
  `cpu` line.
  [`bench/2026-12-15-1654-j3-param-drive-150mv-cpu.csv`](bench/2026-12-15-1654-j3-param-drive-150mv-cpu.csv)
  ([plot](bench/2026-12-15-1654-j3-param-drive-150mv-cpu.png)),
  [manifest](bench/MANIFEST.md).
- 2026-12-25 13:45-13:48: **runs from SRAM under the Daisy Bootloader**
  (v6.4 extdfu-2000ms). 66ccacb (flowerbox 2cbeaa3) built with
  `APP_TYPE=BOOT_SRAM` (108048 bytes, 22% of 480 KB; 66.5 KB of 128 KB DTCM),
  flashed over J7 with the `bootloader` command, no buttons. `id` reports
  `daisy-driver 66ccacb ... app=sram`; `set midf`, `trim`, `match` and a bad
  value behave as before. Drive sweep with the 2026-12-15 16:54 settings
  (1 kHz 150 mV, wet only, EQ flat, matching on, trim off; 21 steps over
  J7): THD 1.10% at drive 0.30, 12.46% at 0.50, 31.21% at 0.65, 40.05% at
  full drive, gain +0.20 to -0.50 dB, within 0.22 points of THD and 0.01 dB
  of that internal-flash run at every step. **CPU** at drive 1, fx on: mean
  15,567 cycles per block (3.24%), max 16,105, against 15,893 and 16,831
  from internal flash. Not checked: the knobs, SW1, SW3 and SW4 by hand, a
  power cycle, playing a guitar through it, and 66ccacb's internal-flash
  build (built, 82%, not flashed).
  [`bench/2026-12-25-1347-j3-param-drive-150mv-boot-sram.csv`](bench/2026-12-25-1347-j3-param-drive-150mv-boot-sram.csv)
  ([plot](bench/2026-12-25-1347-j3-param-drive-150mv-boot-sram.png)),
  [manifest](bench/MANIFEST.md).
- 2026-12-25, between 13:48 and 13:58, by hand (user): with the SRAM build
  above (66ccacb), the hand controls work and a cold start works. This is
  the first check of SW4 by hand. Not played with a guitar in this build.
- 2026-12-25 13:58-14:00: 87b9ab6 (same code as 66ccacb) built for
  internal flash, the default (108032 bytes, 82%), and flashed over ROM DFU
  (user entered DFU; usual `Error 74`), J7 back after RESET (user). This
  replaced the Daisy Bootloader. `id` reports `daisy-driver 87b9ab6 ...
  app=flash`, and `bootloader` is refused with `err`, as intended. Quick
  drive check with the 13:47 settings: THD 0.07% at drive 0, 12.46% at
  0.50, 39.96% at full drive; gain +0.20, +0.13, -0.51 dB: the same as from
  SRAM. **CPU** at drive 1: mean 15,509 cycles per block (3.23%), max
  16,850. So the two builds cost the same on average; the difference from
  2026-12-15 is not due to SRAM. Hand controls not repeated on this build.
  Left on the board.
  [`bench/2026-12-25-1359-j3-param-drive-150mv-internal-flash.csv`](bench/2026-12-25-1359-j3-param-drive-150mv-internal-flash.csv)
  ([plot](bench/2026-12-25-1359-j3-param-drive-150mv-internal-flash.png)),
  [manifest](bench/MANIFEST.md).
- 2026-12-25 14:12: f153c18 (flowerbox c6e3f5d: SRAM is now the default
  build) flashed over J7 without buttons. `id` reports `app=sram`. Quick
  drive check with the 13:47 settings: THD 0.07% at drive 0, 12.46% at 0.50,
  40.06% at full drive; gain +0.20, +0.13, -0.51 dB; unchanged.
  [`bench/2026-12-25-1412-j3-param-drive-150mv-default-sram.csv`](bench/2026-12-25-1412-j3-param-drive-150mv-default-sram.csv)
  ([plot](bench/2026-12-25-1412-j3-param-drive-150mv-default-sram.png)),
  [manifest](bench/MANIFEST.md).
- 2026-12-25 15:00-15:14: **bench tests added: `make test`** (`tests/`,
  flowerbox 137f320). The effect is unchanged since f153c18. Standard setup,
  J7 connected, all set over J7, no buttons. b3d7c0e: 42 passed in 49 s after
  a 3.8 s flash. 1 kHz 150 mV: THD 0.08% at drive 0, 1.09% at 0.30, 12.47% at
  0.50, 31.22% at 0.65, 39.96% at full drive, with the gain 0 to -0.70 dB
  from bypass: the same as the sweeps at 13:47 and 14:12. Trim -12.02 and
  +11.99 dB at the ends of `level`, nothing with the trim off. Tight, tone
  and mid within 0.08 dB of `notes/eq_model.py`, down to -20 dB. New: with no
  input, full drive raises J3's noise by only 9% over bypass (0.21 mV rms,
  20 Hz-20 kHz). Load 3.24%.
  **The tests can fail:** builds with 54 dB of drive instead of 60, with
  level matching never applied, and with a mid Q of 1.2 each failed the tests
  meant to catch them (not committed). Not checked: the controls by hand, the
  LEDs, a cold start, and playing a guitar. Left on the board: b3d7c0e.
  [`bench/2026-12-25-1513-test-results.csv`](bench/2026-12-25-1513-test-results.csv),
  [manifest](bench/MANIFEST.md).
- 2026-12-25 19:34-19:37: **drive and EQ sweeps for the design notes.**
  facb221 flashed over J7 without buttons (it replaced verb-garden
  c8e4f2b). Standard setup, all set over J7, trim off. Bypass before the
  sweeps: +0.20 dB, THD 0.08%, DC -2.4 mV at J3.
  Drive 0-1 in 21 steps at seven levels from 20 mV to 1 V, level matching
  on: 1% to 30% THD takes 0.34-0.37 of the knob at every level, and the
  gain stays within -0.73 to 0 dB of bypass
  ([notes/drive-curve.md](notes/drive-curve.md)). Tight, tone and mid with
  matching off: within 0.48, 0.13 and 0.07 dB of `notes/eq_model.py` over
  24 Hz-20 kHz; tight's 0.48 dB is 27 dB down
  ([notes/eq-profile.md](notes/eq-profile.md)). Captures:
  `bench/2026-12-25-1935-*` to `bench/2026-12-25-1937-*`,
  [manifest](bench/MANIFEST.md).
- 2026-12-25 19:40, **moved to flowerbox 77d63be** and rewrote the design
  notes from the sweeps above; only comments changed in the code. 0d0246a
  flashed over J7, `make test`: 42 passed in 49 s. Not checked: the
  controls by hand, the LEDs, a cold start, and playing a guitar. Left on
  the board: 0d0246a.
- 2026-12-26, user, by ear: **`set match off` into an amp is dangerously
  loud.** Pedal in front of a 35 W solid-state amp (not in the FX loop),
  master at about 8:00, SW2 on remote with J7 connected. With matching off a
  constant tone came through at once (pitch not known); with the amp muted
  for the switch, it "screamed as though at max volume" when unmuted. Not
  recorded: the firmware's `id`, the knob values, what was on the input, the
  level at J3. Likely reason, not measured: with up to 60 dB of drive, noise
  or feedback can reach the clipper's limit, which is digital full scale,
  about 2.9 V peak at J3 (`flowerbox/docs/pedal-kit.md`), and only level
  matching turns that down. Bench only from now on. The test was meant to
  find the "warble" heard next to a BOSS OD-3 on 2026-12-14; no result.
- 2026-12-26, **output capped while level matching is off; not flashed or
  measured yet.** The board was last reported connected to an amp, so
  nothing was sent to it. Matching off now undoes the drive gain, down to a
  clipped signal of about 150 mV peak, with a hard limit at 0.6 V. Checked
  by running `effect.cpp` on the computer (2.94 V = full scale): at drive 1
  with 150 mV in, 0.15 V peak against 2.94 V before; over 64,152
  combinations of input, frequency, drive, mid, trim, SW1 and mix, never
  above 0.6 V. With matching on, the figures are identical to before. The
  SRAM build compiles (22%). To do on the bench with no amp connected:
  `make test`, which has a new test for the cap.
- 2026-12-26 09:05-09:08, **output cap flashed and tested**: 0fbf84d over J7,
  on the bench, no amp (user). `make test`: 45 passed in 54 s. Drive 1,
  matching off, 150 mV in: 0.168 V peak at J3 with the EQ flat, 0.160 V with
  mid +12 dB, the same with the trim at +12 dB. With matching on, drive, trim,
  EQ and load are as on 2026-12-25.
  [`bench/2026-12-26-0906-test-results.csv`](bench/2026-12-26-0906-test-results.csv)
  **Looked for the tone from the amp:** no input, matching off, W1 idle on
  J2. At the knobs' positions that morning (drive 0.99, mid 0.85, tight 0.51,
  tone 0.49) J3 has 2.8 mV rms, 6.7 mV at full drive with the EQ flat. That
  is noise with no strong tone. In a mean of 24 spectra (not saved) at the
  flat setting, faint lines stand 4-7 dB above the noise at multiples of
  about 1 kHz (4001.5, 5002, 6001, 7002, 8003, 9001.5 Hz, bins 2.4 Hz apart),
  0.1-0.3 mV each. That fits the audio block rate, 48014 / 48 = 1000.3 Hz;
  USB's 1 kHz frames are not ruled out. Without the cap, 2.8 mV would have
  been about 140 mV rms (calculated), a little above playing level, so bench
  noise alone doesn't explain the scream. What was on J2 at the amp is not
  recorded.
  [as played](bench/2026-12-26-0907-j3-idle-match-off-as-played.png),
  [flat](bench/2026-12-26-0907-j3-idle-match-off-flat.png),
  [manifest](bench/MANIFEST.md). Left on the board: 0fbf84d, matching on,
  drive 1 and EQ flat over J7. Not checked: the controls by hand, playing.
- 2026-12-26, user, **the order of events at the amp that morning**
  (corrects the two entries above, which treat the tone and the scream as
  one sound). Only a guitar was on the input, d58ecaf on the board.
  1. Pedal in front of the amp, played normally for a while.
  2. High drive and boosted mid set (drive 0.99, mid 0.85, tight 0.51, tone
     0.49, read over J7 at 09:05).
  3. Amp muted by switching to its dirty channel, at volume 0 and gain 0.
  4. USB cable connected to the pedal.
  5. `set match off`: a **quiet tone** at once, through the muted channel, no
     louder than single-coil hum at the usual 8:00 volume.
  6. Unmuted, guitar in hand: **"insanely loud distortion, screaming high
     gain", like a Marshall stack at 10**.

  The scream needs no tone to explain it: at drive 1 the old firmware put
  3 mV from a guitar out at 2.3 V peak (calculated), so string noise, hum or
  feedback was enough. The quiet tone's source is still open; the guitar
  and amp were not part of the 09:07 bench captures.
- 2026-12-26 09:16-09:18, **looked for the "warble"** the user heard next to
  a BOSS OD-3 on 2026-12-14 (worse with drive and with mid boost). 0fbf84d,
  bench, no amp, 150 mV peak in, tight 0.51, tone 0.49, midf 1160. Two
  effects measured; which one is the warble is not settled.
  **Level matching passes beating on.** Two tones 4 Hz apart (levels 1 and
  0.7) at drive 0.99: J3's level swings 11.6 dB with matching on and 0.2-0.5
  dB with it off, against 14.9 dB in bypass. At 8 Hz 8.1 dB, at 16 Hz 4.7
  dB. Mid boost doesn't change it. A fifth 8 Hz out of tune: about 1 dB
  either way.
  **The clipper aliases at high drive.** Single tones: nothing above the
  floor up to drive 0.7. At 0.99 the strongest line off the harmonics is -62
  to -65 dBc for a 330 Hz tone, -36 to -45 at 659 Hz, -32 to -39 at 879 Hz
  and -27 to -38 at 1318 Hz, at the predicted fold-back frequencies from
  659 Hz up. Matching makes no difference. Mid boost can raise single lines
  (659 Hz: -44.8 to -36.3 dBc from flat to +12 dB) but not always.
  Not measured: the OD-3 with the same signals, a guitar, drive between 0.7
  and 0.99.
  [`notes/warble.py`](notes/warble.py), [`notes/aliasing.py`](notes/aliasing.py),
  [plot](bench/2026-12-26-0916-j3-warble.png),
  [aliasing figures](bench/2026-12-26-0917-j3-aliasing-figures.csv),
  [manifest](bench/MANIFEST.md).
- 2026-12-26 09:33, **guitar in J2 on the bench, not played** (user plugged
  it in; no amp, 0fbf84d). The pickup brings in mains hum: in bypass the
  strongest line at J3 is 540 Hz (9 x 60 Hz) at 0.18 mV peak, then 60 Hz at
  0.15 mV. With matching off and full drive, 540 Hz is 10.3 mV with the
  output cap, about 0.2 V without it (calculated). Neither 540 Hz nor any
  other mains line stood out at 09:07 without the guitar. So the quiet tone
  heard at the amp that morning was probably this hum; its pitch there was
  not measured. Recorded with the new [`notes/record.py`](notes/record.py):
  bypass (`bench/2026-12-26-0933-j3-guitar-idle-bypass.wav`),
  matching off, full drive (`bench/2026-12-26-0933-j3-guitar-idle-match-off-drive-max.wav`),
  [manifest](bench/MANIFEST.md).
- 2026-12-26 09:37-09:38, **four 10 s takes of the dry guitar** (bypass,
  0fbf84d, bench, no amp), then rendered on the computer through
  `effect.cpp` as it is and with two possible warble fixes
  ([`notes/render.py`](notes/render.py); drive 0.99, mid 0.85, tight 0.51,
  tone 0.49). The user says the guitar was at volume 10 on the neck single
  coil at 09:33. Calculated, not measured on the pedal:
  - Aliasing on real playing is weaker than single tones suggested: the part
    8x oversampling removes is typically 60-63 dB below the sound in 100 ms
    stretches, and 33-40 dB below in the worst one of each take. (The
    figure's floor at drive 0.3 is -112 dB.)
  - The level's movement faster than about 2 Hz is 2.8-4.8 dB, picking
    included. Slowing the matching from 10 Hz to 1 Hz takes 0.2-0.6 dB off;
    oversampling takes off nothing.
  Not yet compared by ear.
  chords (`bench/2026-12-26-0937-j3-guitar-open-chords.wav`),
  two strings (`bench/2026-12-26-0937-j3-guitar-two-strings-beating.wav`),
  bends (`bench/2026-12-26-0937-j3-guitar-high-bends.wav`),
  warble (`bench/2026-12-26-0938-j3-guitar-warble-licks.wav`),
  [manifest](bench/MANIFEST.md).
- 2026-12-26 09:48-09:50, **four takes of one open chord** (user; dry, in
  bypass, 0fbf84d, guitar at volume 10 on the neck single coil, no amp), to
  replace the mixed takes of 09:37. The partials fit an open G. Takes 3 and 4
  have a single clean strum; 1 and 2 have a small second onset.
  Rendered through `effect.cpp` on the computer (tight 0.51, tone 0.49), the
  ringing chord's level (0.6-3.1 s after the strum) moves by 0.1 dB rms at
  2-15 Hz in every version, the same as the dry guitar. In bands: 60-350 Hz
  goes from 0.1 dB dry to 0.3 dB at drive 0.99 and mid 0.85, with matching on
  or off; 800-1700 Hz and 2-5 kHz stay at 0.4-0.9 dB, dry 0.4-0.6 dB. Neither
  oversampling nor slower matching changes that. So on this chord nothing
  measured so far accounts for a warble. Aliasing removed by oversampling:
  -65 to -67 dB. The band script was not kept. Not yet compared by ear.
  Takes 1 (`bench/2026-12-26-0948-j3-guitar-open-chord-take1.wav`),
  2 (`bench/2026-12-26-0949-j3-guitar-open-chord-take2.wav`),
  3 (`bench/2026-12-26-0949-j3-guitar-open-chord-take3.wav`),
  4 (`bench/2026-12-26-0949-j3-guitar-open-chord-take4.wav`),
  [manifest](bench/MANIFEST.md).
- 2026-12-26: the guitar recordings above (`bench/*.wav`) are kept only on
  the computer that made them, not in git (user). Their manifest rows are
  in git.
- 2026-12-26, user: not sure a single chord brought the warble out before,
  and hasn't heard it on single notes. So at 10:08-10:10 **four takes of a
  progression**, open G, Cadd9, open D (dry, bypass, 0fbf84d, no amp;
  `bench/2026-12-26-1008-*` and `1009-*`, local only,
  [manifest](bench/MANIFEST.md)). Strummed throughout, 65-72 mV rms against
  14-27 mV for the single chord. Rendered through `effect.cpp` on the
  computer, tight 0.51, tone 0.49, means of the four takes; movement is dB
  rms at 2-15 Hz, strums included, 1.2-1.5 dB for the dry guitar:

  | Drive, mid flat | Output, matching on | Output, matching off | Matching's gain | Its gain at 1 Hz | Aliasing |
  |---|---|---|---|---|---|
  | 0.30 | 1.4 | 1.3 | 0.1 | 0.1 | -118 dB |
  | 0.50 | 1.3 | 0.9 | 0.5 | 0.2 | -108 dB |
  | 0.70 | 1.2 | 0.2 | 1.1 | 0.4 | -74 dB |
  | 0.99 | 1.2 | 0.1 | 1.2 | 0.5 | -40 dB |

  Both suspects grow with drive. Mid boost changes neither by more than 0.1
  dB (matching) or 1 dB (aliasing), so nothing here explains why it makes
  the warble worse. The analysis script was not kept. Not yet compared by ear.
- 2026-12-26, user, after hearing the take 2 renders on the computer: not
  much difference between them, except `5-no-matching`, which has "a nasty
  buzzing in the background". The user wants to go back to the amp.
- 2026-12-26 13:01, **441c4d4 flashed** (`effect.cpp` as in 0fbf84d) and
  checked for an amp, no amp connected:
  - **Restarting is the danger.** Recorded through `make flash`, J3 gave
    bursts of at least 2.78 V, full scale
    (`bench/2026-12-26-1301-j3-flash-restart-bursts.png`,
    [manifest](bench/MANIFEST.md)). The amp must be off for any restart,
    flash or power change. Power on and off were not measured.
  - No signal, matching on, drive 1, mid +12 dB, trim off and +12 dB, tight
    at both ends: 1.0-1.4 mV peak, as in bypass (1.0). Every setting switched
    over J7 at drive 1, trim +12 dB: at most 34.5 mV.
  - Simulated only: `effect.cpp`, matching on, trim off, nine guitar takes
    at 216 settings: loudest 50 ms at most 1.1 dB above the dry guitar,
    peaks at most 5.3 dB above (0.89 V). Trim adds up to 12 dB. Scripts not
    kept.
  - **Not yet measured: the output while playing** with the effect on. W1 is
    not on J2, so the bench tests were not run on this build.
- 2026-12-26 13:15, 441c4d4, no amp: **no louder than bypass while playing.**
  Guitar on the humbucker, volume 10, strummed as hard as the user could:
  about as loud as this guitar gets (user), so close to a worst case for
  the input. It is not a comparison of pickups: the earlier neck single
  coil takes were not played that hard. At the user's knob settings but with
  the mid at 1800 Hz (LED2 cue): 184 mV rms with the effect on, 180 in
  bypass straight after; loudest 50 ms 321 and 331 mV; peak 0.69 and
  1.28 V. Guitar connected, not played, effect on: 3.0 mV peak
  (`bench/2026-12-26-1315-j3-guitar-humbucker-on-then-bypass.wav`, local only, [manifest](bench/MANIFEST.md)). Remote mode;
  local mode and power on/off not measured.
- 2026-12-26, user, DD in front of the amp: thinks the "warble" is the level
  matching, and "hesitation" is a better word. Easiest to bring out by
  changing the guitar's output quickly: strumming a chord heavily but
  slowly, or varying how hard the chords of a progression are strummed. No
  sure method yet.
  Simulated afterwards (`effect.cpp` on the computer, drive 0.993, tight
  0.514, mid 0.847, tone 0.491; a synthetic chord whose level jumps; script
  not kept). Output level against where it settles, dB:

  | Jump | Version | 0-10 ms | 10-20 | 20-30 | 30-50 | 50-80 | 80-120 |
  |---|---|---|---|---|---|---|---|
  | +12 dB | as it is | -4.1 | -1.6 | -0.5 | -0.3 | -0.1 | 0 |
  | +12 dB | matching at 1 Hz | -9.9 | -8.1 | -6.0 | -5.4 | -4.0 | -2.8 |
  | -12 dB | as it is | +10.1 | +7.9 | +4.5 | +3.3 | +0.9 | +0.1 |
  | either | matching off | 0 | 0 | 0 | 0 | 0 | 0 |

  So slower matching would make a hesitation worse. Planned by the user: a
  loop recorded on a BOSS RC-1, played into both DD and the OD-3.
- 2026-12-26, user: the RC-1 loop won't work, as the RC-1 loses it when
  powered off. Agreed to try a level knob instead of matching, switched
  with SW4 so the two can be compared by ear.
- 2026-12-26, **`vol` setting on SW4, replacing the trim: written and
  simulated, not flashed or measured** (`effect.cpp` on the computer;
  scripts not kept):
  - `vol matched`, and matching off, give exactly the output of 441c4d4 in
    18 runs with a guitar take.
  - `vol knob` never passed 0.600 V over 52,488 combinations of settings,
    level and signal, up to a full-scale input.
  - The jumps of +12 and -12 dB simulated above settle at once with the knob
    (at most 0.1 dB off), against up to 4.2 and 10.1 dB with matching.
  - Loudness changes with drive and playing, as expected. Knob at noon,
    drive 1, mid 0.847: +15.2 dB rms against the dry guitar for a gentle open
    chord (25 mV rms), +1.4 dB for the hardest strums (179 mV rms).
  - Hum: the idle guitar's 0.24 mV rms becomes 10.7 mV with the knob at
    noon and drive 1, 1.3 mV at drive 0.7, 0.3 mV at 0.5. Matched: 0.24.
- 2026-12-26 14:21-14:25, **level knob flashed and measured**, standard
  setup, no amp. 2e946be: 44 passed, 4 failed
  ([results](bench/2026-12-26-1421-test-results.csv)), all from my limits:
  THD of a 38 mV tone (0.35 %; bypass reads 0.39-0.42 % there) and the peak
  at the limiter. The limiter holds 0.60-0.61 V, but the codec's filter
  overshoots sharp edges, to 0.84 V for some 20 us
  ([capture](bench/2026-12-26-1425-j3-vol-knob-limit-overshoot.png)).
  Limits corrected, 8b625b8 (same DSP) flashed: **48 passed**
  ([results](bench/2026-12-26-1423-test-results.csv)).
  Checked for the amp, tight 0.514, tone 0.491, 1 kHz at 150 mV peak, rms
  (bypass 108.5 mV):

  | Drive, mid | Matched | Knob at 0.3 | Knob at noon | Knob full up |
  |---|---|---|---|---|
  | 0.993, 0.847 | 108.4 | 106.8 | 295.6 | 577.1 |
  | 1, 1 | 108.3 | 148.6 | 391.2 | 573.8 |
  | 1, 1, no input | 0.2 | 3.7 | 10.6 | 41.4 |

  Switching `vol` and `fx` back and forth gave no burst: 176 mV peak with
  no input and the knob full up, 215 mV with the tone and the knob at 0.3.
  Not checked: SW4 by hand, LED2's blinking, local mode, a guitar in this
  mode, power on and off.
- 2026-12-26, user, 8b625b8 at the amp: with LED2 blinking (the level knob,
  no matching) it "is immediately WAY better". So **level matching caused
  the hesitation** first reported as a warble on 2026-12-14, and is removed:
  VR1 is always the level, SW4 does nothing, and `match` and `vol` are gone.
  Simulated: the output is identical to 8b625b8's level-knob mode in 162
  runs with the hard-strummed guitar, and never passed 0.600 V over 52,488
  combinations. **Not flashed or measured yet**; the tests' new drive gains
  come from the simulation. Unlike before, the level knob applies as soon
  as the pedal starts.
- 2026-12-26 14:43-14:46, **c99536a flashed and measured**, no matching,
  standard setup, no amp: **45 passed**
  ([results](bench/2026-12-26-1444-test-results.csv)). The drive gains agree
  with the simulation within 0.05 dB. rms at 1 kHz, 150 mV peak (bypass
  108.5 mV), tight 0.514, tone 0.491:

  | Drive, mid | Level 0.2 | 0.3 | Noon | Full up |
  |---|---|---|---|---|
  | 0.993, 0.847 | 47.4 | 106.8 | 295.6 | 577.1 |
  | 1, 1 | 66.0 | 148.6 | 391.2 | 573.8 |
  | 1, 1, no input | 1.7 | 3.8 | 10.4 | 42.1 |

  Switching over J7 with the level full up and no input gave one peak of
  608 mV, against 176 mV before drive and level were among the values
  switched. Probably drive jumping from 1 to 0 in one step, which raises the
  fixed gain while the filters still hold the louder signal; not looked
  into. A knob can't jump like that. Not checked: local mode, a guitar and
  the amp on this build, power on and off.
  Where the knobs stood when it came back from the amp (level 0.471, drive
  0.398, tight 0.065, mid 0.621, tone 0.766, midf 1800): 90.8 mV.
- 2026-12-26: garden/ rewritten for the level knob, with the new figures.
- 2026-12-26, user, c99536a in the guitar rig: "works great". Only the bottom
  half of the level knob gets used, and even less of the OD-3's; lowering
  its maximum is in the README's "Possible changes". **The warble hunt is
  done:** it was level matching lagging changes in playing. Never explained:
  why mid boost made it worse.
- 2026-12-27 07:56: **moved to flowerbox v0.1.0**, b6eb97a, flashed over J7.
  The effect is c99536a's, unchanged. Standard setup, no amp. `make test`:
  45 passed, load 2.47%
  ([results](bench/2026-12-27-0756-test-results.csv),
  [manifest](bench/MANIFEST.md)). Not played on this build.
- 2026-12-27 07:59: **1.0.0 released** (flowerbox v0.1.0). The `.bin` from
  GitHub, flashed over J7: `id` reports `v1.0.0`, 45 passed
  (`make release-check`, results not saved). Standard setup, no amp. Not
  played.
- 2026-12-27 08:22-08:39: **1.0.0 flashed from the Community Garden, as a new
  user would.** Flashed by the user, standard setup, no amp.
  - `dfu-util`, following the garden's pop-up in Firefox: the downloaded
    `.bin` is identical to the GitHub release's (SHA-256). RESET, BOOT while
    the LED pulsed, flashed over J7 in place of verb-garden 1.0.0. `id`:
    `v1.0.0`; `make test-only`: 44 passed, 1 skipped (results not saved). The
    pop-up's bootloader steps were not done.
  - The garden's flasher in Chrome, all six steps: it installed the
    bootloader over the Seed3's own USB-C, then flashed the project over J7,
    and reported success at each step (user). `id`: `v1.0.0`; 44 passed, 1
    skipped ([results](bench/2026-12-27-0839-test-results.csv),
    [manifest](bench/MANIFEST.md)). The same version was already on the
    board, so `id` doesn't show by itself that it was written again.
  The skipped test is the start-up test, which needs `make test`. Left on the
  board: this.
- 2026-12-30 13:43-14:01: **FSW1 switches the effect, besides SW3**
  (8fb8f20, flowerbox v0.1.0-10-gb1b6267, flashed over J7). Standard setup, no amp.
  `make test`: 45 passed, load 2.46%; results not saved. By hand in
  local mode (user, by 14:01): each press of FSW1 switches LED1. Not
  checked: a guitar, an amp, how switching sounds.
- 2026-12-30 16:43-16:45: **v1.1.0 (1cab86e) flashed over J7 and compared
  with the BOSS OD-3**, in place of lotus v1.0.0-11-g9ffc810. Standard setup,
  J7 connected, no amp. `make test` not run. Mix 1, level 0.5, tight 0, mid 0.5.
  - [Response at seven tone settings](bench/2026-12-30-1643-j3-response-tone-vs-od3.csv),
    drive 0: first-order low-pass, -3 dB at 0.79 (tone 0) to 11.9 kHz (tone 1).
  - The OD-3 has no frequency response on record: only 1 kHz tones, tone knob
    at about 2 o'clock (od3-profile, 2026-12-14). Its upper response there was
    estimated from the harmonics. Fitting this pedal's clipper and a
    first-order low-pass to H3-H7 of its captures gives 1.9 kHz, tone 0.316
    (rms error 1.9 dB; assumes a similar clipper). Without that assumption, a
    square wave as the limit, it loses at most 3.7 / 7.1 / 11.2 dB at 3 / 5 / 7 kHz
    relative to 1 kHz. Nothing is known about it below 1 kHz.
  - Tried at tone 0.316, 1 kHz, 150 mV peak: drive 0.57 against the OD-3's
    minimum, H3/H5/H7 -17.6/-32.0/-45.6 against -17.8/-31.9/-44.1 dBc; drive
    0.92 against its maximum, -14.0/-22.0/-27.6 against -13.2/-21.1/-28.1. The
    OD-3 falls faster higher up (H9/H11/H13 -35.5/-43.4/-50.5 against
    -31.8/-35.3/-38.2 at maximum), and has 18-29 dB more H2.
  - Stepped sine at drive 0.92, tone 0.316:
    [15 mV](bench/2026-12-30-1644-j3-sweep-od3fit-d092-15mv.csv),
    [150 mV](bench/2026-12-30-1645-j3-sweep-od3fit-d092-150mv.csv).
    The other captures are `j3-od3fit-*` in the [manifest](bench/MANIFEST.md).
  - Same day, 16:49-16:58, the OD-3's response was measured (od3-profile,
    README, 2026-12-30). At tone 2 it loses 1.9 dB at 3.2 kHz and 5.1 dB at
    5 kHz relative to 1 kHz, so the 1.9 kHz estimate was too dark. It also cuts
    bass: -8.3 dB at 80 Hz relative to 1 kHz. This pedal's EQ model fitted to its curve
    (80 Hz-6.3 kHz, drive minimum, tone 2) gives tight 0.54, tone 0.58, midf
    1800, mid 0.60, within 0.9 dB. **From the model, not measured here.**
  Left on the board: this. Not checked: a guitar, an amp.
- 2026-12-31 19:25, released 19:47: **1.1.0 released**. The `.bin` GitHub Actions
  built, downloaded (checksums OK) and flashed over J7 (`make release-check`):
  `id` reports `v1.1.0`, 45 passed, load 2.5%; results not
  saved. Standard setup, no amp. Not checked: a guitar, an amp, the controls by
  hand, flashing it from the Community Garden. Left on the board: lotus 2.0.0.
