<p align="center"><img src="images/daisy-driver.svg" alt="A smiling daisy driving a little red car down a country road" width="100%"></p>

# Daisy Driver

A mono guitar overdrive for the Daisy
[Seed3](https://daisy.audio/products/seed3) in the
[Seed3 Pedal dev kit](https://daisy.audio/products/seed3-development-kit-pedal).
The overdrive is DaisySP's `SoftClip` after a gain of 0 to +60 dB set by
the drive knob, linear in dB. DaisySP's `Balance` matches the overdriven
signal to the dry guitar's loudness, so the drive knob changes tone rather
than volume and switching the effect on and off stays level.

Chain: tight → overdrive → tone → mid → level matching → mix with dry →
trim. Tight and tone are DaisySP's first-order `ATone` and `Tone`; the mid
is a peaking filter from the RBJ Audio EQ Cookbook. `Balance`, `ATone` and
`Tone` are in DaisySP's LGPL part (`USE_DAISYSP_LGPL = 1`).

Daisy Driver is built on
[flowerbox](https://github.com/benjaminjnoack/flowerbox), the submodule
`flowerbox/`, which supplies the hardware, audio callback, remote control,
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
| `set match on\|off` | Level matching on or off; a test switch for measuring the filters alone. **Bench only: NEVER turn it off with an amp connected, at any volume.** Since 2026-12-26 the output is then capped (clipped signal about 150 mV peak, never above 0.6 V), but firmware before that can reach full scale, about 2.9 V |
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
make flash                 # over J7, no buttons
make test                  # the same, then the bench tests
```

The pedal runs from SRAM under the Daisy Bootloader. If `make flash` can't
reach it (another firmware, or a crash), press and release RESET, tap BOOT
while the Seed3's USER LED pulses, and run it again. The bootloader adds about 2 s before the pedal starts.

To run from internal flash instead, which **replaces the Daisy Bootloader**,
use `make APP_TYPE=BOOT_NONE` and `make APP_TYPE=BOOT_NONE program-dfu` after
BOOT + RESET on the Seed3's own USB-C. The sound and the CPU load are the
same either way. Full steps:
[flowerbox/docs/flashing.md](flowerbox/docs/flashing.md). To move to a
newer flowerbox: `flowerbox/tools/update.sh`.

`make test` needs the bench setup and SW2 on remote
([flowerbox/docs/testing.md](flowerbox/docs/testing.md)). Besides the tests
every pedal shares, it checks the drive curve, level matching, mix, trim, the
three EQ controls against `notes/eq_model.py`, the noise and the CPU load.

## Design notes

Measured on this pedal (2026-12-25, firmware facb221):

- [notes/drive-curve.md](notes/drive-curve.md): why the drive is 0 to
  +60 dB linear in dB. Clean to saturated takes about a third of the
  knob's travel at any input level from 20 mV to 1 V.
- [notes/eq-profile.md](notes/eq-profile.md): tight, tone and mid
  frequency responses. All three match their filter equations to within
  0.48, 0.13 and 0.07 dB.

## Layout

| Path | What |
|------|------|
| `effect.cpp` | The overdrive: knob names, the `midf`, `match` and `trim` settings, `Init`, `SetParams`, `Process`, LED2 in `UpdateUi` |
| `Makefile` | `TARGET`, the LGPL flag; includes `flowerbox/pedal.mk` |
| `flowerbox/` | flowerbox, pinned: core firmware, docs, bench tools, libDaisy and DaisySP |
| `tests/` | Bench tests of the effect, run by `make test` |
| `notes/` | Design measurements and the EQ model scripts |
| `STATUS.md` | The dated log of what was tried on hardware |
| `bench/` | This pedal's captures and `MANIFEST.md` |

## Status

What was tried on hardware and what happened, dated: [STATUS.md](STATUS.md).

## License

MIT: [LICENSE](LICENSE). [flowerbox](https://github.com/benjaminjnoack/flowerbox/blob/main/LICENSE) is MIT too. The
libraries it brings keep their own licenses: libDaisy and DaisySP are MIT,
and libDaisy includes ST and Arm code under their own terms.
The firmware also links `Balance`, `ATone` and `Tone` from DaisySP-LGPL,
which is LGPL-2.1.
