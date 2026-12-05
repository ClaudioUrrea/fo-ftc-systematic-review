# -*- coding: utf-8 -*-
"""Reason why criterion (iii) (equivalent tuning) scores 0 in each FO-integer pair (fair_i = 1) of layer P.
Classification read from the extraction note of each study (not redistributed), fixed before any count:
  COPIED      the integer counterpart reuses the gains of the FO design without its own tuning (documented unequal effort);
  DIFF_METHOD the text states different tuning methods or efforts for the two designs (documented unequal effort);
  UNDESCRIBED the tuning or the gains of the integer counterpart are not given (equivalence cannot be documented).
'key' is a fragment of the note that supports the class; it was checked against the note before the release."""
REASON = {
    'FO0026': ('UNDESCRIBED', 'gains of the comparator not given'),
    'FO0030': ('COPIED', 'same parameters reused, no retuning'),
    'FO0057': ('COPIED', 'gains selected by the approach of [41] and copied'),
    'FO0058': ('DIFF_METHOD', 'different tuning methods'),
    'FO0068': ('UNDESCRIBED', 'IOSMC gains, tuning and limits not given'),
    'FO0083': ('DIFF_METHOD', 'PFC parameters taken from [16] and c by trial and error'),
    'FO0105': ('COPIED', 'parameters copied'),
    'FO0113': ('UNDESCRIBED', 'LADRC tuning not described'),
    'FO0149': ('COPIED', 'other parameters copied'),
    'FO0155': ('COPIED', 'the same parameter values ((iii) = 0'),
    'FO0157': ('COPIED', 'same faults, limits and parameter values for all schemes'),
    'FO0163': ('COPIED', 'gains are those of the FO design without retuning'),
    'FO0169': ('COPIED', 'the gains of Table 1 for every order'),
    'FO0192': ('UNDESCRIBED', 'the tuning cost for the example and the common setup not stated'),
    'FO0202': ('UNDESCRIBED', 'comparator gains not given'),
    'FO0207': ('COPIED', 'gains copied from the FO design'),
    'FO0221': ('COPIED', 'gains copied, (iii) = 0'),
    'FO0222': ('COPIED', 'gains copied, (iii) = 0'),
    'FO0243': ('COPIED', 'the same listed gains for every order, without a tuning statement'),
    'FO0264': ('COPIED', 'gains not retuned for each order'),
    'FO0302': ('UNDESCRIBED', 'gains not given ((iii) = 0'),
    'FO0327': ('COPIED', 'the same listed gains for every order, without a tuning statement'),
    'FO0333': ('UNDESCRIBED', 'PI gains and tuning not given'),
    'FO0359': ('UNDESCRIBED', 'gains of the IO scheme and tuning not given'),
    'FO0382': ('UNDESCRIBED', 'FTSMC gains and common limits and disturbances not stated'),
    'FO0444': ('DIFF_METHOD', "the PI is 'conventionally tuned'"),
}
