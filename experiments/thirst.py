"""Does a thirsty fly drink through its wiring? MN9 (the feeding motor neuron) with water on its feet.

Water touches Shiu et al.'s 18 water taste neurons (brain.WATER_IDS); thirst sets their input rate by the game's rule
(lab.World.senses: 150 Hz x (0.3 + 1.4 x thirst), an added rule). Whether that reaches MN9 is the wiring. Seeds 1-3,
1 s each from rest, the game's brain. MN9 = the faster of its two cells.
Prediction: thirst 1 >= 20 Hz (FEED_HZ) in at least 2 of 3 seeds, thirst 0 < 5 Hz, thirst 1 + bitter < 20 Hz.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\thirst.py      (under a minute)
"""
import numpy as np
from fastbrain import FastBrain, _seed
from brain import WATER
from lab import World, SENSOR_TYPES, FEED_HZ

SEEDS, MS = (1, 2, 3), 1000
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's default brain
b.live_start(SENSOR_TYPES)

def rates(thirst, bitter=False):
    """What the game's world sends in: water (and poison) beside it, at this thirst."""
    w = World()
    w.thirst = thirst
    w.give('water')
    if bitter:
        w.give('bitter')
    return w.senses()

def mn9(thirst, bitter=False):
    out = []
    for s in SEEDS:
        _seed(s)
        b.rest()
        out.append(b.type_rate(b.live_step(rates(thirst, bitter), MS), 'MN9'))
    return np.array(out)

res = {}
for name, th, bit in [('thirst 0', 0.0, False), ('thirst 0.5', 0.5, False), ('thirst 1', 1.0, False),
                      ('thirst 1 + bitter', 1.0, True)]:
    res[name] = mn9(th, bit)
    print(f'{name:18s} water {rates(th, bit)[WATER]:5.0f} Hz -> MN9 per seed {res[name].round(1).tolist()}, '
          f'mean {res[name].mean():.1f} Hz')
checks = [('thirst 1 >= FEED_HZ in 2 of 3 seeds', (res['thirst 1'] >= FEED_HZ).sum() >= 2),
          ('thirst 0 < 5 Hz', res['thirst 0'].mean() < 5),
          ('thirst 1 + bitter < FEED_HZ', res['thirst 1 + bitter'].mean() < FEED_HZ),
          ('monotone in thirst', res['thirst 0'].mean() <= res['thirst 0.5'].mean() <= res['thirst 1'].mean())]
for label, ok in checks:
    print(('PASS  ' if ok else 'FAIL  ') + label)
print('PASS' if all(ok for _, ok in checks) else 'FAIL')
