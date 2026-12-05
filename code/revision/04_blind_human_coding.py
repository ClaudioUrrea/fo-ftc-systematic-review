# -*- coding: utf-8 -*-
"""Agreement between the blind human coding of the comparison type (data/BLIND_HUMAN_CODING.csv, Data S4 of the
article, rows in the random order of coding) and the automatic layer-P codes (data/EXTRACTION_FO_P_public.csv), with
H1 recomputed from the human codes. Statistics: percent agreement, Cohen's kappa and Gwet's AC1 with percentile
bootstrap 95 % CI (fo_acuerdo.py of the registered protocol). Writes results_revision/."""
import csv, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common_revision import C, DATA, OUT, write_summary
import fo_acuerdo as AG
E = C.E
SHEET = os.path.join(DATA, 'BLIND_HUMAN_CODING.csv')
L = []
def p(*a): L.append(' '.join(str(x) for x in a))
P = C.load_p(); inc = C.included(P); byid = {s['id']: s for s in inc}
# Data S4 columns as the columns of the coding sheet: F integer comparator (S/N), G (i), I condition, J (ii), K (iii),
# L reason why (iii) = 0, M (iv), N the setup states limits or noise (S/N), P comparison type when F = N
YN = {'Y': 'S', 'N': 'N', '': None}
def num(x): return int(x) if x != '' else None
rows, errs = [], []
for d in C.read(SHEET):
    k = d['id']
    F, G, I, J, K = YN[d['integer_comparator']], num(d['i_integer_pair']), d['condition'] or None, num(d['ii_same_fault']), num(d['iii_equivalent_tuning'])
    Lm, M, N = d['reason_iii_not_met'] or None, num(d['iv_same_setup']), YN[d['setup_states_limits_or_noise']]
    Pt = d['comparison_type'] if F == 'N' else None
    if F not in ('S', 'N'):
        errs.append((k, 'F')); continue
    if F == 'N':
        if Pt not in ('FO_VS_FO', 'NONE', 'FO_BASE'):
            errs.append((k, 'P')); continue
        t = Pt; crit = (0, 0, 0, 0); cond = ''
    else:
        if G not in (0, 1):
            errs.append((k, 'G')); continue
        if G == 1:
            if I not in ('FAULT_SAME', 'FAULT_DIFFERENT', 'NOFAULT_ONLY') or J not in (0, 1) or K not in (0, 1) or M not in (0, 1):
                errs.append((k, 'I/J/K/M')); continue
            if J == 1 and K == 1 and M == 1 and I == 'FAULT_SAME':
                t = 'PAIR_FAIR'
            elif J == 1 and K + M == 1:
                t = 'PAIR_PARTIAL'
            else:
                t = 'PAIR_UNFAIR'
            crit = (1, J, K, M)
        else:
            t = 'IO_OTHER'; crit = (0, J if J in (0, 1) else 0, K if K in (0, 1) else 0, M if M in (0, 1) else 0)
        cond = I or ''
    assert t == d['comparison_type'], k
    rows.append({'clave': k, 'id': k, 'grupo': d['group'], 'h_type': t, 'h_crit': crit, 'h_cond': cond,
                 'h_reason': Lm or '', 'h_limits': N or '', 'min': num(d['minutes'])})
p('Sheet:', os.path.basename(SHEET), '| coded units:', len(rows), '| incomplete rows:', len(errs), errs[:20])
if errs:
    p('*** complete the rows above before reporting ***')
for x in rows:
    s = byid[x['id']]
    x['a_type'] = s['comp_type']; x['a_crit'] = tuple(int(s[f]) for f in ('fair_i', 'fair_ii', 'fair_iii', 'fair_iv')); x['a_cond'] = s['comp_condition']
STATS = []
def rep(lab, a, b, cats=None, grp=''):
    r = AG.field_report(a, b, cats)
    STATS.append([grp, lab, r['n'], sum(1 for x, y in zip(a, b) if x == y), '%.1f' % (100 * r['agreement']), '%.3f' % r['kappa'],
                  '%.3f' % r['kappa_ci'][0], '%.3f' % r['kappa_ci'][1], '%.3f' % r['ac1'], '%.3f' % r['ac1_ci'][0], '%.3f' % r['ac1_ci'][1]])
    p('  %-44s n=%3d  agreement %.1f%%  kappa %.3f [%.3f, %.3f]  AC1 %.3f [%.3f, %.3f]' % (
        lab, r['n'], 100 * r['agreement'], r['kappa'], r['kappa_ci'][0], r['kappa_ci'][1], r['ac1'], r['ac1_ci'][0], r['ac1_ci'][1]))
