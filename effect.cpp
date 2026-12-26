// Daisy Driver: a mono guitar overdrive. The interface is
// flowerbox/core/effect.h.
//
// Signal chain:
//   guitar -> tight -> overdrive -> tone -> mid -> fixed gain
//   -> mix with dry -> level -> limiter
// The fixed gain offsets the drive's, so the level knob is useful at any
// drive, but drive, mid and how hard the guitar is played all change the
// volume, as on an analog pedal. Until 2026-12-26 DaisySP's Balance matched
// the loudness to the dry guitar's instead; it lagged sudden changes in
// playing, heard as hesitation (STATUS.md). The filters are DaisySP's
// first-order ATone and Tone (LGPL). The mid control is a peaking biquad
// from Robert Bristow-Johnson's "Audio EQ Cookbook" (DaisySP has none,
// flowerbox/docs/daisysp.md "No peaking EQ").
//
// Measurements: notes/drive-curve.md, notes/eq-profile.md.
#include "effect.h"
#include "daisysp.h"
#include "pedal_devkit.h"
#include <cmath>

using namespace daisysp;

namespace effect
{
const char* const kKnobNames[kNumKnobs]
    = {"level", "mix", "drive", "tight", "mid", "tone"};

enum Knob
{
    KNOB_LEVEL, // VR1, pot[0]
    KNOB_MIX,   // VR2, pot[1]
    KNOB_DRIVE, // VR3, pot[2]
    KNOB_TIGHT, // VR4, pot[3]
    KNOB_MID,   // VR5, pot[4]
    KNOB_TONE,  // VR6, pot[5]
};

// Settings (flowerbox/core/effect.h), in Params::setting order:
//   midf:  SW1, mid frequency. Index 0 at libDaisy's POS_LEFT (D7 low),
//          1 centre, 2 POS_RIGHT (D8 low), which libDaisy's template prints
//          as "L" / "C" / "R" (src/pedal_devkit.cpp:66-68). POS_LEFT is
//          the lever towards the USB-C ports (flowerbox/docs/pedal-kit.md
//          "Controls in firmware").
enum SettingIndex
{
    SET_MIDF,
};
const char* const kMidfNames[] = {"750", "1160", "1800", nullptr};
const Setting     kSettings[]  = {
    {"midf", Source::kSw1, kMidfNames, 1},
    {},
};

namespace
{
// Mid filter Q. 1.4 gives a band about one octave wide at half gain
// (RBJ Audio EQ Cookbook definition), so the three SW1 frequencies, 0.63
// octave apart, sound distinct; Q 0.7 (about 1.9 octaves) made them
// overlap heavily (measured, notes/eq-profile.md).
constexpr float kMidQ = 1.4f;

// Peaking EQ (RBJ Audio EQ Cookbook), transposed direct form II.
class PeakingEq
{
  public:
    void Init(float sample_rate)
    {
        sample_rate_ = sample_rate;
        z1_ = z2_ = 0.0f;
        Set(1160.0f, kMidQ, 0.0f);
    }

    void Set(float freq, float q, float gain_db)
    {
        const float a     = powf(10.0f, gain_db / 40.0f);
        const float w0    = 2.0f * PI_F * freq / sample_rate_;
        const float alpha = sinf(w0) / (2.0f * q);
        const float cosw  = cosf(w0);
        const float a0    = 1.0f + alpha / a;
        b0_ = (1.0f + alpha * a) / a0;
        b1_ = (-2.0f * cosw) / a0;
        b2_ = (1.0f - alpha * a) / a0;
        a1_ = (-2.0f * cosw) / a0;
        a2_ = (1.0f - alpha / a) / a0;
    }

    float Process(float in)
    {
        const float out = b0_ * in + z1_;
        z1_             = b1_ * in - a1_ * out + z2_;
        z2_             = b2_ * in - a2_ * out;
        return out;
    }

