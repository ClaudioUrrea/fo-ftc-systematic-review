# -*- coding: utf-8 -*-
"""Step 1: confirmatory tests H1 and H2 (protocol v1.0, Sections 3, 14 and 17), with and
without OWN studies (S3). Only fo_estimacion functions are used for the statistics."""
import csv
from common import *

P, M = load_p(), load_m()
W = exact_weights(P)
inc = included(P)
cluster_map(inc)
R = Registry('01_confirmatory_tests')
lines = []


def run(label, studies, Mrows):
    k1, n1, fair, elig = h1_counts(studies)
    k2, n2, _ = h2_counts(Mrows)
    p1, a1, p2, a2 = tests(k1, n1, k2, n2)
    w1, w2 = E.wilson(k1, n1), E.wilson(k2, n2)
    return dict(label=label, k1=k1, n1=n1, p1=p1, a1=a1, w1=w1, k2=k2, n2=n2, p2=p2, a2=a2, w2=w2, fair=fair)


res = [run('with OWN (main)', inc, M),
       run('without OWN (S3)', [s for s in inc if s['own'] != '1'], [r for r in M if r['own'] != '1'])]
own_p = sum(1 for s in inc if s['own'] == '1')
own_m = sum(1 for r in M if r['own'] == '1')

ct = cluster_types(inc)
n_fair = res[0]['k1']
rule = 'evidence insufficient' if n_fair < 10 else 'N >= 10 met'

# H2 companion: design-weighted share of E3-E4 among included layer-P studies (INCLUDE only)
p_inc = included(P, comp=False)
hw = wprop(p_inc, W, lambda s: s['evidence_level'] in ('E3', 'E4'))

lines.append('Step 1 - confirmatory tests (EXTRACTION_FO_P_public.csv MD5 %s; SCREEN_FO_M_public.csv MD5 %s)' % (md5(P_CSV), md5(M_CSV)))
lines.append('OWN studies: layer P %d, layer M %d' % (own_p, own_m))
lines.append('Included layer-P studies (main corpus): %d; dependency clusters: %d' % (len(inc), len(ct)))
for r in res:
    lines.append('')
    lines.append('== %s ==' % r['label'])
    lines.append('H1: fair clusters %d of %d clusters with an FO-integer comparison = %s %% (Wilson 95 %% %s-%s %%); '
                 'exact one-sided binomial p = %.3g; Holm-adjusted p = %.3g' % (
                     r['k1'], r['n1'], pct(r['w1'][0]), pct(r['w1'][1]), pct(r['w1'][2]), r['p1'], r['a1']))
    lines.append('H2: BENCH or PHYS %d of %d eligible layer-M records = %s %% (Wilson 95 %% %s-%s %%); '
                 'exact one-sided binomial p = %.3g; Holm-adjusted p = %.3g' % (
                     r['k2'], r['n2'], pct(r['w2'][0]), pct(r['w2'][1]), pct(r['w2'][2]), r['p2'], r['a2']))
    lines.append('Fair clusters: ' + ', '.join(r['fair']))
lines.append('')
lines.append('Rule N = 10 (Section 17): %d fair clusters -> %s' % (n_fair, rule))
lines.append('Cluster types: ' + ', '.join('%s %d' % (t, sum(1 for c in ct.values() if c[0] == t)) for t in E.PRECEDENCE))
lines.append('H2 companion (layer P, INCLUDE, E3-E4): %d of %d unweighted = %s %% (Wilson %s-%s %%); design-weighted %s %% (bootstrap 95 %% %s-%s %%)' % (
    hw['k'], hw['n'], pct(hw['p']), pct(hw['lo']), pct(hw['hi']), pct(hw['wp']), pct(hw['wlo']), pct(hw['whi'])))

Mid = {r['id']: r for r in M}
over = [s for s in p_inc if Mid[s['id']]['evidence_bin'] in ('BENCH', 'PHYS') and s['evidence_level'] not in ('E3', 'E4')]
under = [s for s in p_inc if Mid[s['id']]['evidence_bin'] not in ('BENCH', 'PHYS') and s['evidence_level'] in ('E3', 'E4')]
lines.append('Abstract against full text (layer P, INCLUDE): BENCH/PHYS in the abstract but E0-E2 at full text %d (%s); E3-E4 at full text without BENCH/PHYS in the abstract %d (%s)' % (
    len(over), ','.join(s['id'] for s in over), len(under), ','.join(s['id'] for s in under)))
R.add('abs_over', len(over)); R.add('abs_under', len(under))
m = res[0]
for tag, r in (('', res[0]), ('noown_', res[1])):
    R.add(tag + 'H1_k', r['k1']); R.add(tag + 'H1_n', r['n1'])
    R.add(tag + 'H1_pct', pct(r['w1'][0])); R.add(tag + 'H1_lo', pct(r['w1'][1])); R.add(tag + 'H1_hi', pct(r['w1'][2]))
    R.add(tag + 'H1_p', '%.2g' % r['p1']); R.add(tag + 'H1_padj', '%.2g' % r['a1'])
    R.add(tag + 'H2_k', r['k2']); R.add(tag + 'H2_n', r['n2'])
    R.add(tag + 'H2_pct', pct(r['w2'][0])); R.add(tag + 'H2_lo', pct(r['w2'][1])); R.add(tag + 'H2_hi', pct(r['w2'][2]))
    R.add(tag + 'H2_p', '%.2g' % r['p2']); R.add(tag + 'H2_padj', '%.2g' % r['a2'])
R.add('N_rule', 10); R.add('included_P', len(inc)); R.add('clusters_P', len(ct))
for t in E.PRECEDENCE:
    R.add('clusters_' + t, sum(1 for c in ct.values() if c[0] == t))
for k in ('k', 'n'):
    R.add('H2comp_' + k, hw[k])
for k in ('p', 'lo', 'hi', 'wp', 'wlo', 'whi'):
    R.add('H2comp_' + k, pct(hw[k]))
R.add('alpha', '0.05'); R.add('H1_p0', 50); R.add('H2_p0', 20)

with open(out('results/confirmatory_tests.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f)
    wr.writerow(['analysis', 'hypothesis', 'k', 'n', 'proportion', 'wilson_lo', 'wilson_hi', 'p_raw', 'p_holm', 'decision_alpha_0.05'])
    for r in res:
        wr.writerow([r['label'], 'H1', r['k1'], r['n1'], '%.4f' % r['w1'][0], '%.4f' % r['w1'][1], '%.4f' % r['w1'][2],
                     '%.6g' % r['p1'], '%.6g' % r['a1'], 'reject H0' if r['a1'] < 0.05 else 'not rejected'])
        wr.writerow([r['label'], 'H2', r['k2'], r['n2'], '%.4f' % r['w2'][0], '%.4f' % r['w2'][1], '%.4f' % r['w2'][2],
                     '%.6g' % r['p2'], '%.6g' % r['a2'], 'reject H0' if r['a2'] < 0.05 else 'not rejected'])
R.write()
print('\n'.join(lines))
