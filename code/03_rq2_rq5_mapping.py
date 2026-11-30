# -*- coding: utf-8 -*-
"""Step 3: RQ2-RQ5 (protocol v1.0, Section 14), exploratory associations EA1-EA3, item FO-8 and
finite-time claims, and the data of Tables 4, 6, 7, 8 and 10 (Part B) and Figures 2, 3 and 5.
Layer M: census counts with Wilson 95 %. Layer P: unweighted n and design-weighted shares with a
stratified bootstrap (2000 replicates, seed 20261127). Denominator: eligible studies of the main
corpus, INCLUDE-COMP excluded."""
import csv, re, statistics
from collections import Counter, defaultdict
from common import *

P, M = load_p(), load_m()
W = exact_weights(P)
inc_all = included(P)
cluster_map(inc_all)
inc = included(P, comp=False)
R = Registry('03_rq2_rq5_mapping')
L = []
EORD = ['E0', 'E1', 'E2', 'E3', 'E4']
SYS = S.STRATA_ORDER
FC = ['F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F0', 'FC']
LOC = ['PLANT', 'LAW', 'SURF', 'OBS', 'FILT', 'ADAPT']
COPY = ['system', 'system_all', 'robot_subtype', 'gen_method', 'mas', 'fo_location', 'fo_summary', 'fault_class', 'accommodation', 'broad_fault']


def fv(r, f):
    """Layer-M value; UNCERTAIN records resolved at full text take their full-text code (as in the screening of layer M)."""
    return r['ft_' + f] if r['decision'] == 'UNCERTAIN' and f in COPY else r[f]


# ---------------- layer M ----------------
_, _, MEL = h2_counts(M)
nM = len(MEL)
L.append('Layer M: eligible records of the main corpus (INCLUDE-COMP excluded): %d' % nM)
R.add('M_n', nM)
mrows = []


def mcount(var, multi):
    c = Counter()
    for r in MEL:
        v = fv(r, var) if var != 'evidence_bin' else r[var]
        for t in (split(v) if multi else [v]):
            c[t] += 1
    for t, k in sorted(c.items(), key=lambda kv: -kv[1]):
        p, lo, hi = E.wilson(k, nM)
        mrows.append([var, t, k, nM, pct(p), pct(lo), pct(hi)])
        R.add('M_%s_%s_k' % (var, t), k); R.add('M_%s_%s_pct' % (var, t), pct(p))
        R.add('M_%s_%s_lo' % (var, t), pct(lo)); R.add('M_%s_%s_hi' % (var, t), pct(hi))
    L.append('M %s: ' % var + ', '.join('%s %d (%s %%)' % (t, k, pct(k / nM)) for t, k in sorted(c.items(), key=lambda kv: -kv[1])))
    return c


for var, multi in (('system', False), ('fo_summary', False), ('fo_location', True), ('fault_class', True),
                   ('accommodation', True), ('evidence_bin', False), ('mas', False), ('gen_method', False)):
    mcount(var, multi)
