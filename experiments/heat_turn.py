"""Heat avoidance: does a heat lamp on one side drive the FAR side's steering neuron DNa01 through the wiring?

One antenna's heat cells (TRN_VP2, 3 left / 4 right) at 117 Hz, the most the game's lamp gives (square to the side, the
next cell: STIM_HZ 150 x exp(-1/4)); cold (TRN_VP3a/b) and moist (HRN_VP5) at 200 Hz on one side as controls. 1 s
from rest, seeds 4-19 (the sweep, path and lesion: 4-6), the game's brain: il3LN6 wiring plus DN1a's steady bias as
sim.py sets it (`nobias` on the command line leaves it out). DNa01/DNa02 L/R = max over each side's cell. Then a rate
sweep (60/117/200 Hz) and a trace of the path: each input's drive onto each DNa01 = (rate with heat - rate at rest) x
signed synapses, two layers back.
Prediction (journal 2026-12-14 item 15, written for 3 seeds; "2 of 3" read here as >= 2/3 of seeds): right heat at
117 Hz gives DNa01 L >= 6 Hz and L-R >= 5 Hz in every seed, mirrored for left heat at 117 Hz (R-L >= 3 Hz in 2/3);
moist and cold at 200 Hz on one side give |L-R| < 2 Hz in every seed. Falsified if the heat-side sign is wrong in any
seed, if L-R < 3 Hz in 2/3 of seeds, or if moist/cold give >= half the heat asymmetry.
Result (2026-12-15, 16 seeds): PASS, lopsided. Game brain: right heat L-R 10.2 +- 1.9 Hz (16/16), left heat R-L
5.4 +- 1.1 (>= 3 in 16/16), cold and moist |L-R| < 2 in 16/16. No bias: 10.8 +- 2.3 and 4.9 +- 2.1 (14/16). (The
first run, seeds 4-6 without the bias, left 0/4, 0/2, 0/2, called it a FAIL on unlucky seeds.) Still not used in the
game: 5-11 Hz is far below the 60 Hz the turn rule needs. Seeds 4-6, game brain: sweep right 60 Hz 3/0, 1/0, 2/0;
200 Hz 16/0, 16/0, 14/0; left 200 Hz 0/9, 0/13, 1/7. Path (rate x synapses): TRN_VP2(r) -> VP2_adPN(r) ->
M_l2PN3t18(r) -> PVLP076(r) -> PVLP141(r) -> DNa01 L (+2584), and PVLP141(r) -> CB0677(l) -| DNa01 R (-3780), so one
right-side PVLP141 excites the far DNa01 and inhibits the near one. The lopsidedness is not the 3 vs 4 heat cells: the
heated side's VP2_adPN/PVLP141 fire about equally (left 130/21, 119/18, 118/19 Hz; right 134/25, 126/23, 122/20), and
matched drive does not even it out (left 156 Hz 0/9, 0/6, 2/8; right 88 Hz 8/0, 7/0, 7/0). It is DNg74_a, which
inhibits DNa01: left heat drives it +15/+19 Hz (L/R), mostly via DNp35(l), and its rate-weighted drive onto the right
DNa01 is -1119 - 406 = -1525; right heat holds it to +6/+4 because CB0534(r) inhibits it (-5454/-5211 against DNp35(r)
+2895/+2408). DNg74_a(l) -> DNa01(r) is -73 synapses, the mirror DNg74_a(r) -> DNa01(l) -46. Silencing DNg74_a: left
117 Hz 1/10, 1/9, 0/8; right 12/0, 12/0, 11/0.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\heat_turn.py      (about 30 s)
"""
import sys
import numpy as np, scipy.sparse as sp
from fastbrain import FastBrain, _seed, W_SYN, tonic_mv
from lab import DN1A_TONIC_HZ

SEEDS = tuple(range(4, 20))                                  # the verdict: 16 seeds
DETAIL = (4, 5, 6)                                           # sweep, path and lesion: the first three
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's default brain
BIAS = 'nobias' not in sys.argv[1:]
if BIAS:                                                     # as sim.py does: DN1a's tonic firing
    b.set_bias(b.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))
print('DN1a bias', 'on (the game brain)' if BIAS else 'off (the published model)', flush=True)
b.live_start(['TRN_VP2', 'TRN_VP3a', 'TRN_VP3b', 'HRN_VP5'])
sel = lambda t, k: b.groups[t][b.side[b.groups[t]] == k]

def run(rates, seed):
    _seed(seed); b.rest()
    r = b.live_step(rates, 1000)
    return r, {(t, k): r[sel(t, k)].max(initial=0) for t in ('DNa01', 'DNa02') for k in ('left', 'right')}

