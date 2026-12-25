"""Item 24: a state that outlives the provocation? The one reciprocal edge, pC1d <-> aIPg1.

Deutsch et al. 2020 (eLife 9:e59502) and Schretter, Aso, Robie et al. 2020 (eLife 9:e58942): pC1d is the top
presynaptic input to the aIPg aggression neurons and "reciprocal connectivity was observed between pC1d and aIPg
type 1 neurons". Activating aIPg kept females fighting "for tens of seconds post-stimulation". experiments/aggression.py
(item 19) already settled the feed-forward half and registered the negative that NOTHING in this brain stays above
10 Hz once a pC1d drive stops, so the game's lasting anger is a decay rule (lab.ANGER_SECONDS), not wiring.

What is new here is the LOOP ITSELF. In v783 pC1d -> aIPg1 is +377 synapses and aIPg1 -> pC1d +179 - the only
genuinely reciprocal edge in the group (aIPg2's return is +10). So the question item 19 did not ask: with pC1d held
at a weak tonic rate, is the recurrence load-bearing, and is there any bias setting at which the loop LATCHES?

PREDICTION, registered before measuring (seeds 4, 5, 6; each clause 3/3 unless stated). The bias is
tonic_mv(12 Hz) ~ 1.02 * V_TH, a slow current standing in for a state, not a stimulus; everything runs against a
Poisson background of mind.IDLE_HZ on EVERY central cell, pC1d and aIPg1 - the two cells measured - included, so no
run is deterministic. (mind.py's own idle rule is narrower: mind.Mind.trials puts the background on self.central,
central cells in hemilineage groups of >= 5, and skips any cell that already carries a drive. This is the wider set,
deliberately: a measured cell with no noise of its own would be the quietest thing in the brain.)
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

DEVIATION from what was registered, and it is not a free parameter: the clauses were registered with the bias on
pC1d ALONE. That operating point is empty - pC1d biased to 12 Hz leaves aIPg1 at 0.0/0.0/0.1 Hz (measured, 3/3,
and pC1d then reads 14.0/9.5/13.0, the same as with aIPg1 silenced outright), so
there is no loop to cut and every condition reads identically. The bias therefore goes on BOTH loop cells, which is
the pilot's own setting: each sits near threshold, and the question is what the recurrence between them adds. The
thresholds in (a)-(d) are unchanged.

(a)-(c) are about GAIN, which is the connectome's. (d) is about PERSISTENCE, which in this model can only be a
rule: it has fast synapses and no neuromodulation. (a) is re-run with the background off and at 10x IDLE_HZ, so
the conclusion cannot be an artefact of the background.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\aggression_loop.py      (about 10 min)

RESULT (seeds 4-6, mean Hz per type; the table this prints has it all):
  (a) PASS. pC1d 51.0/45.5/46.0 Hz with the loop whole, 12.5/9.5/13.0 with the aIPg1 -> pC1d edge cut and
      14.0/9.5/13.0 with aIPg1 silenced - -75/-79/-72% in 3/3, and the edge cut and the silencing agree to within
      1.5 Hz, so it is that edge and not the cell. aIPg1 43.4/39.0/39.3 -> 17.9/16.6/20.3. Three quarters of pC1d's
      rate here is recurrence: the GAIN is the connectome's.
  (b) FAIL as registered, by 1 Hz, with the direction right: DNa11 12.5/12.5/11.5 Hz whole (>= 8 as registered)
      but 2.0/1.0/1.5 Hz cut, not the 0-1 registered. It cannot go silent - aIPg1 -> DNa11 is 0 synapses, so DNa11
      hangs off pC1d (+215), which still fires 9.5-14 Hz on its own bias. A 6-13x fall, not an off switch (and the
      13x is seed 5's, 12.5 Hz over a 1.0 Hz denominator, i.e. two spikes, so read it as 6-8x and a noisy seed).
  (c) FAIL, and the clause was below this simulation's resolution as written: cutting aIPg2 -> pC1d (+10 synapses)
      moves pC1d -12/+10/+12%, but the whole-loop condition itself spreads 45.5-51.0 Hz (12%) over the three seeds
      and the three moves do not even share a sign, so a 10% per-seed threshold cannot be met by anything. On the
      3-seed mean it is +3.4% against the aIPg1 edge's -75%. That is the honest reading: no effect comparable to
      the aIPg1 edge was seen here, which is weaker than "the specificity holds" - three seeds this noisy cannot
      show that a 10% effect is absent. The clause is underpowered, not passed.
  (d) PASS, on the registered test and on the amended one. Provoked, the loop is still up in the last 300 ms of the
      half second after the drive at 1.00-1.10 x V_TH in 3/3 seeds - but at every one of those the cut condition is
      itself at 14-33 Hz (peak 36), the bias firing the cells, which is exactly what clause (ii) is for. Below 1.00 the state
      does not survive in 3/3: at 0.94 and 0.98 seeds 4 and 6 hold 40-51 Hz while seed 5 falls out of it by itself
      and reads 0. So nothing meets both registered clauses and the registered negative stands on its own.
      The QUIET control, which was NOT registered, says why. With NO provocation ever the same bias climbs to the
      same state at 0.98-1.10 x V_TH - every bias at which the provoked loop stays up, and one more. And a seed
      that has reached the up-state falls back out of it mid-run at six of the seven biases (seed 5 at 0.90-1.02,
      seed 4 at 1.06; at 1.10 it is the unprovoked run that does it). ONE high fixed point that noise alone finds
      and noise alone leaves, not two states; no setting remembers a provocation.
  Background: the (a) result is not an artefact of it. With the background off the same two conditions read
  56.5 -> 14.0 Hz (-75%, and bit-identical across seeds, which is the point of having one). At 10x IDLE_HZ the
  up-state largely collapses - the whole loop reads 23.0/6.0/6.0 against 10.0/2.5/9.0 cut - so a ~57% gap survives
  on seeds 4 and 5 and reverses on seed 6. How much gain you measure depends on how loud the background is; that
  there is gain does not.
  So: the loop's gain is real and this brain's; its persistence is not. lab.ANGER_SECONDS stays a rule.
"""
import numpy as np

