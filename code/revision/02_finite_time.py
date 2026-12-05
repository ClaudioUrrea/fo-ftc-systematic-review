# -*- coding: utf-8 -*-
"""Reviewer 2, comment 7: type of every finite-, fixed- or prescribed-time claim for a variable with FO dynamics
(ft_claim = FT_FO, 55 studies), read from the claim quote (quote_st) and the extraction note. The reading classifies
the TYPE of claim, not the validity of each proof:
  A  reaching: finite-time reaching of a sliding variable that contains an FO operator, proved with integer-order
     reaching dynamics (integer derivative of a Lyapunov function of s); standard sliding-mode result.
  B  practical: convergence in finite (fixed, prescribed) time to a neighborhood, residual set, compact set or funnel
     of prescribed accuracy; consistent with the known limits of FO systems.
  C  exact: convergence to zero (or exact stability) in finite, fixed or prescribed time of a state or error governed by
     Caputo or Riemann-Liouville dynamics, or reaching dynamics written with an FO operator; such equilibria cannot be
     finite-time stable when the continuous solution exists globally (Shen and Lam 2014): requires verification.
  flag NOPROOF: the claim is stated without a finite-time proof for the FO variable.
A study with claims of several types takes the most demanding one (C > B > A)."""
import csv, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common_revision import C, OUT, write_numbers, write_summary
G = {
 'FO0068': ('A', '', 'reaching of the switching manifold proved with an integer derivative of s'),
 'FO0206': ('A', '', 'reaching of the sliding surface (contains I^(1-d)) with integer derivative of V'),
 'FO0245': ('A', '', 'reaching of the FO sliding plane with V = S^2/2 and integer derivative'),
 'FO0254': ('A', '', 'finite-time reaching of the FO surface with an integer Lyapunov function'),
 'FO0314': ('A', '', 'finite-time sliding-mode convergence of S with V = S^2/2, integer derivative'),
 'FO0453': ('A', '', 'sliding variable reaches zero in finite time, integer Lyapunov function'),
 'FO0067': ('B', '', 'trajectory converges into a neighborhood of the origin in finite time'),
 'FO0117': ('B', '', 'sliding variable enters its boundary layer (residual set) in finite time'),
 'FO0209': ('B', '', 'errors uniformly ultimately bounded in finite time'),
 'FO0252': ('B', '', 'stabilization error to an adjustable neighborhood of zero in finite time'),
 'FO0288': ('B', '', 'prescribed-time tracking with assignable (prespecifiable) accuracy'),
 'FO0318': ('B', '', 'finite-time reaching of a practical neighborhood of the FO manifold'),
 'FO0353': ('B', '', 'tracking error to an arbitrarily small domain of the origin in finite time'),
 'FO0394': ('B', '', 'prescribed-time funnel confines the tracking error'),
 'FO0397': ('B', '', 'containment error to a small residual neighborhood in fixed time'),
 'FO0404': ('B', '', 'prescribed-time output constraint |x1| <= 0.5 by Ts'),
 'FO0460': ('B', '', 'predefined-time convergence into a small region around the origin'),
 'FO0463': ('B', '', 'tracking error enters a neighborhood of the origin in finite time'),
 'FO0465': ('B', '', 'sliding variable enters a compact set in finite time'),
 'FO0024': ('C', '', 'error converges to zero in finite time on the FO nonsingular terminal surface'),
 'FO0026': ('C', '', 'error converges to the equilibrium in finite time under fractional error dynamics'),
 'FO0057': ('C', 'NOPROOF', 'finite-time stability of e = 0 for FO sliding dynamics; proof delegated to another paper'),
 'FO0069': ('C', '', 'finite-time stability of z1, z2 through the FO manifold terms'),
 'FO0070': ('C', '', 'tracking errors to zero in finite time with a fractional integral in the error dynamics'),
 'FO0093': ('C', '', 'reaching dynamics written with a Riemann-Liouville derivative; errors to zero in limited time'),
 'FO0098': ('C', '', 'states of the FO model to the equilibrium in finite time, D^alpha V <= -c'),
 'FO0110': ('C', '', 'finite-time reaching of the fractional surface with a fractional Lyapunov analysis'),
 'FO0125': ('C', '', 'finite-time convergence of the error on the fractional surface s = 0'),
 'FO0138': ('C', '', 'sliding-phase error dynamics of fractional order converge to zero in finite time'),
 'FO0149': ('C', '', 'finite-time convergence of the fractional manifold (Mittag-Leffler analysis)'),
 'FO0157': ('C', '', 'attitude errors finite-time convergent with D^(a-1) terms in their dynamics'),
 'FO0163': ('C', '', 'finite- and fixed-time zero set of the tracking error on the FO manifold'),
 'FO0169': ('C', '', 'fractional sub-surface converges to zero with a terminal time'),
 'FO0190': ('C', '', 'finite-time synchronization of a Caputo system with a settling-time bound'),
 'FO0216': ('C', '', 'reaching dynamics written with D^gamma; finite-time stable FO system'),
 'FO0227': ('C', 'NOPROOF', 'position error to zero in finite time after the fault, stated from the figures'),
 'FO0229': ('C', 'NOPROOF', 'finite-time convergence in the abstract; asymptotic proofs in the text'),
 'FO0232': ('C', 'NOPROOF', 'finite-time convergence of the FO resonator; proofs cover integer-order variables only'),
 'FO0238': ('C', '', 'reaching time bounded by the fractional integral of D^alpha V <= -k|s|'),
 'FO0243': ('C', '', 'tracking errors converge in finite time on FO surfaces'),
 'FO0247': ('C', '', 'tracking error to zero within a fractional finite-time bound'),
 'FO0270': ('C', '', 'reaching of the FO surface and finite-time convergence of the FO states'),
 'FO0278': ('C', '', 'transformed error stabilized in finite time on the FO surface'),
 'FO0280': ('C', '', 'super-twisting variables to zero at t_f with an FO integral in the reaching term'),
 'FO0289': ('C', '', 'tracking errors of the FO plant to zero within a given time'),
 'FO0291': ('C', '', 'finite-time stability with a settling-time bound for errors on FO surfaces'),
 'FO0296': ('C', '', 'tracking error converges to zero in finite time on the FO surface'),
 'FO0301': ('C', '', 'finite-time consensus of a Caputo multi-agent system with settling bounds'),
 'FO0305': ('C', '', 'master tracking error converges in finite time on the FO sliding motion'),
 'FO0311': ('C', '', 'outputs to references in finite time on FO error dynamics'),
 'FO0364': ('C', '', 'pitch error to zero within finite time on the FO surface'),
 'FO0380': ('C', '', 'fixed-time convergence of the tracking errors on the FO manifold'),
 'FO0422': ('C', '', 'reaching of s = 0 in finite time with a fractional (variable-order) Lie derivative'),
 'FO0433': ('C', '', 'fixed-time stability of the closed loop and error on the FO manifold'),
 'FO0464': ('C', '', 'finite-time tracking of the FO system with a fractional finite-time lemma'),
}
P = C.load_p(); fo = [s for s in C.included(P) if s['decision'] == 'INCLUDE']
ft = {s['id']: s for s in fo if s['ft_claim'] == 'FT_FO'}
assert set(ft) == set(G), (set(ft) ^ set(G))
out = os.path.join(OUT, 'table_S12_finite_time.csv')
with open(out, 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['study', 'first_author', 'year', 'group', 'flag', 'stability_tool', 'reading'])
    for i in sorted(G):
        s = ft[i]; w.writerow([i, s['first_author'], s['year'], G[i][0], G[i][1], s['stability_tool'], G[i][2]])
c = collections.Counter(g for g, _, _ in G.values())
nop = sum(1 for g, fl, _ in G.values() if fl == 'NOPROOF')
cml = collections.Counter('FO_LYAPUNOV_ML' in ft[i]['stability_tool'] for i, (g, _, _) in G.items() if g == 'C')
L = ['FT_FO claims: %d; A reaching %d, B practical %d, C exact %d (of which %d without a finite-time proof); C with an FO Lyapunov or Mittag-Leffler tool: %d; FT_IO (integer-order variables only): %d' % (
    len(G), c['A'], c['B'], c['C'], nop, cml[True], sum(1 for s in fo if s['ft_claim'] == 'FT_IO'))]
write_summary('summary_rv02_finite_time.txt', L)
write_numbers('numbers_rv02_finite_time.csv', '02_finite_time', (('FT_A', c['A']), ('FT_B', c['B']), ('FT_C', c['C']), ('FT_C_noproof', nop), ('FT_C_fo_tool', cml[True])))
print('\n'.join(L))
