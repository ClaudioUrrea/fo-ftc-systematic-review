# -*- coding: utf-8 -*-
"""Sampling, design weights and validation samples.

Implements Sections 7.3, 8 and 15 of protocol v1.0 of the fractional-order FTC systematic review.
All seeds are fixed here and in the protocol. Paths are relative to the working folder.
"""
import hashlib, json, os, random

SEED_D = 20261126          # stratified sample (d)
SEED_BOOT = 20261127       # stratified bootstrap of weighted proportions
SEED_REEXT_M = 20261128    # blind automatic re-extraction, layer M
SEED_REEXT_P = 20261129    # blind automatic re-extraction, layer P
SEED_AUTHOR = 20261130     # author verification sample (drawn when extraction closes)
SEED_C_SUB = 20261131      # contingency: subsample of census (c)
SEED_B_SUB = 20261132      # contingency: subsample of census (b) when |a U b| > 200
SEED_KAPPA_BOOT = 20261133 # bootstrap intervals of agreement statistics
SEED_AUTHOR_2 = 20261134   # second author verification sample (only if a field fails)
SEED_RETEST_M = SEED_REEXT_M + 10  # new re-extraction sample after a clarified definition, layer M
SEED_RETEST_P = SEED_REEXT_P + 10  # idem, layer P
STRATA_ORDER = ['SYS-ROB', 'SYS-AIR', 'SYS-SPC', 'SYS-VEH', 'SYS-DRV', 'SYS-ENE', 'SYS-GEN', 'SYS-OTH']
AUTHOR_INCLUDED = {'a': 7, 'b': 4, 'c': 4, 'd': 5}
AUTHOR_EXCLUDED = 10
SECOND_INCLUDED, SECOND_EXCLUDED = 7, 3
REEXT_M_SHARE, REEXT_M_MIN = 0.20, 60
REEXT_P_N = 40
CAP_P = 200
MAX_P = 240
MIN_D = 40


def n_d(abc_size):
    """Size of sample (d): max(40, 200 - |a U b U c|), with |a U b U c| capped at 200."""
    return max(MIN_D, CAP_P - min(abc_size, CAP_P))


def allocate(sizes, n, minimum=2):
    """Proportional allocation with a minimum per stratum and largest-remainder rounding.

    sizes: {stratum: N_h}. Strata with N_h < minimum receive all their units. If the minimums
    alone exceed n, the minimums prevail (documented behavior). Ties broken by STRATA_ORDER.
    """
    order = [h for h in STRATA_ORDER if h in sizes] + sorted(h for h in sizes if h not in STRATA_ORDER)
    total = sum(sizes.values())
    n = min(n, total)
    base = {h: min(sizes[h], minimum) for h in order}
    if sum(base.values()) >= n:
        return {h: base[h] for h in order if base[h] > 0}
    target = {h: n * sizes[h] / total for h in order}
    alloc = {h: min(sizes[h], max(base[h], int(target[h]))) for h in order}
    while sum(alloc.values()) < n:
        cand = [h for h in order if alloc[h] < sizes[h]]
        cand.sort(key=lambda h: (-(target[h] - alloc[h]), order.index(h)))
        alloc[cand[0]] += 1
    while sum(alloc.values()) > n:
        cand = [h for h in order if alloc[h] > base[h]]
        cand.sort(key=lambda h: ((target[h] - alloc[h]), -order.index(h)))
        alloc[cand[0]] -= 1
    return {h: alloc[h] for h in order if alloc[h] > 0}


def draw_d(frame, n, seed=SEED_D):
    """frame: list of dicts with 'id' and 'system'. Returns (selected ids, full ordered draw per stratum, allocation)."""
    strata = {}
    for r in sorted(frame, key=lambda r: r['id']):
        strata.setdefault(r['system'], []).append(r['id'])
    alloc = allocate({h: len(v) for h, v in strata.items()}, n)
    rng = random.Random(seed)
    order_used = [h for h in STRATA_ORDER if h in strata] + sorted(h for h in strata if h not in STRATA_ORDER)
    full, selected = {}, []
    for h in order_used:
        perm = rng.sample(strata[h], len(strata[h]))
        full[h] = perm
        selected += perm[:alloc.get(h, 0)]
    return selected, full, alloc


def weights(frame_sizes, retrieved):
    """Design weights N_h / n_h over retrieved units (non-retrieved units are not replaced).

    frame_sizes: {stratum: N_h}; retrieved: {stratum: [ids retrieved]}. Census units weigh 1 (not passed here).
    """
    w = {}
    for h, ids in retrieved.items():
        for i in ids:
            w[i] = frame_sizes[h] / len(ids)
    return w


