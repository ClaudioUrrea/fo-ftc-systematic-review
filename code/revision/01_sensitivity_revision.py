# -*- coding: utf-8 -*-
"""Sensitivity analyses added at peer review and their tables (release 1.1.0).
  S17  evidentiary standard of criteria (iii) and (iv) applied symmetrically (reviewer 3.1; reviewer 1.1)
  S18  alternative dependency rules (reviewer 1.2; reviewer 2.2)
  S19  design-weighted extrapolation of fair clusters to the eligible corpus (reviewer 3.3; reviewer 2.2)
  S20  alternative denominators of H1 (reviewer 2.1)
  S3b  the author's own study coded with the codebook (reviewer 3.8)
  descriptive robustness (reviewer 1.6) and exact intervals where the stratified bootstrap has zero width
Reads data/ (layer P with MD5 check, AUTHOR_GROUPS_ONE_SHARED.csv, OWN_S3b_coded.csv) and writes results_revision/."""
import csv, os, sys, collections, math
from math import comb, lgamma, exp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common_revision import C, DATA, OUT, write_numbers, write_summary
from reasons_iii import REASON
E = C.E
L, REG = [], []
def p(*a): L.append(' '.join(str(x) for x in a))
def reg(k, v): REG.append((k, str(v))); return v
P = C.load_p(); inc = C.included(P); fo = [s for s in inc if s['decision'] == 'INCLUDE']
W = C.exact_weights(P)
ct = C.cluster_types(inc)
elig = {c: v for c, v in ct.items() if v[0] in C.PAIR_TYPES}
k0, n0, fair0, _ = C.h1_counts(inc)
assert (k0, n0) == (6, 86)
for i, (cls, key) in REASON.items():
    s = next(x for x in inc if x['id'] == i)
    assert s['fair_iii'] == '0', i  # the supporting fragment was checked against the extraction note (not redistributed)
assert {s['id'] for s in inc if s['fair_i'] == '1' and s['fair_iii'] == '0'} == set(REASON)

def pv(k, n): return E.binom_test_less(k, n, 0.5)
def wil(k, n): w = E.wilson(k, n); return 100 * w[1], 100 * w[2]
ROB = []  # rows of the robustness table: (label, k, n, note)

# ---------- S20 denominators
pairs = [c for c, (t, v) in elig.items() if t in ('PAIR_FAIR', 'PAIR_PARTIAL', 'PAIR_UNFAIR')]
fp = [c for c, (t, v) in elig.items() if t in ('PAIR_FAIR', 'PAIR_PARTIAL')]
p('== S20 alternative denominators of H1')
for lab, n in (('integer pairs (fair, partial, unfair)', len(pairs)), ('pairs under the same fault (fair, partial)', len(fp))):
    lo, hi = wil(k0, n)
    p('  %-45s %d/%d = %.1f%% (Wilson %.1f-%.1f%%), exact one-sided p = %.2g' % (lab, k0, n, 100 * k0 / n, lo, hi, pv(k0, n)))
reg('S20_pairs_n', len(pairs)); reg('S20_pairs_pct', '%.1f' % (100 * k0 / len(pairs))); reg('S20_pairs_ci', '%.1f-%.1f' % wil(k0, len(pairs))); reg('S20_pairs_p', '%.1e' % pv(k0, len(pairs)))
reg('S20_fp_n', len(fp)); reg('S20_fp_pct', '%.1f' % (100 * k0 / len(fp))); reg('S20_fp_ci', '%.1f-%.1f' % wil(k0, len(fp))); reg('S20_fp_p', '%.3f' % pv(k0, len(fp)))

# ---------- S17 evidentiary standard
def recount(strict_iv, lenient_iii):
    out = set()
    for c, (t, v) in elig.items():
        for s in v:
            if s['fair_i'] != '1' or s['fair_ii'] != '1' or s['comp_condition'] != 'FAULT_SAME':
                continue
            iii = s['fair_iii'] == '1' or (lenient_iii and REASON.get(s['id'], ('',))[0] == 'UNDESCRIBED')
            iv = s['fair_iv'] == '1' and (not strict_iv or s['fi_7'] == '1' or s['fi_8'] == '1')
            if iii and iv:
                out.add(c)
    return sorted(out)