with open(out('results/rq2_rq4_layer_M.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f); wr.writerow(['variable', 'code', 'k', 'n', 'pct', 'wilson_lo', 'wilson_hi']); wr.writerows(mrows)
# Figure 2 and Figure 3 data
yr = Counter((r['year'], fv(r, 'system')) for r in MEL)
with open(out('results/figure_2_data.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f); wr.writerow(['year'] + SYS + ['total'])
    for y in sorted(set(r['year'] for r in MEL)):
        wr.writerow([y] + [yr[(y, s)] for s in SYS] + [sum(yr[(y, s)] for s in SYS)])
ys = Counter(r['year'] for r in MEL)
R.add('M_years_min', min(ys)); R.add('M_years_max', max(ys))
R.add('M_2020plus', sum(v for y, v in ys.items() if int(y) >= 2020)); R.add('M_2020plus_pct', pct(sum(v for y, v in ys.items() if int(y) >= 2020) / nM))
sl = Counter((fv(r, 'system'), t) for r in MEL for t in split(fv(r, 'fo_location')))
with open(out('results/figure_3_data.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f); wr.writerow(['system'] + LOC + ['ND', 'COMP'])
    for s in SYS:
        wr.writerow([s] + [sl[(s, l)] for l in LOC + ['ND', 'COMP']])

# ---------------- layer P ----------------
nP = len(inc)
L.append('')
L.append('Layer P: included studies (INCLUDE-COMP excluded): %d' % nP)
R.add('P_n', nP)
prows = []


def padd(var, code, pred, base=None, label=None):
    b = base if base is not None else inc
    r = wprop(b, W, pred)
    prows.append([var, label or code, r['k'], r['n'], pct(r['p']), pct(r['lo']), pct(r['hi']), pct(r['wp']), pct(r['wlo']), pct(r['whi'])])
    key = 'P_%s_%s' % (var, code)
    R.add(key + '_k', r['k']); R.add(key + '_n', r['n']); R.add(key + '_pct', pct(r['p']))
    R.add(key + '_lo', pct(r['lo'])); R.add(key + '_hi', pct(r['hi']))
    R.add(key + '_wpct', pct(r['wp'])); R.add(key + '_wlo', pct(r['wlo'])); R.add(key + '_whi', pct(r['whi']))
    return r


def pvar(var, multi, codes=None):
    vals = Counter(t for s in inc for t in (split(s[var]) if multi else [s[var]]))
    for c in (codes or sorted(vals, key=lambda k: -vals[k])):
        padd(var, c, (lambda s, c=c: c in split(s[var])) if multi else (lambda s, c=c: s[var] == c))
    L.append('P %s: ' % var + ', '.join('%s %d' % (t, vals[t]) for t in sorted(vals, key=lambda k: -vals[k])))


pvar('system', False, SYS)
pvar('fo_summary', False)
pvar('fo_location', True, LOC)
padd('fo_location', 'LAW_or_SURF', lambda s: bool(set(split(s['fo_location'])) & {'LAW', 'SURF'}), label='LAW or SURF (merged, S16)')
pvar('fault_class', True, [c for c in FC if any(c in split(s['fault_class']) for s in inc)])
pvar('normal_form', False, ['FULL', 'PARTIAL', 'NONE'])
pvar('accommodation', False)
pvar('evidence_level', False, EORD)
padd('evidence_level', 'E3E4', lambda s: s['evidence_level'] in ('E3', 'E4'), label='E3 or E4')
padd('fault_profile', 'NR', lambda s: s['fault_profile'] == 'NR', label='not stated or other (e.g., sinusoidal)')
for c in ('ABRUPT', 'INTERMITTENT', 'INCIPIENT'):
    padd('fault_profile', c, lambda s, c=c: s['fault_profile'] == c)
pvar('op_definition', True)
pvar('op_approx', False)
pvar('memory_handling', False)
pvar('tuning', False)
padd('cost_reported', '1', lambda s: s['cost_reported'] == '1')
padd('op_local', '1', lambda s: s['op_local'] == '1')
pvar('stability_tool', True)
pvar('ft_claim', False, ['FT_FO', 'FT_IO', 'FT_NONE'])
padd('mas', '1', lambda s: s['mas'] == '1')

# Table 6: operator realization completeness
T6 = [('definition', lambda s: s['op_definition'] not in ('', 'NR')),
      ('approximation', lambda s: s['op_approx'] not in ('', 'NR')),
      ('parameters', lambda s: s['op_params'] not in ('', 'NR')),
      ('memory_handling', lambda s: s['memory_handling'] not in ('', 'NR')),
      ('sampling', lambda s: s['sampling'] not in ('', 'NR')),
      ('orders', lambda s: s['orders'] not in ('', 'NR')),
      ('tuning', lambda s: s['tuning'] not in ('', 'NR')),
      ('cost', lambda s: s['cost_reported'] == '1'),
      ('finite_time_claim_FO', lambda s: s['ft_claim'] == 'FT_FO'),
      ('finite_time_claim_IO', lambda s: s['ft_claim'] == 'FT_IO')]
t6 = []
for name, pr in T6:
    r = padd('T6', name, pr)
    t6.append([name, r['k'], r['n'], pct(r['p']), pct(r['wp']), pct(r['wlo']), pct(r['whi'])])
with open(out('results/table_6_operator_realization.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f); wr.writerow(['item', 'n', 'N', 'pct_unweighted', 'pct_weighted', 'boot_lo', 'boot_hi']); wr.writerows(t6)
nall = sum(1 for s in inc if all(pr(s) for _, pr in T6[:8]))
R.add('T6_all8', nall)

# Table 7: checklist adherence by item and system stratum
items = ['fi_%d' % i for i in range(1, 14)] + ['fo_%d' % i for i in range(1, 9)]
t7 = []
for it in items:
    base = [s for s in inc if s[it] in ('0', '1')]
    r = padd('T7', it, lambda s, it=it: s[it] == '1', base=base)
    row = [it.upper().replace('_', '-'), r['k'], r['n'], pct(r['p']), pct(r['wp']), pct(r['wlo']), pct(r['whi'])]
    for h in SYS:
        b = [s for s in base if s['system'] == h]
        row.append('%d/%d' % (sum(s[it] == '1' for s in b), len(b)))
    t7.append(row)
with open(out('results/table_7_reporting_checklist.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f); wr.writerow(['item', 'n', 'N', 'pct_unweighted', 'pct_weighted', 'boot_lo', 'boot_hi'] + SYS); wr.writerows(t7)
fo_score = {s['id']: sum(s['fo_%d' % i] == '1' for i in range(1, 9)) for s in inc}
fi_score = {s['id']: sum(s['fi_%d' % i] == '1' for i in range(1, 14)) for s in inc}
R.add('fo_items_median', '%g' % statistics.median(fo_score.values())); R.add('fi_items_median', '%g' % statistics.median(fi_score.values()))
R.add('fo_items_max', max(fo_score.values())); R.add('fi_items_max', max(fi_score.values()))
R.add('FO8_k', sum(s['fo_8'] == '1' for s in inc)); R.add('FO7_k', sum(s['fo_7'] == '1' for s in inc))
L.append('FO-8 (memory and history at fault onset) = 1 in %d of %d; memory_handling stated in %d' % (
    sum(s['fo_8'] == '1' for s in inc), nP, sum(s['memory_handling'] not in ('', 'NR') for s in inc)))
L.append('Finite-time or fixed-time claims for FO-governed states (FT_FO): %d of %d; for integer-order states only (FT_IO): %d' % (
    sum(s['ft_claim'] == 'FT_FO' for s in inc), nP, sum(s['ft_claim'] == 'FT_IO' for s in inc)))
ftfo = [s for s in inc if s['ft_claim'] == 'FT_FO']
R.add('FTFO_with_FO_lyap', sum('FO_LYAPUNOV_ML' in split(s['stability_tool']) for s in ftfo))

# fault onset fraction (limited reliability; descriptive only)
on = [float(s['fault_onset_fraction']) for s in inc if s['fault_onset_fraction'] not in ('', 'NR')]
q = statistics.quantiles(on, n=4) if len(on) >= 3 else [float('nan')] * 3
L.append('Fault onset fraction (limited reliability; descriptive): reported in %d of %d; median %.2f (IQR %.2f-%.2f); onset 0 in %d' % (
    len(on), nP, statistics.median(on), q[0], q[2], sum(1 for x in on if x == 0)))
R.add('onset_n', len(on)); R.add('onset_median', '%.2f' % statistics.median(on)); R.add('onset_q1', '%.2f' % q[0]); R.add('onset_q3', '%.2f' % q[2])
R.add('onset_zero', sum(1 for x in on if x == 0))

# Table 4: fault class x evidence level with hardware by class
t4 = []
for c in [x for x in FC if any(x in split(s['fault_class']) for s in inc)]:
    b = [s for s in inc if c in split(s['fault_class'])]
    ev = Counter(s['evidence_level'] for s in b)
    hwn = sum(1 for s in inc if c in split(s['hw_fault_classes']))
    t4.append([c] + [ev[e] for e in EORD] + [len(b), hwn])
    R.add('T4_%s_n' % c, len(b)); R.add('T4_%s_hw' % c, hwn)
    for e in EORD:
        R.add('T4_%s_%s' % (c, e), ev[e])
with open(out('results/table_4_fault_evidence.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f); wr.writerow(['fault_class'] + EORD + ['studies', 'hardware_runs_with_this_class']); wr.writerows(t4)
hw = [s for s in inc if s['evidence_level'] in ('E3', 'E4')]
R.add('hw_studies', len(hw)); R.add('hw_with_class', sum(1 for s in hw if split(s['hw_fault_classes']) and s['hw_fault_classes'] != 'NONE'))

# Figure 5 data: fault class x FO location, highest evidence, counts (layer P) and layer-M counts
cell = defaultdict(list)
for s in inc:
    for c in split(s['fault_class']):
        for l in split(s['fo_location']):
            cell[(c, l)].append(s)
cellm = Counter((c, l) for r in MEL for c in split(fv(r, 'fault_class')) for l in split(fv(r, 'fo_location')))
fair_ids = set(s['id'] for s in inc if s['comp_type'] == 'PAIR_FAIR')
with open(out('results/figure_5_data.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f)
    wr.writerow(['fault_class', 'fo_location', 'P_studies', 'P_weighted', 'highest_evidence', 'P_E3E4', 'P_fair_pair_studies', 'M_records'])
    for c in FC:
        for l in LOC:
            v = cell.get((c, l), [])
            wr.writerow([c, l, len(v), '%.1f' % sum(W[s['id']] for s in v),
                         max((s['evidence_level'] for s in v), key=EORD.index) if v else '',
                         sum(s['evidence_level'] in ('E3', 'E4') for s in v), sum(s['id'] in fair_ids for s in v), cellm[(c, l)]])
empty = sum(1 for c in FC[:8] for l in LOC if not cell.get((c, l)))
R.add('fig5_empty_cells', empty); R.add('fig5_cells', 8 * len(LOC))
R.add('fig5_cells_hw', sum(1 for c in FC[:8] for l in LOC if any(s['evidence_level'] in ('E3', 'E4') for s in cell.get((c, l), []))))

# Table 8: robot stratum (layer P), with and without the studies shared with the related review (S11)
shared_doi = set(x.strip().rstrip('.').lower() for x in open(STRINGS, encoding='utf-8').read().split('== Known-item set A (DOIs) ==\n')[1].split('\n')[0].split(';'))
shared = set(r['id'] for r in M if r['doi'].strip().lower() in shared_doi)
rob = [s for s in inc if s['system'] == 'SYS-ROB']
R.add('shared_M', len(shared)); R.add('shared_elig_M', sum(1 for r in MEL if r['id'] in shared))
R.add('rob_P', len(rob)); R.add('rob_P_shared', sum(1 for s in rob if s['id'] in shared))
R.add('rob_M', sum(1 for r in MEL if fv(r, 'system') == 'SYS-ROB'))
with open(out('results/table_8_robots.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f)
    wr.writerow(['study', 'first_author', 'year', 'robot_subtype', 'shared_with_related_review', 'fault_class', 'fo_location', 'accommodation', 'evidence_level', 'comp_type', 'direction'])
    for s in sorted(rob, key=lambda s: s['id']):
        wr.writerow([s['id'], s['first_author'], s['year'], s['robot_subtype'], int(s['id'] in shared), s['fault_class'], s['fo_location'],
                     s['accommodation'], s['evidence_level'], s['comp_type'], s['direction']])
for tag, base in (('rob', rob), ('rob_noshared', [s for s in rob if s['id'] not in shared])):
    R.add(tag + '_n', len(base))
    R.add(tag + '_E3E4', sum(s['evidence_level'] in ('E3', 'E4') for s in base))
    R.add(tag + '_pairs', sum(s['comp_type'] in PAIR_TYPES[:3] for s in base))
    R.add(tag + '_fair', sum(s['comp_type'] == 'PAIR_FAIR' for s in base))
    for l in LOC:
        R.add('%s_loc_%s' % (tag, l), sum(l in split(s['fo_location']) for s in base))
L.append('Robot stratum (P): %d studies, %d shared with the related review; E3-E4 %d; PAIR_* %d' % (
    len(rob), sum(s['id'] in shared for s in rob), sum(s['evidence_level'] in ('E3', 'E4') for s in rob), sum(s['comp_type'] in PAIR_TYPES[:3] for s in rob)))
open(out('results/studies_shared_related_review.csv'), 'w', encoding='utf-8').write('id\n' + '\n'.join(sorted(shared)) + '\n')

# Table 10 Part B: benchmark fault scenarios (Section 13.2)
NUM = re.compile(r'-?\d+(?:\.\d+)?')


def mag(s, c):
    for part in s['fault_magnitude'].split(';'):
        if part.startswith(c + ':'):
            if c in ('F2', 'F3') and not re.fullmatch(r'\s*-?\d+(?:\.\d+)?\s*', part[len(c) + 1:]):
                return None  # F2 and F3 count only when stated relative to the input range (codebook FM-MAG)
            v = [abs(float(x)) for x in NUM.findall(part[len(c) + 1:].split('(')[0])]
            if v:
                return statistics.median(v)
    return None


t10 = []
for h in SYS:
    b = [s for s in inc if s['system'] == h]
    use = [s for s in b if s['evidence_level'] in ('E1', 'E2', 'E3', 'E4') and s['normal_form'] in ('FULL', 'PARTIAL')]
    if len(b) < 5:
        t10.append([h, '', '', '', '', '', len(use), 'insufficient studies'])
        continue
    cc = Counter(c for s in use for c in split(s['fault_class']))
    hwc = Counter(c for s in use if s['evidence_level'] in ('E3', 'E4') for c in split(s['fault_class']))
    top = sorted(cc, key=lambda c: (-cc[c], -hwc[c], c))[0]
    ms = [m for m in (mag(s, top) for s in use if top in split(s['fault_class'])) if m is not None]
    mtxt = ('%.2f (%.2f-%.2f; n = %d)' % ((statistics.median(ms),) + tuple(statistics.quantiles(ms, n=4)[::2]) + (len(ms),))) if len(ms) >= 3 else 'not derivable (n < 3)'
    ons = [float(s['fault_onset_fraction']) for s in use if top in split(s['fault_class']) and s['fault_onset_fraction'] not in ('', 'NR')]
    otxt = ('%.2f (n = %d)' % (statistics.median(ons), len(ons))) if len(ons) >= 3 else 'not derivable (n < 3)'
    prof = Counter(s['fault_profile'] for s in use if top in split(s['fault_class']) and s['fault_profile'] not in ('', 'NR'))
    t10.append([h, top, mtxt, otxt, prof.most_common(1)[0][0] if prof else 'not derivable', 'FO-7 + RMSE/IAE + effort + recovery time', len(use), 'derived'])
with open(out('results/table_10B_benchmark_scenarios.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f)
    wr.writerow(['system', 'fault_class', 'magnitude_median_IQR_n', 'onset_fraction_median_n (limited reliability)', 'profile', 'minimum_metrics', 'studies_used', 'status'])
    wr.writerows(t10)
for r in t10:
    L.append('Table 10B ' + ' | '.join(str(x) for x in r))

# EA1-EA3 (exploratory, unweighted)
ct = cluster_types(inc_all)
cl = []
for c, (t, v) in ct.items():
    if t in PAIR_TYPES:
        ss = [s for s in v if s['comp_type'] == t]
        d = E.combine_directions([s['direction'] for s in ss])
        if d != 'NR':
            cl.append((c, t, d, max((s['evidence_level'] for s in ss), key=EORD.index)))


def ea(name, rows, grp):
    a = sum(1 for r in rows if grp(r) and r[2] == 'FO_BETTER'); b = sum(1 for r in rows if grp(r) and r[2] != 'FO_BETTER')
    c = sum(1 for r in rows if not grp(r) and r[2] == 'FO_BETTER'); d = sum(1 for r in rows if not grp(r) and r[2] != 'FO_BETTER')
    o, lo, hi = E.odds_ratio(a, b, c, d)
    L.append('%s: [[%d, %d], [%d, %d]] OR %.2f (Wald 95 %% %.2f-%.2f)' % (name, a, b, c, d, o, lo, hi))
    for k, v in zip('abcd', (a, b, c, d)):
        R.add('%s_%s' % (name, k), v)
    R.add(name + '_or', '%.2f' % o); R.add(name + '_lo', '%.2f' % lo); R.add(name + '_hi', '%.2f' % hi)


L.append('')
L.append('Clusters with an FO-integer comparison and a direction other than NR: %d' % len(cl))
R.add('EA_clusters', len(cl))
ea('EA1', cl, lambda r: r[1] in ('PAIR_FAIR', 'PAIR_PARTIAL'))
ea('EA2', cl, lambda r: r[3] in ('E3', 'E4'))
rows3 = [(s['id'], '', 'FO_BETTER' if fo_score[s['id']] >= 6 else 'X', int(s['year']) <= 2019) for s in inc]
ea('EA3', rows3, lambda r: r[3])
R.add('EA3_complete', sum(1 for v in fo_score.values() if v >= 6))
R.add('EA3_early', sum(1 for s in inc if int(s['year']) <= 2019))

with open(out('results/rq2_rq5_layer_P.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f); wr.writerow(['variable', 'code', 'k', 'n', 'pct', 'wilson_lo', 'wilson_hi', 'pct_weighted', 'boot_lo', 'boot_hi']); wr.writerows(prows)
R.write()
print('\n'.join(L))
