<p align="center"><img src="images/daisy-driver.svg" alt="A smiling daisy driving a little red car down a country road" width="100%"></p>

# Daisy Driver

A mono guitar overdrive for the Daisy Seed3 in the Seed3 Pedal dev kit.
The overdrive is DaisySP's `SoftClip` after a gain of 0 to +60 dB set by
the drive knob, linear in dB. DaisySP's `Balance` matches the overdriven
signal to the dry guitar's loudness, so the drive knob changes tone rather
than volume and switching the effect on and off stays level.

Chain: tight → overdrive → tone → mid → level matching → mix with dry →
trim. Tight and tone are DaisySP's first-order `ATone` and `Tone`; the mid
is a peaking filter from the RBJ Audio EQ Cookbook. `Balance`, `ATone` and
`Tone` are in DaisySP's LGPL part (`USE_DAISYSP_LGPL = 1`).

Daisy Driver is Pedal-Overdrive (d3c2255) ported onto
[flowerbox](https://github.com/benjaminjnoack/flowerbox), with the same DSP
and the same libDaisy and DaisySP commits. flowerbox is the submodule
`flowerbox/` and supplies the hardware, audio callback, remote control,
docs and bench tools; this repository holds only the effect
(`effect.cpp`), its notes and its measurements.

## Controls

| Control | Function |
|---------|----------|
| Knob 1 (VR1) | Level trim while the effect is on: -12 dB to +12 dB, centre = same loudness as the dry guitar. Only while the trim is on (SW4); otherwise the trim is 0 dB |
| Button SW4 | Trim on/off: off after reset (0 dB, VR1 ignored); each press toggles. Set VR1 near noon before turning it on, as it takes effect from where it stands |
| Knob 2 (VR2) | Mix: fully down = dry, fully clockwise = full drive |
| Knob 3 (VR3) | Drive: gain into the clipper, 0 dB to +60 dB, linear in dB |
| Knob 4 (VR4) | Tight: high-pass before the overdrive, 20 Hz (full bass) to 800 Hz (tight) |
| Knob 5 (VR5) | Mid boost/cut: -12 dB to +12 dB, flat at the centre; Q 1.4 (about one octave wide) |
| Toggle SW1 (3-position) | Mid frequency: 750 Hz (lever towards the USB-C ports) / 1.16 kHz (centre) / 1.8 kHz (away from them) |
| Knob 6 (VR6) | Tone: low-pass after the overdrive, 800 Hz (dark) to 12 kHz (bright) |
| Toggle SW3 | Effect on (lever away from the USB-C ports) / bypass |
| Toggle SW2 | Local (lever away from the USB-C ports) / remote (towards them) |
| LED1 (red) | Lit while the effect is on |
| LED2 (RGB) | Mid frequency: blue 750 Hz, green 1.16 kHz, red 1.8 kHz |
| Seed3 user LED (on the module) | Remote-control traffic: lit while a command is handled (at least 50 ms) |

Connections: guitar into IN LEFT (J2). OUT LEFT (J3) and OUT RIGHT (J5)
carry the same signal. Power the kit from a 9 V centre-negative supply on
its barrel jack. Leave the Seed3's own USB-C unplugged except for flashing,
because a cable there adds hum.

## Remote control

Over USB serial on the **kit's USB-C (J7)**. With SW2 on remote, a script
sets the knobs and switches; the hardware is ignored until SW2 goes back.
Entering remote mode copies the current hardware settings, so nothing
jumps; leaving it turns level matching back on (`match` is a remote-only
setting).

| Command | Effect |
|---------|--------|
| `id` | Project name, firmware revision (`git describe`) and build time |
| `mode` | `mode remote` or `mode local` (SW2) |
| `get` | One `state` line: mode, values in effect, physical readings |
| `set <knob> <0..1>` | `level`, `mix`, `drive`, `tight`, `mid` or `tone`, on the knob's 0..1 scale |
| `set fx on\|off` | Effect on / bypass (SW3's job in local mode) |
| `set midf 750\|1160\|1800` | Mid frequency (SW1's job in local mode) |
| `set match on\|off` | Level matching on or off; a test switch for measuring the filters alone |
| `set trim on\|off` | Trim on (VR1 / `level` applies) or off (0 dB) (SW4's job in local mode) |
| `stream <0..100>` | `state` lines at that rate (Hz); 0 stops |
| `help` | The command list |

`set` works only in remote mode.

```sh
.venv/bin/python flowerbox/tools/bench/pedal_remote.py get
.venv/bin/python flowerbox/tools/bench/scope.py param --param drive --values 0:1:21 --set "fx=on mix=1"
```

Details and the command convention:
[flowerbox/docs/remote-control.md](flowerbox/docs/remote-control.md);
bench method: [flowerbox/docs/bench.md](flowerbox/docs/bench.md).

## Build and flash

```sh
git clone --recurse-submodules <this repository>   # or, in a clone:
flowerbox/tools/setup.sh   # once: submodules, libDaisy + DaisySP, bench venv
make
make program-dfu           # after BOOT + RESET, on the Seed3's own USB-C
```

The closing `Error 74` is normal. Afterwards press RESET to bring J7 back,
and unplug the Seed3's USB-C. Full steps:
[flowerbox/docs/flashing.md](flowerbox/docs/flashing.md). To move to a
newer flowerbox: `flowerbox/tools/update.sh`.

## Design notes

Measured on Pedal-Overdrive with this same DSP:

- [notes/drive-curve.md](notes/drive-curve.md): why the drive is 0 to
  +60 dB linear in dB. Clean to saturated takes about a third of the
  knob's travel at any input level from 20 mV to 1 V.
- [notes/eq-profile.md](notes/eq-profile.md): tight, tone and mid
  frequency responses. All three match their filter equations to within
  0.6, 0.26 and 0.12 dB.

## Layout

| Path | What |
|------|------|
| `effect.cpp` | The overdrive: knob names, the `midf`, `match` and `trim` settings, `Init`, `SetParams`, `Process`, LED2 in `UpdateUi` |
| `Makefile` | `TARGET`, the LGPL flag; includes `flowerbox/pedal.mk` |
| `flowerbox/` | flowerbox, pinned: core firmware, docs, bench tools, libDaisy and DaisySP |
| `notes/` | Design measurements and the EQ model scripts |
| `bench/` | This pedal's captures and `MANIFEST.md` |

## Status

The first three entries are from the first daisy-driver repository, a
clone of flowerbox 35d3b96; its commits (57f22f8, 4c22883) are not in this
history. This repository restarted it on flowerbox as a submodule.

- 2026-12-14: started from flowerbox 35d3b96 and ported Pedal-Overdrive
  d3c2255's DSP into `effect.cpp` (57f22f8). Builds; FLASH 106352 B
  (81%).
- 2026-12-14 06:54: 4c22883 flashed over DFU; after RESET, J7 enumerated
  and `id` reported `daisy-driver 4c22883`. The `get` line carries
  `midf=` and `match=`, and every `set` (knobs, fx, midf) was accepted.
- 2026-12-14 07:55, first drive sweep (`scope.py param`, drive 0-1 in 21
  steps, 1 kHz 150 mV into J2, wet only, EQ flat, level matching on, all
  set over J7): 1% THD at drive 0.30, 10% at 0.48, 30% at 0.64,
  saturating at 40%; gain -0.59 to +0.13 dB. Pedal-Overdrive 19bcd91
  measured 0.29 / 0.48 / 0.64 and -0.63 to +0.11 dB the same way
  ([notes/drive-curve.md](notes/drive-curve.md)), so the port behaves
  the same. J3 sat at +7.5 mV DC, against +35 to +57 mV on
  Pedal-Overdrive's bench runs; cause not known.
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
  +0.12 dB. The same as 07:55 and as Pedal-Overdrive.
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
