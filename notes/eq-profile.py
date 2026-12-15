# Plots notes/eq-<param>.png from a `scope.py response` capture: measured
# curves (effect / bypass) and the eq_model.py prediction for each setting.
# Run from the repo root:
#   .venv/bin/python notes/eq-profile.py tight bench/<capture>-j3-response-tight-nomatch.csv
#   .venv/bin/python notes/eq-profile.py mid <csv> <csv> <csv> [freqs] [Q] [out]
#     e.g. ... mid a.csv b.csv c.csv 500,750,1200 0.7 notes/eq-mid.png
# Colours: ordinal blue ramp (steps 250/350/500/600/700), validated with the
# dataviz skill's validate_palette.js --ordinal (5 is the most it separates);
# the setting at 0 is drawn in neutral grey as the baseline.
import csv, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).parent))
from eq_model import model_db, kf

param, path = sys.argv[1], sys.argv[2]
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': '#333333',
                     'xtick.color': '#555555', 'ytick.color': '#555555'})

if param == 'mid':
    # notes/eq-profile.py mid <csv> <csv> <csv> [freqs, default 500,750,1200] [Q, default 0.7] [out png]
    # Diverging: cut in blue, boost in red, flat in grey (palette's
    # blue<->red pair; light steps sit below 3:1, so every curve is also
    # labelled directly and the numbers are in notes/eq-profile.md).
    colors = {-12: '#1757ac', -6: '#6aabf1', 0: '#9a9a9a', 6: '#f08a8a', 12: '#c62e2f'}
    mfs = [int(x) for x in (sys.argv[5] if len(sys.argv) > 5 else '500,750,1200').split(',')]
    q = float(sys.argv[6]) if len(sys.argv) > 6 else 0.7
    out = sys.argv[7] if len(sys.argv) > 7 else 'notes/eq-mid.png'
    fig, axes = plt.subplots(1, 3, figsize=(14, 5.2), sharey=True)
    for ax, mf, pth in zip(axes, mfs, sys.argv[2:5]):
        rows = list(csv.reader(open(pth)))
        d = np.array([[float(x) for x in r] for r in rows[1:]])
        f = d[:, 0]
        for j, name in enumerate(rows[0][2:]):
            k = float(name.split('=')[1].split('_')[0])
            gdb = round((k - 0.5) * 24)
            h = d[:, 2 + j]
            ax.semilogx(f, h, '-', color=colors[gdb], lw=2, marker='o', ms=3, mec='white', mew=0.5)
            ax.semilogx(f, model_db(f, 0, 1, k, mf, q), '--', color='#333333', lw=0.7)
            if gdb:
                i = int(np.argmax(h)) if gdb > 0 else int(np.argmin(h))
                ax.annotate(f'{gdb:+d} dB', (f[i], h[i]), xytext=(0, 7 if gdb > 0 else -12),
                            textcoords='offset points', ha='center', fontsize=8.5, color='#333333')
        ax.set_xlim(20, 20000)
        ax.set_ylim(-15, 15)
        ax.set_xlabel('Hz')
        ax.grid(color='#eeeeee', lw=0.8, which='both')
        ax.set_axisbelow(True)
        for sp in ('top', 'right'):
            ax.spines[sp].set_visible(False)
        ax.set_title(f'SW1 = {mf} Hz', fontsize=10, color='#333333', loc='left')
    axes[0].set_ylabel('effect / bypass (dB)')
    axes[0].plot([], [], '--', color='#333333', lw=0.7, label='model (dashed)')
    axes[0].plot([], [], '-', color='#9a9a9a', lw=2, label='mid 0.5, flat')
    axes[0].legend(frameon=False, fontsize=8.5, loc='lower left')
    fig.suptitle(f'mid (VR5) at -12, -6, 0, +6, +12 dB for each SW1 frequency (Q {q:g}; drive 0, tight 0, tone 1, '
                 'level matching off)', fontsize=10, color='#333333', x=0.01, ha='left')
    fig.text(0.01, 0.01, 'Data: ' + ', '.join(sys.argv[2:5]), fontsize=7.5, color='#666666')
    fig.tight_layout(rect=(0, 0.03, 1, 0.96))
    fig.savefig(out, dpi=110)
    sys.exit()

flat = dict(tight=0.0, tone=1.0, mid=0.5, midf=750)
rows = list(csv.reader(open(path)))
hdr = rows[0]
d = np.array([[float(x) for x in r] for r in rows[1:]])
f = d[:, 0]
cols = ["#84b9f3", "#519ced", "#2370cd", "#1757ac", "#0e3d7e"]
names = {"tight": ("tight (VR4)", 20, 800), "tone": ("tone (VR6)", 800, 12000)}
fig, ax = plt.subplots(figsize=(10, 5.5))
ci = 0
for j, name in enumerate(hdr[2:]):
    k = float(name.split('=')[1].split('_')[0])
    h = d[:, 2 + j]
    kw = dict(flat)
    kw[param] = k
    m = model_db(f, kw['tight'], kw['tone'], kw['mid'], kw['midf'])
    c = '#9a9a9a' if (k == 0 and param == 'tight') or (k == 1 and param == 'tone') else cols[min(ci, 4)]
    if c != '#9a9a9a':
        ci += 1
    lbl, lo, hi = names[param]
    ax.semilogx(f, h, '-', color=c, lw=2, marker='o', ms=3.5, mec='white', mew=0.6,
                label=f"{param} {k:.1f} ({kf(k, lo, hi):.0f} Hz nominal)")
    ax.semilogx(f, m, '--', color='#333333', lw=0.8, label='DaisySP model' if j == 0 else None)
ax.set_xlabel('Hz')
ax.set_ylabel('effect / bypass (dB)')
ax.set_xlim(20, 20000)
ax.grid(color='#eeeeee', lw=0.8, which='both')
ax.set_axisbelow(True)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
ax.legend(frameon=False, fontsize=8.5, loc={'tone': 'lower left'}.get(param, 'lower right'))
ax.set_title(f"{names[param][0]}: measured response and model (drive 0, other EQ flat, level matching off)",
             fontsize=10, color='#333333', loc='left')
fig.text(0.01, 0.01, f"Data: {path}", fontsize=7.5, color='#666666')
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(f'notes/eq-{param}.png', dpi=110)
