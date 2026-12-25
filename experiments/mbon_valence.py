"""Is her memory readable in her spikes, not only in her synapse weights?

The game already learns, but `odor_values()` reads the KC->MBON WEIGHTS: the memory exists nowhere in the fly's
live activity. Hige, Aso, Modi, Rubin & Turner 2015 (Neuron 88:985, doi:10.1016/j.neuron.2015.11.003) show the
depression IS visible in spiking: pairing an odour with its compartment's dopamine neuron cuts that compartment's
KC->MBON response by ~80%, odour-specifically but not perfectly ("reciprocally pairing either OCT or MCH with DAN
activation also slightly but significantly depressed responses to the other odor"). Their recorded cell,
MBON-gamma1pedc>alpha/beta, is FlyWire MBON11.

Protocol: the game's brain (il3LN6 + fix_smell + DN1a's tonic bias), the game's learning (enable_learning
rate=0.15), fresh seeds 10-12. Read = 1 s of fruity at lab.STIM_HZ from rest; train = 20 chunks of 50 ms of
fruity with punish=1.0 (the game's chunk and teaching rule). A type's rate is the mean over its cells, as the
game's chart rows are. Population total = sum of those per-type means over all MBON types. Spike valence index =
sum(rate x mbon_sign) / sum(rate) over MBON types, with mbon_sign as fastbrain.enable_learning derives it
(-1 approach, +1 avoid, from each MBON's PAM-vs-PPL1 input share).

GOTCHA, found the hard way: FastBrain.probe() swaps self.w for self.w0, so it is BLIND to learning. A first pilot
that read through probe() measured exactly zero effect. Every read here goes through run() with the learned
weights live (see `read`, which also bypasses live_step so the read itself cannot teach or extinguish).

PREDICTION, registered before measuring (journal item 23):
  (a) MBON14 falls >= 80% and MBON11 to <= 2 Hz in 3/3, while MBON02 and MBON07 stay within +-15% of baseline;
  (b) the spike valence index rises >= +0.4 in 3/3;
  (c) DOSE CONTROL: at an untrained concentration matched to the trained population total (+-15%), the valence
      index stays within +-0.15 of the untrained value and MBON14 is still the top MBON in 3/3;
  (d) vinegar's MBON14 falls by 10-50% - a partial spill, not a total one - in 3/3.
Falsifier: (c) fails, i.e. a plain concentration change reproduces the valence shift; or MBON02/MBON07 move as
much as MBON14, which would make this a global gain change rather than a compartment.

NOT claimed: which MBONs get depressed. That selection is the model's own rule (mbon_sign / pun_gain from each
MBON's PAM-vs-PPL1 input share), not Hige's compartment map; FlyWire's MBON numbering is not matched to hemibrain
compartment names in this repo, except that MBON11 = MBON-gamma1pedc>alpha/beta.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\mbon_valence.py      (about 3 min)
"""
import numpy as np
from fastbrain import FastBrain, _seed, tonic_mv, W_SYN
from lab import DN1A_TONIC_HZ, STIM_HZ, CHUNK_MS, ODOR_ORNS, FRUITY, VINEGAR

SEEDS = (10, 11, 12)
PUNISH_CHUNKS = 20
READ_MS = 1000
DOSES = (30, 50, 70, 90, 110, 130, 150)          # the untrained concentration ladder, Hz on the receptors

b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')
b.set_bias(b.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))
b.enable_learning(ODOR_ORNS, rate=0.15)          # the game's learning rate (sim.py, server.py)
b.live_start([t for ts in ODOR_ORNS.values() for t in ts])
MBONS = sorted(t for t in b.groups if t.startswith('MBON'))
SIGN = {t: float(b.mbon_sign[b.groups[t]].mean()) for t in MBONS}
WATCH = ('MBON14', 'MBON11', 'MBON02', 'MBON07')


def read(types, hz=STIM_HZ, ms=READ_MS):
    """Per-type mean Hz over `ms` from rest, with the LEARNED weights live. Not live_step: that would teach."""
    b.rest()
    r = np.zeros(len(b.targets))
    for t in types:
        r[b.slices[t]] = hz
    counts = b.run(round(ms / 0.1), r)
    rates = counts / (ms / 1000)
    return {t: float(rates[b.groups[t]].mean()) for t in MBONS}


