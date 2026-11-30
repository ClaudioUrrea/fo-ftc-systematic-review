# -*- coding: utf-8 -*-
"""Step 2: RQ1 (protocol v1.0, Sections 10, 14 and 17): comparison types in studies and clusters,
conditions, fair and partial clusters by fault class, FO location and evidence level, direction
of effect (vote counting, exploratory sign test), Table 5 and the data of Figure 4."""
import csv
from collections import Counter
from common import *

P = load_p()
inc = included(P)
cluster_map(inc)
ct = cluster_types(inc)
R = Registry('02_rq1_comparisons')
L = []
EORD = ['E0', 'E1', 'E2', 'E3', 'E4']


def cdir(t, v):
    return E.combine_directions([s['direction'] for s in v if s['comp_type'] == t])


def cattr(t, v):
    ss = [s for s in v if s['comp_type'] == t]
    fc = sorted(set(x for s in ss for x in split(s['fault_class'])))
    lo = sorted(set(x for s in ss for x in split(s['fo_location'])))
    ev = max((s['evidence_level'] for s in ss), key=EORD.index)
    return fc, lo, ev, ss


# comparison types
st = Counter(s['comp_type'] for s in inc)
cc = Counter(t for t, v in ct.values())
L.append('RQ1 - included studies %d, clusters %d' % (len(inc), len(ct)))
L.append('Type | studies | clusters')
for t in E.PRECEDENCE:
    L.append('%s | %d | %d' % (t, st[t], cc[t]))
    R.add('st_' + t, st[t]); R.add('cl_' + t, cc[t])
R.add('st_pairs_any', sum(st[t] for t in PAIR_TYPES)); R.add('cl_pairs_any', sum(cc[t] for t in PAIR_TYPES))
R.add('st_pair_i1', sum(st[t] for t in PAIR_TYPES[:3])); R.add('cl_pair_i1', sum(cc[t] for t in PAIR_TYPES[:3]))
present = Counter(x for s in inc for x in set(s['comp_types_all'].split(';')) if x)
L.append('Types present in comp_types_all (studies): ' + ', '.join('%s %d' % (t, present[t]) for t in E.PRECEDENCE if present[t]))
for t in E.PRECEDENCE:
    R.add('present_' + t, present[t])

# conditions
L.append('')
L.append('Condition of the primary comparison by type (studies)')
cond = Counter((s['comp_type'], s['comp_condition']) for s in inc if s['comp_type'] in PAIR_TYPES + ('FO_BASE',))
for (t, c), n in sorted(cond.items()):
    L.append('%s | %s | %d' % (t, c or '-', n))
    R.add('cond_%s_%s' % (t, c or 'NA'), n)
nof = [s for s in inc if s['comp_condition'] == 'NOFAULT_ONLY']
R.add('nofault_only_studies', len(nof))
fd = [s for s in inc if s['comp_condition'] == 'FAULT_DIFFERENT']
R.add('fault_different_studies', len(fd))
fs = [s for s in inc if s['comp_condition'] == 'FAULT_SAME']
R.add('fault_same_studies', len(fs))

# criteria among (i) = 1 studies
i1 = [s for s in inc if s['fair_i'] == '1']
L.append('')
L.append('Studies with criterion (i) = 1: %d; (ii) %d, (iii) %d, (iv) %d' % (
    len(i1), sum(s['fair_ii'] == '1' for s in i1), sum(s['fair_iii'] == '1' for s in i1), sum(s['fair_iv'] == '1' for s in i1)))
R.add('crit_i1', len(i1))
for c in ('ii', 'iii', 'iv'):
    R.add('crit_%s_among_i1' % c, sum(s['fair_' + c] == '1' for s in i1))
    R.add('crit_%s_all' % c, sum(s['fair_' + c] == '1' for s in inc))

# fair and partial clusters
rows4 = []
for label, types in (('fair', ('PAIR_FAIR',)), ('partial', ('PAIR_PARTIAL',)), ('unfair', ('PAIR_UNFAIR',)), ('io_other', ('IO_OTHER',)), ('fo_base', ('FO_BASE',))):
    cl = [(c, t, v) for c, (t, v) in ct.items() if t in types]
    dirs = Counter()
    fcc, loc, evc = Counter(), Counter(), Counter()
    L.append('')
    L.append('== %s clusters: %d ==' % (label, len(cl)))
    for c, t, v in cl:
        d = cdir(t, v)
        fc, lo, ev, ss = cattr(t, v)
        dirs[d] += 1
        fcc.update(fc); loc.update(lo); evc[ev] += 1
        rows4.append([c, t, label, d, ';'.join(fc), ';'.join(lo), ev, ';'.join(s['id'] for s in ss), len(v)])
        if label in ('fair', 'partial'):
            L.append('%s %s dir=%s fault=%s loc=%s E=%s studies=%s' % (c, t, d, ';'.join(fc), ';'.join(lo), ev, ','.join(s['id'] for s in ss)))
    L.append('direction: ' + ', '.join('%s %d' % kv for kv in sorted(dirs.items())))
    L.append('fault class: ' + ', '.join('%s %d' % kv for kv in sorted(fcc.items())))
    L.append('FO location: ' + ', '.join('%s %d' % kv for kv in sorted(loc.items())))
    L.append('evidence: ' + ', '.join('%s %d' % kv for kv in sorted(evc.items())))
    for d in ('FO_BETTER', 'FO_WORSE', 'EQUAL', 'MIXED', 'NR'):
        R.add('%s_dir_%s' % (label, d), dirs[d])
    for k, n in fcc.items():
        R.add('%s_fc_%s' % (label, k), n)
    for k, n in loc.items():
        R.add('%s_loc_%s' % (label, k), n)
    for k, n in evc.items():
        R.add('%s_ev_%s' % (label, k), n)

