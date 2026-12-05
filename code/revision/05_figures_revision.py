# -*- coding: utf-8 -*-
"""Revision R1 figures, in the style of the published package (TeX Gyre Pagella TTF, PDF with TrueType fonts and
PNG at 600 dpi, RGB): Figure 4 revised as two panels (fair pairs; partial pairs with the documented reason why
equivalent tuning is not met) and a new figure of the fair-cluster count under every analysis (threshold 10).
Reads results/figure_4_data.csv and results_revision/table_6_robustness_fair_count.csv; writes figures_revision/."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common_revision import PKG, OUT as RES, FIG
from reasons_iii import REASON
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
TTF = os.path.join(PKG, 'code', 'fonts')
for f in sorted(x for x in os.listdir(TTF) if x.endswith('.ttf')):
    font_manager.fontManager.addfont(os.path.join(TTF, f))
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['TeX Gyre Pagella TTF'], 'pdf.fonttype': 42, 'ps.fonttype': 42,
                     'mathtext.fontset': 'custom', 'mathtext.rm': 'TeX Gyre Pagella TTF', 'font.size': 8,
                     'axes.spines.top': False, 'axes.spines.right': False})
assert 'Pagella' in font_manager.findfont('TeX Gyre Pagella TTF')
OUT = FIG
GREY, BLUE, ORANGE, DARK = '#9e9e9e', '#2b6ca3', '#d9822b', '#333333'
def save(fig, name):
    fig.savefig(os.path.join(OUT, name + '.pdf'), bbox_inches='tight', metadata={'CreationDate': None})
    fig.savefig(os.path.join(OUT, name + '.png'), dpi=600, bbox_inches='tight', facecolor='white')
    from PIL import Image
    Image.open(os.path.join(OUT, name + '.png')).convert('RGB').save(os.path.join(OUT, name + '.png'), dpi=(600, 600))
    plt.close(fig)
rows = [r for r in csv.DictReader(open(os.path.join(PKG, 'results', 'figure_4_data.csv'), encoding='utf-8')) if r['fairness'] in ('fair', 'partial')]
FCORD = ['F1', 'F2', 'F4', 'F5', 'F6', 'F7', 'F8', 'F0']
prim = lambda r: next((c for c in FCORD if c in r['fault_class'].split(';')), 'F0')
rows.sort(key=lambda r: ({'fair': 0, 'partial': 1}[r['fairness']], FCORD.index(prim(r)), r['cluster']))
LOCW = {'PLANT': 'Plant', 'LAW': 'Law', 'SURF': 'Surface', 'OBS': 'Observer', 'FILT': 'Filter', 'ADAPT': 'Adaptation', 'COMP': 'Comparator'}
TUNE = {'COPIED': 'Gains copied', 'DIFF_METHOD': 'Different methods', 'UNDESCRIBED': 'Not described'}
def tuning(r):
    ids = [i for i in r['studies_of_type'].split(';') if i in REASON]
    ks = sorted({REASON[i][0] for i in ids})
    return 'Equivalent' if r['fairness'] == 'fair' else '; '.join(TUNE[k] for k in ks)
sym = {'FO_BETTER': ('^', BLUE), 'FO_WORSE': ('v', ORANGE), 'EQUAL': ('D', GREY), 'MIXED': ('s', DARK), 'NR': ('o', 'white')}
fair = [r for r in rows if r['fairness'] == 'fair']; part = [r for r in rows if r['fairness'] == 'partial']
fig, axes = plt.subplots(2, 1, figsize=(7.2, 4.6), gridspec_kw={'height_ratios': [len(fair) + 2.1, len(part) + 2.1], 'hspace': 0.08})
for ax, sub, title in ((axes[0], fair, '(a) Fair pairs: criteria (i)–(iv) met under the same fault'),
                       (axes[1], part, '(b) Partial pairs: same architecture and fault; equivalent tuning not met')):
    for i, r in enumerate(sub):
        m, c = sym[r['direction']]
        ax.scatter(0, i, marker=m, s=34, c=c, edgecolors=DARK, linewidths=0.6, zorder=3)
        ax.text(0.15, i, r['evidence_level'], va='center', fontsize=6.5)
        ax.text(0.40, i, ', '.join(r['fault_class'].split(';')), va='center', fontsize=6.5)
        ax.text(0.85, i, ', '.join(LOCW[x] for x in r['fo_location'].split(';')), va='center', fontsize=6.5)
        ax.text(1.42, i, tuning(r), va='center', fontsize=6.5)
        if i and prim(r) != prim(sub[i - 1]):
            ax.axhline(i - 0.5, color=GREY, lw=0.3, ls=':')
    ax.set_yticks(range(len(sub))); ax.set_yticklabels([r['cluster'] for r in sub], fontsize=6.5)
    ax.set_ylim(len(sub) - 0.5, -1.6); ax.set_xlim(-0.3, 2.05); ax.set_xticks([]); ax.tick_params(axis='y', length=0)
    for x, t in ((0, 'Direction'), (0.15, 'Evidence'), (0.40, 'Fault classes'), (0.85, 'FO element'), (1.42, 'Tuning of the integer pair')):
        ax.text(x, -1.1, t, fontsize=7, weight='bold', ha='center' if x == 0 else 'left')
    ax.set_title(title, fontsize=7.5, loc='left', pad=2)
    ax.spines['left'].set_visible(False); ax.spines['bottom'].set_visible(False)
for k, (m, c) in sym.items():
    axes[1].scatter([], [], marker=m, c=c, edgecolors=DARK, linewidths=0.6, label={'FO_BETTER': 'FO better', 'FO_WORSE': 'FO worse', 'EQUAL': 'Equal (< 5%)', 'MIXED': 'Mixed', 'NR': 'Not reported'}[k])
axes[1].legend(loc='upper center', bbox_to_anchor=(0.5, 0.0), ncol=5, fontsize=6.5, frameon=False)
save(fig, 'figure_4_effect_direction_R1')
# robustness figure
rob = list(csv.DictReader(open(os.path.join(RES, 'table_6_robustness_fair_count.csv'), encoding='utf-8')))
lab = [r['analysis'].split(':')[0] if ':' in r['analysis'] else 'Main' for r in rob]
lab = ['Registered' if r['analysis'].startswith('Registered') else r['analysis'].split(':')[0] for r in rob]
val = [float(r['fair']) for r in rob]
fig, ax = plt.subplots(figsize=(6.4, 3.0))
for i, (l, v, r) in enumerate(zip(lab, val, rob)):
    c = BLUE if v < 10 else ORANGE
    ax.plot([0, v], [i, i], color=GREY, lw=0.6)
    ax.scatter(v, i, s=26, c=c, edgecolors=DARK, linewidths=0.5, zorder=3)
    if l.startswith('S19'):
        ax.plot([v, 10], [i, i], color=BLUE, lw=0.8, ls=':')
        ax.plot([9, 9], [i - 0.18, i + 0.18], color=BLUE, lw=0.8); ax.plot([10, 10], [i - 0.18, i + 0.18], color=BLUE, lw=0.8)
    txt = ('%.1f' % v if l.startswith('S19') else '%d' % v) + ' of ' + r['units'] + ('  (one-sided 95% upper limit 9–10)' if l.startswith('S19') else '')
    ax.text((10.4 if l.startswith('S19') else v + 0.4), i, txt, va='center', fontsize=6.5, bbox=dict(facecolor='white', edgecolor='none', pad=0.3))
ax.axvline(10, color=DARK, lw=0.8, ls='--'); ax.text(10.2, -0.9, 'Threshold (10)', fontsize=6.5, va='center')
ax.set_yticks(range(len(lab))); ax.set_yticklabels(lab, fontsize=7); ax.invert_yaxis()
ax.set_xlabel('Fair clusters'); ax.set_xlim(0, 28); ax.spines['left'].set_visible(False); ax.tick_params(axis='y', length=0)
save(fig, 'figure_5_robustness_fair_count')
print('figures written to figures_revision/')
