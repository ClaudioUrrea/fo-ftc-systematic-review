# -*- coding: utf-8 -*-
"""Step 4: sensitivity analyses S1a-S13 (protocol v1.0, Section 18) and S14-S16 (added after
registration; definitions in Supplementary File S4 of the article),
with Table S1. Same tests, weights and clusters as the main analysis."""
import csv, hashlib, re
from collections import Counter
from common import *

P, M = load_p(), load_m()
W = exact_weights(P)
inc = included(P)
cluster_map(inc)
Mid = {r['id']: r for r in M}
R = Registry('04_sensitivity')
L, T = [], []
EORD = ['E0', 'E1', 'E2', 'E3', 'E4']


def figures(studies, Mrows, extra=(), fair_condition=('FAULT_SAME',), success=('PAIR_FAIR',)):
    if success == ('PAIR_FAIR',):
        k1, n1, fair, _ = h1_counts(studies, fair_condition, extra)
    else:
        ct = cluster_types(studies)
        el = [c for c, (t, v) in ct.items() if t in PAIR_TYPES]
        fair = [c for c in el if ct[c][0] in success]
        k1, n1 = len(fair), len(el)
    k2, n2, _ = h2_counts(Mrows) if Mrows is not None else (None, None, None)
    p1, a1, p2, a2 = tests(k1, n1, k2, n2)
    return dict(k1=k1, n1=n1, a1=a1, w1=E.wilson(k1, n1), k2=k2, n2=n2, a2=a2, w2=E.wilson(k2, n2), N=k1)


def txt(f, h2=True):
    s = 'H1 %d/%d = %s %% (Wilson %s-%s %%), Holm p = %.2g; fair clusters %d (%s)' % (
        f['k1'], f['n1'], pct(f['w1'][0]), pct(f['w1'][1]), pct(f['w1'][2]), f['a1'], f['N'], 'N < 10' if f['N'] < 10 else 'N >= 10')
    if h2:
        s += '; H2 %d/%d = %s %% (Wilson %s-%s %%), Holm p = %.2g' % (
            f['k2'], f['n2'], pct(f['w2'][0]), pct(f['w2'][1]), pct(f['w2'][2]), f['a2'])
    return s


def reg(tag, f):
    R.add(tag + '_H1_k', f['k1']); R.add(tag + '_H1_n', f['n1']); R.add(tag + '_H1_pct', pct(f['w1'][0]))
    R.add(tag + '_H1_lo', pct(f['w1'][1])); R.add(tag + '_H1_hi', pct(f['w1'][2])); R.add(tag + '_H1_padj', '%.2g' % f['a1'])
    if f['k2'] is not None:
        R.add(tag + '_H2_k', f['k2']); R.add(tag + '_H2_n', f['n2']); R.add(tag + '_H2_pct', pct(f['w2'][0]))
        R.add(tag + '_H2_lo', pct(f['w2'][1])); R.add(tag + '_H2_hi', pct(f['w2'][2])); R.add(tag + '_H2_padj', '%.2g' % f['a2'])


def change(f, base):
    keys = [('H1 conclusion', f['a1'] < 0.05, base['a1'] < 0.05), ('rule N = 10', f['N'] >= 10, base['N'] >= 10)]
    if f['k2'] is not None:
        keys.append(('H2 conclusion', f['a2'] < 0.05, base['a2'] < 0.05))
    ch = [k for k, a, b in keys if a != b]
    return 'changes: ' + ', '.join(ch) if ch else 'no change in H1, H2 or the rule N = 10'


def row(sid, variant, n, f, base, added=False, note='', h2=True):
    T.append([sid, variant, n, txt(f, h2) + (('; ' + note) if note else ''), change(f, base), 'added after registration' if added else 'pre-specified'])
    L.append('%s | %s | %s | %s' % (sid, variant, T[-1][3], T[-1][4]))
    reg(sid, f)


base = figures(inc, M)
L.append('Main: ' + txt(base))
T.append(['Main', 'Main analysis', len(inc), txt(base), '-', 'registered'])

# S1a: UNCERTAIN record without full text counted as eligible
M1 = [dict(r, final_decision='INCLUDE') if r['final_decision'] == 'NOT_RETRIEVED' else r for r in M]
row('S1a', 'UNCERTAIN records without full text counted as eligible', len(inc), figures(inc, M1), base,
    note='%d record added to H2' % sum(1 for r in M if r['final_decision'] == 'NOT_RETRIEVED'))