pr = [s for s in inc if s['fair_i'] == '1']
part = [s for s in pr if s['comp_type'] == 'PAIR_PARTIAL']
rc = collections.Counter(REASON[s['id']][0] for s in part)
silent = [s for s in pr if s['fair_iv'] == '1' and s['fi_7'] == '0' and s['fi_8'] == '0']
p('== S17 evidentiary standard; reasons (iii)=0 in the 21 partial-pair studies:', dict(rc))
p('  (iv)=1 in a common setup without stated limits or noise: %d of %d pairs (%d of %d fair-pair studies)' % (
    len(silent), len(pr), sum(1 for s in silent if s['comp_type'] == 'PAIR_FAIR'), sum(1 for s in pr if s['comp_type'] == 'PAIR_FAIR')))
for k_, v_ in rc.items(): reg('S17_reason_' + k_, v_)
reg('S17_silent_iv', len(silent)); reg('S17_silent_iv_fair', sum(1 for s in silent if s['comp_type'] == 'PAIR_FAIR'))
S17 = {}
for lab, a, b in (('S17a', True, False), ('S17b', False, True), ('S17c', True, True)):
    f = recount(a, b); S17[lab] = f
    p('  %s fair clusters %d of %d: %s' % (lab, len(f), n0, ' '.join(f))); reg(lab + '_k', len(f))
assert recount(False, False) == sorted(fair0)

# ---------- S18 dependency rules
# groups by at least one shared author (connected components over the author lists of the databases, with the
# person-matching rule of the extraction); the author lists are not redistributed
g1 = {r['id']: r['author_group_1'] for r in C.read(os.path.join(DATA, 'AUTHOR_GROUPS_ONE_SHARED.csv'))}
assert set(g1) == {s['id'] for s in inc}
def units(keyf):
    by = collections.defaultdict(list)
    for s in inc: by[keyf(s)].append(s)
    tps = {u: (E.top_type([s['comp_type'] for s in v]), v) for u, v in by.items()}
    el2 = {u: x for u, x in tps.items() if x[0] in C.PAIR_TYPES}
    fr = [u for u, (t, v) in el2.items() if t == 'PAIR_FAIR' and any(s['comp_type'] == 'PAIR_FAIR' and s['comp_condition'] == 'FAULT_SAME' for s in v)]
    d = collections.Counter(E.combine_directions([s['direction'] for s in v]) for u, (t, v) in el2.items() if t in ('PAIR_FAIR', 'PAIR_PARTIAL'))
    return len(fr), len(el2), d
RULES = [('S18a', 'Study as unit (no clustering)', lambda s: s['id']),
         ('S18b', 'Author group and plant (fault scenario ignored)', lambda s: (s['author_group'], s['plant_model'].strip().lower())),
         ('S18c', 'Author group as unit', lambda s: s['author_group']),
         ('S18d', 'Groups by at least one shared author, plant and fault scenario', lambda s: (g1[s['id']], s['plant_model'].strip().lower(), s['fault_scenario'].strip().lower())),
         ('S18e', 'Groups by at least one shared author, group as unit', lambda s: g1[s['id']])]
p('== S18 dependency rules')
S18 = {}
for code, lab, f in RULES:
    a, b, d = units(f); S18[code] = (lab, a, b, d)
    lo, hi = wil(a, b)
    p('  %s %-62s fair %d of %d (%.1f%%; %.1f-%.1f); FO better %d, equal %d, FO worse %d among fair+partial units with a direction' % (
        code, lab, a, b, 100 * a / b, lo, hi, d['FO_BETTER'], d['EQUAL'], d['FO_WORSE']))
    reg(code + '_k', a); reg(code + '_n', b)