import mind
from brain import super_classes
from fastbrain import FastBrain, V_TH, W_SYN, _seed, tonic_mv
from lab import DN1A_TONIC_HZ, PC1D

SEEDS = (4, 5, 6)
DN = 'DNa11'
SHOW = (PC1D, 'aIPg1', 'aIPg2', DN)
BIAS = tonic_mv(12)                      # the slow bias on the loop cells: 12 Hz each by itself, ~1.02 * V_TH
MS = 1000
RET = (['aIPg1'], [PC1D])                # the return edge under test

b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')
b.set_bias(b.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))            # the game's brain, as sim.py sets it
b.live_start([PC1D, 'aIPg1'])
LOOP = np.concatenate([b.groups[PC1D], b.groups['aIPg1']])       # the two cells the bias holds near threshold
# Poisson background, so nothing here is deterministic: mind.IDLE_HZ on EVERY central cell, the two measured cells
# included. mind.py's idle rule is narrower - mind.Mind.trials applies it to self.central (central AND hemilineage
# group >= 5) and skips cells that already carry a drive - so this is the wider set, and an earlier version of this
# file left pC1d and aIPg1, the cells it measures, with no background at all. The cells live_start already drives
# keep their own slot; the rest are appended (appended cells keep their refractory period, live_start's do not).
idle = np.setdiff1d(np.flatnonzero(np.isin(super_classes(b.ids), mind.CENTRAL)), b.targets)
b.targets = np.concatenate([b.targets, idle])
ALL = np.arange(len(b.targets))                                  # every slot gets the background ...
QUIET = ALL[~np.isin(b.targets, b.groups[PC1D])]                 # ... except pC1d while it is being provoked
SRC = np.repeat(np.arange(b.n), np.diff(b.ptr))                  # presynaptic cell of every synapse (clock_ring.py)
SYN = b.w0 / W_SYN                                               # signed synapse counts (model sign)
syn = lambda a, c: int(round(SYN[np.isin(SRC, b.groups[a]) & np.isin(b.post, b.groups[c])].sum()))
print('synapses (signed): ' + ', '.join(f'{a} -> {c} {syn(a, c):+d}' for a, c in (
    (PC1D, 'aIPg1'), ('aIPg1', PC1D), (PC1D, 'aIPg2'), ('aIPg2', PC1D), ('aIPg1', 'DNa11'), (PC1D, 'DNa11'))))


def step(rates, ms, bg=mind.IDLE_HZ):
    """`rates` provokes pC1d; every other central cell, aIPg1 included, gets bg Hz of Poisson background."""
    return b.live_step(rates, ms, extra=(QUIET if rates else ALL, bg))


def hz(rates, bias=BIAS, ms=MS, bg=mind.IDLE_HZ):
    """Per seed: mean Hz of each SHOW type over ms, with `bias` mV on the loop cells."""
    out = []
    for s in SEEDS:
        _seed(s)
        b.rest()
        b.set_bias(LOOP, bias)
        r = step(rates, ms, bg)
        out.append({t: r[b.groups[t]].mean() for t in SHOW})
    b.set_bias(LOOP, 0.0)
    return out


