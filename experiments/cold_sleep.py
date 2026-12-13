"""Does cold silence the clock neurons DN1a through the wiring? (results: Readme, "Sleep"; Alpert et al. 2020 Curr Biol)

Heat receptors (TRN_VP2) excite DN1a through the heat PNs VP2_adPN and VP2+_adPN; cold receptors (TRN_VP3a/b) drive
the GABA cold PN VP3+_vPN, which inhibits DN1a. Each condition runs 1 s from rest per seed (the first 100 ms skipped),
with fresh Poisson input, on the game's brain. 'warm room' is the game's 35 C room (heat receptors at full drive on
both antennae); 'warm room + cold spot' adds a cold spot under the fly (cold receptors at half drive).
Prints DN1a left / right and the PNs, mean +- sd over seeds, and checks the prediction from the journal:
with warmth, cold cuts DN1a by more than 80% (falsified below 30%).

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\cold_sleep.py 8      (about a minute)
"""
import sys
import numpy as np
from fastbrain import FastBrain
from lab import World, TEMP_TYPES

N = int(sys.argv[1]) if len(sys.argv) > 1 else 8
MS, SKIP = 1000, 100
HEAT, COLD = TEMP_TYPES['heat'], TEMP_TYPES['cold']
b = FastBrain(seed=7, fix_smell=True, wiring='il3LN6')        # the game's default brain
b.live_start(HEAT + COLD)


def game(room_c, cold_spot=False):
    w = World()
    w.room_c = room_c
    if cold_spot:
        w.temps[w.fly] = 'cold'
    return w.senses()


CONDS = {'none': {}, 'heat': {t: 150 for t in HEAT}, 'heat+cold': {t: 150 for t in HEAT + COLD},
         'cold': {t: 150 for t in COLD}, 'warm room (35 C)': game(35), 'warm room + cold spot': game(35, True),
         'cold room (15 C)': game(15)}
READ = ['DN1a@left', 'DN1a@right', 'VP2_adPN', 'VP2+_adPN', 'VP3+_vPN']


def idx(t):
    t, _, side = t.partition('@')
    ix = b.groups[t]
    return ix[b.side[ix] == side] if side else ix


res = {}
for name, drive in CONDS.items():
    rows = []
    for s in range(N):
        b.live_start(HEAT + COLD)
        acc = 0
        for k in range(MS // 50):
            r = b.live_step(drive, 50)
            if k * 50 >= SKIP:
                acc = acc + r
        r = acc / ((MS - SKIP) // 50)
        rows.append([r[idx(t)].mean() for t in READ])
    res[name] = np.array(rows)
    m, sd = res[name].mean(0), res[name].std(0)
    print(f'{name:24s}' + '  '.join(f'{t} {a:5.1f}+-{e:4.1f}' for t, a, e in zip(READ, m, sd)), flush=True)

dn = {k: v[:, :2].mean() for k, v in res.items()}
for warm, both in [('heat', 'heat+cold'), ('warm room (35 C)', 'warm room + cold spot')]:
    print(f'{both}: DN1a {dn[warm]:.1f} -> {dn[both]:.1f} Hz, a {100 * (1 - dn[both] / dn[warm]):.0f}% drop')
assert dn['none'] == 0 and dn['cold'] == 0, 'DN1a is silent at rest and in cold alone'
assert dn['heat'] > 10 and dn['heat+cold'] < 0.3 * dn['heat'], ('cold silences warm DN1a', dn)
assert dn['warm room + cold spot'] < 0.7 * dn['warm room (35 C)'], ('falsified: cold cuts DN1a under 30%', dn)
print('cold_sleep OK')
