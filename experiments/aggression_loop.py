"""Item 24: a state that outlives the provocation? The one reciprocal edge, pC1d <-> aIPg1.

Deutsch et al. 2020 (eLife 9:e59502) and Schretter, Aso, Robie et al. 2020 (eLife 9:e58942): pC1d is the top
presynaptic input to the aIPg aggression neurons and "reciprocal connectivity was observed between pC1d and aIPg
type 1 neurons". Activating aIPg kept females fighting "for tens of seconds post-stimulation". experiments/aggression.py
(item 19) already settled the feed-forward half and registered the negative that NOTHING in this brain stays above
10 Hz once a pC1d drive stops, so the game's lasting anger is a decay rule (lab.ANGER_SECONDS), not wiring.

What is new here is the LOOP ITSELF. In v783 pC1d -> aIPg1 is +377 synapses and aIPg1 -> pC1d +179 - the only
genuinely reciprocal edge in the group (aIPg2's return is +10). So the question item 19 did not ask: with pC1d held
at a weak tonic rate, is the recurrence load-bearing, and is there any bias setting at which the loop LATCHES?

PREDICTION, registered before measuring (seeds 4, 5, 6; each clause 3/3 unless stated). The bias on pC1d alone is
tonic_mv(12 Hz) ~ 1.02 * V_TH, a slow current standing in for a state, not a stimulus; everything runs against a
Poisson background (mind.IDLE_HZ on every central cell, mind.py's idle rule) so no run is deterministic:
  (a) LOOP GAIN IS REAL: cutting the aIPg1 -> pC1d return edge (cut_edge, both cells left firing) or silencing
      aIPg1 drops pC1d's mean rate by >= 40%. The recurrence carries the rate; it is not feed-forward drive.
  (b) NECESSITY DOWNSTREAM: DNa11 fires >= 8 Hz with the loop whole and 0-1 Hz with the return cut.
  (c) SPECIFICITY: cutting aIPg2's return instead (+10 synapses) changes pC1d by <= 10%, so (a) belongs to the
      aIPg1 edge and is not "any aIPg perturbation".
  (d) PRE-REGISTERED NEGATIVE, the heart of the item: there is NO bistable window. A state counts as PERSISTENT
      only if, after the provoking drive is removed, it (i) stays >= 10 Hz with the loop whole AND (ii) collapses
      below 10 Hz when the aIPg1 -> pC1d edge is cut. Clause (ii) is what makes this honest: a bias that is simply
      supra-threshold keeps the cells firing with the loop cut too, which is self-firing, not a latch. Sweeping the
      bias 0.90-1.10 * V_TH, PREDICT no setting satisfies both: below threshold the state decays within ~150 ms,
      above it the bias alone fires the cells.
FALSIFIED if a genuine bistable window is found - that would be a positive finding, that the connectome's own gain
latches, and should be reported as one. Also falsified if (a) fails in 2 of 3 seeds.

(a)-(c) are about GAIN, which is the connectome's. (d) is about PERSISTENCE, which in this model can only be a
rule: it has fast synapses and no neuromodulation. (a) is re-run with the background off and at 10x IDLE_HZ, so
the conclusion cannot be an artefact of the background.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\aggression_loop.py      (a few minutes)

RESULT: see the table this prints, and Readme.md, "The science, and its limits".
"""
import numpy as np

import mind
from brain import super_classes
from fastbrain import FastBrain, V_TH, W_SYN, _seed, tonic_mv
from lab import DN1A_TONIC_HZ, PC1D

SEEDS = (4, 5, 6)
DN = 'DNa11'
SHOW = (PC1D, 'aIPg1', 'aIPg2', DN)
BIAS = tonic_mv(12)                      # the slow bias on pC1d alone: 12 Hz by itself, ~1.02 * V_TH
MS = 1000
RET = (['aIPg1'], [PC1D])                # the return edge under test

b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')
b.set_bias(b.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))            # the game's brain, as sim.py sets it
b.live_start([PC1D, 'aIPg1'])
# Poisson background, so nothing here is deterministic: mind.IDLE_HZ on every central cell, appended as extra live
# targets exactly as mind.Mind.trials does (they keep their refractory period; live_start's own targets do not).
idle = np.setdiff1d(np.flatnonzero(np.isin(super_classes(b.ids), mind.CENTRAL)), b.targets)
IDLE = slice(len(b.targets), len(b.targets) + len(idle))
b.targets = np.concatenate([b.targets, idle])
SRC = np.repeat(np.arange(b.n), np.diff(b.ptr))                  # presynaptic cell of every synapse (clock_ring.py)
SYN = b.w0 / W_SYN                                               # signed synapse counts (model sign)
syn = lambda a, c: int(round(SYN[np.isin(SRC, b.groups[a]) & np.isin(b.post, b.groups[c])].sum()))
print('synapses (signed): ' + ', '.join(f'{a} -> {c} {syn(a, c):+d}' for a, c in (
    (PC1D, 'aIPg1'), ('aIPg1', PC1D), (PC1D, 'aIPg2'), ('aIPg2', PC1D), ('aIPg1', 'DNa11'), (PC1D, 'DNa11'))))


def step(rates, ms, bg=mind.IDLE_HZ):
    return b.live_step(rates, ms, extra=(IDLE, bg))


def hz(rates, bias=BIAS, ms=MS, bg=mind.IDLE_HZ):
    """Per seed: mean Hz of each SHOW type over ms, with `bias` mV on pC1d."""
    out = []
    for s in SEEDS:
        _seed(s)
        b.rest()
        b.set_bias(b.groups[PC1D], bias)
        r = step(rates, ms, bg)
        out.append({t: r[b.groups[t]].mean() for t in SHOW})
    b.set_bias(b.groups[PC1D], 0.0)
    return out