  private:
    float sample_rate_;
    float b0_, b1_, b2_, a1_, a2_;
    float z1_, z2_;
};

// Output levels, as fractions of full scale, which is about 2.94 V peak at J3
// (flowerbox/docs/pedal-kit.md "Measured full scale"). Without limits the
// clipper's full scale reaches J3: 26 dB above playing level (150 mV peak),
// "as though at max volume" through an amp (STATUS.md, 2026-12-26).
//   kClipLevel: the driven signal once it clips, with the level at noon.
//   kLevelKnee: the limiter leaves everything below this alone.
//   kLevelMax:  it rounds off the rest and never passes this. (At J3 the
//               codec's filter overshoots sharp edges, to 0.84 V for some
//               20 us.) For comparison, a guitar strummed as hard as it goes
//               peaks at 1.28 V in bypass (STATUS.md, 2026-12-26).
constexpr float kFullScaleVolts = 2.94f;
constexpr float kClipLevel      = 0.15f / kFullScaleVolts;
constexpr float kLevelKnee      = 0.3f / kFullScaleVolts;
constexpr float kLevelMax       = 0.6f / kFullScaleVolts;

float     fixed_gain = 1.0f; // after the clipper, offsets the drive
float     drive_gain = 1.0f; // linear gain into the soft clipper (VR3)
float     level      = 1.0f; // output level (VR1)
ATone     tight;             // high-pass before the clipper
Tone      tone;              // low-pass after the clipper
CrossFade mix;               // dry (position 0) to driven (position 1)
PeakingEq mid;               // mid boost/cut after the tone control

// SW1 position -> mid frequency in Hz; 1160 Hz is the geometric middle of
// 750 and 1800
constexpr float kMidfHz[] = {750.0f, 1160.0f, 1800.0f};

// Knob 0..1 -> frequency on a logarithmic scale from lo to hi Hz
float KnobToFreq(float knob, float lo, float hi)
{
    return lo * powf(hi / lo, knob);
}

// Straight up to kLevelKnee, then bends over to kLevelMax. SoftClip starts
// with a slope of 1 and stays within +-1 (DaisySP Source/Utility/dsp.h:242).
float Limit(float x)
{
    const float a = fabsf(x);
    if(a <= kLevelKnee)
        return x;
    constexpr float range = kLevelMax - kLevelKnee;
    return copysignf(kLevelKnee + range * SoftClip((a - kLevelKnee) / range), x);
}
} // namespace

void Init(float sample_rate)
{
    tight.Init(sample_rate);
    tone.Init(sample_rate);
    mix.Init(CROSSFADE_LIN);
    mid.Init(sample_rate);
}

void SetParams(const Params& p)
{
    const float* k = p.knob;

    // VR1: level, a square law: silent fully down, 0 dB at noon, +12 dB
    // fully up.
    level = 4.0f * k[KNOB_LEVEL] * k[KNOB_LEVEL];

    // VR2: mix, linear crossfade. Linear suits two signals
    // that are largely in phase (the driven signal comes from the dry one).
    mix.SetPos(k[KNOB_MIX]);

    // VR3: drive, 0..1 -> 0..+60 dB of gain into the soft clipper, linear
    // in dB. Replaces DaisySP's Overdrive::SetDrive curve, which spent 0-0.3
    // of the knob on gains that never clip and 0.3-1 on -1 to +70 dB
    // (notes/drive-curve.md). The clipper is the one Overdrive
    // uses (DaisySP Source/Utility/dsp.h:242 SoftClip); its output gain is
    // left out because the level is set afterwards.
    drive_gain = powf(10.0f, 60.0f * k[KNOB_DRIVE] / 20.0f);

    // VR4: tight. Fully down = full bass (20 Hz), fully clockwise = 800 Hz.
    // ATone::SetFreq takes a non-const reference (DaisySP-LGPL
    // Source/Filters/atone.h:38), hence the variable.
    float tight_hz = KnobToFreq(k[KNOB_TIGHT], 20.0f, 800.0f);
    tight.SetFreq(tight_hz);

    // VR5: mid, knob 0..1 -> -12..+12 dB, Q kMidQ, at the SW1 frequency
    mid.Set(kMidfHz[p.setting[SET_MIDF]], kMidQ, (k[KNOB_MID] - 0.5f) * 24.0f);

    // VR6: tone. Fully down = dark (800 Hz), fully clockwise = bright (12 kHz).
    tone.SetFreq(KnobToFreq(k[KNOB_TONE], 800.0f, 12000.0f));

    // Undo the drive gain, but not below the gain that puts the clipped signal
    // at kClipLevel. At drive 0 the gain is 1, the same as the dry guitar.
    fixed_gain = fmaxf(1.0f / drive_gain, kClipLevel);
}

float Process(float in)
{
    float dry = in;
    float pre = tight.Process(dry); // ATone takes a reference
    float sig = mid.Process(tone.Process(SoftClip(drive_gain * pre)));
    float wet = sig * fixed_gain;
    return Limit(mix.Process(dry, wet) * level); // Process takes references
}

// LED2 shows the mid frequency picked with SW1: blue 750 Hz, green
// 1160 Hz, red 1800 Hz.
void UpdateUi(daisy::pedal_devkit::Hardware& hw, const Params& p, bool on)
{
    (void)on;
    const int f = p.setting[SET_MIDF];
    hw.led2.Set(f == 2, f == 1, f == 0); // red, green, blue
    hw.led2.Update();
}
} // namespace effect
