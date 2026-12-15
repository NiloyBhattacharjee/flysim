"""Female aggression: does pC1d drive the aIPg neurons, do they drive it back, and does anything stay on afterwards?

Schretter, Aso, Robie et al. 2020 (eLife 9:e58942): "pC1d is the top pre-synaptic input to aIPg neurons, devoting
~13% of its output synapses to them" and "reciprocal connectivity was observed between pC1d and aIPg type 1 neurons".
Activating aIPg made females keep fighting "for tens of seconds post-stimulation", but they "did not observe similar
persistence with pC1d". Here aIPg is v783's hemibrain_type only (brain.AIPG): aIPg1 = CB2131 (7 cells),
aIPg2 = CB1127 + CB2204 (8), aIPg3 = CB2258 (4), aIPg4 = CB1877 (4). pC1d's own inputs are mostly inhibitory
AVLP/AOTU cells, so its rate is a labelled rule in the game (lab.PC1D_HZ), like SAG's 40 Hz.
1 s from rest, fresh seeds 4-6, the game's brain (il3LN6 + DN1a's bias as sim.py sets it). Per-seed max Hz per type.

Prediction (journal 2026-12-15 item 19): (a) pC1d 60 Hz -> aIPg1 >= 8 Hz and aIPg2 >= 15 Hz in 3/3, and aIPg1 at
100 Hz -> pC1d >= 30 Hz in 3/3 (the loop closes); (b) specificity: SAG at 40 Hz leaves every aIPg type at 0 Hz while
pC1a >= 25 Hz; (c) silencing pC1d drops the aIPg1-driven aIPg2 and DNa11 to 0 Hz in 3/3; (d) PRE-REGISTERED NEGATIVE:
after a 500 ms pC1d drive, nothing is above 10 Hz past the first 100 ms chunk. Falsified if (a) or (c) fails in 2 of 3.

(d) is the point: the persistence Schretter measured is aIPg-driven and was explicitly NOT seen from pC1d, and this
model has only fast synapses, so the loop holds nothing. The game's lasting anger is a decay rule, not this wiring.
No published function was found for DNa11: it is a readout here, not a claim about behaviour.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\aggression.py      (about 1 min)
"""
import numpy as np
from fastbrain import FastBrain, _seed, tonic_mv, W_SYN
from brain import AIPG
from lab import DN1A_TONIC_HZ, SAG, SAG_HZ, PC1D

SEEDS = (4, 5, 6)
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')
b.set_bias(b.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))
b.live_start([PC1D, 'aIPg1', SAG])
SHOW = list(AIPG) + [PC1D, 'pC1e', 'DNa11', 'pC1a']
ALL_IX = np.concatenate([b.groups[t] for t in SHOW])


def hz(rates, ms=1000):
    out = []
    for s in SEEDS:
        _seed(s); b.rest()
        r = b.live_step(rates, ms)
        out.append({t: r[b.groups[t]].max() for t in SHOW})
    return out


def show(name, res):
    print(f'{name:26s} ' + '  '.join(f'{t} ' + '/'.join(f'{o[t]:.0f}' for o in res) for t in SHOW), flush=True)
    return res


drive = show('pC1d 60', hz({PC1D: 60}))
back = show('aIPg1 100', hz({'aIPg1': 100}))
sag = show(f'SAG {SAG_HZ} (mating, not anger)', hz({SAG: SAG_HZ}))
show('nothing', hz({}))
b.silence([PC1D])                                                # the loop cut at pC1d
cut = show('aIPg1 100, pC1d silenced', hz({'aIPg1': 100}))
b.silence([PC1D], False)

# (d) the pre-registered negative: drive pC1d for 500 ms, then nothing, and watch 100 ms chunks of everything above.
after = []
for s in SEEDS:
    _seed(s); b.rest()
    b.live_step({PC1D: 60}, 500)
    after.append([b.live_step({}, 100)[ALL_IX].max() for _ in range(5)])
print('\npersistence, loudest of aIPg1-4/pC1d/pC1e/DNa11 per 100 ms chunk after a 500 ms pC1d 60 Hz drive:')
for s, row in zip(SEEDS, after):
    print(f'  seed {s}: ' + '  '.join(f'{v:.0f} Hz' for v in row))

syn = lambda a, c: int(round(sum(b.w[(b.post >= 0) & np.isin(b.post, b.groups[c]) & np.isin(
    np.repeat(np.arange(b.n), np.diff(b.ptr)), b.groups[a])] / W_SYN)))
print('synapses: ' + ', '.join(f'{a} -> {c} {syn(a, c):+d}' for a, c in (
    (PC1D, 'aIPg1'), (PC1D, 'aIPg2'), (PC1D, 'aIPg3'), (PC1D, 'aIPg4'), ('aIPg1', PC1D), (PC1D, 'DNa11'),
    ('aIPg1', 'aIPg2'), ('aIPg1', 'DNa11'), (SAG, 'aIPg1'), (SAG, PC1D))))

a = all(d['aIPg1'] >= 8 and d['aIPg2'] >= 15 for d in drive) and all(k[PC1D] >= 30 for k in back)
spec = all(all(s[t] == 0 for t in AIPG) and s['pC1a'] >= 25 for s in sag)
c = all(k['aIPg2'] == 0 and k['DNa11'] == 0 for k in cut) and all(k['aIPg2'] > 0 for k in back)
d = all(max(row[1:]) <= 10 for row in after)
bad = sum(x['aIPg1'] < 8 for x in drive) >= 2 or sum(x['aIPg2'] > 0 for x in cut) >= 2
print('\n(a) pC1d 60 -> aIPg1 ' + '/'.join(f'{x["aIPg1"]:.0f}' for x in drive) + ' Hz, aIPg2 '
      + '/'.join(f'{x["aIPg2"]:.0f}' for x in drive) + '; aIPg1 100 -> pC1d '
      + '/'.join(f'{x[PC1D]:.0f}' for x in back) + ' Hz -> ' + ('PASS' if a else 'FAIL'))
print(f'(b) SAG {SAG_HZ}: every aIPg type 0 Hz while pC1a ' + '/'.join(f'{x["pC1a"]:.0f}' for x in sag)
      + ' Hz -> ' + ('PASS' if spec else 'FAIL'))
print('(c) pC1d silenced: aIPg1 100 -> aIPg2 ' + '/'.join(f'{x["aIPg2"]:.0f}' for x in cut) + ', DNa11 '
      + '/'.join(f'{x["DNa11"]:.0f}' for x in cut) + ' Hz (was ' + '/'.join(f'{x["aIPg2"]:.0f}' for x in back)
      + ' and ' + '/'.join(f'{x["DNa11"]:.0f}' for x in back) + ') -> ' + ('PASS' if c else 'FAIL'))
print('(d) NEGATIVE, as registered: past the first 100 ms chunk the loudest cell is '
      + '/'.join(f'{max(row[1:]):.0f}' for row in after) + ' Hz -> ' + ('PASS: the loop holds nothing' if d else
      'FAIL: something persists, which this model has no mechanism for'))
print(('FALSIFIED: ' if bad else 'not falsified; ') + ('PASS' if a and spec and c and d and not bad else 'FAIL'))