def show(name, res):
    print(f'{name:30s} ' + '  '.join(f'{t} ' + '/'.join(f'{o[t]:.1f}' for o in res) for t in SHOW), flush=True)
    return res


# ---- (a)-(c): is the recurrence load-bearing, and is it this edge?
print(f'\nmean Hz per seed {SEEDS}, {MS} ms, bias {BIAS:.2f} mV on pC1d alone ({BIAS / V_TH:.2f} x V_TH):')
whole = show('loop whole', hz({}))
b.cut_edge(*RET)
retcut = show('aIPg1 -> pC1d cut', hz({}))
b.cut_edge(*RET, on=False)
b.silence(['aIPg1'])
sil = show('aIPg1 silenced', hz({}))
b.silence(['aIPg1'], False)
b.cut_edge(['aIPg2'], [PC1D])
a2cut = show('aIPg2 -> pC1d cut (control)', hz({}))
b.cut_edge(['aIPg2'], [PC1D], on=False)
nobias = show('no bias (background only)', hz({}, bias=0.0))

# the background is not doing the work: (a) again with it off and at 10x
print('\nbackground check (same two conditions, IDLE_HZ x0 and x10):')
arte = {}
for k, bg in (('x0', 0.0), ('x10', 10 * mind.IDLE_HZ)):
    w = show(f'loop whole, idle {k}', hz({}, bg=bg))
    b.cut_edge(*RET)
    c = show(f'aIPg1 -> pC1d cut, idle {k}', hz({}, bg=bg))
    b.cut_edge(*RET, on=False)
    arte[k] = (w, c)

# ---- (d) the pre-registered negative: sweep the bias for a bistable window.
# PERSISTENT means both halves: the state stays up after the 500 ms provocation is removed AND it dies when the
# aIPg1 -> pC1d edge is cut. Only then is it the loop holding it and not the bias firing the cells by itself.
FRAC = (0.90, 0.94, 0.98, 1.00, 1.02, 1.06, 1.10)
sweep = {}
for frac in FRAC:
    for cut in (False, True):
        if cut:
            b.cut_edge(*RET)
        rows = []
        for s in SEEDS:
            _seed(s)
            b.rest()
            b.set_bias(b.groups[PC1D], frac * V_TH)
            step({PC1D: 100}, 500)                                   # the provocation
            rows.append([step({}, 100)[np.concatenate([b.groups[t] for t in SHOW])].max() for _ in range(5)])
        b.set_bias(b.groups[PC1D], 0.0)
        if cut:
            b.cut_edge(*RET, on=False)
        sweep[(frac, cut)] = rows
print('\n(d) bias sweep: loudest of pC1d/aIPg1/aIPg2/DNa11 per 100 ms chunk after the drive stops (10 Hz = one spike):')
for frac in FRAC:
    for cut in (False, True):
        for s, row in zip(SEEDS, sweep[(frac, cut)]):
            print(f'  {frac:.2f} x V_TH, {"cut   " if cut else "whole "} seed {s}: '
                  + '  '.join(f'{v:3.0f} Hz' for v in row))

# late = the last 300 ms after the drive, so a tail that is merely decaying does not count as a state
late = lambda frac, cut: min(max(row[2:]) for row in sweep[(frac, cut)])
window = [f for f in FRAC if late(f, False) >= 10 and late(f, True) < 10]

drop = lambda res: 1 - np.array([x[PC1D] for x in res]) / np.array([x[PC1D] for x in whole])
a = all(drop(retcut) >= 0.40) and all(drop(sil) >= 0.40)
bb = all(x['DNa11'] >= 8 for x in whole) and all(x['DNa11'] <= 1 for x in retcut)
c = all(abs(drop(a2cut)) <= 0.10)
assert all(x[t] < 1 for x in nobias for t in SHOW), ('the background alone is not quiet', nobias)
pct = lambda res: '/'.join(f'{100 * v:+.0f}%' for v in drop(res))
print(f'\n(a) pC1d {"/".join(f"{x[PC1D]:.1f}" for x in whole)} Hz whole -> '
      f'{"/".join(f"{x[PC1D]:.1f}" for x in retcut)} with the return edge cut ({pct(retcut)}), '
      f'{"/".join(f"{x[PC1D]:.1f}" for x in sil)} with aIPg1 silenced ({pct(sil)}) -> ' + ('PASS' if a else 'FAIL'))
print(f'(b) DNa11 {"/".join(f"{x[DN]:.1f}" for x in whole)} Hz whole -> '
      f'{"/".join(f"{x[DN]:.1f}" for x in retcut)} cut -> ' + ('PASS' if bb else 'FAIL'))
print(f'(c) aIPg2 -> pC1d cut moves pC1d by {pct(a2cut)} -> ' + ('PASS' if c else 'FAIL'))
print('(d) NEGATIVE, as registered: ' + ('PASS: no bistable window. Every setting either decays after the drive or '
      'keeps firing with the loop cut (the bias alone), so the loop latches nothing'
      if not window else f'FALSIFIED, and this is a POSITIVE finding: a genuine bistable window at {window} x V_TH'))
bad = max(sum(drop(retcut) < 0.40), sum(drop(sil) < 0.40)) >= 2
print(('FALSIFIED: ' if bad or window else 'not falsified; ')
      + ('PASS' if a and bb and c and not window and not bad else 'FAIL'))
