<p align="center"><img src="images/daisy-driver.svg" alt="A smiling daisy driving a little red car down a country road" width="100%"></p>

# Daisy Driver

A mono guitar overdrive for the Daisy
[Seed3](https://daisy.audio/products/seed3) in the
[Seed3 Pedal dev kit](https://daisy.audio/products/seed3-development-kit-pedal).
The overdrive is DaisySP's `SoftClip` after a gain of 0 to +60 dB set by
the drive knob, linear in dB. The level knob sets the volume afterwards, as
on an analog pedal: drive, mid boost and how hard you play all change the
loudness too, and a limiter keeps the output under about 0.6 V.

Chain: tight → overdrive → tone → mid → fixed gain → mix with dry → level →
limiter. Tight and tone are DaisySP's first-order `ATone` and `Tone`; the mid
is a peaking filter from the RBJ Audio EQ Cookbook. `ATone` and `Tone` are in DaisySP's LGPL part (`USE_DAISYSP_LGPL = 1`).

Daisy Driver is built on
[flowerbox](https://github.com/benjaminjnoack/flowerbox), the submodule
`flowerbox/`, which supplies the hardware, audio callback, remote control,
docs and bench tools; this repository holds only the effect
(`effect.cpp`), its notes and its measurements.

## Controls

| Control | Function |
|---------|----------|
| Knob 1 (VR1) | Level while the effect is on: silent fully down, about playing level at noon, +12 dB fully up, limited to 0.6 V. Turn it down before turning drive or mid up. It works as soon as the pedal starts |
| Knob 2 (VR2) | Mix: fully down = dry, fully clockwise = full drive |
| Knob 3 (VR3) | Drive: gain into the clipper, 0 dB to +60 dB, linear in dB |
| Knob 4 (VR4) | Tight: high-pass before the overdrive, 20 Hz (full bass) to 800 Hz (tight) |
| Knob 5 (VR5) | Mid boost/cut: -12 dB to +12 dB, flat at the centre; Q 1.4 (about one octave wide) |
| Toggle SW1 (3-position) | Mid frequency: 750 Hz (lever towards the USB-C ports) / 1.16 kHz (centre) / 1.8 kHz (away from them) |
| Knob 6 (VR6) | Tone: low-pass after the overdrive, 800 Hz (dark) to 12 kHz (bright) |
| Footswitch FSW1 | Each press switches the effect on or off |
| Toggle SW3 | Moving it switches the effect on (lever away from the USB-C ports) or to bypass (towards them), whatever FSW1 did before. Its position decides at power-up |
| Toggle SW2 | Local (lever away from the USB-C ports) / remote (towards them) |
| LED1 (red) | Lit while the effect is on |
| LED2 (RGB) | Mid frequency: blue 750 Hz, green 1.16 kHz, red 1.8 kHz |
| Seed3 user LED (on the module) | Remote-control traffic: lit while a command is handled (at least 50 ms) |

Connections: guitar into IN LEFT (J2). OUT LEFT (J3) and OUT RIGHT (J5)
carry the same signal. Power the kit from a 9 V centre-negative supply on
its barrel jack. Leave the Seed3's own USB-C unplugged except to install the
bootloader, because a cable there adds hum.

## Remote control

Over USB serial on the **kit's USB-C (J7)**. With SW2 on remote, a script
sets the knobs and switches; the hardware is ignored until SW2 goes back.
Entering remote mode copies the current hardware settings, so nothing
jumps.

| Command | Effect |
|---------|--------|
| `id` | Project name, version, build time and flowerbox's version |
| `mode` | `mode remote` or `mode local` (SW2) |
| `get` | One `state` line: mode, values in effect, physical readings |
| `set <knob> <0..1>` | `level`, `mix`, `drive`, `tight`, `mid` or `tone`, on the knob's 0..1 scale |
| `set fx on\|off` | Effect on / bypass (FSW1's and SW3's job in local mode) |
| `set midf 750\|1160\|1800` | Mid frequency (SW1's job in local mode) |
| `stream <0..100>` | `state` lines at that rate (Hz); 0 stops |
| `help` | The command list |

`set` works only in remote mode.

```sh
.venv/bin/python flowerbox/tools/bench/pedal_remote.py get
.venv/bin/python flowerbox/tools/bench/scope.py param --param drive --values 0:1:21 --set "fx=on mix=1"
```

Details and the command convention:
[flowerbox/docs/remote-control.md](https://github.com/benjaminjnoack/flowerbox/blob/main/docs/remote-control.md);
bench method: [flowerbox/docs/bench.md](https://github.com/benjaminjnoack/flowerbox/blob/main/docs/bench.md).

## Download

The latest version, ready to flash:
**[daisy-driver releases](https://github.com/benjaminjnoack/daisy-driver/releases/latest)** (the file ending in
`-seed3-pedal.bin`). No toolchain needed.

The easiest way to flash it is from its page in the
[Daisy Community Garden](https://bell.daisy.audio/garden), in Chrome or Edge:
it installs the bootloader too, if needed. By hand:

1. **Disconnect or switch off the amp:** flashing and restarting can send
   loud bursts to the output.
2. The Seed3 needs the Daisy Bootloader v6.4 in its "external" version, which
   takes programs over the kit's own USB-C port (J7). If yours is missing:
   [Install it once](https://github.com/benjaminjnoack/flowerbox/blob/main/docs/flashing.md#install-it-once).
3. Connect J7 to the computer. Press and release RESET, then tap BOOT while
   the Seed3's USER LED pulses.
4. With [dfu-util](https://dfu-util.sourceforge.net/):

```sh
dfu-util -a 0 -s 0x90040000:leave -d ,0483:df11 -D daisy-driver-v1.0.0-seed3-pedal.bin
```

"File downloaded successfully" is what counts; an error after it is normal.
`id` over the remote control reports the version. What changed in each one:
[CHANGELOG.md](CHANGELOG.md).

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
[flowerbox/docs/flashing.md](https://github.com/benjaminjnoack/flowerbox/blob/main/docs/flashing.md). To move to a
newer flowerbox: `flowerbox/tools/update.sh`.

`make test` needs the bench setup and SW2 on remote
([flowerbox/docs/testing.md](https://github.com/benjaminjnoack/flowerbox/blob/main/docs/testing.md)). Besides the tests
every pedal shares, it checks the drive curve, mix, the level knob and its limit, the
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
| `effect.cpp` | The overdrive: knob names, the `midf` setting, `Init`, `SetParams`, `Process`, LED2 in `UpdateUi` |
| `Makefile` | `TARGET`, the LGPL flag; includes `flowerbox/pedal.mk` |
| `flowerbox/` | flowerbox, pinned: core firmware, docs, bench tools, libDaisy and DaisySP |
| `tests/` | Bench tests of the effect, run by `make test` |
| `notes/` | Design measurements and the EQ model scripts |
| `CHANGELOG.md` | What changed in each version |
| `STATUS.md` | The dated log of what was tried on hardware |
| `bench/` | This pedal's captures and `MANIFEST.md` |

## Status

What was tried on hardware and what happened, dated: [STATUS.md](STATUS.md).

## Possible changes

- **Lower the level knob's maximum** from +12 dB to +6 dB (`level` in
  `SetParams`, `effect.cpp`: 2 instead of 4 times the knob squared). At the
  amp only the bottom half of the knob gets used (user, 2026-12-26). The
  volume now at noon would move to about 2 o'clock, leaving less boost at
  the top.

## License

MIT: [LICENSE](LICENSE). [flowerbox](https://github.com/benjaminjnoack/flowerbox/blob/main/LICENSE) is MIT too. The
libraries it brings keep their own licenses: libDaisy and DaisySP are MIT,
and libDaisy includes ST and Arm code under their own terms.
The firmware also links `ATone` and `Tone` from DaisySP-LGPL,
which is LGPL-2.1.