# ---------- S19 weighted extrapolation
org = collections.Counter(); ht_n = ht_k = 0.0
for c, (t, v) in elig.items():
    cen = any(s['design_stratum'] == 'census' for s in v)
    org[(t, 'census' if cen else 'd')] += 1
    w = 1.0 if cen else sum(W[s['id']] for s in v) / len(v)
    ht_n += w; ht_k += w if t == 'PAIR_FAIR' else 0
nd = sum(v for (t, o), v in org.items() if o == 'd')
frame = sum(int(v) for v in {r['design_stratum']: r['frame_N_h'] for r in P if r['design_stratum'].startswith('SYS')}.values())
nread = sum(1 for r in P if r['design_stratum'].startswith('SYS') and r['ft_status'] == 'RETRIEVED')
unread = frame - nread
def h0(K): return comb(frame - K, nread) / comb(frame, nread)
ub95 = max(K for K in range(30) if h0(K) >= 0.05)
def bb(x, n, a, b): return exp(lgamma(n + 1) - lgamma(x + 1) - lgamma(n - x + 1) + lgamma(x + a) + lgamma(n - x + b) - lgamma(n + a + b) + lgamma(a + b) - lgamma(a) - lgamma(b))
def pred(a0, b0):
    a, b = a0, b0 + nread; cdf, q = 0, {}
    for x in range(unread + 1):
        cdf += bb(x, unread, a, b); q[x] = cdf
    return unread * a / (a + b), 1 - q[3], min(x for x in q if q[x] >= 0.95)
ej, pj, uj = pred(0.5, 0.5); eu, pu, uu = pred(1, 1)
p('== S19 clusters from sample (d): %d (%s); fair from (d): %d' % (nd, {t: v for (t, o), v in org.items() if o == 'd'}, org.get(('PAIR_FAIR', 'd'), 0)))
p('  Horvitz-Thompson: %.1f comparison clusters, %.1f fair (%.1f%%)' % (ht_n, ht_k, 100 * ht_k / ht_n))
p('  frame %d, read %d, unread %d; exact hypergeometric one-sided 95%% upper total = %d; Jeffreys: E=%.2f, P(>=10)=%.3f, upper total=%d; uniform: E=%.2f, P(>=10)=%.3f, upper total=%d' % (
    frame, nread, unread, 6 + ub95, ej, pj, 6 + uj, eu, pu, 6 + uu))
for k_, v_ in (('S19_nd', nd), ('S19_d_io_other', org[('IO_OTHER', 'd')]), ('S19_d_partial', org[('PAIR_PARTIAL', 'd')]), ('S19_d_unfair', org[('PAIR_UNFAIR', 'd')]),
               ('S19_ht_n', '%.1f' % ht_n), ('S19_ht_k', '%.1f' % ht_k), ('S19_ht_pct', '%.1f' % (100 * ht_k / ht_n)), ('S19_frame', frame), ('S19_read', nread),
               ('S19_unread', unread), ('S19_exact_upper_total', 6 + ub95), ('S19_jeffreys_upper_total', 6 + uj), ('S19_jeffreys_p10', '%.3f' % pj),
               ('S19_uniform_upper_total', 6 + uu), ('S19_uniform_p10', '%.3f' % pu)):
    reg(k_, v_)

# ---------- S3b own study
own = list(csv.DictReader(open(os.path.join(DATA, 'OWN_S3b_coded.csv'), encoding='utf-8')))[0]
k3, n3 = k0 + (own['comp_type'] == 'PAIR_FAIR'), n0 + 1
lo, hi = wil(k3, n3)
p('== S3b own study coded: %s, %s; H1 with it: %d of %d (%.1f%%; %.1f-%.1f), p = %.2g; fewer than 10: %s' % (
    own['comp_type'], own['direction'], k3, n3, 100 * k3 / n3, lo, hi, pv(k3, n3), k3 < 10))
reg('S3b_k', k3); reg('S3b_n', n3); reg('S3b_pct', '%.1f' % (100 * k3 / n3))

