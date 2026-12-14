"""Bitter recoil: does bitter taste (LB1a-d) drive its own descending neurons (DNp42, DNge067, DNpe007), which sugar,
salt and water leave silent?

Game conditions take their input from lab.World.senses() after give() (the taste rates, hunger-scaled, are the game's
rule; everything after them is wiring). Direct conditions drive the receptors at 150 Hz (STIM_HZ), one side or both.
Seeds 1-3, 1 s each from rest, the game's wiring without the DN1a bias sim.py adds (a rerun with it changed no verdict). DNp42, DNge067, DNpe007 per side (L/R), MN9 = max cell; MDN, DNp09,
DNa02 = max over seeds.
Prediction (journal, 2026-12-14 item 11): bitter at 150 Hz gives DNp42 >= 20 Hz in 3 of 3 seeds; sugar, salt or water
alone < 2 Hz; adding sugar does not reduce it. Falsified if any non-bitter taste drives it above 5 Hz.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\bitter_dn.py      (about a minute)
"""
import numpy as np
from fastbrain import FastBrain, _seed, W_SYN
from lab import World, SENSOR_TYPES, BITTER, WATER, STIM_HZ

SEEDS, MS, DNS = (1, 2, 3), 1000, ('DNp42', 'DNge067', 'DNpe007')
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's default brain
b.live_start(SENSOR_TYPES)

def game(*kinds, hunger=None):
    """The game's taste input with these items given to the fly (hunger None = the game's start, 0.7)."""
    w = World()
    if hunger is not None:
        w.hunger = hunger
    for k in kinds:
        w.give(k)
    return {t: v for t, v in w.senses().items() if t != 'LPLC2'}

def side(r, t, s):
    ix = b.groups[t]
    return r[ix[b.side[ix] == s]].max(initial=0)

def run(rates):
    """Per seed: L, R of each DN, then MN9, MDN, DNp09, DNa02 (max cell)."""
    out = []
    for s in SEEDS:
        _seed(s)
        b.rest()
        r = b.live_step(rates, MS)
        out.append([side(r, t, k) for t in DNS for k in ('left', 'right')]
                   + [b.type_rate(r, t) for t in ('MN9', 'MDN', 'DNp09', 'DNa02')])
    return np.array(out)

both = lambda types, hz=STIM_HZ: {t: hz for t in types}
conds = {'game bitter (hunger .7)': game('bitter'), 'game bitter (hunger 0)': game('bitter', hunger=0),
         'game bitter (hunger 1)': game('bitter', hunger=1), 'game sugar': game('sugar'), 'game salt': game('salt'),
         'game water': game('water'), 'game sugar+bitter': game('sugar', 'bitter'),
         'bitter 150': both(BITTER), 'sugar 150': both(['LB3c']), 'salt 150': both(['LB3b']),
         'water 150': both([WATER]), 'sugar+bitter 150': both(BITTER + ['LB3c']),
         'bitter L 150': both([t + '@left' for t in BITTER]), 'bitter R 150': both([t + '@right' for t in BITTER])}
res = {}
for name, rates in conds.items():
    res[name] = a = run(rates)
    hz = ' '.join(f'{k}={v:.0f}' for k, v in {'LB1': rates.get('LB1a', rates.get('LB1a@left', rates.get('LB1a@right', 0))),
                                             'LB3c': rates.get('LB3c', 0), 'LB3b': rates.get('LB3b', 0),
                                             'W': rates.get(WATER, 0)}.items())
    lr = lambda i: ' '.join(f'{l:.0f}/{r:.0f}' for l, r in a[:, i:i + 2])
    print(f'{name:24s} in {hz:28s} DNp42 L/R {lr(0):17s} DNge067 {lr(2):17s} DNpe007 {lr(4):17s} '
          f'MN9 {" ".join(f"{v:.0f}" for v in a[:, 6]):11s} max MDN {a[:, 7].max():.0f} DNp09 {a[:, 8].max():.0f} '
          f'DNa02 {a[:, 9].max():.0f}')
# why sugar dims DNp42 at game rates: synapse counts (signed) from the connectome
syn = lambda pre, post: sum(int(round(b.w0[b.ptr[i]:b.ptr[i + 1]][np.isin(b.post[b.ptr[i]:b.ptr[i + 1]], b.groups[post])].sum()
                                      / W_SYN)) for t in pre for i in b.groups[t])
print(f'synapses: bitter GRNs -> AVLP445 {syn(BITTER, "AVLP445")}, AVLP445 -> DNp42 {syn(["AVLP445"], "DNp42")}; '
      f'sugar (LB3c) -> CB0070 {syn(["LB3c"], "CB0070")}, CB0070 -> AVLP445 {syn(["CB0070"], "AVLP445")}; '
      f'LB3c -> DNp42 {syn(["LB3c"], "DNp42")}')
b.silence(['CB0070'])
a = run(conds['game sugar+bitter'])
b.silence(['CB0070'], on=False)
print(f'game sugar+bitter, CB0070 silenced: DNp42 L/R {" ".join(f"{l:.0f}/{r:.0f}" for l, r in a[:, 0:2])}')
p42 = lambda n: res[n][:, 0:2].max(1)                        # the faster DNp42 cell, per seed
others = [n for n in res if any(k in n for k in ('sugar', 'salt', 'water')) and 'bitter' not in n]
checks = [('bitter 150: DNp42 >= 20 Hz in 3 of 3 seeds', (p42('bitter 150') >= 20).all()),
          ('game bitter (hunger .7): DNp42 >= 20 Hz in 3 of 3 seeds', (p42('game bitter (hunger .7)') >= 20).all()),
          ('sugar, salt, water alone (game and 150): DNp42 < 2 Hz', all(p42(n).max() < 2 for n in others)),
          ('sugar+bitter 150: DNp42 not below bitter alone (mean)', p42('sugar+bitter 150').mean() >= p42('bitter 150').mean()),
          ('game sugar+bitter: DNp42 not below game bitter alone (mean)',
           p42('game sugar+bitter').mean() >= p42('game bitter (hunger .7)').mean()),
          ('bitter L / R: DNp42 on that side only', res['bitter L 150'][:, 0].mean() > res['bitter L 150'][:, 1].mean()
           and res['bitter R 150'][:, 1].mean() > res['bitter R 150'][:, 0].mean())]
for label, ok in checks:
    print(('PASS  ' if ok else 'FAIL  ') + label)
falsified = max(p42(n).max() for n in others) > 5
print('FALSIFIED: a non-bitter taste drives DNp42 above 5 Hz' if falsified else
      'PASS' if all(ok for _, ok in checks) else 'FAIL (see which line)')
