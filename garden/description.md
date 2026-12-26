# Daisy Driver

Daisy Driver is a mono guitar overdrive for the Daisy Seed3 in the Seed3 Pedal dev kit. It has 0 to 60 dB of drive, three tone-shaping controls and automatic **level matching**.

Level matching keeps the overdriven signal as loud as the dry guitar. The drive knob changes the tone rather than the volume, and switching the effect on and off stays level.

## How it works

The signal path is: tight → overdrive → tone → mid → level matching → mix with dry → level trim.

- **Overdrive:** a gain stage into DaisySP's `SoftClip`. The gain is linear in dB, so going from clean to saturated takes about a third of the knob's travel whether the input is quiet or loud.
- **Level matching:** DaisySP's `Balance` scales the overdriven signal to the level of the dry guitar.
- **Mid:** a peaking filter from Robert Bristow-Johnson's "Audio EQ Cookbook", about one octave wide. It sits before level matching, so boosting the mids brings them forward without raising the overall volume.

## Controls

| Control | What it does |
|---------|--------------|
| Knob 1 | Level trim, -12 to +12 dB, when switched on with SW4 |
| Knob 2 | Mix, from dry to full overdrive |
| Knob 3 | Drive, 0 to +60 dB |
| Knob 4 | Tight: cuts bass before the overdrive, 20 to 800 Hz |
| Knob 5 | Mid cut or boost, -12 to +12 dB, flat at the centre |
| Knob 6 | Tone: low-pass after the overdrive, 800 Hz (dark) to 12 kHz (bright) |
| SW1 | Mid frequency: 750 Hz (lever towards the USB-C ports), 1.16 kHz (centre), 1.8 kHz (away from them) |
| SW2 | Local control (lever away from the USB-C ports) or remote control over USB (towards them) |
| SW3 | Effect on (lever away from the USB-C ports) or bypass |
| SW4 | Level trim on/off |
| LED1 | Lit while the effect is on |
| LED2 | Mid frequency: blue for 750 Hz, green for 1.16 kHz, red for 1.8 kHz |

The trim is off at power-up, so knob 1 does nothing until you press SW4. Set knob 1 near noon before turning the trim on, to avoid a jump in level.

## Connections

- Guitar into IN LEFT. OUT LEFT and OUT RIGHT carry the same mono signal.
- 9 V centre-negative supply on the barrel jack.
- Leave the Seed3's own USB-C unplugged while playing, because a cable there adds hum.

## Build and flash

The source is at [github.com/benjaminjnoack/daisy-driver](https://github.com/benjaminjnoack/daisy-driver).

```sh
git clone --recurse-submodules https://github.com/benjaminjnoack/daisy-driver.git
cd daisy-driver
flowerbox/tools/setup.sh   # once: libraries and Python tools
make
```

The default build runs from SRAM under the Daisy Bootloader. If a flowerbox-based pedal is already running on the kit, set SW2 to remote and run `make flash`, which flashes over the kit's own USB port (J7) without any button presses.

If the pedal can't be reached that way, press and release RESET, tap BOOT while the Seed3's USER LED pulses, and run `make flash` again. This needs the Daisy Bootloader on the Seed3; `flowerbox/docs/flashing.md` in the repository has the details.

## Remote control

With SW2 on remote, every knob and setting can be driven over USB serial, which is handy for testing or for saving a sound as a script:

```text
set drive 0.6
set midf 1160
set mid 0.7
```

## Measured on the pedal

- Across the whole drive range, a 1 kHz tone stays within about 0.7 dB of its bypass level, at inputs from 20 mV to 1 V.
- With a 150 mV, 1 kHz tone, distortion runs from 0.08% at minimum drive to 40% at full drive.
- With no input, full drive raises the output noise by only 9% over bypass (0.21 mV RMS).
- CPU load is about 3.2%, which leaves plenty of room to add to it.

The repository includes the bench tests and design notes behind these numbers, and a dated log of what was tried on hardware.

## Built on flowerbox

Daisy Driver is built on [flowerbox](https://github.com/benjaminjnoack/flowerbox), a shared base for Seed3 pedal programs that handles the hardware, audio and remote control. The effect itself is one C++ file, `effect.cpp`. [verb-garden](https://github.com/benjaminjnoack/verb-garden), a hall, plate and spring reverb, is another pedal on the same base with matching controls.

## License

MIT. The firmware also links `Balance`, `ATone` and `Tone` from DaisySP-LGPL, which are LGPL-2.1. libDaisy and DaisySP keep their own licenses.