TYPES = ['PAIR_FAIR', 'PAIR_PARTIAL', 'PAIR_UNFAIR', 'IO_OTHER', 'FO_BASE', 'FO_VS_FO', 'NONE']
for grp, sel in (('all units', rows), ('H1 studies', [x for x in rows if x['grupo'] == 'H1']), ('controls', [x for x in rows if x['grupo'] == 'CONTROL'])):
    if not sel: continue
    p('== Agreement,', grp)
    rep('comparison type (7 classes)', [x['a_type'] for x in sel], [x['h_type'] for x in sel], TYPES, grp)
    rep('fair pair vs not', [x['a_type'] == 'PAIR_FAIR' for x in sel], [x['h_type'] == 'PAIR_FAIR' for x in sel], None, grp)
    rep('criterion (i)', [x['a_crit'][0] for x in sel], [x['h_crit'][0] for x in sel], None, grp)
both = [x for x in rows if x['a_crit'][0] == 1 and x['h_crit'][0] == 1]
p('== Criteria where both codings have (i) = 1:', len(both))
for j, lab in ((1, '(ii) same fault'), (2, '(iii) equivalent tuning'), (3, '(iv) same setup')):
    rep(lab, [x['a_crit'][j] for x in both], [x['h_crit'][j] for x in both], None, 'both (i) = 1')
rep('condition', [x['a_cond'] for x in both], [x['h_cond'] for x in both], None, 'both (i) = 1')
p('== Confusion matrix of the comparison type (rows automatic, columns human), all units')
cm = collections.Counter((x['a_type'], x['h_type']) for x in rows)
p('  %-13s' % '' + ''.join('%-9s' % t[:8] for t in TYPES))
for a in TYPES:
    p('  %-13s' % a[:13] + ''.join('%-9d' % cm.get((a, h), 0) for h in TYPES))
rank = {t: i for i, t in enumerate(TYPES)}
dis = [x for x in rows if x['a_type'] != x['h_type']]
p('== Disagreements:', len(dis), '| human stricter (lower precedence):', sum(1 for x in dis if rank[x['h_type']] > rank[x['a_type']]),
  '| human laxer:', sum(1 for x in dis if rank[x['h_type']] < rank[x['a_type']]),
  '| involving PAIR_FAIR:', sum(1 for x in dis if 'PAIR_FAIR' in (x['a_type'], x['h_type'])))
for x in dis:
    p('   %s %s auto %s %s -> human %s %s' % (x['id'], x['grupo'], x['a_type'], x['a_crit'], x['h_type'], x['h_crit']))
# H1 recomputed with human codes (clusters as registered; a control study with a human pair forms its own cluster)
hs = {x['id']: x['h_type'] for x in rows}
by = collections.defaultdict(list)
for s in inc:
    if s['id'] in hs:
        by[s['cluster']].append(hs[s['id']])
ctype = {c: E.top_type(t) for c, t in by.items()}
el = [c for c, t in ctype.items() if t in C.PAIR_TYPES]
fair = [c for c in el if ctype[c] == 'PAIR_FAIR']
k, n = len(fair), len(el)
w = E.wilson(k, n)
p('== H1 with human codes: %d of %d clusters fair (%.1f%%, Wilson %.1f-%.1f%%), exact one-sided p = %.2g; fewer than 10: %s' % (
    k, n, 100 * k / n, 100 * w[1], 100 * w[2], E.binom_test_less(k, n, 0.5), k < 10))
p('   human fair clusters:', ' '.join(sorted(fair)))
hp = [x for x in rows if x['h_type'] == 'PAIR_PARTIAL']
p('== Human reasons for (iii) = 0 in human partial pairs:', dict(collections.Counter(x['h_reason'] for x in hp)))
strict = [x for x in rows if x['h_type'] == 'PAIR_FAIR' and x['h_limits'] == 'S']
p('== Human fair pairs whose common setup states limits or noise:', len(strict), 'of', sum(1 for x in rows if x['h_type'] == 'PAIR_FAIR'))
mins = [x['min'] for x in rows if isinstance(x['min'], (int, float))]
p('== Minutes recorded:', sum(mins), 'over', len(mins), 'units')
# counts behind the text of the revision (manuscript 3.2 and 4.5, Table S9 panel (c), response letter)
p('== Counts for the text')
p('   comparison type agree: %d of %d' % (sum(x['a_type'] == x['h_type'] for x in rows), len(rows)))
p('   fair classification agree: %d of %d' % (sum((x['a_type'] == 'PAIR_FAIR') == (x['h_type'] == 'PAIR_FAIR') for x in rows), len(rows)))
p('   fair: automatic %d, human %d' % (sum(x['a_type'] == 'PAIR_FAIR' for x in rows), sum(x['h_type'] == 'PAIR_FAIR' for x in rows)))
tr = collections.Counter((x['a_type'], x['h_type']) for x in dis)
for (a, h), n_ in sorted(tr.items(), key=lambda z: (-z[1], z[0])):
    p('   disagreement auto %s -> human %s: %d' % (a, h, n_))