# S1b: dubious FO phrase only (D-FO-TERMS) removed
dub = set(r['id'] for r in M if 'D-FO-TERMS' in r['rule'])
p1b = [s for s in inc if s['id'] not in dub]
row('S1b', 'Records whose only FO cue is a dubious phrase (D-FO-TERMS) removed', len(p1b), figures(p1b, [r for r in M if r['id'] not in dub]), base,
    note='%d layer-M and %d layer-P records removed' % (sum(1 for r in M if r['id'] in dub and r['final_decision'] == 'INCLUDE'), len(inc) - len(p1b)))
R.add('S1b_removed_M', sum(1 for r in M if r['id'] in dub and r['final_decision'] == 'INCLUDE')); R.add('S1b_removed_P', len(inc) - len(p1b))

# S2: broad fault definition
broad = [r for r in M if r['final_decision'] == 'EX-FAULT' and (r['broad_fault'] == '1' or r['ft_broad_fault'] == '1')]
M2 = [dict(r, final_decision='INCLUDE') if r in broad else r for r in M]
row('S2', 'Broad fault definition (communication or network failures included)', len(inc), figures(inc, M2), base,
    note='%d layer-M records added to H2 (none in layer P)' % len(broad))
R.add('S2_added', len(broad))

# S3: without OWN
row('S3', 'Without OWN studies', sum(1 for s in inc if s['own'] != '1'),
    figures([s for s in inc if s['own'] != '1'], [r for r in M if r['own'] != '1']), base, note='no OWN study in the corpus')

# S4: journal articles only
JOUR = ('Article', 'Article; Early Access', 'Review')
p4 = [s for s in inc if Mid[s['id']]['doctype'] in JOUR]
row('S4', 'Journal articles only', len(p4), figures(p4, [r for r in M if r['doctype'] in JOUR]), base,
    note='conference papers, book chapters and records without a document type removed')

# S5: 2018-2026
p5 = [s for s in inc if int(s['year']) >= 2018]
row('S5', 'Publication years 2018-2026 only', len(p5), figures(p5, [r for r in M if r['year'] and int(r['year']) >= 2018]), base)

# S6: one study per author group (highest evidence level, then lowest identifier)
best = {}
for s in sorted(inc, key=lambda s: (-EORD.index(s['evidence_level']), s['id'])):
    best.setdefault(s['author_group'], s)
p6 = list(best.values())
row('S6', 'One study per author group (highest evidence level, then lowest identifier)', len(p6), figures(p6, M), base,
    note='layer M not grouped (H2 as main)', h2=False)

# S7: fair plus partial
f7 = figures(inc, M, success=('PAIR_FAIR', 'PAIR_PARTIAL'))
ct = cluster_types(inc)
fp = [(c, E.combine_directions([s['direction'] for s in v if s['comp_type'] == t])) for c, (t, v) in ct.items() if t in ('PAIR_FAIR', 'PAIR_PARTIAL')]
d7 = Counter(d for _, d in fp)
nd = sum(v for k, v in d7.items() if k != 'NR')
m7, k7 = Counter({k: v for k, v in d7.items() if k != 'NR'}).most_common(1)[0]
row('S7', 'RQ1 with fair and partial comparisons against fair only', len(inc), f7, base,
    note='fair or partial clusters %d (N >= 10); %s in %d of %d with a direction (%s %%; consistent), breakpoint %d' % (
        len(fp), m7, k7, nd, pct(k7 / nd), E.breakpoint(k7, nd)))
R.add('S7_fp', len(fp)); R.add('S7_modal_k', k7); R.add('S7_modal_n', nd); R.add('S7_modal_pct', pct(k7 / nd)); R.add('S7_bp', E.breakpoint(k7, nd))

# S8: breakpoint (fair clusters)
fair_d = Counter(E.combine_directions([s['direction'] for s in v if s['comp_type'] == 'PAIR_FAIR']) for c, (t, v) in ct.items() if t == 'PAIR_FAIR')
nf = sum(v for k, v in fair_d.items() if k != 'NR')
kf = fair_d['FO_BETTER']
T.append(['S8', 'RQ1 breakpoint analysis (Section 17)', base['N'],
          'fair clusters with a direction %d of %d (FO_BETTER %d); breakpoint %d; with fair and partial clusters, breakpoint %d' % (
              nf, base['N'], kf, E.breakpoint(kf, nf), E.breakpoint(k7, nd)),
          'descriptive: below N = 10 no general direction is stated', 'pre-specified'])
