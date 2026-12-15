"""Virgin or mated: do the ascending SAG neurons make her acceptance neuron vpoDN (DNp37) answer harder, through pC1?

Wang et al. 2020 (Nature 579:101): sex peptide from the male silences the uterine SPSNs and the SAG neurons they drive;
SAG directly activate the female pC1 neurons (most pC1a). Wang et al. 2021 (Nature 589:577): vpoDN (vaginal plate
opening, acceptance) takes excitatory input from song-tuned vpoEN and from pC1, which encode mating status; after mating
vpoDN's response to song weakens. Here SAG = FlyWire AN_SMP_2 (2 cells). 1 s from rest, fresh seeds 4-6, the game's
brain (il3LN6 + DN1a's bias as sim.py sets it). Virgin = SAG at lab.SAG_HZ (the game's rule) or 50 (the pilot's);
mated = SAG 0. vpoEN driven directly at 50 Hz, standing in for song: the game's song never reaches vpoEN, so this half
is experiment-only. Per-seed max Hz over each type's cells.
Prediction (journal 2026-12-15 item 18): with vpoEN at 50 Hz, virgin DNp37 >= 2x mated in 3/3 seeds, DNp13 (also fed
by vpoEN, not by pC1) ratio within 0.8-1.25, pC1a >= 30 Hz virgin vs < 2 mated. Falsified if the DNp37 ratio is < 1.3
in 2 of 3 seeds. The egg-laying half is a documented negative: SAG -> oviIN has 0 synapses in v783 (Wang 2020 has SAG
drive oviIN), so SAG should leave the oviDNs at >= 80% of their mated rate with oviEN (candidate SMP550) driven.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\mated.py      (about 20 s)
"""
import numpy as np
from fastbrain import FastBrain, _seed, tonic_mv, W_SYN
from lab import DN1A_TONIC_HZ, SAG, SAG_HZ

SEEDS = (4, 5, 6)
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')
b.set_bias(b.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))
b.live_start([SAG, 'vpoEN', 'SMP550'])
SHOW = ['pC1a', 'pC1b', 'pC1c', 'DNp37', 'DNp13', 'oviIN', 'oviDNa_a', 'oviDNa_b', 'oviDNb']


def hz(rates):
    out = []
    for s in SEEDS:
        _seed(s); b.rest()
        r = b.live_step(rates, 1000)
        out.append({t: r[b.groups[t]].max() for t in SHOW})
    return out


def show(name, res):
    print(f'{name:28s} ' + '  '.join(f'{t} ' + '/'.join(f'{o[t]:.0f}' for o in res) for t in SHOW), flush=True)
    return res


mated = show('mated, vpoEN 50', hz({'vpoEN': 50}))
virgin = show(f'virgin (SAG {SAG_HZ}), vpoEN 50', hz({'vpoEN': 50, SAG: SAG_HZ}))
show('virgin (SAG 50), vpoEN 50', hz({'vpoEN': 50, SAG: 50}))
show(f'virgin (SAG {SAG_HZ}) alone', hz({SAG: SAG_HZ}))
show('nothing', hz({}))
ovi_m = show('mated, oviEN (SMP550) 100', hz({'SMP550': 100}))
ovi_v = show(f'virgin (SAG {SAG_HZ}), oviEN 100', hz({'SMP550': 100, SAG: SAG_HZ}))

syn = lambda a, c: int(round(sum(b.w[(b.post >= 0) & np.isin(b.post, b.groups[c]) & np.isin(
    np.repeat(np.arange(b.n), np.diff(b.ptr)), b.groups[a])] / W_SYN)))
print('\nsynapses: ' + ', '.join(f'{a} -> {c} {syn(a, c):+d}' for a, c in (
    (SAG, 'pC1a'), (SAG, 'pC1b'), (SAG, 'pC1c'), (SAG, 'oviIN'), (SAG, 'DNp37'), ('pC1a', 'DNp37'), ('vpoEN', 'DNp37'),
    ('vpoEN', 'DNp13'), ('pC1a', 'DNp13'))))

ratio = np.array([v['DNp37'] / max(m['DNp37'], 1e-9) for v, m in zip(virgin, mated)])
r13 = np.array([v['DNp13'] / max(m['DNp13'], 1e-9) for v, m in zip(virgin, mated)])
ok = (ratio >= 2).all() and ((r13 >= 0.8) & (r13 <= 1.25)).all() and \
    all(v['pC1a'] >= 30 for v in virgin) and all(m['pC1a'] < 2 for m in mated)
bad = (ratio < 1.3).sum() >= 2
print(f'DNp37 virgin/mated {np.round(ratio, 2)}, DNp13 {np.round(r13, 2)}, pC1a virgin '
      + '/'.join(f'{v["pC1a"]:.0f}' for v in virgin) + ' mated ' + '/'.join(f'{m["pC1a"]:.0f}' for m in mated))
print('PASS' if ok and not bad else 'FAIL' + (' (falsified)' if bad else ' (below prediction)'))
ovi = [min(v[t] / max(m[t], 1e-9) for t in ('oviDNa_a', 'oviDNa_b', 'oviDNb') if m[t] > 0) for v, m in zip(ovi_v, ovi_m)]
print(f'egg laying (negative expected): virgin/mated oviDN, lowest type per seed {np.round(ovi, 2)} -> '
      + ('SAG does not hold the oviDNs down (>= 0.8), as the 0 SAG -> oviIN synapses predict' if min(ovi) >= 0.8
         else 'SAG reduces the oviDNs: a surprise'))