def crit_changed(x):
    return ''.join(lab for j, lab in ((0, '(i)'), (1, '(ii)'), (2, '(iii)'), (3, '(iv)')) if x['a_crit'][j] != x['h_crit'][j])
for a, h in (('PAIR_FAIR', 'PAIR_PARTIAL'), ('PAIR_PARTIAL', 'PAIR_FAIR'), ('PAIR_PARTIAL', 'PAIR_UNFAIR'), ('PAIR_UNFAIR', 'PAIR_PARTIAL')):
    sel = [x for x in dis if x['a_type'] == a and x['h_type'] == h]
    p('   %s -> %s: %d, criteria that differ: %s' % (a, h, len(sel), dict(collections.Counter(crit_changed(x) for x in sel))))
p('   fair -> lower class: %d | lower class -> fair: %d' % (sum(1 for x in dis if x['a_type'] == 'PAIR_FAIR'), sum(1 for x in dis if x['h_type'] == 'PAIR_FAIR')))
aby = collections.defaultdict(list)
for s in inc:
    aby[s['cluster']].append(s['comp_type'])
act = {c: E.top_type(t) for c, t in aby.items()}
ael = [c for c, t in act.items() if t in C.PAIR_TYPES]
p('== Clusters, registered (automatic) against human codes')
p('   registered clusters with an FO-integer comparison: %d, fair %d' % (len(ael), sum(act[c] == 'PAIR_FAIR' for c in ael)))
p('   registered fair clusters under human codes:', ', '.join('%s %s' % (c, ctype.get(c, '-')) for c in sorted(ael) if act[c] == 'PAIR_FAIR'))
p('   clusters leaving the denominator (no FO-integer comparison under human codes): %d %s' % (len(set(ael) - set(el)), sorted(set(ael) - set(el))))
p('   clusters entering the denominator (control studies with a human comparison): %d %s' % (len(set(el) - set(ael)), sorted(set(el) - set(ael))))
hd = collections.Counter(ctype[c] for c in el)
p('   human cluster types: fair %d, partial %d, unfair %d, different integer controller %d; fair or partial %d' % (
    hd['PAIR_FAIR'], hd['PAIR_PARTIAL'], hd['PAIR_UNFAIR'], hd['IO_OTHER'], hd['PAIR_FAIR'] + hd['PAIR_PARTIAL']))
write_summary('summary_rv04_blind_human_coding.txt', L)
with open(os.path.join(OUT, 'table_S9c_agreement.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f); wr.writerow(['group', 'field', 'n', 'agree', 'agreement_pct', 'kappa', 'kappa_low', 'kappa_high', 'ac1', 'ac1_low', 'ac1_high'])
    wr.writerows(STATS)
with open(os.path.join(OUT, 'table_S9c_confusion_matrix.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f); wr.writerow(['automatic'] + TYPES)
    for a in TYPES:
        wr.writerow([a] + [cm.get((a, h), 0) for h in TYPES])
with open(os.path.join(OUT, 'blind_human_coding_by_unit.csv'), 'w', encoding='utf-8', newline='') as f:
    wr = csv.writer(f); wr.writerow(['id', 'group', 'auto_type', 'auto_i_iv', 'auto_cond', 'human_type', 'human_i_iv', 'human_cond', 'human_reason_iii', 'human_limits_noise'])
    for x in rows:
        wr.writerow([x['id'], x['grupo'], x['a_type'], ''.join(map(str, x['a_crit'])), x['a_cond'], x['h_type'], ''.join(map(str, x['h_crit'])), x['h_cond'], x['h_reason'], {'S': 'Y'}.get(x['h_limits'], x['h_limits'])])
print('\n'.join(L))
