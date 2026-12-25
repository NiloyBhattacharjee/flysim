"""Humidity: do moist (HRN_VP5) and dry (HRN_VP4) air reach DNb05 and DNp44 through the wiring?

Game conditions take their input from lab.World.senses() with patches placed around the fly (facing east, so the cell
north of it is on its left): the receptor rates are the game's rule, everything after them is wiring. Two direct
conditions drive the receptors at the journal pilot's dose (VP5 250 Hz, VP4 150 Hz) to test the wiring itself.
Seeds 1-3, 1 s each from rest, the game's wiring without the DN1a bias sim.py adds (a rerun with it changed no verdict). DNb05 and DNp44 per side; DNa02, MN9, ISN, BiT = max over seeds.
It also prints the one panel the README's "DNb05 is not a humidity cell" line rests on: cold, heat, moist and dry
at the same 150 Hz on both antennae, 8 seeds, busiest DNb05 cell. That panel is an observation, not a registered
prediction; the predictions below are.
Prediction (journal, 2026-12-14 item 9): moist on one antenna gives that side's DNb05 >= 60 Hz and the other < 20;
moist gives DNp44 >= 10 Hz in 2 of 3 seeds; adding dry brings DNp44 under 3 Hz and under half of moist alone.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\humidity.py      (about two minutes)
"""
import numpy as np
from fastbrain import FastBrain, _seed
from lab import World, SENSOR_TYPES, TEMP_TYPES

SEEDS, MS = (1, 2, 3), 1000
MOIST, DRY = TEMP_TYPES['moist'][0], TEMP_TYPES['dry'][0]
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's default brain
b.live_start(list(dict.fromkeys(SENSOR_TYPES + [t for ts in TEMP_TYPES.values() for t in ts])))

def world(*patches):
    """The game's input with patches (kind, dx, dy) placed relative to the fly; dy -1 is its left."""
    w = World()
    w.heading = 0
    fx, fy = w.fly
    for kind, dx, dy in patches:
        w.place(fx + dx, fy + dy, kind)
    return w.senses()

def side(r, t, s):
    ix = b.groups[t]
    return r[ix[b.side[ix] == s]].max(initial=0)

def run(rates, seeds=SEEDS):
    """Per seed: DNb05 L, DNb05 R, DNp44 L, DNp44 R, and max of DNa02, MN9, ISN, BiT."""
    out = []
    for s in seeds:
        _seed(s)
        b.rest()
        r = b.live_step(rates, MS)
        out.append([side(r, t, k) for t in ('DNb05', 'DNp44') for k in ('left', 'right')]
                   + [b.type_rate(r, t) for t in ('DNa02', 'MN9', 'ISN', 'BiT')])
    return np.array(out)

conds = {'moist on patch': world(('moist', 0, 0)), 'moist beside L': world(('moist', 0, -1)),
         'moist beside R': world(('moist', 0, 1)), 'dry on patch': world(('dry', 0, 0)),
         'dry beside L': world(('dry', 0, -1)), 'moist L + dry on': world(('moist', 0, -1), ('dry', 0, 0)),
         'heat beside L': world(('heat', 0, -1)),
         'VP5 250 (direct)': {MOIST: 250}, 'VP5 250 + VP4 150': {MOIST: 250, DRY: 150}}
res = {}
for name, rates in conds.items():
    res[name] = a = run(rates)
    hz = '/'.join(f'{rates.get(t + "@left", rates.get(t, 0)):.0f}-{rates.get(t + "@right", rates.get(t, 0)):.0f}'
                  for t in (MOIST, DRY, 'TRN_VP2'))
    lr = lambda i: ' '.join(f'{l:.0f}/{r:.0f}' for l, r in a[:, i:i + 2])
    print(f'{name:18s} in L-R VP5/VP4/VP2 {hz:17s} DNb05 L/R {lr(0):20s} DNp44 L/R {lr(2):14s} '
          f'max DNa02 {a[:, 4].max():.0f} MN9 {a[:, 5].max():.0f} ISN {a[:, 6].max():.0f} BiT {a[:, 7].max():.0f}')

