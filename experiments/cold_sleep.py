"""Does cold quiet the clock neurons DN1a through the wiring? (results: Readme, "Cold mornings"; Alpert et al. 2020)

Heat receptors (TRN_VP2) excite DN1a through the heat PNs VP2_adPN and VP2+_adPN; cold receptors (TRN_VP3a/b) drive
the GABA cold PN VP3+_vPN, which inhibits DN1a. As in the game, DN1a get a steady bias current for 10 Hz (their
clock-driven tonic firing, which the model has no clock for; lab.DN1A_TONIC_HZ). Each condition runs 1 s from rest per
seed (the first 100 ms skipped), with fresh Poisson input, on the game's brain. Rooms use the game's rule
(lab.World.temp_levels): 25 C drives nothing, 15 C the cold receptors fully, 35 C the heat receptors fully; the cold
spot sits under the fly (cold receptors at half). Prints DN1a left / right, the PNs, and the morning wake vote each
rate would give (lab.World.dn1a_vote, + keeps it awake, - makes it sleepier), mean +- sd over seeds.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\cold_sleep.py 8      (about a minute)
"""
import sys
import numpy as np
from fastbrain import FastBrain, tonic_mv
from lab import World, TEMP_TYPES, DN1A_TONIC_HZ

N = int(sys.argv[1]) if len(sys.argv) > 1 else 8
MS, SKIP = 1000, 100
HEAT, COLD = TEMP_TYPES['heat'], TEMP_TYPES['cold']
b = FastBrain(seed=7, fix_smell=True, wiring='il3LN6')        # the game's default brain
b.set_bias(b.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))


def game(room_c, cold_spot=False):
    w = World()
    w.room_c, w.clock = room_c, 8.0
    if cold_spot:
        w.temps[w.fly] = 'cold'
    return w.senses()


CONDS = {'25 C (none)': game(25), '15 C room (cold)': game(15), '35 C room (heat)': game(35),
         'heat + cold, both full': {t: 150 for t in HEAT + COLD}, '35 C + cold spot': game(35, True)}
READ = ['DN1a@left', 'DN1a@right', 'VP2_adPN', 'VP2+_adPN', 'VP3+_vPN']


def idx(t):
    t, _, side = t.partition('@')
    ix = b.groups[t]
    return ix[b.side[ix] == side] if side else ix


def vote(hz):
    w = World()
    w.clock, w.dn1a = 8.0, hz
    return w.dn1a_vote()


res, cells = {}, {}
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
        rows.append([r[idx(t)].mean() for t in READ] + [r[i] for i in b.groups['DN1a']])
    res[name] = np.array(rows)
    m, sd = res[name].mean(0), res[name].std(0)
    print(f'{name:24s}' + '  '.join(f'{t} {a:5.1f}+-{e:4.1f}' for t, a, e in zip(READ, m, sd))
          + f'  vote {vote(m[:2].mean()):+.2f}', flush=True)
    cells[name] = m[len(READ):]

print('DN1a per cell (Hz):', {int(b.ids[i]): str(b.side[i]) for i in b.groups['DN1a']})
for name, c in cells.items():
    print(f'  {name:24s}', np.round(c, 1))
dn = {k: v[:, :2].mean() for k, v in res.items()}
print(f"15 C room: DN1a {dn['25 C (none)']:.1f} -> {dn['15 C room (cold)']:.1f} Hz; heat {dn['35 C room (heat)']:.1f}, "
      f"heat + cold {dn['heat + cold, both full']:.1f}, 35 C + cold spot {dn['35 C + cold spot']:.1f}")
assert 8 < dn['25 C (none)'] < 12, 'tonic at 25 C'
assert dn['15 C room (cold)'] < 0.2 * dn['25 C (none)'] and vote(dn['15 C room (cold)']) < -0.2, 'cold alone quiets DN1a'
assert dn['35 C room (heat)'] > 2 * dn['25 C (none)'] and vote(dn['35 C room (heat)']) > 0.2, 'warmth drives DN1a'
assert dn['heat + cold, both full'] < 0.7 * dn['35 C room (heat)'], ('falsified: cold cuts warm DN1a under 30%', dn)
print('cold_sleep OK')
