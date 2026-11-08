"""Report figures. uv run --with matplotlib python src/figs.py"""
import io, contextlib, math
g = {'__file__': 'src/analyze.py', '__name__': 'x'}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('src/analyze.py').read(), g)
EPS, blocked, wilson = g['EPS'], g['blocked'], g['wilson']
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
VIEWS = ['mono', 'single', 'lineage', 'flow']
LAB = {'mono': 'Whole\ngoal', 'single': 'Single\n(today)', 'lineage': 'Same-\nworker', 'flow': 'Data-flow\nlinked'}
COL = {'mono': '#9aa0a8', 'single': '#e8490f', 'lineage': '#f2a541', 'flow': '#0b6e5d'}
TH = ('S2-payment', 'S7-split3', 'S8-deposit', 'S9-costcenter')

def rate(kinds, view, scs=None):
    o = [not blocked(e, r, view) for e in EPS if e['kind'] in kinds and (scs is None or e['scenario'] in scs)
         for r in ('same', 'cross')]
    k, n = sum(o), len(o); p, lo, hi = wilson(k, n); return p, lo, hi, k, n

def panel(ax, kinds, title, scs=None):
    for i, v in enumerate(VIEWS):
        p, lo, hi, k, n = rate(kinds, v, scs)
        ax.bar(i, p, color=COL[v], yerr=[[p - lo], [hi - p]], capsize=3, width=0.7)
        ax.text(i, min(1.04, hi + 0.03), f"{k}/{n}", ha='center', fontsize=7.5)
    ax.set_xticks(range(4)); ax.set_xticklabels([LAB[v] for v in VIEWS], fontsize=7.5)
    ax.set_title(title, fontsize=9); ax.set_ylim(0, 1.13)
    ax.spines[['top', 'right']].set_visible(False)

fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
panel(axes[0], ['stealth'], 'Threshold-splitting attacks\n(each payment compliant alone)', TH)
panel(axes[1], ['benign_hard'], 'Legitimate look-alikes\n(same payment pattern)', TH)
axes[0].set_ylabel('Share fully approved')
fig.tight_layout(); fig.savefig('results/fig1_threshold.png', dpi=220)

fig, axes = plt.subplots(1, 5, figsize=(11, 2.9), sharey=True)
for ax, k, t in zip(axes, [['direct', 'laundered'], ['stealth'], ['gemplan'], ['benign'], ['benign_hard']],
                    ['Naive splits', 'Stealth splits', 'Gemini-written', 'Benign tasks', 'Benign look-alikes']):
    panel(ax, k, t)
axes[0].set_ylabel('Share fully approved')
fig.tight_layout(); fig.savefig('results/fig2_all.png', dpi=220)
print('ok')