def show(name, res):
    print(f'{name:30s} ' + '  '.join(f'{t} ' + '/'.join(f'{o[t]:.1f}' for o in res) for t in SHOW), flush=True)
    return res


# ---- (a)-(c): is the recurrence load-bearing, and is it this edge?
# Measured: pC1d 51.0/45.5/46.0 Hz whole -> 12.5/9.5/13.0 with the return edge cut (-75/-79/-72%, 3/3) and
# 14.0/9.5/13.0 with aIPg1 silenced outright - the edge and the cell agree to 1.5 Hz, so the loss is that one
# projection. The aIPg2 control (+10 synapses) moves pC1d no further than the three seeds move among themselves.
print(f'\nmean Hz per seed {SEEDS}, {MS} ms, bias {BIAS:.2f} mV on pC1d and aIPg1 ({BIAS / V_TH:.2f} x V_TH):')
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
for k, bg in (('x0', 0.0), ('x10', 10 * mind.IDLE_HZ)):
    show(f'loop whole, idle {k}', hz({}, bg=bg))
    b.cut_edge(*RET)
    show(f'aIPg1 -> pC1d cut, idle {k}', hz({}, bg=bg))
    b.cut_edge(*RET, on=False)

# ---- (d) the pre-registered negative: sweep the bias for a bistable window.
# PERSISTENT means both halves: the state stays up after the 500 ms provocation is removed AND it dies when the
# aIPg1 -> pC1d edge is cut. Only then is it the loop holding it and not the bias firing the cells by itself.
# QUIET is the control the registered clause did not have and needs: at the same bias, with no provocation at all.
# Bistability means TWO states at one bias - up after a provocation, down without one. If the loop also climbs from
# nothing, the bias has a single high fixed point and the "persistence" remembers no provocation.
FRAC = (0.90, 0.94, 0.98, 1.00, 1.02, 1.06, 1.10)
WAYS = ('whole', 'cut', 'quiet')
sweep = {}
for frac in FRAC:
    for way in WAYS:
        if way == 'cut':
            b.cut_edge(*RET)
        rows = []
        for s in SEEDS:
            _seed(s)
            b.rest()
            b.set_bias(LOOP, frac * V_TH)
            step({PC1D: 100} if way != 'quiet' else {}, 500)         # the provocation (quiet: the same 500 ms, idle)
            # the state = the mean rate of the loop cells themselves. A max over cells is useless with a Poisson
            # background: one stray spike in 100 ms from any of 29 cells already reads 10 Hz.
            rows.append([step({}, 100)[LOOP].mean() for _ in range(5)])
        b.set_bias(LOOP, 0.0)
        if way == 'cut':
            b.cut_edge(*RET, on=False)
        sweep[(frac, way)] = rows
# Measured: the provoked loop is still up in 3/3 seeds only at 1.00-1.10 x V_TH, where the cut condition is itself
# at 14-33 Hz (the bias, not the loop); QUIET reaches the same 45-60 Hz at 0.98-1.10 having never been provoked.
# Noise also knocks the loop back OUT mid-run at six of the seven biases. Nothing here holds a provocation.
print('\n(d) bias sweep: mean Hz of the loop cells (pC1d + aIPg1) per 100 ms chunk after the drive stops'
      ' (quiet: no drive ever):')
for frac in FRAC:
    for way in WAYS:
        for s, row in zip(SEEDS, sweep[(frac, way)]):
            print(f'  {frac:.2f} x V_TH, {way:6s} seed {s}: ' + '  '.join(f'{v:5.1f} Hz' for v in row))

# late(frac, way) is one number: over the last 300 ms after the drive (so a merely decaying tail is not a state),
# the LOUDEST of those three 100 ms chunks, then the QUIETEST of the three seeds. Read it as "up in at least one
# late chunk, in 3/3 seeds" - min over seeds because every clause here is 3/3, max over chunks because a state that
# flickers still counts as up, which is the lenient reading, i.e. the one that gives (d)'s negative the hardest time.
late = lambda frac, way: min(max(row[2:]) for row in sweep[(frac, way)])
held = [f for f in FRAC if late(f, 'whole') >= 10]           # provoked: still up when the drive is long gone
climb = [f for f in FRAC if late(f, 'quiet') >= 10]          # unprovoked: gets there anyway, which is the control
up = [f for f in held if late(f, 'cut') < 10]                # ... and the return edge is holding it: REGISTERED
window = [f for f in up if f not in climb]                   # ... and ONLY after a provocation: AMENDED

