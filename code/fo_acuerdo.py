# -*- coding: utf-8 -*-
"""Agreement statistics and acceptance rules of protocol v1.0 (Section 15).

Percent agreement, Cohen's kappa and Gwet's AC1 per field, with percentile bootstrap 95 %
intervals (2000 replicates, seed 20261133). Multi-label fields are evaluated per label.
"""
import random

SEED_KAPPA_BOOT = 20261133
B = 2000


def _pairs(a, b):
    return [(x, y) for x, y in zip(a, b)]


def agreement(pairs):
    return sum(x == y for x, y in pairs) / len(pairs) if pairs else float('nan')


def kappa(pairs):
    n = len(pairs)
    if n == 0:
        return float('nan')
    cats = sorted(set(x for x, _ in pairs) | set(y for _, y in pairs))
    po = agreement(pairs)
    pe = sum((sum(x == c for x, _ in pairs) / n) * (sum(y == c for _, y in pairs) / n) for c in cats)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def ac1(pairs, categories=None):
    n = len(pairs)
    if n == 0:
        return float('nan')
    cats = sorted(set(categories or []) | set(x for x, _ in pairs) | set(y for _, y in pairs))
    q = len(cats)
    po = agreement(pairs)
    if q < 2:
        return 1.0
    pi = {c: (sum(x == c for x, _ in pairs) + sum(y == c for _, y in pairs)) / (2 * n) for c in cats}
    pe = sum(p * (1 - p) for p in pi.values()) / (q - 1)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def boot_ci(pairs, stat, b=B, seed=SEED_KAPPA_BOOT, **kw):
    rng = random.Random(seed)
    n = len(pairs)
    vals = []
    for _ in range(b):
        s = [pairs[rng.randrange(n)] for _ in range(n)]
        v = stat(s, **kw)
        if v == v:
            vals.append(v)
    vals.sort()
    if not vals:
        return (float('nan'), float('nan'))
    return (vals[int(0.025 * (len(vals) - 1))], vals[int(0.975 * (len(vals) - 1))])


def min_prevalence(pairs):
    """Prevalence of the least frequent category over both coders (0 if a category is absent)."""
    n = len(pairs)
    if n == 0:
        return float('nan')
    cats = sorted(set(x for x, _ in pairs) | set(y for _, y in pairs))
    if len(cats) < 2:
        return 0.0
    return min((sum(x == c for x, _ in pairs) + sum(y == c for _, y in pairs)) / (2 * n) for c in cats)


def field_report(a, b, categories=None):
    p = _pairs(a, b)
    return {'n': len(p), 'agreement': agreement(p), 'kappa': kappa(p), 'kappa_ci': boot_ci(p, kappa),
            'ac1': ac1(p, categories), 'ac1_ci': boot_ci(p, ac1, categories=categories), 'min_prevalence': min_prevalence(p)}


def magnitude_agreement(a, b, tol=1.0):
    """Agreement on the magnitude field: both NR, or both numeric and within tol percentage points."""
    def num(x):
        try:
            return float(x)
        except (TypeError, ValueError):
            return None
    hits = []
    for x, y in zip(a, b):
        fx, fy = num(x), num(y)
        hits.append((fx is None and fy is None) or (fx is not None and fy is not None and abs(fx - fy) <= tol))
    return sum(hits) / len(hits) if hits else float('nan')


def multilabel_report(a, b, sep=';'):
    """Per-label binary agreement for multi-label fields; prevalence over both coders."""
    sa = [set(x for x in s.split(sep) if x) for s in a]
    sb = [set(x for x in s.split(sep) if x) for s in b]
    labels = sorted(set().union(*sa, *sb)) if sa else []
    out = {}
    for lab in labels:
        x = [lab in s for s in sa]
        y = [lab in s for s in sb]
        prev = (sum(x) + sum(y)) / (2 * len(x))
        r = field_report(x, y)
        r['prevalence'] = prev
        out[lab] = r
    return out


def accept(report, min_agreement, min_kappa=None, low_prevalence=0.10):
    """Acceptance of one field: agreement >= threshold and, if given, kappa >= threshold.
    When the least frequent category has prevalence below low_prevalence, AC1 replaces kappa
    against the same threshold (Section 15.2); both statistics are reported."""
    ok = report['agreement'] >= min_agreement
    if min_kappa is not None:
        stat = report['ac1'] if report.get('min_prevalence', 1.0) < low_prevalence else report['kappa']
        ok = ok and stat >= min_kappa
    return ok


def accept_multilabel(rep, min_agreement, min_prevalence=0.10):
    return all(r['agreement'] >= min_agreement for r in rep.values() if r['prevalence'] >= min_prevalence)