def simple_sample(ids, k, seed):
    pool = sorted(set(ids))
    return sorted(random.Random(seed).sample(pool, min(k, len(pool))))


def subsample_c(c_only_ids, k, seed=SEED_C_SUB):
    """Contingency of Section 8: subsample records of census (c) that are not in (a) or (b)."""
    return simple_sample(c_only_ids, k, seed)


def subsample_b(b_only_ids, k, seed=SEED_B_SUB):
    """Contingency of Section 8: subsample records of census (b) that are not in (a) when |a U b| > 200."""
    return simple_sample(b_only_ids, k, seed)


def retest_sample(ids, k, first, seed):
    """New re-extraction sample of the same size after a clarified definition (seed + 10),
    drawn among records not in the first sample."""
    return simple_sample([i for i in set(ids) if i not in set(first)], k, seed)


def reextraction_m(screened_ids, seed=SEED_REEXT_M):
    """Layer-M records for the blind automatic re-extraction: 20 % of all deduplicated records
    (automatic exclusions included), minimum 60."""
    k = max(REEXT_M_MIN, int(round(REEXT_M_SHARE * len(set(screened_ids)))))
    return simple_sample(screened_ids, k, seed)


def reextraction_p(p_ids, seed=SEED_REEXT_P):
    """Layer-P records for the blind automatic re-extraction: 40 records assessed at full text
    (included and excluded; all if fewer)."""
    return simple_sample(p_ids, REEXT_P_N, seed)


def _stratified_included(sets, own, sizes, rng, exclude=()):
    seen, pools = set(own) | set(exclude), {}
    for k in ('a', 'b', 'c', 'd'):
        pools[k] = sorted(i for i in sets.get(k, []) if i not in seen)
        seen |= set(pools[k])
    out, short = {}, 0
    for k in ('a', 'b', 'c'):
        take = min(sizes.get(k, 0), len(pools[k]))
        out[k] = sorted(rng.sample(pools[k], take))
        short += sizes.get(k, 0) - take
    take = min(sizes.get('d', 0) + short, len(pools['d']))
    out['d'] = sorted(rng.sample(pools['d'], take))
    return out


def author_sample(included_sets, excluded_ft, excluded_m, own, seed=SEED_AUTHOR):
    """Author verification sample, drawn when extraction closes.

    included_sets: {'a','b','c','d': ids of included layer-P studies by census membership}.
    20 included (7 a, 4 b, 4 c, 5 d; first set a study belongs to; shortfalls to d) and
    10 excluded at full text (completed with layer-M exclusions if fewer). OWN excluded.
    """
    rng = random.Random(seed)
    inc = _stratified_included(included_sets, own, AUTHOR_INCLUDED, rng)
    ft = sorted(i for i in set(excluded_ft) if i not in set(own))
    exc = sorted(rng.sample(ft, min(AUTHOR_EXCLUDED, len(ft))))
    if len(exc) < AUTHOR_EXCLUDED:
        m = sorted(i for i in set(excluded_m) if i not in set(own) and i not in exc)
        exc += sorted(rng.sample(m, min(AUTHOR_EXCLUDED - len(exc), len(m))))
    return {'included': inc, 'excluded': sorted(exc)}


def second_author_sample(included_ids, excluded_ids, already, own, seed=SEED_AUTHOR_2):
    """Second sample of 10 (7 included, 3 excluded) from records not yet verified; only if a field fails."""
    rng = random.Random(seed)
    inc = sorted(i for i in set(included_ids) if i not in set(already) | set(own))
    exc = sorted(i for i in set(excluded_ids) if i not in set(already) | set(own))
    return {'included': sorted(rng.sample(inc, min(SECOND_INCLUDED, len(inc)))),
            'excluded': sorted(rng.sample(exc, min(SECOND_EXCLUDED, len(exc))))}


def register_sample(name, ids, path='MUESTRAS_FO.json'):
    """Record a drawn sample with the SHA-256 of its sorted identifier list. A sample is drawn once."""
    ids = sorted(ids)
    digest = hashlib.sha256('\n'.join(ids).encode('utf-8')).hexdigest()
    reg = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    if name in reg:
        raise ValueError('sample already drawn: ' + name)
    reg[name] = {'ids': ids, 'sha256': digest}
    json.dump(reg, open(path, 'w', encoding='utf-8'), indent=1)
    return digest
