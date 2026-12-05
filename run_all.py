# -*- coding: utf-8 -*-
"""Regenerates every result of the article from data/: first the steps of release 1.0.0 (code/00_regenerate_all.py,
which writes results/ and figures/), then the steps added at peer review (code/revision/, which write
results_revision/ and figures_revision/). Prints the SHA-256 of every output file.
Usage (from the repository root): python run_all.py"""
import hashlib, os, subprocess, sys

sys.dont_write_bytecode = True
PKG = os.path.dirname(os.path.abspath(__file__))
REV = os.path.join(PKG, 'code', 'revision')
STEPS = [os.path.join(PKG, 'code', '00_regenerate_all.py')] + [os.path.join(REV, s) for s in (
    '01_sensitivity_revision.py', '02_finite_time.py', '03_metrics_s21.py', '04_blind_human_coding.py', '05_figures_revision.py')]
env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
for s in STEPS:
    r = subprocess.run([sys.executable, s], cwd=os.path.dirname(s), env=env, capture_output=True, text=True)
    if r.returncode:
        sys.exit('%s failed (stderr below)\n%s' % (os.path.relpath(s, PKG), r.stderr[-3000:]))
    print('%s: done' % os.path.relpath(s, PKG).replace(os.sep, '/'))
for d in ('results', 'figures', 'results_revision', 'figures_revision'):
    for f in sorted(os.listdir(os.path.join(PKG, d))):
        print(hashlib.sha256(open(os.path.join(PKG, d, f), 'rb').read()).hexdigest(), d + '/' + f)
