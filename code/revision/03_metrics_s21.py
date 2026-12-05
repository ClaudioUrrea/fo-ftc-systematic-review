# -*- coding: utf-8 -*-
"""S21 (reviewer 1, comment 3): direction on every metric family reported for both orders under the fault, in the
20 studies with a direction that report two or more named metrics. Values read at revision from the full texts
(not redistributed) and from the extraction note; d = 100 (IO - FO)/IO per scenario or channel, median per
study; EQUAL when |d| < 5 %, as registered. Families: ERROR (RMSE, IAE, ITAE, ISE, MAE, MSE), RECOVERY (recovery or
settling time), PEAK (peak deviation, overshoot, maximum error), EFFORT. NR: not reported for both orders under the
fault or not readable in the text (figures only). Post hoc; does not change the registered primary metric."""
import csv, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common_revision import C, OUT, write_numbers, write_summary
# id: [(family, metric, direction, median_d, source)]
S = {
 'FO0052': [('PEAK', 'overshoot', 'FO_BETTER', None, 'Table 3 (HTML): AFC/ISM-CA 0.00/0.00, 1.6/0, 4.67/3.33 % (minor, moderate, major)')],
 'FO0058': [('ERROR', 'ISE', 'FO_BETTER', 44.5, 'Table IV: FOPID/IOPID 2.928/5.189 (abrupt), 3.091/5.649 (incipient)')],
 'FO0083': [('ERROR', 'ITAE', 'EQUAL', 2.4, 'Table 2: PFC/FOPFC 51.773/52.217 ... 96.301/94.254, all |d| < 5 %'),
            ('PEAK', 'maximum deviation Md', 'FO_BETTER', 13.1, 'Table 2: 2.443/2.098, 3.435/3.018, 3.698/3.312, 3.189/2.381, 3.739/2.981, 4.576/4.270')],
 'FO0087': [('RECOVERY', 'fault recovery time', 'FO_BETTER', 29.4, 'Tables 11-12, GA pair: 7.72/11.94, 27.93/32.43, 11.99/19.53, 33.23/43.40 s')],
 'FO0113': [],
 'FO0127': [('RECOVERY', 'fault recovery time', 'NR', None, 'figures only')],
 'FO0192': [],
 'FO0202': [('ERROR', 'ISE', 'FO_BETTER', 45.6, 'Tables 2-3 (circle): x 0.06123/0.02961, y 0.1475/0.08904'),
            ('ERROR', 'ITAE', 'FO_BETTER', 67.5, 'Tables 2-3 (circle): x 3.298/1.225, y 4.036/1.13')],
 'FO0214': [('EFFORT', 'MSCT', 'EQUAL', 3.5, 'Table 2: traditional SMC 0.03045 against Theorem 1 0.02937')],
 'FO0245': [('ERROR', 'MAE', 'NR', None, 'Table 3 is an image in the text layer')],
 'FO0248': [('RECOVERY', 'fault recovery time', 'FO_WORSE', None, 'text: the fault-recovery time of the FTID is longer than that of the PID for both faults')],
 'FO0278': [('ERROR', 'MAE', 'FO_BETTER', 97.9, 'Table 2: SST-AMFC/MFF-PPFTC per joint, e.g. 9.86E-4/2.03E-5'),
            ('ERROR', 'MSE', 'FO_BETTER', 99.8, 'Table 2: per joint, e.g. 1.91E-6/4.12E-9')],
 'FO0304': [],
 'FO0318': [('PEAK', 'maximum error', 'FO_BETTER', None, 'Table 2 (case 1): SFTSMC/proposed xe 55.7/7.3, ye 25.3/12.5, theta_e 68.9/31.6 (x 1e-3)'),
            ('ERROR', 'MAE', 'FO_BETTER', None, 'Table 2 (case 1): proposed lower in every channel')],
 'FO0338': [('ERROR', 'ITAE', 'FO_BETTER', 47.4, 'extraction note: ITAE gives 47.4 %')],
 'FO0397': [('ERROR', 'ISE', 'FO_BETTER', 59.4, 'Table 4: 68.42/27.77'),
            ('RECOVERY', 'settling time', 'FO_BETTER', 62.6, 'Table 4: 20.91/7.82 s')],
 'FO0433': [('ERROR', 'ISE', 'FO_BETTER', 83.6, 'Table 7: FASMC/LR-AFxTC 0.0823/0.0135'),
            ('RECOVERY', 'stabilization time (5 %)', 'FO_BETTER', None, 'Table 6: LR-AFxTC lowest at every load instant'),
            ('PEAK', 'overshoot', 'FO_BETTER', None, 'Table 6: e.g. 0.3283/0.1220 at 0 s')],
 'FO0443': [('PEAK', 'overshoot', 'NR', None, 'Table 2 values not readable in the saved text')],
 'FO0448': [('ERROR', 'ISE', 'FO_WORSE', None, 'Table 8: SMC/proposed X 1.04e-3/4.09e-4, Y 2.07e-3/6.52e-4, Z 1.20e-4/55.55, phi 286.5/2.97e-3, theta 0.0755/1.18, psi 1.14e-3/23.39 (median d negative)'),
            ('PEAK', 'overshoot', 'FO_WORSE', None, 'Table 8: proposed larger in most channels'),
            ('RECOVERY', 'settling time', 'FO_WORSE', None, 'Table 8: about 200 s against 300 s (runs of different length)')],
 'FO0460': [('ERROR', 'ITAE', 'FO_BETTER', None, 'extraction note: ITAE in the same direction')],
}
P = C.load_p(); inc = {s['id']: s for s in C.included(P)}
assert len(S) == 20 and all(i in inc for i in S)
rows = []; agree = collections.Counter(); per = collections.Counter(); studies_read = 0; rev = []
for i, lst in sorted(S.items()):
    s = inc[i]
    read = [x for x in lst if x[2] != 'NR']
    if read: studies_read += 1
    for fam, met, d, med, src in lst:
        rows.append([i, s['cluster'], s['comp_type'], s['primary_metric'], s['direction'], fam, met, d, '' if med is None else med, src])
        if d == 'NR': continue
        per[(fam, d)] += 1
        same = d == s['direction']
        agree['same' if same else 'different'] += 1
        if not same: rev.append((i, s['comp_type'], s['direction'], fam, d))
out = OUT
with open(os.path.join(out, 'table_S11_metrics_S21.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['study', 'cluster', 'comparison', 'primary_metric', 'primary_direction', 'family', 'metric', 'direction', 'median_d', 'source']); w.writerows(rows)
L = ['S21: 20 studies with >= 2 named metrics; single metric under the fault after reading (FO0113, FO0192, FO0304): 3; studies with >= 1 secondary metric read: %d' % studies_read,
     'secondary readings by family and direction: %s' % dict(per),
     'secondary readings agreeing with the primary direction: %d; differing: %d' % (agree['same'], agree['different']),
     'differences: %s' % rev,
     'fair or partial clusters changing from FO better to IO better: %d' % sum(1 for x in rev if x[1] in ('PAIR_FAIR', 'PAIR_PARTIAL') and x[4] == 'FO_WORSE')]
write_summary('summary_rv03_metrics_s21.txt', L)
write_numbers('numbers_rv03_metrics_s21.csv', '03_metrics_s21', (('S21_studies_read', studies_read), ('S21_same', agree['same']), ('S21_diff', agree['different'])))
print('\n'.join(L))
