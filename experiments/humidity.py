"""Humidity: do moist (HRN_VP5) and dry (HRN_VP4) air reach DNb05 and DNp44 through the wiring?

Inputs are the game's rule (lab.TEMP_TYPES / TEMP_HZ: moist 250 Hz, dry 150 Hz at the source); everything after the
receptors is wiring. Seeds 1-3, 1 s each from rest, the game's brain. Hz = the faster cell of a type, or per side.
Prediction (journal, 2026-12-14 item 9): moist on one antenna gives that side's DNb05 >= 60 Hz and the other < 20 Hz,
on both sides; moist on both gives DNp44 >= 10 Hz in at least 2 of 3 seeds; adding dry brings DNp44 under 3 Hz.
Falsified if moist + dry DNp44 is at least half of moist alone, or DNb05 is not ipsilateral on both sides.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\humidity.py      (about a minute)
"""
import numpy as np
from fastbrain import FastBrain, _seed
from lab import TEMP_TYPES, TEMP_HZ, STIM_HZ

SEEDS, MS = (1, 2, 3), 1000
MOIST, DRY = TEMP_TYPES['moist'][0], TEMP_TYPES['dry'][0]
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's default brain
b.live_start([MOIST, DRY])

def side(r, t, s):
    ix = b.groups[t]
    return r[ix[b.side[ix] == s]].max(initial=0)

def run(rates):
    """Per seed: DNb05 left, DNb05 right, DNp44 (faster cell)."""
    out = []
    for s in SEEDS:
        _seed(s)
        b.rest()
        r = b.live_step(rates, MS)
        out.append([side(r, 'DNb05', 'left'), side(r, 'DNb05', 'right'), b.type_rate(r, 'DNp44')])
    return np.array(out)

m, d = TEMP_HZ['moist'], TEMP_HZ.get('dry', STIM_HZ)
conds = {'moist left': {MOIST + '@left': m}, 'moist right': {MOIST + '@right': m}, 'moist both': {MOIST: m},
         'dry both': {DRY: d}, 'moist + dry': {MOIST: m, DRY: d}}
res = {}
for name, rates in conds.items():
    res[name] = run(rates)
    a = res[name].round(1)
    print(f'{name:12s} DNb05 L {a[:, 0].tolist()}  R {a[:, 1].tolist()}  DNp44 {a[:, 2].tolist()}')
L, R = res['moist left'], res['moist right']
moist, both = res['moist both'][:, 2], res['moist + dry'][:, 2]
checks = [('moist left: DNb05 L >= 60, R < 20 (mean)', L[:, 0].mean() >= 60 and L[:, 1].mean() < 20),
          ('moist right: DNb05 R >= 60, L < 20 (mean)', R[:, 1].mean() >= 60 and R[:, 0].mean() < 20),
          ('moist both: DNp44 >= 10 Hz in 2 of 3 seeds', (moist >= 10).sum() >= 2),
          ('moist + dry: DNp44 < 3 Hz (mean)', both.mean() < 3),
          ('not falsified: moist + dry DNp44 < half of moist alone', both.mean() < 0.5 * moist.mean())]
for label, ok in checks:
    print(('PASS  ' if ok else 'FAIL  ') + label)
print('PASS' if all(ok for _, ok in checks) else 'FAIL')