# ---------- robustness table (main text)
ROB = [('Registered criteria (main analysis)', 6, 86),
       ('S17a: (iv) requires stated limits or noise in the common setup', len(S17['S17a']), 86),
       ('S17b: undescribed tuning of the comparator read as equivalent', len(S17['S17b']), 86),
       ('S17c: S17a and S17b together', len(S17['S17c']), 86),
       ('S7: partial pairs counted as fair (registered)', 24, 86)]
ROB += [('%s: %s' % (c, S18[c][0]), S18[c][1], S18[c][2]) for c in ('S18a', 'S18b', 'S18c', 'S18d', 'S18e')]
ROB += [('S14: worst case for the 8 unretrieved full texts (registered)', 9, 89),
        ('S3b: own study added, coded with the codebook', k3, n3)]
with open(os.path.join(OUT, 'table_6_robustness_fair_count.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['analysis', 'fair', 'units', 'pct', 'wilson_low', 'wilson_high', 'below_10'])
    for lab, a, b in ROB:
        lo, hi = wil(a, b); w.writerow([lab, a, b, '%.1f' % (100 * a / b), '%.1f' % lo, '%.1f' % hi, 'yes' if a < 10 else 'no'])
    w.writerow(['S19: design-weighted estimate for the eligible corpus', '%.1f' % ht_k, '%.1f' % ht_n, '%.1f' % (100 * ht_k / ht_n), '', '', 'yes (one-sided 95%% upper limit %d-%d)' % (6 + uj, 6 + ub95)])
tex = ['\\begin{tabular}{>{\\raggedright}p{8.6cm}ccc}', '\\toprule', '\\textbf{Analysis} & \\textbf{Fair clusters} & \\textbf{\\% (95\\% CI)} & \\textbf{Below 10} \\\\', '\\midrule']
for lab, a, b in ROB:
    lo, hi = wil(a, b)
    tex.append('%s & %d of %d & %.1f (%.1f--%.1f) & %s \\\\' % (lab, a, b, 100 * a / b, lo, hi, 'Yes' if a < 10 else 'No'))
tex.append('S19: design-weighted estimate for the eligible corpus & %.1f of %.1f & %.1f & Yes$^{a}$ \\\\' % (ht_k, ht_n, 100 * ht_k / ht_n))
tex += ['\\bottomrule', '\\end{tabular}']
# (the LaTeX layout of Table 6, tex, is built as in the manuscript but not written)

# ---------- Table S: reason for (iii) = 0 per study
with open(os.path.join(OUT, 'table_S8_reasons_iii.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['study', 'first_author', 'year', 'cluster', 'comparison', 'reason_iii', 'support_in_extraction_note', 'iv_without_limits_or_noise'])
    for s in sorted(pr, key=lambda s: (s['comp_type'], s['id'])):
        r = REASON.get(s['id'], ('MET', ''))
        w.writerow([s['id'], s['first_author'], s['year'], s['cluster'], s['comp_type'], r[0], r[1], 'yes' if s in silent else 'no'])

# ---------- descriptive robustness (R1.6) and exact intervals for zero-width bootstrap intervals
def cp(k, n, conf=0.95):
    a = (1 - conf) / 2
    def solve(target, up):
        lo_, hi_ = 0.0, 1.0
        for _ in range(80):
            mid = (lo_ + hi_) / 2
            v = E.binom_cdf(k, n, mid) if up else 1 - (E.binom_cdf(k - 1, n, mid) if k > 0 else 0)
            if up:
                lo_, hi_ = (mid, hi_) if v > target else (lo_, mid)
            else:
                lo_, hi_ = (lo_, mid) if v > target else (mid, hi_)
        return (lo_ + hi_) / 2
    low = 0.0 if k == 0 else solve(a, False)
    up = 1.0 if k == n else solve(a, True)
    return low, up
cen = [s for s in fo if s['design_stratum'] == 'census']; dd = [s for s in fo if s['design_stratum'] != 'census']
Wd = sum(W[s['id']] for s in dd)
def hybrid(f):
    kc = sum(1 for s in cen if f(s)); kd = sum(1 for s in dd if f(s))
    lo_q, hi_q = cp(kd, len(dd))
    den = len(cen) + Wd
    return (kc + Wd * lo_q) / den, (kc + Wd * hi_q) / den
ITEMS = [('Fault class F1', lambda s: 'F1' in s['fault_class'].split(';')),
         ('Fault class F2', lambda s: 'F2' in s['fault_class'].split(';')),
         ('Fault class F6', lambda s: 'F6' in s['fault_class'].split(';')),
         ('Evidence E3 or E4', lambda s: s['evidence_level'] in ('E3', 'E4')),
         ('Operator definition stated', lambda s: s['op_definition'] not in ('NR', '')),
         ('Approximation method stated', lambda s: s['op_approx'] not in ('NR', '')),
         ('FO-1', lambda s: s['fo_1'] == '1'),
         ('Memory handling stated', lambda s: s['memory_handling'] not in ('NR', '')),
         ('FO-4', lambda s: s['fo_4'] == '1'),
         ('FO-8', lambda s: s['fo_8'] == '1'),
         ('FI-10', lambda s: s['fi_10'] == '1'),
         ('FO-7', lambda s: s['fo_7'] == '1')]
p('== Descriptive robustness (R1.6): unweighted | weighted [bootstrap] | exact census+sample interval | census | sample (d) | bounds with 8 unretrieved')
with open(os.path.join(OUT, 'table_S10_descriptive_robustness.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['item', 'k', 'N', 'unweighted_pct', 'weighted_pct', 'boot_low', 'boot_high', 'exact_low', 'exact_high', 'census_k_n', 'sample_k_n', 'bound_low', 'bound_high'])
    for lab, fn in ITEMS:
        r = C.wprop(fo, W, fn); el_, eh_ = hybrid(fn)
        kc = sum(1 for s in cen if fn(s)); kd = sum(1 for s in dd if fn(s))
        row = [lab, r['k'], r['n'], '%.1f' % (100 * r['p']), '%.1f' % (100 * r['wp']), '%.1f' % (100 * r['wlo']), '%.1f' % (100 * r['whi']),
               '%.1f' % (100 * el_), '%.1f' % (100 * eh_), '%d/%d' % (kc, len(cen)), '%d/%d' % (kd, len(dd)),
               '%.1f' % (100 * r['k'] / 196), '%.1f' % (100 * (r['k'] + 8) / 196)]
        w.writerow(row)
        p('  %-30s %s' % (lab, ' | '.join(str(x) for x in row[1:])))
act = [s for s in fo if s['fi_13'] != 'NA']; cen_a = [s for s in act if s['design_stratum'] == 'census']; dd_a = [s for s in act if s['design_stratum'] != 'census']
Wa = sum(W[s['id']] for s in dd_a); ka = sum(1 for s in act if s['fi_13'] == '1'); kc_a = sum(1 for s in cen_a if s['fi_13'] == '1'); kd_a = sum(1 for s in dd_a if s['fi_13'] == '1')
lq, hq = cp(kd_a, len(dd_a))
p('  FI-13 (active schemes, N = %d): k = %d; exact census+sample interval %.1f-%.1f' % (len(act), ka, 100 * (kc_a + Wa * lq) / (len(cen_a) + Wa), 100 * (kc_a + Wa * hq) / (len(cen_a) + Wa)))
reg('FI13_exact_high', '%.1f' % (100 * (kc_a + Wa * hq) / (len(cen_a) + Wa)))
p('  weights of sample (d): %s; census studies %d, sample studies %d, sum of sample weights %.1f' % (
    sorted({round(W[s['id']], 3) for s in dd}), len(cen), len(dd), Wd))
write_summary('summary_rv01_sensitivity.txt', L)
write_numbers('numbers_rv01_sensitivity.csv', '01_sensitivity_revision', REG)
print('\n'.join(L))