# DNb05 IS NOT A HUMIDITY CELL. The same cell reads out heat, cold and damp, so the game chart's "heat/humidity"
# row is a three-way confound, and the README says so - from these lines. Same dose on both antennae, busiest cell
# either side, 8 seeds because the gaps between the rows are only a few Hz wide.
TEMP_SEEDS = range(1, 9)
panel = {'cold (TRN_VP3a + VP3b)': {t: 150 for t in TEMP_TYPES['cold']},
         'heat (TRN_VP2)': {TEMP_TYPES['heat'][0]: 150},
         'moist (HRN_VP5)': {MOIST: 150}, 'dry (HRN_VP4)': {DRY: 150},
         'cold, VP3a alone (7 cells = VP2\'s count)': {'TRN_VP3a': 150}}
print(f'\nDNb05, busiest cell, driven at 150 Hz on BOTH antennae, {len(TEMP_SEEDS)} seeds, 1 s from rest:')
dnb05 = {}
for name, rates in panel.items():
    dnb05[name] = v = run(rates, TEMP_SEEDS)[:, 0:2].max(1)
    print(f'  {name:40s} DNb05 {v.mean():5.1f} +-{v.std(ddof=1):3.1f} Hz')
hz = {n: v.mean() for n, v in dnb05.items()}
# the ordering the README quotes; not one of the registered predictions below, just the figure refusing to rot
assert hz['cold (TRN_VP3a + VP3b)'] > hz['heat (TRN_VP2)'] > hz['moist (HRN_VP5)'] > hz['dry (HRN_VP4)'], hz
assert hz["cold, VP3a alone (7 cells = VP2's count)"] > hz['heat (TRN_VP2)'], ('not a cell-count artefact', hz)

L, R = res['moist beside L'], res['moist beside R']
p44 = lambda n: res[n][:, 2:4].max(1)                        # the faster DNp44 cell, per seed
checks = [('game, moist beside L: DNb05 L >= 60, R < 20 (mean)', L[:, 0].mean() >= 60 and L[:, 1].mean() < 20),
          ('game, moist beside R: DNb05 R >= 60, L < 20 (mean)', R[:, 1].mean() >= 60 and R[:, 0].mean() < 20),
          ('game, moist beside L: DNp44 >= 10 Hz in 2 of 3 seeds', (p44('moist beside L') >= 10).sum() >= 2),
          ('wiring, VP5 250: DNp44 >= 10 Hz in 2 of 3 seeds', (p44('VP5 250 (direct)') >= 10).sum() >= 2),
          ('wiring, + VP4 150: DNp44 < 3 Hz and < half of VP5 alone',
           p44('VP5 250 + VP4 150').mean() < min(3, 0.5 * p44('VP5 250 (direct)').mean()))]
# The DNp44 line is item 9's registered prediction and it FAILED on 2026-12-14: at the game's own rates DNp44
# reads 0-5 Hz, and the journal and README both carry that as a documented negative. It is marked `False` here so
# the script fails LOUDLY if any check that is supposed to pass ever stops passing, without the known negative
# hiding behind an exit code of 0.
EXPECTED_FAIL = {'game, moist beside L: DNp44 >= 10 Hz in 2 of 3 seeds'}
for label, ok in checks:
    note = '  (expected FAIL: item 9 registered negative: DNp44 never reaches the game rates)' \
        if label in EXPECTED_FAIL else ''
    print(('PASS  ' if ok else 'FAIL  ') + label + note)
bad = [label for label, ok in checks if not ok and label not in EXPECTED_FAIL]
assert not bad, ('a check that used to pass no longer does', bad)
print('PASS (the DNp44 line excepted, which is a documented negative)'
      if all(ok for label, ok in checks if label not in EXPECTED_FAIL) else 'FAIL (see which line)')
