# -*- coding: utf-8 -*-
"""Shared inputs and helpers of the analysis scripts. Reads the public data files in data/ and the registered
protocol modules fo_estimacion.py and fo_muestreo.py; writes only to results/ and figures/."""
import csv, hashlib, json, os, sys

CODE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(CODE)
DATA = os.path.join(PKG, 'data')
P_CSV = os.path.join(DATA, 'EXTRACTION_FO_P_public.csv')
M_CSV = os.path.join(DATA, 'SCREEN_FO_M_public.csv')
U_CSV = os.path.join(DATA, 'UPDATE_records_public.csv')
PRISMA = os.path.join(DATA, 'PRISMA_COUNTS.json')
VAL_CSV = os.path.join(DATA, 'VALIDATION_AGREEMENT.csv')
CODEBOOK = os.path.join(DATA, 'CODEBOOK_FO.csv')
STRINGS = os.path.join(DATA, 'SEARCH_STRINGS.txt')
P_MD5 = 'be80a3da071bd59fc0f3ed2615be32fd'
sys.path.insert(0, CODE)
import fo_estimacion as E  # noqa: E402
import fo_muestreo as S    # noqa: E402

PAIR_TYPES = ('PAIR_FAIR', 'PAIR_PARTIAL', 'PAIR_UNFAIR', 'IO_OTHER')


def md5(path):
    return hashlib.md5(open(path, 'rb').read()).hexdigest()


def read(path):
    return list(csv.DictReader(open(path, encoding='utf-8')))


def load_p():
    if md5(P_CSV) != P_MD5:
        raise SystemExit('EXTRACTION_FO_P_public.csv MD5 mismatch')
    return read(P_CSV)


def load_m():
    return read(M_CSV)


def included(P, comp=True):
    """Included layer-P studies of the main corpus; comp=False drops INCLUDE-COMP (RQ2-RQ5 denominator)."""
    ok = ('INCLUDE', 'INCLUDE-COMP') if comp else ('INCLUDE',)
    return [r for r in P if r['decision'] in ok and r['source'] in ('DATABASE', 'SNOWBALL')]


def exact_weights(P):
    """Design weights N_h / n_h from fo_muestreo.weights (n_h = retrieved units of stratum h of (d));
    census units weigh 1. Checked against the 6-decimal column of the CSV."""
    frame, retrieved = {}, {}
    for r in P:
        h = r['design_stratum']
        if h == 'census' or r['ft_status'] != 'RETRIEVED':
            continue
        frame[h] = int(r['frame_N_h'])
        retrieved.setdefault(h, []).append(r['id'])
    w = S.weights(frame, retrieved)
    out = {}
    for r in P:
        if r['ft_status'] != 'RETRIEVED':
            continue
        out[r['id']] = 1.0 if r['design_stratum'] == 'census' else w[r['id']]
        if abs(out[r['id']] - float(r['weight'])) > 5e-6:
            raise SystemExit('weight mismatch ' + r['id'])
    return out


def cluster_map(studies):
    cl = E.clusters([{'id': s['id'], 'group': s['author_group'], 'plant': s['plant_model'],
                      'scenario': s['fault_scenario']} for s in studies])
    m = {i: c for c, v in cl.items() for i in v}
    for s in studies:
        if m[s['id']] != s['cluster']:
            raise SystemExit('cluster mismatch ' + s['id'])
    return cl


def wprop(studies, W, pred):
    """Unweighted k/n with Wilson 95 % and design-weighted share with stratified bootstrap
    (fo_estimacion.stratified_bootstrap: 2000 replicates, seed 20261127)."""
    n = len(studies)
    k = sum(1 for s in studies if pred(s))
    p, lo, hi = E.wilson(k, n)
    units = [{'w': W[s['id']], 'y': 1 if pred(s) else 0,
              'stratum': 'census' if s['design_stratum'] == 'census' else s['design_stratum']} for s in studies]
    if n:
        wp, wlo, whi = E.stratified_bootstrap(units)
    else:
        wp = wlo = whi = float('nan')
    return {'k': k, 'n': n, 'p': p, 'lo': lo, 'hi': hi, 'wp': wp, 'wlo': wlo, 'whi': whi}


def pct(x, d=1):
    return ('%.' + str(d) + 'f') % (100 * x)


def split(v):
    return [t for t in v.split(';') if t and t != 'NR'] if v else []


class Registry:
    """Results registry (key, value, source): every number computed by a step, in results/numbers_<step>.csv."""

    def __init__(self, name):
        self.name, self.rows = name, []

    def add(self, key, value, source=None):
        self.rows.append((key, str(value), source or self.name))
        return value

    def write(self):
        path = os.path.join(PKG, 'results', 'numbers_%s.csv' % self.name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='') as f:
            wr = csv.writer(f)
            wr.writerow(['key', 'value', 'source'])
            wr.writerows(self.rows)
        return path


def out(path_rel):
    p = os.path.join(PKG, path_rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def cluster_types(studies):
    """{cluster: (type, studies)}: type = highest-precedence comparison type of its studies (top_type)."""
    by = {}
    for s in studies:
        by.setdefault(s['cluster'], []).append(s)
    return {c: (E.top_type([s['comp_type'] for s in v]), v) for c, v in sorted(by.items())}


def h1_counts(studies, fair_condition=('FAULT_SAME',), extra=()):
    """H1 unit: clusters of type PAIR_FAIR, PAIR_PARTIAL, PAIR_UNFAIR or IO_OTHER.
    Success: PAIR_FAIR cluster with a PAIR_FAIR study under a condition in fair_condition.
    extra: additional clusters as (type, condition) pairs (S14)."""
    ct = cluster_types(studies)
    elig = [c for c, (t, v) in ct.items() if t in PAIR_TYPES]
    fair = [c for c in elig if ct[c][0] == 'PAIR_FAIR' and any(
        s['comp_type'] == 'PAIR_FAIR' and s['comp_condition'] in fair_condition for s in ct[c][1])]
    k, n = len(fair), len(elig)
    for t, cond in extra:
        if t in PAIR_TYPES:
            n += 1
            if t == 'PAIR_FAIR' and cond in fair_condition:
                k += 1
    return k, n, fair, elig


def h2_counts(M):
    el = [r for r in M if r['final_decision'] == 'INCLUDE' and r['source'] in ('DATABASE', 'SNOWBALL')]
    return sum(1 for r in el if r['evidence_bin'] in ('BENCH', 'PHYS')), len(el), el


def tests(k1, n1, k2, n2):
    """H1 (H0 p >= 0.5) and H2 (H0 p >= 0.20): exact one-sided binomial tests with Holm."""
    p1 = E.binom_test_less(k1, n1, 0.5) if n1 >= 5 else float('nan')
    p2 = E.binom_test_less(k2, n2, 0.20)
    if n1 >= 5:
        a1, a2 = E.holm([p1, p2])
    else:
        a1, a2 = float('nan'), p2
    return p1, a1, p2, a2