L.append('S8 | ' + T[-1][3])
R.add('S8_nf', nf); R.add('S8_kf', kf); R.add('S8_bp', E.breakpoint(kf, nf))

# S9: without conformable operators
p9 = [s for s in inc if not (s['op_local'] == '1' or 'CONFORMABLE' in split(s['op_definition']))]
row('S9', 'Without local operators named fractional (conformable)', len(p9), figures(p9, M), base,
    note='%d layer-P study removed; layer M not coded for the operator (H2 as main)' % (len(inc) - len(p9)))
R.add('S9_removed', len(inc) - len(p9))

# S10: design-weighted pairs expected among non-sampled records
dd = [s for s in inc if s['design_stratum'] != 'census']
exp_f = sum(W[s['id']] - 1 for s in dd if s['comp_type'] == 'PAIR_FAIR')
exp_fp = sum(W[s['id']] - 1 for s in dd if s['comp_type'] in ('PAIR_FAIR', 'PAIR_PARTIAL'))
found_f = sum(1 for s in dd if s['comp_type'] == 'PAIR_FAIR')
found_fp = sum(1 for s in dd if s['comp_type'] in ('PAIR_FAIR', 'PAIR_PARTIAL'))
T.append(['S10', 'RQ1 adding the design-weighted number of pairs expected among non-sampled records', len(dd),
          'sample (d): fair-pair studies %d, expected among non-sampled records %.1f; fair or partial %d, expected %.1f; fair clusters at most %.1f' % (
              found_f, exp_f, found_fp, exp_fp, base['N'] + exp_f),
          'no change in the rule N = 10' if base['N'] + exp_f < 10 else 'changes: rule N = 10', 'pre-specified'])
L.append('S10 | ' + T[-1][3])
R.add('S10_found_f', found_f); R.add('S10_exp_f', '%.1f' % exp_f); R.add('S10_found_fp', found_fp); R.add('S10_exp_fp', '%.1f' % exp_fp)
R.add('S10_N_max', '%.1f' % (base['N'] + exp_f))

# S11: robot stratum without shared studies (RQ2-RQ4, step 3)
shared = set(open(out('results/studies_shared_related_review.csv'), encoding='utf-8').read().split()[1:])
rob = [s for s in inc if s['system'] == 'SYS-ROB' and s['decision'] == 'INCLUDE']
rob2 = [s for s in rob if s['id'] not in shared]


def rsum(b):
    return 'studies %d; E3-E4 %d; PAIR_* %d (fair %d); FO in the law or surface %d' % (
        len(b), sum(s['evidence_level'] in ('E3', 'E4') for s in b), sum(s['comp_type'] in PAIR_TYPES[:3] for s in b),
        sum(s['comp_type'] == 'PAIR_FAIR' for s in b), sum(bool(set(split(s['fo_location'])) & {'LAW', 'SURF'}) for s in b))


T.append(['S11', 'Robot stratum without the studies shared with the related review', len(rob2),
          'with: ' + rsum(rob) + ' | without: ' + rsum(rob2), 'robot-stratum description only (no test)', 'pre-specified'])
L.append('S11 | ' + T[-1][3])
R.add('S11_n', len(rob2)); R.add('S11_shared', len(rob) - len(rob2))
R.add('S11_E3E4', sum(s['evidence_level'] in ('E3', 'E4') for s in rob2)); R.add('S11_pairs', sum(s['comp_type'] in PAIR_TYPES[:3] for s in rob2))
R.add('S11_lawsurf', sum(bool(set(split(s['fo_location'])) & {'LAW', 'SURF'}) for s in rob2))
R.add('rob_lawsurf', sum(bool(set(split(s['fo_location'])) & {'LAW', 'SURF'}) for s in rob))

