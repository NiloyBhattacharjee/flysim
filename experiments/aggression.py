"""Female aggression: does pC1d drive the aIPg neurons, do they drive it back, and does anything stay on afterwards?

Schretter, Aso, Robie et al. 2020 (eLife 9:e58942): "pC1d is the top pre-synaptic input to aIPg neurons, devoting
~13% of its output synapses to them" and "reciprocal connectivity was observed between pC1d and aIPg type 1 neurons".
Activating aIPg made females keep fighting "for tens of seconds post-stimulation", but they "did not observe similar
persistence with pC1d". Here aIPg is v783's hemibrain_type only (brain.AIPG): aIPg1 = CB2131 (7 cells),
aIPg2 = CB1127 + CB2204 (8), aIPg3 = CB2258 (4), aIPg4 = CB1877 (4). pC1d's input is an even split by synapse count
but its STRONGEST inputs are all inhibitory (printed below), so its rate is a labelled rule in the game (lab.PC1D_HZ),
like SAG's 40 Hz. 1 s from rest, fresh seeds 4-6, the game's brain (il3LN6 + DN1a's bias as sim.py sets it).
Per-seed max Hz per type.

Prediction (journal 2026-12-15 item 19): (a) pC1d 60 Hz -> aIPg1 >= 8 Hz and aIPg2 >= 15 Hz in 3/3, and aIPg1 at
100 Hz -> pC1d >= 30 Hz in 3/3 (the loop closes); (b) specificity: SAG at 40 Hz leaves every aIPg at 0 Hz while
pC1a >= 25 Hz; (c) silencing pC1d drops the aIPg1-driven aIPg2 and DNa11 to 0 Hz in 3/3; (d) PRE-REGISTERED NEGATIVE:
after a 500 ms pC1d drive, nothing is above 10 Hz past the first 100 ms chunk. Falsified if (a) or (c) fails in 2 of 3.

(d) is the point: the persistence Schretter measured is aIPg-driven and was explicitly NOT seen from pC1d, and this
model has only fast synapses, so the loop holds nothing. It is run at 60 Hz (as registered), at the game's own
PC1D_HZ, and after a 2 s hold. 10 Hz is exactly one spike in a 100 ms chunk, so read the result as "at most one
spike per chunk", not as silence. The game's lasting anger is a decay rule, not this wiring.
No published function was found for DNa11: it is a readout here, not a claim about behaviour.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\aggression.py      (about 2 min)
"""
import numpy as np
from fastbrain import FastBrain, _seed, tonic_mv, W_SYN
from brain import AIPG
from lab import DN1A_TONIC_HZ, SAG, SAG_HZ, PC1D, PC1D_HZ

SEEDS = (4, 5, 6)
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')
b.set_bias(b.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))
b.live_start([PC1D, 'aIPg1', SAG])
SHOW = list(AIPG) + [PC1D, 'pC1e', 'DNa11', 'pC1a']
ALL_IX = np.concatenate([b.groups[t] for t in SHOW])
SRC = np.repeat(np.arange(b.n), np.diff(b.ptr))                  # presynaptic cell of every synapse (clock_ring.py)
SYN = b.w0 / W_SYN                                               # signed synapse counts (model sign)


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
show(f'pC1d {PC1D_HZ} (the game)', hz({PC1D: PC1D_HZ}))
show('pC1d 220 (aIPg3 needs this much)', hz({PC1D: 220}))    # the only committed source for the README's aIPg3 figure
back = show('aIPg1 100', hz({'aIPg1': 100}))
sag = show(f'SAG {SAG_HZ} (mating, not anger)', hz({SAG: SAG_HZ}))
base = show('nothing', hz({}))
b.silence([PC1D])                                                # the loop cut at pC1d
cut = show('aIPg1 100, pC1d silenced', hz({'aIPg1': 100}))
b.silence([PC1D], False)

# (d) the pre-registered negative: drive pC1d, then nothing, and watch 100 ms chunks of everything above.
after = {}
for hold, drv in ((500, 60), (500, PC1D_HZ), (2000, PC1D_HZ)):
    rows = []
    for s in SEEDS:
        _seed(s); b.rest()
        b.live_step({PC1D: drv}, hold)
        rows.append([b.live_step({}, 100)[ALL_IX].max() for _ in range(5)])
    after[(hold, drv)] = rows
print('\npersistence, loudest of aIPg1-4/pC1d/pC1e/DNa11 per 100 ms chunk after the drive stops (10 Hz = one spike):')
for (hold, drv), rows in after.items():
    for s, row in zip(SEEDS, rows):
        print(f'  {drv} Hz for {hold} ms, seed {s}: ' + '  '.join(f'{v:.0f} Hz' for v in row))

