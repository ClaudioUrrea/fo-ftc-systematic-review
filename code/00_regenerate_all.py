# -*- coding: utf-8 -*-
"""Regenerates the result tables (results/) and figures (figures/) from data/, running steps 1-7 in order, and
checks that Part B of data/BENCHMARK_SCENARIOS.csv equals the regenerated benchmark scenarios.
Usage (from the repository root): python code/00_regenerate_all.py"""
import csv, hashlib, os, subprocess, sys

sys.dont_write_bytecode = True
CODE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(CODE)
STEPS = ['01_confirmatory_tests.py', '02_rq1_comparisons.py', '03_rq2_rq5_mapping.py', '04_sensitivity.py',
         '05_tables_figures.py', '06_evidence_gap_map.py', '07_update_s13.py']
for d in ('results', 'figures'):
    os.makedirs(os.path.join(PKG, d), exist_ok=True)
env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
for s in STEPS:
    r = subprocess.run([sys.executable, os.path.join(CODE, s)], cwd=CODE, env=env, capture_output=True, text=True)
    if r.returncode:
        sys.exit('%s failed (stderr below)\n%s' % (s, r.stderr[-3000:]))
    print('%s: done' % s)

read = lambda p: list(csv.DictReader(open(p, encoding='utf-8')))
cols = ['system', 'fault_class', 'magnitude_median_IQR_n', 'onset_fraction_median_n (limited reliability)', 'profile',
        'minimum_metrics', 'studies_used', 'status']
partB = [[r[c] for c in cols] for r in read(os.path.join(PKG, 'data', 'BENCHMARK_SCENARIOS.csv')) if r['part'] == 'B']
regen = [[r[c] for c in cols] for r in read(os.path.join(PKG, 'results', 'table_10B_benchmark_scenarios.csv'))]
if partB != regen:
    sys.exit('data/BENCHMARK_SCENARIOS.csv (Part B) differs from results/table_10B_benchmark_scenarios.csv')
print('Part B of data/BENCHMARK_SCENARIOS.csv equals the regenerated benchmark scenarios')
for d in ('results', 'figures'):
    for f in sorted(os.listdir(os.path.join(PKG, d))):
        print(hashlib.sha256(open(os.path.join(PKG, d, f), 'rb').read()).hexdigest(), d + '/' + f)