# S12: RQ1 in studies
k12 = sum(1 for s in inc if s['comp_type'] == 'PAIR_FAIR' and s['comp_condition'] == 'FAULT_SAME')
n12 = sum(1 for s in inc if s['comp_type'] in PAIR_TYPES)
a12 = E.holm([E.binom_test_less(k12, n12, 0.5), E.binom_test_less(base['k2'], base['n2'], 0.2)])[0]
f12 = dict(k1=k12, n1=n12, a1=a12, w1=E.wilson(k12, n12), k2=base['k2'], n2=base['n2'], a2=base['a2'], w2=base['w2'], N=k12)
row('S12', 'RQ1 counted in studies instead of dependency clusters', n12, f12, base, note='unit: studies')

# S13: single update (reported apart: code/07_update_s13.py)
T.append(['S13', 'RQ1, H1 and H2 adding the records of the single update (Section 6.4)', '', 'run with the single update (reported apart: results/s13_update.csv)', 'pending', 'pre-specified'])

# S14: full texts not retrieved, best and worst case
nr = [r for r in P if r['ft_status'] == 'NOT_RETRIEVED']
worst = [('PAIR_FAIR', 'FAULT_SAME') if Mid[r['id']]['io_mention'] not in ('NONE', '') else ('NONE', '') for r in nr]
f14 = figures(inc, M, extra=worst)
row('S14', 'Full texts not retrieved: worst case against H1 (best case = main analysis)', len(inc) + len(nr), f14, base, added=True,
    note='%d of %d records counted as fair clusters; clusters with an FO-integer comparison %d' % (sum(1 for t, _ in worst if t == 'PAIR_FAIR'), len(nr), f14['n1']))
R.add('S14_nr', len(nr)); R.add('S14_added_fair', sum(1 for t, _ in worst if t == 'PAIR_FAIR'))

# S15: tipping point of H1
k, n, _, _ = h1_counts(inc)
tip = None
for x in range(0, n - k + 1):
    if E.holm([E.binom_test_less(k + x, n, 0.5), E.binom_test_less(base['k2'], base['n2'], 0.2)])[0] >= 0.05:
        tip = x
        break
agree = float([r for r in read(VAL_CSV) if (r['layer'], r['round'], r['field'], r['label'], r['n']) == ('P', '2', 'comp_type', '', '40')][0]['agreement'])
dis = 1 - agree
T.append(['S15', 'H1 tipping point under misclassification of the comparison type', n,
          'k = %d of %d non-fair clusters reclassified as fair (%s %% of %d clusters with an FO-integer comparison); comp_type disagreement in the re-test %s %%' % (
              tip, n - k, pct(tip / n), n, pct(dis)),
          'robust (share above the disagreement rate)' if tip / n > dis else 'not robust', 'added after registration'])
L.append('S15 | ' + T[-1][3] + ' | ' + T[-1][4])
R.add('S15_k', tip); R.add('S15_share', pct(tip / n)); R.add('S15_dis', pct(dis)); R.add('S15_nonfair', n - k)

# S16: limited-reliability fields
f16 = figures(inc, M, fair_condition=('FAULT_SAME', 'FAULT_DIFFERENT', ''))
row('S16a', 'comp_condition: PAIR_FAIR clusters counted whatever their condition (NOFAULT_ONLY excluded)', len(inc), f16, base, added=True)
loc = Counter()
for c, (t, v) in ct.items():
    if t == 'PAIR_FAIR':
        ls = set(x for s in v if s['comp_type'] == t for x in split(s['fo_location']))
        loc['LAW_or_SURF' if ls & {'LAW', 'SURF'} else 'other'] += 1
T.append(['S16b', 'LAW and SURF merged ("control law or sliding surface")', base['N'],
          'fair clusters with FO in the law or surface %d of %d (main: LAW 3, SURF 3); layer-P studies with LAW or SURF in step 3' % (loc['LAW_or_SURF'], base['N']),
          'no result by FO location changes direction; RQ2 shares merged in step 3', 'added after registration'])
L.append('S16b | ' + T[-1][3])
R.add('S16b_fair_lawsurf', loc['LAW_or_SURF'])
T.append(['S16c', 'Fault onset fraction described only', '', 'never used in a test or a direction count (step 3, descriptive)', 'no test depends on it', 'added after registration'])

with open(out('results/table_S1_sensitivity.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f); wr.writerow(['id', 'variant', 'n', 'key_figures', 'change_against_main', 'status']); wr.writerows(T)
R.write()
print('\n'.join(L))