def show(name, rates, seeds=DETAIL):
    out = [run(rates, s)[1] for s in seeds]
    print(f'{name:22s} DNa01 L/R ' + ', '.join(f"{o['DNa01', 'left']:.0f}/{o['DNa01', 'right']:.0f}" for o in out) +
          '   DNa02 L/R ' + ', '.join(f"{o['DNa02', 'left']:.0f}/{o['DNa02', 'right']:.0f}" for o in out), flush=True)
    return np.array([o['DNa01', 'left'] - o['DNa01', 'right'] for o in out]), np.array([o['DNa01', 'left'] for o in out])

d_r, l_r = show('heat right 117 Hz', {'TRN_VP2@right': 117}, SEEDS)
d_l, _ = show('heat left 117 Hz', {'TRN_VP2@left': 117}, SEEDS)
d_c, _ = show('cold right 200 Hz', {'TRN_VP3a@right': 200, 'TRN_VP3b@right': 200}, SEEDS)
d_m, _ = show('moist right 200 Hz', {'HRN_VP5@right': 200}, SEEDS)
for hz in (60, 200):
    show(f'heat right {hz} Hz', {'TRN_VP2@right': hz})
    show(f'heat left {hz} Hz', {'TRN_VP2@left': hz})
show('heat left 156 Hz', {'TRN_VP2@left': 156})          # matched drive: 117 x 4/3 cells on the left,
show('heat right 88 Hz', {'TRN_VP2@right': 88})          # 117 x 3/4 on the right

n = len(SEEDS)                                               # the 3-seed rule scaled: "2 of 3" -> >= 2/3 of seeds
ms = lambda x: f'{x.mean():.1f} +- {x.std(ddof=1):.1f}'
print(f'\n{n} seeds: right heat far-minus-near (L-R) {ms(d_r)} Hz, L >= 6 and L-R >= 5 in {((l_r >= 6) & (d_r >= 5)).sum()}/{n};'
      f' left heat (R-L) {ms(-d_l)} Hz, >= 3 in {(-d_l >= 3).sum()}/{n};'
      f' cold |L-R| < 2 in {(np.abs(d_c) < 2).sum()}/{n}, moist {(np.abs(d_m) < 2).sum()}/{n}')
ok = ((l_r >= 6) & (d_r >= 5)).all() and (-d_l >= 3).sum() >= 2 * n / 3 and (np.abs(d_c) < 2).all() and (np.abs(d_m) < 2).all()
bad = (d_r < 0).any() or (d_l > 0).any() or (d_r < 3).sum() >= 2 * n / 3 or \
    max(np.abs(d_c).mean(), np.abs(d_m).mean()) >= d_r.mean() / 2      # wrong sign; controls vs right-heat asymmetry
print('PASS' if ok and not bad else 'FAIL' + (' (falsified)' if bad else ' (below prediction)'))

# the path: drive change onto each DNa01, by input type, two layers back (seeds pooled)
pre = np.repeat(np.arange(b.n), np.diff(b.ptr))
W = sp.csr_matrix((b.w / W_SYN, (pre, b.post)), shape=(b.n, b.n)).tocsc()      # signed synapse counts
dr = np.mean([run({'TRN_VP2@right': 117}, s)[0] - run({}, s)[0] for s in DETAIL], axis=0)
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

# the asymmetry: DNg74_a, which inhibits DNa01, is driven by left heat and silenced by right heat
base = np.mean([run({}, s)[0] for s in DETAIL], axis=0)
syn = lambda a, ka, c, kc: W[sel(a, ka)][:, sel(c, kc)].sum()
print('\nsynapses DNg74_a -> DNa01: ' + ', '.join(f'({a[0]})->({c[0]}) {syn("DNg74_a", a, "DNa01", c):+.0f}'
                                                  for a in ('left', 'right') for c in ('left', 'right')))
for side in ('left', 'right'):
    rs = [run({f'TRN_VP2@{side}': 117}, s)[0] for s in DETAIL]
    print(f'{side} heat 117: same-side VP2_adPN / PVLP141 Hz ' + ', '.join(
        f'{r[sel("VP2_adPN", side)].mean():.0f}/{r[sel("PVLP141", side)].mean():.0f}' for r in rs))
    d = np.mean(rs, axis=0) - base
    for k in ('left', 'right'):
        ix = sel('DNg74_a', k)
        c = W[:, ix].sum(1).A1 * d
        top = np.argsort(-np.abs(c))[:3]
        print(f'{side} heat 117: DNg74_a({k[0]}) dHz {d[ix].mean():+.0f}  <- ' + ', '.join(f'{name(i)} {c[i]:+.0f}' for i in top) +
              '   -> DNa01 ' + ', '.join(f'{o[0]} {(W[ix][:, sel("DNa01", o)].sum(1).A1 * d[ix]).sum():+.0f}' for o in ('left', 'right')))

# the lesion test: silence DNg74_a and the left/right difference should close (a lesioned brain, not the game's)
b.silence(['DNg74_a'])
show('DNg74_a off: left 117', {'TRN_VP2@left': 117})
show('DNg74_a off: right 117', {'TRN_VP2@right': 117})
b.silence(['DNg74_a'], False)
