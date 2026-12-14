"""Heat avoidance: does a heat lamp on one side drive the FAR side's steering neuron DNa01 through the wiring?

One antenna's heat cells (TRN_VP2, 3 left / 4 right) at 117 Hz, about what the game's lamp one cell beside the fly gives
(STIM_HZ x exp(-1/4)); cold (TRN_VP3a/b) and moist (HRN_VP5) at 200 Hz on one side as controls. 1 s from rest, fresh
seeds 4-6, the game's brain. DNa01/DNa02 L/R = max over each side's cell. Then a rate sweep (60/117/200 Hz) and a trace
of the path: each input's drive onto each DNa01 = (rate with heat - rate at rest) x signed synapses, two layers back.
Prediction (journal 2026-12-14 item 15): right heat gives DNa01 L >= 6 Hz and L-R >= 5 Hz in 3/3; left heat gives
R-L >= 3 Hz in 2/3; cold/moist one side give |L-R| < 2 Hz in 3/3. Falsified if the sign is wrong in any seed, L-R < 3
in 2/3 seeds (either side), or cold/moist give >= half the heat asymmetry.
Result (2026-12-14): FAIL, so the game does not use DNa01. Right heat 117 Hz: DNa01 L/R 10/0, 11/0, 10/0 (DNa02 10/1,
5/1, 6/2); cold and moist 0/0 in all seeds. But left heat 117 Hz: 0/4, 0/2, 0/2, R-L >= 3 in only 1/3 (left VP2 has 3
cells, right 4); the left lamp needs ~200 Hz (0/10, 0/6, 1/9), more than a lamp beside the fly gives. Sweep, right:
60 Hz 2/0, 2/0, 1/0; 200 Hz 15/0, 19/0, 21/0. Path (rate x synapses): TRN_VP2(r) -> VP2_adPN(r) -> M_l2PN3t18(r) ->
PVLP076(r) -> PVLP141(r) -> DNa01 L (+2850), and PVLP141(r) -> CB0677(l) -| DNa01 R (-4340), so the far side is
excited and the near side inhibited by the same right-side PVLP141, four synapses past the projection neuron.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\heat_turn.py      (about a minute)
"""
import numpy as np, scipy.sparse as sp
from fastbrain import FastBrain, _seed, W_SYN

SEEDS = (4, 5, 6)
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's default brain
b.live_start(['TRN_VP2', 'TRN_VP3a', 'TRN_VP3b', 'HRN_VP5'])
sel = lambda t, k: b.groups[t][b.side[b.groups[t]] == k]

def run(rates, seed):
    _seed(seed); b.rest()
    r = b.live_step(rates, 1000)
    return r, {(t, k): r[sel(t, k)].max(initial=0) for t in ('DNa01', 'DNa02') for k in ('left', 'right')}

def show(name, rates):
    out = [run(rates, s)[1] for s in SEEDS]
    print(f'{name:22s} DNa01 L/R ' + ', '.join(f"{o['DNa01', 'left']:.0f}/{o['DNa01', 'right']:.0f}" for o in out) +
          '   DNa02 L/R ' + ', '.join(f"{o['DNa02', 'left']:.0f}/{o['DNa02', 'right']:.0f}" for o in out), flush=True)
    return np.array([o['DNa01', 'left'] - o['DNa01', 'right'] for o in out]), np.array([o['DNa01', 'left'] for o in out])

d_r, l_r = show('heat right 117 Hz', {'TRN_VP2@right': 117})
d_l, _ = show('heat left 117 Hz', {'TRN_VP2@left': 117})
d_c, _ = show('cold right 200 Hz', {'TRN_VP3a@right': 200, 'TRN_VP3b@right': 200})
d_m, _ = show('moist right 200 Hz', {'HRN_VP5@right': 200})
for hz in (60, 200):
    show(f'heat right {hz} Hz', {'TRN_VP2@right': hz})
    show(f'heat left {hz} Hz', {'TRN_VP2@left': hz})

ok = ((l_r >= 6) & (d_r >= 5)).all() and (-d_l >= 3).sum() >= 2 and (np.abs(d_c) < 2).all() and (np.abs(d_m) < 2).all()
bad = (d_r <= 0).any() or (d_l >= 0).any() or (d_r < 3).sum() >= 2 or (-d_l < 3).sum() >= 2 or \
    max(np.abs(d_c).mean(), np.abs(d_m).mean()) >= d_r.mean() / 2
print(f'\nright heat L-R {d_r}, left heat R-L {-d_l}, cold |L-R| {np.abs(d_c)}, moist |L-R| {np.abs(d_m)}')
print('PASS' if ok and not bad else 'FAIL' + (' (falsified)' if bad else ' (below prediction)'))

# the path: drive change onto each DNa01, by input type, two layers back (seeds pooled)
pre = np.repeat(np.arange(b.n), np.diff(b.ptr))
W = sp.csr_matrix((b.w / W_SYN, (pre, b.post)), shape=(b.n, b.n)).tocsc()      # signed synapse counts
dr = np.mean([run({'TRN_VP2@right': 117}, s)[0] - run({}, s)[0] for s in SEEDS], axis=0)
name = lambda i: f'{b.label[i]}({b.side[i][0]})'

def inputs(post_ix, k=4):
    c = W[:, post_ix].sum(1).A1 * dr                    # Hz x synapses
    top = np.argsort(-np.abs(c))[:k]
    return [(i, c[i]) for i in top if c[i] != 0]

for k in ('left', 'right'):
    print(f'\nright heat -> DNa01 {k}: drive change by input (dHz x synapses), and what drives each input')
    for i, c in inputs(sel('DNa01', k)):
        print(f'  {name(i):18s} {c:+7.0f} (dHz {dr[i]:+.0f})  <- ' +
              ', '.join(f'{name(j)} {cj:+.0f}' for j, cj in inputs([i])))

chain, i = [], sel('DNa01', 'left')                       # strongest excitatory chain back to the heat cells
for _ in range(6):
    j, c = max(inputs(i, 20), key=lambda x: x[1])
    chain.append(f'{name(j)} ({c:+.0f})'); i = [j]
    if str(b.label[j]) == 'TRN_VP2': break
print('\nstrongest chain into DNa01 L: ' + ' <- '.join(chain))