# Section 17 statements
fair = [r for r in rows4 if r[2] == 'fair']
fp = [r for r in rows4 if r[2] in ('fair', 'partial')]
L.append('')
nf = len(fair)
L.append('Fair clusters: %d (rule N = 10: %s)' % (nf, 'evidence insufficient' if nf < 10 else 'met'))
cells = Counter((f, l) for r in fair for f in r[4].split(';') for l in r[5].split(';'))
L.append('Fault class x FO location cells with >= 3 fair clusters: %d (max %d)' % (sum(1 for v in cells.values() if v >= 3), max(cells.values()) if cells else 0))
R.add('fair_cells_ge3', sum(1 for v in cells.values() if v >= 3)); R.add('fair_cells_max', max(cells.values()) if cells else 0)


def modal(rs):
    d = Counter(r[3] for r in rs if r[3] != 'NR')
    n = sum(d.values())
    if not n:
        return None, 0, 0, 0
    m, k = d.most_common(1)[0]
    return m, k, n, E.breakpoint(k, n)


for tag, rs in (('fair', fair), ('fairpartial', fp)):
    m, k, n, bp = modal(rs)
    if m:
        share = k / n
        L.append('%s: modal direction %s in %d of %d clusters with a direction (%s %%); consistent (>= 75 %%): %s; breakpoint %d' % (
            tag, m, k, n, pct(share), 'yes' if share >= 0.75 else 'no', bp))
        R.add(tag + '_modal_k', k); R.add(tag + '_modal_n', n); R.add(tag + '_modal_pct', pct(share)); R.add(tag + '_breakpoint', bp)

# vote counting (fair and partial clusters)
better = sum(1 for r in fp if r[3] == 'FO_BETTER')
worse = sum(1 for r in fp if r[3] == 'FO_WORSE')
nv = better + worse
w = E.wilson(better, nv)
ps = E.sign_test(better, nv)
L.append('Vote counting (fair and partial clusters, exploratory): FO_BETTER %d, FO_WORSE %d; share %s %% (Wilson %s-%s %%); exact two-sided sign test p = %.3g; EQUAL %d, MIXED %d, NR %d' % (
    better, worse, pct(w[0]), pct(w[1]), pct(w[2]), ps,
    sum(r[3] == 'EQUAL' for r in fp), sum(r[3] == 'MIXED' for r in fp), sum(r[3] == 'NR' for r in fp)))
R.add('vote_better', better); R.add('vote_worse', worse); R.add('vote_n', nv)
R.add('vote_pct', pct(w[0])); R.add('vote_lo', pct(w[1])); R.add('vote_hi', pct(w[2])); R.add('vote_p', '%.2g' % ps)
R.add('vote_equal', sum(r[3] == 'EQUAL' for r in fp)); R.add('vote_mixed', sum(r[3] == 'MIXED' for r in fp)); R.add('vote_nr', sum(r[3] == 'NR' for r in fp))
R.add('fp_clusters', len(fp))

# studies: direction and magnitude of fair and partial studies
mags = []
for s in inc:
    if s['comp_type'] in ('PAIR_FAIR', 'PAIR_PARTIAL') and s['magnitude'] not in ('', 'NR'):
        mags.append((s['id'], s['comp_type'], float(s['magnitude']), s['primary_metric']))
L.append('Magnitudes (fair and partial studies, listed, no pooling): ' + '; '.join('%s %s %s %% (%s)' % (i, t[5:], ('%g' % m), pm) for i, t, m, pm in sorted(mags)))
R.add('mag_n', len(mags))
if mags:
    R.add('mag_min', '%g' % min(m for _, _, m, _ in mags)); R.add('mag_max', '%g' % max(m for _, _, m, _ in mags))
for i, t, m, pm in mags:
    R.add('mag_' + i, '%g' % m)

# Table 5 (studies with criterion (i) = 1)
with open(out('results/table_5_fo_io_comparisons.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f)
    wr.writerow(['study', 'first_author', 'year', 'cluster', 'comp_type', 'condition', 'system', 'fault_class', 'fo_location',
                 'metrics', 'primary_metric', 'direction', 'magnitude_pct', 'i', 'ii', 'iii', 'iv', 'evidence_level'])
    for s in sorted([s for s in inc if s['fair_i'] == '1'], key=lambda s: (E.PRECEDENCE.index(s['comp_type']), s['id'])):
        wr.writerow([s['id'], s['first_author'], s['year'], s['cluster'], s['comp_type'], s['comp_condition'], s['system'],
                     s['fault_class'], s['fo_location'], s['metrics'], s['primary_metric'], s['direction'], s['magnitude'],
                     s['fair_i'], s['fair_ii'], s['fair_iii'], s['fair_iv'], s['evidence_level']])
with open(out('results/figure_4_data.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f)
    wr.writerow(['cluster', 'type', 'fairness', 'direction', 'fault_class', 'fo_location', 'evidence_level', 'studies_of_type', 'studies_in_cluster'])
    wr.writerows(rows4)
R.write()
print('\n'.join(L))
