# Plots notes/drive-vs-level.png from `scope.py param` captures of the drive
# knob at several input levels: THD at J3 against drive, one curve per level.
# Run from the repo root, with one CSV per level, lowest level first:
#   .venv/bin/python notes/drive-curve.py bench/<capture>-j3-param-drive-<N>mv.csv ...
import csv, re, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

paths = sys.argv[1:]
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': '#333333',
                     'xtick.color': '#555555', 'ytick.color': '#555555'})
# Ordinal blue ramp, light = quiet input; every curve is also labelled.
ramp = plt.matplotlib.colors.LinearSegmentedColormap.from_list('b', ['#84b9f3', '#2370cd', '#0e3d7e'])
fig, ax = plt.subplots(figsize=(10, 5.5))
for path, c in zip(paths, ramp(np.linspace(0, 1, len(paths)))):
    mv = re.search(r'(\d+)mv', path).group(1)
    rows = list(csv.DictReader(open(path)))
    x = np.array([float(r['drive']) for r in rows])
    thd = np.array([float(r['thd']) * 100 for r in rows])
    ax.plot(x, thd, '-', color=c, lw=2, marker='o', ms=4, mec='white', mew=0.6, label=f'{mv} mV')
    # label where the curve passes 20%
    ax.annotate(f'{mv} mV', (np.interp(20, thd, x), 20), xytext=(4, -10), textcoords='offset points',
                fontsize=8.5, color='#333333')
ax.set_xlim(0, 1)
ax.set_ylim(0, 42)
ax.set_xlabel('drive (0..1, set over J7)')
ax.set_ylabel('THD at J3 (%)')
ax.grid(color='#eeeeee', lw=0.8)
ax.set_axisbelow(True)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
ax.legend(title='1 kHz input, peak', frameon=False, fontsize=8.5, loc='upper left')
ax.set_title('THD against drive (wet only, EQ flat, level matching on)', fontsize=10, color='#333333', loc='left')
fig.text(0.01, 0.01, f'Data: {paths[0]} and the other levels of that series', fontsize=7.5, color='#666666')
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig('notes/drive-vs-level.png', dpi=110)
