"""Salt both ways: weak salt (LB3b, 'sugar/low_salt') drives the feeding neuron MN9; strong salt (LB3b + LB1e, the only
glutamatergic taste class, our Ppk23-glut candidate) is refused, and LB1e alone dims sugar.

Jaeger et al. 2018 eLife 7:e37167: low salt excites sweet GRNs; high salt also excites bitter and Ppk23-glut GRNs, and
Ppk23-glut activation is aversive. Direct conditions drive the receptors at STIM_HZ (150) or 75; game conditions take
their input from lab.World.senses() after give() (salt and brine rates are the game's rule, scaled only by frustration
attention, not hunger). Seeds 1-3, 1 s from rest, the game's brain; MN9 = max cell.
Prediction (journal, 2026-12-14 item 12): low salt MN9 >= 20 Hz in 3/3; high salt MN9 < 5 Hz in 3/3; sugar + LB1e 150
below sugar alone by >= 30%. Falsified if low salt < 20 Hz in 2 of 3 seeds or high salt >= 10 Hz in any seed.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\salt.py      (about a minute)
"""
import numpy as np
from fastbrain import FastBrain, _seed, W_SYN
from brain import annotation
from lab import World, SENSOR_TYPES, BITTER, STIM_HZ

SEEDS, MS = (1, 2, 3), 1000
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's default brain
b.live_start(SENSOR_TYPES + ['LB3d'])

def game(*kinds):
    """The game's taste input with these items given to the fly (World's start state, hunger .7)."""
    w = World()
    for k in kinds:
        w.give(k)
    return {t: v for t, v in w.senses().items() if t != 'LPLC2'}

def run(rates):
    out = []
    for s in SEEDS:
        _seed(s)
        b.rest()
        r = b.live_step(rates, MS)
        out.append([b.type_rate(r, t) for t in ('MN9', 'LB1e', 'LB3b')])
    return np.array(out)

hz = lambda types, f=STIM_HZ: {t: f for t in types}
conds = {'low salt (LB3b 150)': hz(['LB3b']), 'high salt (LB3b+LB1e 150)': hz(['LB3b', 'LB1e']),
         'LB1e alone 150': hz(['LB1e']), 'high salt + bitter 75': {**hz(['LB3b', 'LB1e']), **hz(BITTER, 75)},
         'low salt + bitter 20': {**hz(['LB3b']), **hz(BITTER, 20)},
         'sugar (LB3c 150)': hz(['LB3c']), 'sugar + LB1e 75': {**hz(['LB3c']), **hz(['LB1e'], 75)},
         'sugar + LB1e 150': hz(['LB3c', 'LB1e']), 'LB3d 150 (old salt)': hz(['LB3d']),
         'game salt': game('salt'), 'game brine': game('brine'),
         'game sugar': game('sugar'), 'game sugar+brine': game('sugar', 'brine')}
mn9 = {}
for name, rates in conds.items():
    a = run(rates)
    mn9[name] = a[:, 0]
    inp = ' '.join(f'{t}={rates[t]:.0f}' for t in ('LB3b', 'LB1e', 'LB3c', 'LB1a', 'LB3d') if t in rates)
    print(f'{name:28s} in {inp:30s} MN9 {" ".join(f"{v:3.0f}" for v in a[:, 0])}   LB1e {a[:, 1].max():.0f}  '
          f'LB3b {a[:, 2].max():.0f}')
syn = lambda pre, post: sum(int(round(b.w0[b.ptr[i]:b.ptr[i + 1]][np.isin(b.post[b.ptr[i]:b.ptr[i + 1]], b.groups[post])].sum()
                                      / W_SYN)) for i in b.groups[pre])
nt = annotation(b.ids[b.groups['LB1e']], 'top_nt')
print(f'LB1e: FlyWire cell_sub_class {set(annotation(b.ids[b.groups["LB1e"]], "cell_sub_class"))}, predicted transmitter '
      f'{ {t: int(c) for t, c in zip(*np.unique(nt, return_counts=True))} } '
      f'model sign { {int(np.sign(b.w0[b.ptr[i]])) for i in b.groups["LB1e"] if b.ptr[i + 1] > b.ptr[i]} } (+1 excites)')
print(f'cells: LB3b {len(b.groups["LB3b"])}, LB1e {len(b.groups["LB1e"])}, LB3d {len(b.groups["LB3d"])}; synapses '
      f'LB3b->MN9 {syn("LB3b", "MN9")}, LB1e->MN9 {syn("LB1e", "MN9")}, LB3d->MN9 {syn("LB3d", "MN9")}')
low, high = mn9['low salt (LB3b 150)'], mn9['high salt (LB3b+LB1e 150)']
drop = 1 - mn9['sugar + LB1e 150'].mean() / mn9['sugar (LB3c 150)'].mean()
checks = [('low salt: MN9 >= 20 Hz in 3 of 3 seeds', (low >= 20).all()),
          ('high salt: MN9 < 5 Hz in 3 of 3 seeds', (high < 5).all()),
          (f'sugar + LB1e 150: MN9 {100 * drop:.0f}% below sugar alone (>= 30%)', drop >= 0.3)]
for label, ok in checks:
    print(('PASS  ' if ok else 'FAIL  ') + label)
gm = [('game salt: MN9 >= 20 Hz in 3 of 3', (mn9['game salt'] >= 20).all()),
      ('game brine: MN9 < 5 Hz in 3 of 3', (mn9['game brine'] < 5).all())]
for label, ok in gm:
    print(('game PASS  ' if ok else 'game FAIL  ') + label)
falsified = (low < 20).sum() >= 2 or (high >= 10).any()
print('FALSIFIED' if falsified else 'PASS' if all(ok for _, ok in checks) else 'FAIL (see which line)')
