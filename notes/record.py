"""Record J3 for several seconds: the guitar through the pedal, on the bench.

  python notes/record.py --set "fx=off" --seconds 10 --label open-chords

No amp; guitar in J2, J3 on CH1, W1 off and unconnected, SW2 on remote. In bypass
(fx=off) this is the dry guitar at unity gain. LED2 is the cue: red while
recording, otherwise the mid frequency's colour (this moves midf, so don't use it for
takes with the mid control up). Streams with the scope's record mode, since
its buffer holds only 8192 samples. The WAVs stay out of git (.gitignore);
commit only their manifest rows. Writes a 16-bit WAV at 50 kHz, full scale
= 2.5 V, and prints level figures; exits with an error if samples were lost.
"""
import argparse, ctypes as C, sys, time, wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "flowerbox/tools/bench"))
import pedal_remote, scope  # noqa: E402

FS, FULL = 50000, 2.5
ap = argparse.ArgumentParser()
ap.add_argument("--set", default="fx=off")
ap.add_argument("--seconds", type=float, default=10)
ap.add_argument("--lead", type=float, default=0, help="wait before recording")
ap.add_argument("--label", required=True)
ap.add_argument("--out", default=str(ROOT / "bench"))
a = ap.parse_args()


def record(dev, seconds):
    d, h = dev.dwf, dev.h
    dev.set_rate(FS, dev.bufmax)
    d.FDwfAnalogInAcquisitionModeSet(h, 3)  # acqmodeRecord
    d.FDwfAnalogInRecordLengthSet(h, C.c_double(seconds))
    total, got, bad, out = round(seconds * FS), 0, 0, []
    dev._ok(d.FDwfAnalogInConfigure(h, 0, 1), "start recording")
    sts, av, lost, corr = C.c_byte(), C.c_int(), C.c_int(), C.c_int()
    end = time.time() + seconds + 5
    while got < total and time.time() < end:
        dev._ok(d.FDwfAnalogInStatus(h, 1, C.byref(sts)), "status")
        d.FDwfAnalogInStatusRecord(h, C.byref(av), C.byref(lost), C.byref(corr))
        bad += lost.value + corr.value
        if av.value:
            buf = (C.c_double * av.value)()
            d.FDwfAnalogInStatusData(h, 0, buf, av.value)
            out.append(np.array(buf))
            got += av.value
        elif sts.value == scope.STATE_DONE:
            break
        time.sleep(0.002)
    d.FDwfAnalogInAcquisitionModeSet(h, scope.ACQMODE_SINGLE)
    return np.concatenate(out)[:total], bad


ped = pedal_remote.Pedal()
ped.require_remote()
print(ped.id())
midf = ped.state()["midf"]
dev = scope.AD2()
try:
    dev.tone_off()
    ped.apply(a.set)
    time.sleep(max(a.lead, 0.5))
    ped.set("midf", "1800")
    x, bad = record(dev, a.seconds)
finally:
    ped.set("midf", midf)
    dev.close()
    ped.close()
path = Path(a.out) / f"{time.strftime('%Y-%m-%d-%H%M')}-j3-guitar-{a.label}.wav"
with wave.open(str(path), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(FS)
    w.writeframes((np.clip((x - x.mean()) / FULL, -1, 0.99997) * 32768).astype("<i2").tobytes())
y = x - x.mean()
print(f"{path}\n{len(x) / FS:.2f} s, lost or corrupt {bad}, DC {x.mean() * 1e3:.1f} mV, peak {np.abs(y).max() * 1e3:.1f} mV, rms {y.std() * 1e3:.2f} mV")
sys.exit(bad > 0 or len(x) < round(a.seconds * FS))
