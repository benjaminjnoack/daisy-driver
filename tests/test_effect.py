"""Bench tests of the overdrive (README.md "Controls"), run by `make test`
after the tests every pedal shares: flowerbox/docs/testing.md.

1 kHz, 150 mV peak unless a test says otherwise. Gains are relative to
bypass, measured in the same test, so they don't depend on the leads.

Limits: around ten runs on 2026-12-25, in which THD moved by at most 0.3
points and gain by 0.01 dB. They agree with the sweeps in STATUS.md."""

import sys
import time
from pathlib import Path

import numpy as np
import pytest

from pedal_test import BYPASS_THD_PCT

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "notes"))
import eq_model  # noqa: E402

MID_Q = 1.4  # effect.cpp, kMidQ


@pytest.fixture
def bypass_db(pedal, bench):
    """The gain in bypass, the reference for the effect's."""
    pedal.set("fx", "off")
    db = bench.tone()["gain_db"]
    pedal.set("fx", "on")
    return db


@pytest.mark.parametrize("drive,lo,hi,gain", [
    (0.0, 0, 0.15, -0.06), (0.3, 0.9, 1.3, -0.36), (0.5, 11.5, 13.5, 0.51),
    (0.65, 30, 32.5, 1.91), (1.0, 39, 41, 2.06)])
def test_drive_sets_the_distortion(pedal, bench, check, bypass_db, drive, lo, hi, gain):
    """The taper of notes/drive-curve.md, and the fixed gain: a 150 mV
    tone's fundamental moves by `gain` dB (effect.cpp simulated, 2026-12-26)."""
    pedal.set("drive", drive)
    r = bench.tone()
    check("thd_pct", r["thd"] * 100, lo, hi)
    check("gain_db", r["gain_db"] - bypass_db, gain - 0.1, gain + 0.1)


def test_mix_down_is_dry(pedal, bench, check, bypass_db):
    pedal.set("drive", 1.0)
    pedal.set("mix", 0.0)
    r = bench.tone()
    check("gain_db", r["gain_db"] - bypass_db, -0.05, 0.05)
    check("thd_pct", r["thd"] * 100, *BYPASS_THD_PCT)


@pytest.mark.parametrize("level,want,thd", [
    (0.25, -12.04, 0.6), (0.5, 0.0, 0.15), (0.7, 5.85, 0.15)])
def test_level_knob(pedal, bench, check, bypass_db, level, want, thd):
    """The level knob follows its square law, 0 dB at noon. At 0.25 the tone is only 38 mV, where
    bypass itself reads 0.39-0.42 % (2026-12-26), hence the wider limit."""
    pedal.set("level", level)
    r = bench.tone()
    check("knob_db", r["gain_db"] - bypass_db, want - 0.1, want + 0.1)
    check("knob_thd_pct", r["thd"] * 100, 0, thd)


def test_level_down_is_silent(pedal, bench, check):
    pedal.set("drive", 1.0)
    pedal.set("level", 0.0)
    check("rms_v", bench.tone()["rms_ac"], 0, 0.002)


@pytest.mark.parametrize("drive", [0.0, 0.7, 1.0])
def test_level_knob_is_limited(pedal, bench, check, drive):
    """With every knob at its loudest the limiter flattens the output at
    0.6 V (0.61 at J3 with the leads' +0.2 dB), so its rms can't pass that.
    The peak can: the codec's filter overshoots a sharp edge for some 20 us,
    measured 0.62-0.84 V (bench/2026-12-26-1425-j3-vol-knob-limit-overshoot.png)."""
    for k in ("level", "mid"):
        pedal.set(k, 1.0)
    pedal.set("drive", drive)
    for amp in (0.15, 1.3):
        r = bench.tone(amp=amp)
        check(f"peak_v_{amp}", max(abs(r["pk_pos"]), abs(r["pk_neg"])), 0.1, 0.9)
        check(f"rms_v_{amp}", r["rms_ac"], 0.1, 0.63)
    check("noise_rms_v", bench.noise()["rms"], 0, 0.1)


# Tolerance 0.3 dB: the runs on 2026-12-25 stayed within 0.15 dB. Points more
# than 20 dB down are left out: each tone is about 5.7 mV at J2, so noise
# moves them by up to 0.7 dB from run to run.
@pytest.mark.parametrize("control,value,midf", [
    ("tight", 0.0, "1160"), ("tight", 0.5, "1160"), ("tight", 1.0, "1160"),
    ("tone", 0.0, "1160"), ("tone", 0.5, "1160"),
    ("mid", 0.0, "1160"), ("mid", 1.0, "750"), ("mid", 1.0, "1160"), ("mid", 1.0, "1800")])
def test_eq_follows_the_model(pedal, bench, check, control, value, midf):
    """Tight, tone and mid match their filter equations, 24 Hz-20 kHz."""
    pedal.set("midf", midf)
    pedal.set(control, value)
    knobs = {"tight": 0.0, "tone": 1.0, "mid": 0.5, control: value}
    # Down 6.2 dB for a full mid boost, to stay below the limiter's knee
    level = 0.35 if value == 1.0 and control == "mid" else 0.5
    pedal.set("level", level)
    freqs, db = bench.response()
    db = db - 20 * np.log10(4 * level**2)
    want = eq_model.model_db(freqs, knobs["tight"], knobs["tone"], knobs["mid"], int(midf), MID_Q)
    check("worst_error_db", np.max(np.abs(db - want)[want > -20]), 0, 0.3)


def test_hum_without_input(pedal, bench, check):
    """Full drive raises the noise, as on any high-gain pedal, but keeps it
    well under playing level (106 mV rms) with the level at noon."""
    pedal.set("drive", 1.0)
    check("noise_rms_v", bench.noise()["rms"], 0, 0.02)


def test_cpu_load(pedal, check):
    pedal.set("drive", 1.0)
    time.sleep(2.1)  # a full averaging window after the change
    check("load_pct", float(pedal.cpu()["load"].rstrip("%")), 0, 4)
