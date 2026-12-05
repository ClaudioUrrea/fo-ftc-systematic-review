# -*- coding: utf-8 -*-
"""Shared paths of the steps added at peer review (release 1.1.0). The steps read data/ through code/common.py, as
the published steps do, and write only to results_revision/ and figures_revision/."""
import csv, os, sys

REV = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.dirname(REV)
PKG = os.path.dirname(CODE)
sys.path.insert(0, CODE)
import common as C  # noqa: E402

DATA = C.DATA
OUT = os.path.join(PKG, 'results_revision')
FIG = os.path.join(PKG, 'figures_revision')
os.makedirs(OUT, exist_ok=True)
os.makedirs(FIG, exist_ok=True)


def write_numbers(name, step, reg):
    """Every number computed by a step, as key and value (same layout as results/numbers_*.csv)."""
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['key', 'value', 'source'])
        w.writerows((k, v, step) for k, v in reg)


def write_summary(name, lines):
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
