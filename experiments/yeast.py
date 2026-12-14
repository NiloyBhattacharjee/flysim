"""Yeast: taste-peg GRNs keep feeding going once sugar cells start it; pegs alone cannot start it.

Steck et al. 2018 eLife 7:e31625: taste-peg GRNs respond to yeast and are needed to sustain yeast feeding bursts
(sensillar GRNs initiate them); amino-acid deprivation raises the gain of yeast GRNs. Pegs = claw_tpGRN + dorsal_tpGRN.
Direct conditions drive the receptors at fixed rates; game conditions take their input from lab.World.senses() after
give('yeast') at protein_hunger 0 / 0.5 / 1 (and weak sugar = World sugar at hunger 0). Seeds 1-3, 1 s from rest, the
game's brain; MN9 = max cell.
Prediction (journal, 2026-12-14 item 13): weak sugar (LB3c 60) + pegs 60 drives MN9 >= 1.8x weak sugar alone in 3/3;
pegs alone at 120 Hz stay < FEED_HZ in 3/3. Falsified if the ratio is < 1.3 in 2 of 3 seeds.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\yeast.py      (about a minute)
"""
import numpy as np
from fastbrain import FastBrain, _seed
from lab import World, SENSOR_TYPES, FEED_HZ, BITTER

SEEDS, MS, PEGS = (1, 2, 3), 1000, ['claw_tpGRN', 'dorsal_tpGRN']
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's default brain
b.live_start(SENSOR_TYPES)

def game(kind, protein_hunger=0.0, hunger=0.7):
    w = World()
    w.protein_hunger, w.hunger = protein_hunger, hunger
    w.give(kind)
    return {t: v for t, v in w.senses().items() if t != 'LPLC2'}

def run(rates):
    out = []
    for s in SEEDS:
        _seed(s)
        b.rest()
        out.append(b.type_rate(b.live_step(rates, MS), 'MN9'))
    return np.array(out)

hz = lambda types, f: {t: f for t in types}
conds = {'weak sugar (LB3c 60)': hz(['LB3c'], 60), "yeast's sugar part (LB3c 30)": hz(['LB3c'], 30),
         'weak sugar + pegs 60': {**hz(['LB3c'], 60), **hz(PEGS, 60)},
         'pegs 60 alone': hz(PEGS, 60), 'pegs 120 alone': hz(PEGS, 120),
         'pegs 60 + bitter 150': {**hz(PEGS, 60), **hz(BITTER, 150)},
         'game yeast, protein hunger 0': game('yeast', 0.0), 'game yeast, protein hunger .5': game('yeast', 0.5),
         'game yeast, protein hunger 1': game('yeast', 1.0), 'game sugar, hunger 0 (weak)': game('sugar', 0.0, 0.0)}
mn9 = {}
for name, rates in conds.items():
    mn9[name] = a = run(rates)
    inp = ' '.join(f'{t}={rates[t]:.0f}' for t in ['LB3c'] + PEGS if t in rates)
    print(f'{name:32s} in {inp:44s} MN9 {" ".join(f"{v:3.0f}" for v in a)}')
print('cells:', {t: len(b.groups[t]) for t in PEGS})
ratio = mn9['weak sugar + pegs 60'] / np.maximum(mn9['weak sugar (LB3c 60)'], 1)
print('ratio (weak sugar + pegs) / weak sugar:', ' '.join(f'{r:.1f}' for r in ratio))
checks = [('weak sugar + pegs >= 1.8x weak sugar in 3 of 3 seeds', (ratio >= 1.8).all()),
          (f'pegs alone 120 Hz: MN9 < FEED_HZ ({FEED_HZ}) in 3 of 3', (mn9['pegs 120 alone'] < FEED_HZ).all())]
for label, ok in checks:
    print(('PASS  ' if ok else 'FAIL  ') + label)
g0, g1 = mn9['game yeast, protein hunger 0'], mn9['game yeast, protein hunger 1']
print(('game PASS  ' if (g1 > g0).all() else 'game FAIL  ') + 'protein hunger 1 drives MN9 above protein hunger 0 in 3 of 3')
print('FALSIFIED' if (ratio < 1.3).sum() >= 2 else 'PASS' if all(ok for _, ok in checks) else 'FAIL (see which line)')