syn = lambda a, c: int(round(SYN[np.isin(SRC, b.groups[a]) & np.isin(b.post, b.groups[c])].sum()))
print('synapses: ' + ', '.join(f'{a} -> {c} {syn(a, c):+d}' for a, c in (
    (PC1D, 'aIPg1'), (PC1D, 'aIPg2'), (PC1D, 'aIPg3'), (PC1D, 'aIPg4'), ('aIPg1', PC1D), (PC1D, 'DNa11'),
    (PC1D, 'pC1e'), ('aIPg1', 'aIPg2'), ('aIPg1', 'DNa11'), (SAG, 'aIPg1'), (SAG, PC1D))))

# What drives pC1d itself, and why its rate has to be a rule: the split by synapse count is even, but every one of its
# strongest inputs is inhibitory, so nothing in here is a plausible "provocation" drive.
into = np.isin(b.post, b.groups[PC1D])
pos, neg = SYN[into & (SYN > 0)].sum(), SYN[into & (SYN < 0)].sum()
ty = np.empty(b.n, object)
for t, ix in b.groups.items():
    ty[ix] = t
per = {}
for cell, n in zip(SRC[into], SYN[into]):
    per[cell] = per.get(cell, 0.0) + n
top = sorted(per.items(), key=lambda kv: -abs(kv[1]))[:8]
print(f'\npC1d input: {pos:+.0f} excitatory, {neg:+.0f} inhibitory ({100 * -neg / (pos - neg):.1f}% inhibitory), '
      'strongest eight inputs ' + ', '.join(f'{ty[c] or "unlabeled"} {n:+.0f}' for c, n in top))

a1 = all(d['aIPg1'] >= 8 and d['aIPg2'] >= 15 for d in drive)
a2 = all(k[PC1D] >= 30 for k in back)
spec = all(all(s[t] == 0 for t in AIPG) and s['pC1a'] >= 25 for s in sag)   # registered: *every* aIPg stays at 0
c = all(k['aIPg2'] == 0 and k['DNa11'] == 0 for k in cut) and all(k['aIPg2'] > 0 for k in back)
d = all(max(row[1:]) <= 10 for rows in after.values() for row in rows)
assert all(x[t] == 0 for x in base for t in SHOW), ('the brain is not silent with no input', base)
assert all(x['aIPg4'] == 0 for r in (drive, back, sag, cut) for x in r), ('the headline limitation moved: aIPg4 fired', drive, back)
# the registered falsifier: (a) or (c) failing in 2 of 3 seeds, all three halves of (a) included
bad = max(sum(x['aIPg1'] < 8 for x in drive), sum(x['aIPg2'] < 15 for x in drive),
          sum(x[PC1D] < 30 for x in back), sum(x['aIPg2'] > 0 for x in cut)) >= 2
print('\n(a) pC1d 60 -> aIPg1 ' + '/'.join(f'{x["aIPg1"]:.0f}' for x in drive) + ' Hz, aIPg2 '
      + '/'.join(f'{x["aIPg2"]:.0f}' for x in drive) + '; aIPg1 100 -> pC1d '
      + '/'.join(f'{x[PC1D]:.0f}' for x in back) + ' Hz -> ' + ('PASS' if a1 and a2 else 'FAIL'))
print(f'(b) SAG {SAG_HZ}: every aIPg (1-4) at 0 Hz while pC1a ' + '/'.join(f'{x["pC1a"]:.0f}' for x in sag)
      + ' Hz (pC1d itself reaches ' + '/'.join(f'{x[PC1D]:.0f}' for x in sag)
      + ' Hz indirectly: SAG -> pC1d is 0 synapses) -> ' + ('PASS' if spec else 'FAIL'))
print('(c) pC1d silenced: aIPg1 100 -> aIPg2 ' + '/'.join(f'{x["aIPg2"]:.0f}' for x in cut) + ', DNa11 '
      + '/'.join(f'{x["DNa11"]:.0f}' for x in cut) + ' Hz (was ' + '/'.join(f'{x["aIPg2"]:.0f}' for x in back)
      + ' and ' + '/'.join(f'{x["DNa11"]:.0f}' for x in back) + ') -> ' + ('PASS' if c else 'FAIL'))
print('(d) NEGATIVE, as registered: past the first 100 ms chunk the loudest cell is at most '
      + '/'.join(f'{max(max(row[1:]) for row in rows):.0f}' for rows in after.values())
      + ' Hz (60/500, 100/500, 100/2000 Hz-ms) -> ' + ('PASS: the loop holds nothing' if d else
      'FAIL: something persists, which this model has no mechanism for'))
print(('FALSIFIED: ' if bad else 'not falsified; ') + ('PASS' if a1 and a2 and spec and c and d and not bad else 'FAIL'))