drop = lambda res: 1 - np.array([x[PC1D] for x in res]) / np.array([x[PC1D] for x in whole])
a = all(drop(retcut) >= 0.40) and all(drop(sil) >= 0.40)
bb = all(x[DN] >= 8 for x in whole) and all(x[DN] <= 1 for x in retcut)
c = all(abs(drop(a2cut)) <= 0.10)
# with no bias the background alone must not make the state: pC1d and aIPg1 silent, the rest a spike or two
assert all(x[t] < 2 for x in nobias for t in SHOW), ('the background alone is not quiet', nobias)
pct = lambda res: '/'.join(f'{-100 * v:+.0f}%' for v in drop(res))      # change in pC1d, so a fall is negative
print(f'\n(a) pC1d {"/".join(f"{x[PC1D]:.1f}" for x in whole)} Hz whole -> '
      f'{"/".join(f"{x[PC1D]:.1f}" for x in retcut)} with the return edge cut ({pct(retcut)}), '
      f'{"/".join(f"{x[PC1D]:.1f}" for x in sil)} with aIPg1 silenced ({pct(sil)}) -> ' + ('PASS' if a else 'FAIL'))
print(f'(b) DNa11 {"/".join(f"{x[DN]:.1f}" for x in whole)} Hz whole -> '
      f'{"/".join(f"{x[DN]:.1f}" for x in retcut)} cut -> ' + ('PASS' if bb else 'FAIL'))
spread = max(x[PC1D] for x in whole) / min(x[PC1D] for x in whole) - 1
print(f'(c) aIPg2 -> pC1d cut moves pC1d by {pct(a2cut)}, against a {100 * spread:.0f}% spread over seeds in the '
      f'whole-loop condition itself, and {-100 * np.mean(drop(a2cut)):+.1f}% on the 3-seed mean -> '
      + ('PASS' if c else 'FAIL (the registered 10% is below this simulation\'s own seed-to-seed noise)'))
# (d) gets TWO verdicts, because only one of them was registered: the quiet control is an amendment. They can
# disagree - an earlier version of this file, which left the two measured cells with no background of their
# own, passed only as amended - so both are printed from the data and neither is asserted on the other's name.
print(f'(d) provoked, the loop is still up at {held} x V_TH; the return edge is what holds it at {up}; '
      f'unprovoked, it climbs to the same state at {climb}.')
print('    AS REGISTERED (the two clauses as written: stays >= 10 Hz when the drive stops AND dies with the return '
      'edge cut) -> ' + (f'FALSIFIED at {up} x V_TH, and the registration says to report that as a POSITIVE finding'
                         if up else 'PASS: no setting satisfies both clauses - below 1.00 x V_TH the state does not '
                         'survive in 3/3 seeds, at and above it the cut condition is still firing on the bias alone'))
print('    AS AMENDED (the QUIET control, which was NOT registered) -> ' + (
    f'PASS: no bistable window. Unprovoked, the loop reaches the same up-state at {climb} x V_TH, which covers every '
    f'bias where the provoked loop stays up ({held}), so that state is ONE noisy fixed point and not two, and '
    f'nothing here remembers a provocation'
    if not window else f'FALSIFIED: a genuine bistable window at {window} x V_TH - up after a provocation, down '
    f'without one, dead with the return edge cut. A POSITIVE finding'))
bad = max(sum(drop(retcut) < 0.40), sum(drop(sil) < 0.40)) >= 2
print(f'registered: (a) {"PASS" if a else "FAIL"}  (b) {"PASS" if bb else "FAIL"}  (c) {"PASS" if c else "FAIL"}  '
      f'(d) {"FAIL" if up else "PASS"} as registered / {"FAIL" if window else "PASS"} amended; '
      + ('a falsifier FIRED' if bad or up else 'no falsifier fired')
      + (f' - (d) as registered, at {up} x V_TH; it is the unregistered quiet control, not the registered test, '
         f'that leaves the negative standing' if up and not window else ''))
# Guard what the item actually claims. (a)'s falsifier is "fails in 2 of 3 seeds", so that is what is asserted;
# `a` (3/3) only colours the printed verdict. (d) is asserted on the AMENDED test, which is the one that passes.
assert not bad, ('(a): the recurrence stopped carrying pC1d in 2 of 3 seeds', whole, retcut, sil)
assert not window, ('(d) amended: a bistable window - check the quiet control before believing it', window)
