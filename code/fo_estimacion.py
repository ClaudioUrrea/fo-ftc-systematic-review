# -*- coding: utf-8 -*-
"""Wilson intervals, design-weighted proportions and stratified bootstrap (protocol v1.0, Section 14)."""
import math, random

SEED_BOOT = 20261127
B = 2000


def wilson(k, n, z=1.959964):
    if n == 0:
        return (float('nan'), float('nan'), float('nan'))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (p, max(0.0, c - h), min(1.0, c + h))


def weighted_prop(units):
    """units: list of dicts with 'w' (design weight) and 'y' (0/1)."""
    tw = sum(u['w'] for u in units)
    return sum(u['w'] * u['y'] for u in units) / tw if tw else float('nan')


def stratified_bootstrap(units, b=B, seed=SEED_BOOT):
    """Census units ('stratum' starting with 'census') are kept fixed; units of sample strata are
    resampled with replacement within their stratum. Percentile 95 % interval."""
    rng = random.Random(seed)
    groups = {}
    for u in units:
        groups.setdefault(u['stratum'], []).append(u)
    vals = []
    for _ in range(b):
        s = []
        for h in sorted(groups):
            g = groups[h]
            if h.startswith('census'):
                s += g
            else:
                s += [g[rng.randrange(len(g))] for _ in g]
        vals.append(weighted_prop(s))
    vals.sort()
    return (weighted_prop(units), vals[int(0.025 * (b - 1))], vals[int(0.975 * (b - 1))])


def clusters(studies):
    """Dependency clusters: studies of the same author group that share the plant model and the
    fault scenario. studies: list of dicts with 'id', 'group', 'plant', 'scenario'."""
    out = {}
    for s in sorted(studies, key=lambda s: s['id']):
        key = (s['group'], s['plant'].strip().lower(), s['scenario'].strip().lower())
        out.setdefault(key, []).append(s['id'])
    return {'C%03d' % (i + 1): v for i, (k, v) in enumerate(sorted(out.items(), key=lambda kv: kv[1][0]))}


PRECEDENCE = ['PAIR_FAIR', 'PAIR_PARTIAL', 'PAIR_UNFAIR', 'IO_OTHER', 'FO_BASE', 'FO_VS_FO', 'NONE']


def top_type(types):
    """Comparison type of a study (from comp_types_all) or of a cluster (from its studies):
    the type with the highest precedence PAIR_FAIR > PAIR_PARTIAL > PAIR_UNFAIR > IO_OTHER > FO_BASE > FO_VS_FO > NONE."""
    t = [x for x in types if x]
    return min(t, key=PRECEDENCE.index) if t else 'NONE'


def combine_directions(dirs):
    """Direction of a study from its fault scenarios, or of a cluster from its fair studies.
    NR entries are ignored; MIXED if any entry is MIXED or the non-EQUAL entries disagree;
    the common non-EQUAL direction otherwise; EQUAL when every entry is EQUAL; NR when nothing is left."""
    d = [x for x in dirs if x and x != 'NR']
    if not d:
        return 'NR'
    if 'MIXED' in d:
        return 'MIXED'
    ne = set(x for x in d if x != 'EQUAL')
    if not ne:
        return 'EQUAL'
    return ne.pop() if len(ne) == 1 else 'MIXED'


def breakpoint(m, n):
    """Smallest number of additional opposite-direction fair comparisons that lowers the share m/n
    of the modal direction below 0.5 (Section 17); n counts comparisons with a direction other than NR."""
    if n == 0 or 2 * m < n:
        return 0
    return 2 * m - n + 1


def binom_cdf(k, n, p):
    """P(X <= k) for X ~ Binomial(n, p), exact."""
    from math import comb
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(0, k + 1))


def binom_test_less(k, n, p0):
    """Exact one-sided binomial test of H0: p >= p0 against H1: p < p0; returns the p-value."""
    return binom_cdf(k, n, p0)


def sign_test(k, n):
    """Exact two-sided sign test of H0: p = 0.5 for k results in one direction out of n
    (vote counting based on the direction of effect; exploratory, Section 14)."""
    if n == 0:
        return float('nan')
    return min(1.0, 2 * binom_cdf(min(k, n - k), n, 0.5))


def odds_ratio(a, b, c, d, z=1.959964):
    """Odds ratio (a d)/(b c) of a 2x2 table [[a, b], [c, d]] with a Wald 95 % interval;
    0.5 is added to every cell when a cell is zero (exploratory associations, Section 14)."""
    if 0 in (a, b, c, d):
        a, b, c, d = (x + 0.5 for x in (a, b, c, d))
    orr = a * d / (b * c)
    se = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    return (orr, math.exp(math.log(orr) - z * se), math.exp(math.log(orr) + z * se))


def holm(pvalues):
    """Holm step-down adjusted p-values (same order as the input)."""
    m = len(pvalues)
    order = sorted(range(m), key=lambda i: pvalues[i])
    adj = [0.0] * m
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * pvalues[i]))
        adj[i] = running
    return adj
