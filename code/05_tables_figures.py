# -*- coding: utf-8 -*-
"""Step 5: Tables 2 and 3 and Figures 1-6 of protocol v1.0 (Section 21), from the PRISMA count
files, the codebook and the data files written by steps 2 and 3. Figures as PNG (600 dpi) and PDF, with the
font embedded as TrueType (pdf.fonttype 42) from the TrueType conversion of TeX Gyre Pagella in code/fonts/."""
import csv, json, re
from collections import Counter, defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from common import *

from matplotlib import font_manager
TTF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
for _f in sorted(x for x in os.listdir(TTF) if x.endswith('.ttf')):
    font_manager.fontManager.addfont(os.path.join(TTF, _f))
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['TeX Gyre Pagella TTF'], 'pdf.fonttype': 42, 'ps.fonttype': 42,
                     'mathtext.fontset': 'custom', 'mathtext.rm': 'TeX Gyre Pagella TTF', 'font.size': 8, 'axes.spines.top': False, 'axes.spines.right': False})
P, M = load_p(), load_m()
inc = included(P)
cluster_map(inc)
R = Registry('05_tables_figures')
d3 = d4 = json.load(open(PRISMA, encoding='utf-8'))  # flow counts (data/PRISMA_COUNTS.json)
SYS = S.STRATA_ORDER
SYSN = {'SYS-ROB': 'Robot', 'SYS-AIR': 'Aircraft/UAV', 'SYS-SPC': 'Spacecraft', 'SYS-VEH': 'Ground/marine vehicle',
        'SYS-DRV': 'Motor/drive', 'SYS-ENE': 'Energy', 'SYS-GEN': 'Generic FO system', 'SYS-OTH': 'Other process'}
LOC = ['PLANT', 'LAW', 'SURF', 'OBS', 'FILT', 'ADAPT']
FC = ['F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F0']
GREY, BLUE, ORANGE, DARK = '#9e9e9e', '#2b6ca3', '#d9822b', '#333333'


def save(fig, name):
    fig.savefig(out('figures/%s.pdf' % name), bbox_inches='tight', metadata={'CreationDate': None})
    fig.savefig(out('figures/%s.png' % name), dpi=600, bbox_inches='tight', facecolor='white')  # journal: 600 dpi, RGB 8-bit
    from PIL import Image
    Image.open(out('figures/%s.png' % name)).convert('RGB').save(out('figures/%s.png' % name), dpi=(600, 600))
    plt.close(fig)


# ---------- Table 2 ----------
sr = d3['search']  # counts and recall of the search day (data/PRISMA_COUNTS.json)
t2 = [[db, fld, lab, sr['date'], sr[k]['records_no_filters'], sr[k]['records_filters'], sr[k]['recall_A'], sr[k]['recall_B']]
      for db, fld, lab, k in (('Scopus', 'TITLE-ABS-KEY', 'S01', 'Scopus'), ('WoS CC', 'TS', 'X01', 'WoS_CC'))]
