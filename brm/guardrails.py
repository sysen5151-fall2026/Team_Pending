"""F.4.6 release gate; Innoslate 795, HMS-2.1.7, R.1.

A publication candidate must satisfy G1-G5. The initial publication has no
prior dataset; subsequent releases compare the same cell IDs. Acknowledgement
can waive only class drift, never parameter/consistency/calibration checks.
"""
from collections import Counter
from math import isfinite


def check_release(parameters, results, previous=None, *, acknowledged=False):
    def within(x, lo, hi):
        return isinstance(x, (int, float)) and not isinstance(x, bool) and isfinite(x) and lo <= x <= hi
    p = parameters
    cells = results.get('cells', [])
    old = previous.get('cells', []) if previous is not None else []
    threats = p.get('threats', {})
    suitability = p.get('habitat_suitability', {})
    sensitivity = p.get('sensitivity', {})
    classes = p.get('risk_classes', [])
    expected = {'Very high': .8, 'High': .6, 'Moderate': .4, 'Low': .2, 'Very low': 0}
    try:
        g1 = (within(p.get('k'), .05, 1) and within(p.get('z'), 1, 5)
              and set(threats) == {'road', 'urban', 'agriculture'}
              and all(within(v.get('weight'), 0, 1) and within(v.get('max_distance_km'), .5, 15)
                      and v.get('decay') in ('linear', 'exponential') for v in threats.values())
              and sum(v['weight'] for v in threats.values()) > 0
              and bool(suitability) and set(suitability) == set(sensitivity)
              and all(within(v, 0, 1) for v in suitability.values())
              and all(set(v) == set(threats) and all(within(x, 0, 1) for x in v.values()) for v in sensitivity.values())
              and len(classes) == 5 and {v['name']: v['min'] for v in classes} == expected)
    except (TypeError, KeyError, AttributeError, ValueError):
        g1 = False
    def label(r):
        return next(n for n, m in expected.items() if r >= m)
    def consistent(c):
        q, d, r, h = (c.get(k) for k in ('habitat_quality', 'degradation', 'risk_score', 'habitat_suitability'))
        return (all(within(x, 0, 1) for x in (q, d, r, h))
                and abs(r - (1-q)) <= 1.000001e-6 and q <= h + 1e-6
                and c.get('risk_class') == label(r)
                and c.get('land_cover') in suitability
                and within(suitability[c['land_cover']], 0, 1)
                and abs(h-suitability[c['land_cover']]) <= 1e-6)
    try:
        ids = [c['cell_id'] for c in cells]
        g2 = bool(cells) and all(isinstance(x,str) and x for x in ids) and len(set(ids)) == len(ids) and all(consistent(c) for c in cells)
        maximum = max((c['degradation'] for c in cells), default=0)
        g3 = within(maximum, 0, 1) and maximum > 0 and within(p.get('k'), .25*maximum, maximum)
        g4 = bool(cells) and max(Counter(c.get('risk_class') for c in cells).values())/len(cells) <= .8
        old_map = {c['cell_id']: c['risk_class'] for c in old}
        same = previous is None or (len(old_map)==len(old)==len(ids) and set(old_map)==set(ids))
        drift = None if previous is None or not same or not ids else sum(old_map[c['cell_id']] != c['risk_class'] for c in cells)/len(cells)
        g5 = bool(same and (previous is None or (drift is not None and (drift < .25 or acknowledged is True))))
    except (TypeError, KeyError, AttributeError, ValueError):
        g2=g3=g4=g5=False; drift=None
    checks = dict(G1=bool(g1), G2=bool(g2), G3=bool(g3), G4=bool(g4), G5=bool(g5))
    return {'status':'PASS' if all(checks.values()) else 'BLOCK', 'checks':checks,
            'drift_fraction':drift, 'drift_acknowledged':acknowledged is True}