def summary(m):
    """Population total (sum of per-type means) and the spike valence index."""
    tot = sum(m.values())
    return tot, (sum(m[t] * SIGN[t] for t in MBONS) / tot if tot else 0.0)


def train():
    b.rest()
    for _ in range(PUNISH_CHUNKS):
        b.live_step({t: STIM_HZ for t in FRUITY}, CHUNK_MS, punish=1.0)


def top(m):
    return max(MBONS, key=lambda t: m[t])


before, after, ladder, vin_before, vin_after = [], [], [], [], []
for s in SEEDS:
    _seed(s)
    b.forget()
    before.append(read(FRUITY))
    vin_before.append(read(VINEGAR))
    ladder.append({d: read(FRUITY, d) for d in DOSES})       # the dose ladder on the UNTRAINED brain
    train()
    after.append(read(FRUITY))
    vin_after.append(read(VINEGAR))
    print(f'seed {s}: fruity MBON14 {before[-1]["MBON14"]:.0f} -> {after[-1]["MBON14"]:.0f} Hz, '
          f'total {summary(before[-1])[0]:.0f} -> {summary(after[-1])[0]:.0f}', flush=True)
b.forget()

print(f'\n{PUNISH_CHUNKS} x {CHUNK_MS} ms of fruity + punish, seeds {SEEDS}; per-type mean Hz over {READ_MS} ms, '
      f'fruity at {STIM_HZ} Hz')
print(f'{"MBON":9s}{"sign":>5s}  ' + '  '.join(f'{"seed " + str(s):>13s}' for s in SEEDS))
for t in MBONS:
    row = '  '.join(f'{x[t]:6.0f}->{y[t]:5.0f}' for x, y in zip(before, after))
    if max(max(x[t] for x in before), max(y[t] for y in after)) >= 1:
        print(f'{t:9s}{SIGN[t]:+5.0f}  {row}')
tb, ta = [summary(x) for x in before], [summary(x) for x in after]
print(f'{"TOTAL":9s}{"":5s}  ' + '  '.join(f'{x[0]:6.0f}->{y[0]:5.0f}' for x, y in zip(tb, ta)))
print(f'{"valence":9s}{"":5s}  ' + '  '.join(f'{x[1]:+6.2f}->{y[1]:+5.2f}' for x, y in zip(tb, ta)))

print(f'\ndose control: the UNTRAINED brain at {DOSES} Hz on the fruity receptors (per seed)')
for k, s in enumerate(SEEDS):
    print(f'  seed {s}: ' + '  '.join(f'{d}Hz tot {summary(ladder[k][d])[0]:.0f} val {summary(ladder[k][d])[1]:+.2f}'
                                      for d in DOSES))
matched = []                                      # the dose whose total is closest to the trained total
for k, s in enumerate(SEEDS):
    d = min(DOSES, key=lambda d: abs(summary(ladder[k][d])[0] - ta[k][0]))
    mt, mv = summary(ladder[k][d])
    matched.append((d, mt, mv, top(ladder[k][d]), abs(mt - ta[k][0]) <= 0.15 * max(ta[k][0], 1e-9)))
    print(f'  seed {s}: trained total {ta[k][0]:.0f} (valence {ta[k][1]:+.2f}); nearest untrained dose {d} Hz, '
          f'total {mt:.0f} ({"within" if matched[-1][4] else "OUTSIDE"} +-15%), valence {mv:+.2f}, '
          f'top MBON {matched[-1][3]}')

print('\nvinegar after training on fruity (the partial spill):')
for k, s in enumerate(SEEDS):
    v0, v1 = vin_before[k]['MBON14'], vin_after[k]['MBON14']
    print(f'  seed {s}: vinegar MBON14 {v0:.0f} -> {v1:.0f} Hz ({100 * (1 - v1 / max(v0, 1e-9)):+.0f}% change), '
          f'shared KCs with fruity (Jaccard) '
          f'{(b.odor_kc["fruity"] & b.odor_kc["vinegar"]).sum() / max(1, (b.odor_kc["fruity"] | b.odor_kc["vinegar"]).sum()):.3f}')

