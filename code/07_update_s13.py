# -*- coding: utf-8 -*-
"""Step 7: sensitivity S13 (protocol v1.0, Sections 6.4 and 18): RQ1, H1 and H2 adding the records of the single
update (data/UPDATE_records_public.csv), with the same tests (exact one-sided binomial, Holm over H1 and H2), clusters and
rule N = 10 as the main analysis; update records carry no design weight and do not enter sample (d).
Writes results/s13_update.csv."""
import csv
from common import *

P, M = load_p(), load_m()
inc = included(P)
cluster_map(inc)
U = read(U_CSV)
UP = [r for r in U if r['layer'] == 'P']
UM = [r for r in U if r['layer'] == 'M']
upinc = [r for r in UP if r['decision'] in ('INCLUDE', 'INCLUDE-COMP')]

def fig(studies, k2, n2):
    k1, n1, fair, _ = h1_counts(studies)
    p1, a1, p2, a2 = tests(k1, n1, k2, n2)
    return dict(k1=k1, n1=n1, a1=a1, w1=E.wilson(k1, n1), k2=k2, n2=n2, a2=a2, w2=E.wilson(k2, n2), N=k1)

def txt(f):  # same wording as step 4 (04_sensitivity.py)
    return ('H1 %d/%d = %s %% (Wilson %s-%s %%), Holm p = %.2g; fair clusters %d (%s)' % (
        f['k1'], f['n1'], pct(f['w1'][0]), pct(f['w1'][1]), pct(f['w1'][2]), f['a1'], f['N'], 'N < 10' if f['N'] < 10 else 'N >= 10') +
        '; H2 %d/%d = %s %% (Wilson %s-%s %%), Holm p = %.2g' % (f['k2'], f['n2'], pct(f['w2'][0]), pct(f['w2'][1]), pct(f['w2'][2]), f['a2']))

def change(f, b):  # same rule as step 4 (04_sensitivity.py, change)
    keys = [('H1 conclusion', f['a1'] < 0.05, b['a1'] < 0.05), ('rule N = 10', f['N'] >= 10, b['N'] >= 10), ('H2 conclusion', f['a2'] < 0.05, b['a2'] < 0.05)]
    ch = [k for k, x, y in keys if x != y]
    return 'changes: ' + ', '.join(ch) if ch else 'no change in H1, H2 or the rule N = 10'

k2b, n2b, _ = h2_counts(M)
base = fig(inc, k2b, n2b)
el_up = [r for r in UM if r['final_decision'] == 'INCLUDE']
k2u = sum(1 for r in el_up if r['evidence_bin'] in ('BENCH', 'PHYS'))
f13 = fig(inc + upinc, k2b + k2u, n2b + len(el_up))
pairs_up = [r['id'] for r in upinc if r['comp_type'] in PAIR_TYPES]
note = 'update: +%d eligible records in H2 (%d bench or physical), +%d study in layer P (%s; %d added to H1)' % (
    len(el_up), k2u, len(upinc), ', '.join(sorted({r['comp_type'] for r in upinc})), len(pairs_up))
row = ['S13', 'RQ1, H1 and H2 adding the records of the single update (Section 6.4)', len(inc) + len(upinc), txt(f13) + '; ' + note, change(f13, base), 'pre-specified']
with open(out('results/s13_update.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['id', 'variant', 'n', 'result', 'change', 'status']); w.writerow(row)
print('S13 |', row[3], '|', row[4])