with open(out('results/table_2_search.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f); wr.writerow(['database', 'field', 'string', 'date', 'records_no_filters', 'records_filters', 'recall_A', 'recall_B']); wr.writerows(t2)
for r in t2:
    k = 'scopus' if r[0] == 'Scopus' else 'wos'
    R.add(k + '_nofilter', r[4]); R.add(k + '_filter', r[5])
    for i, lab in ((6, 'recA'), (7, 'recB')):
        a, b = r[i].split('/'); R.add('%s_%s_k' % (k, lab), a); R.add('%s_%s_n' % (k, lab), b)

# ---------- Table 3 ----------
cb = read(CODEBOOK)
keys = list(cb[0].keys())
fields = defaultdict(list)
for r in cb:
    v = list(r.values())
    if v[4]:
        fields[(v[1], v[2])].append(v[4])
with open(out('results/table_3_codebook.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f); wr.writerow(['field', 'layer', 'codes'])
    for (fld, lay), codes in sorted(fields.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        wr.writerow([fld, lay, ' / '.join(dict.fromkeys(codes))])
R.add('codebook_rows', len(cb)); R.add('codebook_fields', len(fields))

# ---------- Figure 1: PRISMA 2020 flow ----------
idn, scr, unc = d3['identification'], d3['screening_layer_M'], d3['full_text_eligibility_UNCERTAIN']
lp, el, fp = d3['layer_P_composition'], d3['eligible_layer_M_final'], d4['full_text_layer_P']
inr = d4['studies_included_in_review']
man = scr['records_excluded_manually_by_reason']; aut = scr['records_excluded_by_automation_tools']
boxes = [
    (0.02, 0.86, 0.44, 0.11, 'Records identified from databases (n = %d)\nScopus n = %d; WoS Core Collection n = %d\n(non-English records filtered: %d and %d)' % (
        idn['records_identified_from_databases']['total'], idn['records_identified_from_databases']['Scopus'], idn['records_identified_from_databases']['WoS_CC'],
        idn['excluded_by_language_filter_not_exported']['Scopus'], idn['excluded_by_language_filter_not_exported']['WoS_CC'])),
    (0.52, 0.86, 0.44, 0.11, 'Records identified by snowballing\n(distinct n = %d; added to screening n = %d)' % (
        idn['records_identified_from_other_methods_snowball']['distinct_records'], idn['records_identified_from_other_methods_snowball']['added_to_screening'])),
    (0.02, 0.72, 0.44, 0.09, 'Duplicate records removed (n = %d)' % idn['duplicate_records_removed']),
    (0.02, 0.56, 0.44, 0.12, 'Layer M: records screened on title, abstract\nand keywords (n = %d)' % scr['records_screened']),
    (0.52, 0.56, 0.44, 0.12, 'Records excluded (n = %d)\nby automation tools: no FO operator %d, review %d\nmanually: no fault event %d, detection or diagnosis\nonly %d, no FO operator %d, review %d, duplicate %d' % (
        scr['records_excluded_total'], aut['EX-FO'], aut['EX-REVIEW'], man['EX-FAULT'], man['EX-FDI'], man['EX-FO'], man['EX-REVIEW'], man['EX-DUP'])),
    (0.52, 0.41, 0.44, 0.12, 'Undecided records sought at full text (n = %d)\nnot retrieved n = %d; excluded n = %d\n(no fault event %d, no FO operator %d,\ndetection only %d); eligible n = %d' % (
        unc['reports_sought_for_retrieval'], unc['reports_not_retrieved'], sum(unc['reports_excluded_by_reason'].values()),
        unc['reports_excluded_by_reason']['EX-FAULT'], unc['reports_excluded_by_reason']['EX-FO'], unc['reports_excluded_by_reason']['EX-FDI'],
        unc['eligible_at_full_text']['INCLUDE'])),
    (0.02, 0.41, 0.44, 0.11, 'Eligible records, layer M (n = %d)\nFO proposals %d (%d on title and abstract,\n%d at full text); FO only as baseline %d' % (
        el['total'], el['by_decision']['INCLUDE'], el['by_decision']['INCLUDE'] - unc['eligible_at_full_text']['INCLUDE'],
        unc['eligible_at_full_text']['INCLUDE'], el['by_decision']['INCLUDE-COMP'])),
    (0.02, 0.24, 0.44, 0.13, 'Layer P: reports sought (n = %d)\ncensuses (a) %d, (b) %d, (c) %d; union %d\nstratified sample (d) %d of %d' % (
        fp['reports_sought_for_retrieval'], lp['census_a_comparison'], lp['census_b_robot'], lp['census_c_hardware'], lp['union_a_b_c'], lp['sample_d'], lp['frame_d'])),
    (0.52, 0.24, 0.44, 0.13, 'Reports not retrieved (n = %d)\nReports assessed (n = %d); excluded n = %d\n(no fault event %d, detection only %d,\nno FO operator %d)' % (
        fp['reports_not_retrieved'], fp['reports_assessed_for_eligibility'], sum(fp['reports_excluded_by_reason'].values()),
        fp['reports_excluded_by_reason']['EX-FAULT'], fp['reports_excluded_by_reason']['EX-FDI'], fp['reports_excluded_by_reason']['EX-FO'])),
    (0.02, 0.05, 0.94, 0.11, 'Studies included in the review (n = %d)\nwith full-text extraction (layer P) n = %d: FO proposals %d, FO only as baseline %d; %d dependency clusters\nlayer M only n = %d; H1 on layer-P clusters, H2 on the %d eligible layer-M records' % (
        inr['total'], inr['with_layer_P_full_text'], fp['studies_included_layer_P_by_decision']['INCLUDE'], fp['studies_included_layer_P_by_decision']['INCLUDE-COMP'],
        len(set(s['cluster'] for s in inc)), inr['layer_M_only'], el['eligible_for_H2_denominator_INCLUDE_only'])),
]
for k, v in (('identified', idn['records_identified_from_databases']['total']), ('dup', idn['duplicate_records_removed']),
             ('snow_distinct', idn['records_identified_from_other_methods_snowball']['distinct_records']),
             ('snow_added', idn['records_identified_from_other_methods_snowball']['added_to_screening']),
             ('screened', scr['records_screened']), ('excluded_M', scr['records_excluded_total']), ('eligible_M', el['total']),
             ('unc_sought', unc['reports_sought_for_retrieval']), ('unc_eligible', unc['eligible_at_full_text']['INCLUDE']),
             ('census_a', lp['census_a_comparison']), ('census_b', lp['census_b_robot']), ('census_c', lp['census_c_hardware']),
             ('union_abc', lp['union_a_b_c']), ('sample_d', lp['sample_d']), ('frame_d', lp['frame_d']),
             ('P_sought', fp['reports_sought_for_retrieval']), ('P_not_retrieved', fp['reports_not_retrieved']),
             ('P_assessed', fp['reports_assessed_for_eligibility']), ('P_excluded', sum(fp['reports_excluded_by_reason'].values())),
             ('P_included', inr['with_layer_P_full_text']), ('review_total', inr['total']), ('M_only', inr['layer_M_only'])):
    R.add('flow_' + k, v)
fig, ax = plt.subplots(figsize=(7.2, 8.2)); ax.axis('off')
for x, y, w, h, t in boxes:
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.005', fc='white', ec=DARK, lw=0.8))
    ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=7)
for (x1, y1), (x2, y2) in [((0.24, 0.86), (0.24, 0.81)), ((0.24, 0.72), (0.24, 0.68)), ((0.46, 0.62), (0.52, 0.62)),
                           ((0.74, 0.86), (0.46, 0.66)), ((0.24, 0.56), (0.24, 0.52)), ((0.40, 0.56), (0.52, 0.49)),
                           ((0.52, 0.47), (0.46, 0.47)), ((0.24, 0.41), (0.24, 0.37)), ((0.46, 0.30), (0.52, 0.30)),
                           ((0.24, 0.24), (0.24, 0.16))]:
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle='->', lw=0.8, color=DARK))
for y, lab in ((0.91, 'Identification'), (0.62, 'Screening'), (0.30, 'Full text'), (0.10, 'Included')):
    ax.text(-0.04, y, lab, rotation=90, ha='center', va='center', fontsize=8, weight='bold')
ax.set_xlim(-0.07, 1); ax.set_ylim(0, 1)
save(fig, 'figure_1_prisma_flow')

# ---------- Figure 2: eligible records per year and system ----------
rows = read(out('results/figure_2_data.csv'))
years = [r['year'] for r in rows]
cols = ['#2b6ca3', '#5fa2d6', '#9ccbe8', '#d9822b', '#f0b27a', '#7aa874', '#9e9e9e', '#c9c9c9']
fig, ax = plt.subplots(figsize=(7.2, 3.0)); bottom = [0] * len(rows)
for s, c in zip(SYS, cols):
    v = [int(r[s]) for r in rows]
    ax.bar(years, v, bottom=bottom, color=c, label=SYSN[s], width=0.75, edgecolor='white', lw=0.3)
    bottom = [a + b for a, b in zip(bottom, v)]
ax.set_ylabel('Eligible records (layer M)'); ax.legend(ncol=4, fontsize=6.5, frameon=False, loc='upper left')
plt.xticks(rotation=90); save(fig, 'figure_2_year_system')

# ---------- Figure 3: system x FO location (layer M) ----------
rows = read(out('results/figure_3_data.csv'))
mat = [[int(r[l]) for l in LOC] for r in rows]
fig, ax = plt.subplots(figsize=(5.0, 3.4))
im = ax.imshow(mat, cmap='Blues', aspect='auto')
for i, r in enumerate(mat):
    for j, v in enumerate(r):
        ax.text(j, i, v, ha='center', va='center', fontsize=7, color='white' if v > max(map(max, mat)) * 0.55 else DARK)
ax.set_xticks(range(len(LOC))); ax.set_xticklabels(['Plant', 'Law', 'Surface', 'Observer', 'Filter', 'Adaptation'])
ax.set_yticks(range(len(SYS))); ax.set_yticklabels([SYSN[s] for s in SYS])
ax.set_xlabel('Location of the FO element'); fig.colorbar(im, ax=ax, shrink=0.8, label='Eligible records')
save(fig, 'figure_3_system_location')

# ---------- Figure 4: effect direction plot ----------
rows = [r for r in read(out('results/figure_4_data.csv')) if r['fairness'] in ('fair', 'partial', 'unfair', 'io_other')]
order = {'fair': 0, 'partial': 1, 'unfair': 2, 'io_other': 3}
FCORD = ['F1', 'F2', 'F4', 'F5', 'F6', 'F7', 'F8', 'F0']
prim = lambda r: next((c for c in FCORD if c in r['fault_class'].split(';')), 'F0')
rows.sort(key=lambda r: (order[r['fairness']], FCORD.index(prim(r)), r['cluster']))
show = [r for r in rows if r['fairness'] in ('fair', 'partial')]
LOCW = {'PLANT': 'Plant', 'LAW': 'Law', 'SURF': 'Surface', 'OBS': 'Observer', 'FILT': 'Filter', 'ADAPT': 'Adaptation', 'COMP': 'Comparator'}
sym = {'FO_BETTER': ('^', BLUE), 'FO_WORSE': ('v', ORANGE), 'EQUAL': ('D', GREY), 'MIXED': ('s', DARK), 'NR': ('o', 'white')}
fig, ax = plt.subplots(figsize=(7.2, 4.2))
for i, r in enumerate(show):
    m, c = sym[r['direction']]
    ax.scatter(0, i, marker=m, s=34, c=c, edgecolors=DARK, linewidths=0.6, zorder=3)
    ax.text(0.15, i, r['evidence_level'], va='center', fontsize=6.5)
    ax.text(0.45, i, ', '.join(r['fault_class'].split(';')), va='center', fontsize=6.5)
    ax.text(1.0, i, ', '.join(LOCW[x] for x in r['fo_location'].split(';')), va='center', fontsize=6.5)
    if i and r['fairness'] == show[i - 1]['fairness'] and prim(r) != prim(show[i - 1]):
        ax.axhline(i - 0.5, xmin=0.0, xmax=1.0, color=GREY, lw=0.3, ls=':')
ax.set_yticks(range(len(show))); ax.set_yticklabels(['%s (%s)' % (r['cluster'], 'fair' if r['fairness'] == 'fair' else 'partial') for r in show], fontsize=6.5)
ax.invert_yaxis(); ax.set_xlim(-0.3, 1.75); ax.set_xticks([]); ax.tick_params(axis='y', length=0)
for x, t in ((0, 'Direction'), (0.15, 'Evidence'), (0.45, 'Fault classes'), (1.0, 'Location of the FO element')):
    ax.text(x, -1.2, t, fontsize=7, weight='bold', ha='center' if x == 0 else 'left')
nf = sum(r['fairness'] == 'fair' for r in show)
ax.axhline(nf - 0.5, color=GREY, lw=0.6, ls='--')
for k, (m, c) in sym.items():
    ax.scatter([], [], marker=m, c=c, edgecolors=DARK, linewidths=0.6, label={'FO_BETTER': 'FO better', 'FO_WORSE': 'FO worse', 'EQUAL': 'Equal (< 5%)', 'MIXED': 'Mixed', 'NR': 'Not reported'}[k])
ax.legend(loc='upper center', bbox_to_anchor=(0.5, 0.0), ncol=5, fontsize=6.5, frameon=False)
ax.spines['left'].set_visible(False); ax.spines['bottom'].set_visible(False)
save(fig, 'figure_4_effect_direction')
R.add('fig4_rows', len(show))

# ---------- Figure 5: fault model x FO location matrix ----------
rows = read(out('results/figure_5_data.csv'))
EV = {'': -1, 'E0': 0, 'E1': 1, 'E2': 2, 'E3': 3, 'E4': 4}
grid = [[EV[next(r['highest_evidence'] for r in rows if r['fault_class'] == c and r['fo_location'] == l)] for l in LOC] for c in FC]
cnt = [[int(next(r['P_studies'] for r in rows if r['fault_class'] == c and r['fo_location'] == l)) for l in LOC] for c in FC]
fair = [[int(next(r['P_fair_pair_studies'] for r in rows if r['fault_class'] == c and r['fo_location'] == l)) for l in LOC] for c in FC]
from matplotlib.colors import ListedColormap, BoundaryNorm
cmap = ListedColormap(['#ffffff', '#e3eef8', '#b6d3ec', '#6fa8d8', '#2b6ca3', '#0b3d6b'])
fig, ax = plt.subplots(figsize=(5.6, 4.2))
ax.imshow(grid, cmap=cmap, norm=BoundaryNorm([-1.5, -0.5, 0.5, 1.5, 2.5, 3.5, 4.5], 6), aspect='auto')
for i in range(len(FC)):
    for j in range(len(LOC)):
        t = str(cnt[i][j]) if cnt[i][j] else ''
        if fair[i][j]:
            t += '\n(%d fair)' % fair[i][j]
        ax.text(j, i, t, ha='center', va='center', fontsize=6.5, color='white' if grid[i][j] >= 3 else DARK)
ax.set_xticks(range(len(LOC))); ax.set_xticklabels(['Plant', 'Law', 'Surface', 'Observer', 'Filter', 'Adaptation'])
ax.set_yticks(range(len(FC))); ax.set_yticklabels(['F1 loss of effectiveness', 'F2 bias or drift', 'F3 reduced bound', 'F4 stuck or locked', 'F5 floating or total loss',
                                                    'F6 intermittent or time-varying', 'F7 parametric component fault', 'F8 sensor fault', 'F0 fault without a model'])
for k, e in enumerate(['none', 'E0', 'E1', 'E2', 'E3', 'E4']):
    ax.scatter([], [], marker='s', s=40, c=[cmap(k)], edgecolors=GREY, label=e)
ax.legend(title='Highest evidence', fontsize=6, title_fontsize=6.5, frameon=False, bbox_to_anchor=(1.01, 1), loc='upper left')
ax.set_xlabel('Location of the FO element (layer P, studies; fair-pair studies in parentheses)')
save(fig, 'figure_5_fault_location_matrix')

# ---------- Figure 6: author groups ----------
g = Counter(s['author_group'] for s in inc)
sizes = Counter(g.values())
big = sorted([(k, v) for k, v in g.items() if v >= 3], key=lambda kv: (-kv[1], kv[0]))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.8), gridspec_kw={'width_ratios': [1, 2]})
a1.bar(sorted(sizes), [sizes[k] for k in sorted(sizes)], color=BLUE, width=0.8)
a1.set_xticks(sorted(sizes)); a1.set_xlim(0, max(sizes) + 1)
a1.set_xlabel('Studies per author group'); a1.set_ylabel('Author groups')
def glabel(k):  # most frequent first author of the group (ties: alphabetical), then the group identifier of Data S1
    fa = Counter(' '.join(t for t in s['first_author'].split() if not re.fullmatch(r'([A-Z]\.-?)+', t)) for s in inc if s['author_group'] == k)
    top = sorted(fa.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    return '%s (%s)' % (top, k)
a2.barh([glabel(k) for k, _ in big][::-1], [v for _, v in big][::-1], color=BLUE)
a2.set_xlabel('Included studies (groups with 3 or more)')
save(fig, 'figure_6_author_groups')
R.add('groups', len(g)); R.add('groups_single', sizes[1]); R.add('groups_ge3', len(big)); R.add('group_max', max(g.values()))
R.add('groups_multi_studies', sum(v for v in g.values() if v >= 2))
R.write()
print('Table 2', t2)
print('groups', len(g), 'singletons', sizes[1], 'groups >= 3', len(big), 'max', max(g.values()))