PRE = np.repeat(np.arange(b.n), np.diff(b.ptr))   # the wiring these claims rest on, re-derived here
print('\nwiring: ' + '; '.join(
    f'{t} {len(b.groups[t])} cells, KC syn {int(round(np.abs(b.w0[np.isin(PRE, np.flatnonzero(b.is_kc)) & np.isin(b.post, b.groups[t])]).sum() / W_SYN))}, '
    f'PPL1 syn {int(round(np.abs(b.w0[np.isin(PRE, np.concatenate([b.groups[p] for p in b.groups if p.startswith("PPL1")])) & np.isin(b.post, b.groups[t])]).sum() / W_SYN))}, '
    f'pun_gain {b.pun_gain[b.groups[t]].mean():.2f}, sign {SIGN[t]:+.0f}' for t in WATCH))

# verdicts, COMPUTED from the numbers above
a = all(y['MBON14'] <= 0.2 * x['MBON14'] and y['MBON11'] <= 2
        and all(abs(y[t] - x[t]) <= 0.15 * max(x[t], 1e-9) for t in ('MBON02', 'MBON07'))
        for x, y in zip(before, after))
bb = all(y[1] - x[1] >= 0.4 for x, y in zip(tb, ta))
c = all(ok and abs(mv - x[1]) <= 0.15 and tp == 'MBON14' for (d, mt, mv, tp, ok), x in zip(matched, tb))
dd = all(0.10 <= 1 - y['MBON14'] / max(x['MBON14'], 1e-9) <= 0.50 for x, y in zip(vin_before, vin_after))
glob = all(abs(y[t] - x[t]) >= 0.8 * abs(y['MBON14'] - x['MBON14'])
           for x, y in zip(before, after) for t in ('MBON02', 'MBON07'))
bad = not c or glob
print(f'\n(a) MBON14 ' + '/'.join(f'{x["MBON14"]:.0f}->{y["MBON14"]:.0f}' for x, y in zip(before, after))
      + ' Hz, MBON11 ' + '/'.join(f'{x["MBON11"]:.0f}->{y["MBON11"]:.0f}' for x, y in zip(before, after))
      + ', MBON02 ' + '/'.join(f'{x["MBON02"]:.0f}->{y["MBON02"]:.0f}' for x, y in zip(before, after))
      + ', MBON07 ' + '/'.join(f'{x["MBON07"]:.0f}->{y["MBON07"]:.0f}' for x, y in zip(before, after))
      + ' (MBON02 ' + '/'.join(f'{100 * (y["MBON02"] / max(x["MBON02"], 1e-9) - 1):+.0f}%' for x, y in zip(before, after))
      + ', MBON07 ' + '/'.join(f'{100 * (y["MBON07"] / max(x["MBON07"], 1e-9) - 1):+.0f}%' for x, y in zip(before, after))
      + ') -> ' + ('PASS' if a else 'FAIL'))
print('(b) spike valence index ' + '/'.join(f'{x[1]:+.2f}->{y[1]:+.2f}' for x, y in zip(tb, ta))
      + ' -> ' + ('PASS' if bb else 'FAIL'))
print('(c) matched untrained dose ' + '/'.join(f'{d}Hz val {mv:+.2f} top {tp}' for d, mt, mv, tp, ok in matched)
      + ' vs untrained ' + '/'.join(f'{x[1]:+.2f}' for x in tb) + ' -> ' + ('PASS' if c else 'FAIL'))
print('(d) vinegar MBON14 ' + '/'.join(f'{100 * (1 - y["MBON14"] / max(x["MBON14"], 1e-9)):.0f}%'
                                       for x, y in zip(vin_before, vin_after))
      + ' depressed -> ' + ('PASS' if dd else 'FAIL'))
print(('FALSIFIED: ' + ('a concentration change reproduced the valence shift' if not c else
                        'MBON02/MBON07 moved as much as MBON14: a global gain change, not a compartment')
       if bad else 'not falsified (concentration cannot imitate it; MBON02/MBON07 held still); ')
      + ('PASS' if a and bb and c and dd and not bad else 'FAIL'))
