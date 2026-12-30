# Daisy Driver

Daisy Driver is a mono guitar overdrive for the Daisy Seed3 in the Seed3 Pedal dev kit. It has 0 to 60 dB of drive, three tone-shaping controls, a dry/wet mix and a **level** knob.

Drive and level work together, as on an analog overdrive: dial in the distortion with one, then set the volume with the other. Drive, mid boost and how hard you play all affect the loudness.

## How it works

The signal path is: tight → overdrive → tone → mid → fixed gain → mix with dry → level → limiter.

- **Overdrive:** a gain stage into DaisySP's `SoftClip`. The gain is linear in dB, so going from clean to saturated takes about a third of the knob's travel whether the input is quiet or loud.
- **Level:** a fixed gain offsets most of the drive's, so the level knob stays useful at any drive setting. An earlier version matched the loudness to the dry guitar automatically, but that lagged sudden changes in playing and felt like hesitation, so a plain knob replaced it.
- **Limiter:** leaves normal playing alone and holds the loudest settings to about 0.6 V, so the full-scale output of the clipper never reaches the amp.
- **Mid:** a peaking filter from Robert Bristow-Johnson's "Audio EQ Cookbook", about one octave wide. It sits after the overdrive, so boosting the mids also adds some volume.

## Controls

| Control | What it does |
|---------|--------------|
| Knob 1 | Level: silent fully down, about playing level at noon, +12 dB fully up |
| Knob 2 | Mix, from dry to full overdrive |
| Knob 3 | Drive, 0 to +60 dB |
| Knob 4 | Tight: cuts bass before the overdrive, 20 to 800 Hz |
| Knob 5 | Mid cut or boost, -12 to +12 dB, flat at the centre |
| Knob 6 | Tone: low-pass after the overdrive, 800 Hz (dark) to 12 kHz (bright) |
| SW1 | Mid frequency: 750 Hz (lever towards the USB-C ports), 1.16 kHz (centre), 1.8 kHz (away from them) |
| SW2 | Local control (lever away from the USB-C ports) or remote control over USB (towards them) |
| Footswitch 1 | Each press switches the effect on or off |
| SW3 | Moving it switches the effect on (lever away from the USB-C ports) or to bypass (towards them). Its position decides at power-up |
| LED1 | Lit while the effect is on |
| LED2 | Mid frequency: blue for 750 Hz, green for 1.16 kHz, red for 1.8 kHz |

Turn the level down before turning drive or mid up. **Keep the amp off while powering, restarting or flashing the pedal:** flashing was measured to send short bursts near full scale to the output, and powering it up may do the same.

## Connections

- Guitar into IN LEFT. OUT LEFT and OUT RIGHT carry the same mono signal.
- 9 V centre-negative supply on the barrel jack.
- Leave the Seed3's own USB-C unplugged while playing, because a cable there adds hum.

## Flash it

The firmware here is ready to flash, with no toolchain needed. **Disconnect the amp first.**

**In Chrome or Edge:** use this page's flash button and follow its steps. They have been tried on the pedal kit. There are two USB ports:

1. **The Seed3's own USB-C**, only to install the bootloader: the Daisy Bootloader v6.4 for external USB pins. If your Daisy already has that one, skip this.
2. **The kit's own USB-C (J7)**, to flash the pedal. Tap RESET, then tap BOOT while the Seed3's USER LED pulses.

**With [dfu-util](https://dfu-util.sourceforge.net/):** with that bootloader installed, connect J7, tap RESET, then tap BOOT while the USER LED pulses, and run:

```sh
dfu-util -a 0 -s 0x90040000:leave -d ,0483:df11 -D daisy-driver-v1.1.0-seed3-pedal.bin
```

An error after "File downloaded successfully" is normal.

Unplug the Seed3's own USB-C before playing. Every version, with checksums and licences, is on [GitHub](https://github.com/benjaminjnoack/daisy-driver/releases).

## Build it yourself

The source is at [github.com/benjaminjnoack/daisy-driver](https://github.com/benjaminjnoack/daisy-driver).

```sh
git clone --recurse-submodules https://github.com/benjaminjnoack/daisy-driver.git
cd daisy-driver
flowerbox/tools/setup.sh   # once: libraries and Python tools
make
```

The default build runs from SRAM under the Daisy Bootloader. If a flowerbox-based pedal is already running on the kit, connect J7 and run `make flash`, which flashes over the kit's own USB port (J7) without any button presses.

If the pedal can't be reached that way, press and release RESET, tap BOOT while the Seed3's USER LED pulses, and run `make flash` again. This needs the Daisy Bootloader on the Seed3; `flowerbox/docs/flashing.md` in the repository has the details.

## Remote control

With SW2 on remote, every knob and setting can be driven over USB serial, which is handy for testing or for saving a sound as a script:

```text
set drive 0.6
set midf 1160
set mid 0.7
```

## Measured on the pedal

- With the level at noon, a 150 mV, 1 kHz tone stays between 0.4 dB below and 2.1 dB above its bypass level at the five drive settings measured. Quieter playing gets louder with drive.
- With a 150 mV, 1 kHz tone, distortion runs from 0.07% at minimum drive to 40% at full drive.
- With no input, the output noise is 0.2 mV RMS in bypass and about 8 mV at full drive with the level at noon.
- CPU load is about 2.5%, which leaves plenty of room to add to it.

The repository includes the bench tests and design notes behind these numbers, and a dated log of what was tried on hardware.

## Built on flowerbox

Daisy Driver is built on [flowerbox](https://github.com/benjaminjnoack/flowerbox), a shared base for Seed3 pedal programs that handles the hardware, audio and remote control. The effect itself is one C++ file, `effect.cpp`. [verb-garden](https://github.com/benjaminjnoack/verb-garden), a hall, plate and spring reverb, is another pedal on the same base with matching controls.

## License

MIT. The firmware also links `ATone` and `Tone` from DaisySP-LGPL, which are LGPL-2.1. libDaisy and DaisySP keep their own licenses.
