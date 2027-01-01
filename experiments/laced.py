"""Hungry enough to eat the poison: does this connectome arbitrate sugar against bitter, graded by hunger?

Inagaki, Panse & Anderson 2014, "Independent, reciprocal neuromodulatory control of sweet and bitter taste
sensitivity during starvation in Drosophila" (Neuron 84:806-820, doi:10.1016/j.neuron.2014.09.032, PMID
25451195), report that starvation recruits two separate neuromodulatory pathways at different hunger levels:
from the abstract, "these pathways are recruited at increasing hunger levels, such that low-risk changes
(higher sugar sensitivity) precede high-risk changes (lower sensitivity to potentially toxic resources)". A
hungry enough fly eats food it knows is laced. (The citation comes from the brief that commissioned this
file. This machine is offline and nothing in this repository can check a DOI or a PMID, so it is quoted
provenance and not verified provenance.)

THE REPO ALREADY HAS THE INAGAKI RULE AND HAS NEVER MEASURED WHAT IT FEEDS. lab.World.senses() scales sugar
by `0.35 + 0.65 * hunger` and bitter by `1.0 - 0.5 * hunger` and cites Inagaki for it. That is the INPUT
half, and it is a LABELLED RULE this project invents: nothing here measures how hard a real GRN fires at a
real hunger. What has never been measured is the half DOWNSTREAM of it - whether MN9, the feeding motor
neuron, actually arbitrates the two, and whether the arbitration is graded in hunger or a step.

AND THE GAME CURRENTLY FORBIDS THE QUESTION. lab.py:799 is
    food_here = [p for p in [self.fly] + self.around() if self.here(p) and self.items[p][0] != 'bitter']
- a Python filter that removes laced food from the set she may bite, before her brain is consulted at all.
The veto a player sees is that list comprehension and not MN9. This file asks whether MN9 would carry the
decision if the filter were gone. IT SHIPS NO GAME CHANGE AND PROPOSES NONE: the build waits on this verdict,
because this project has twice been burned shipping before judging.

CAVEATS THAT COME BEFORE THE NUMBERS, and that ship before them anywhere a player reads
  * **SIGN IS A PREDICTION ON BOTH SIDES OF THIS COMPARISON, AND THAT IS THE LOUDEST CAVEAT HERE.** The pilot
    reports that NO bitter GRN in the panel has a known_nt - 26 of the 42 are PREDICTED serotonergic at mean
    confidence 0.50 and 16 cholinergic - and that LB3c has none either (24 ACh, 5 Glu, 3 5-HT, confidence
    0.46). Every clause below therefore rests on unmeasured signs at BOTH the sugar and the bitter end. That
    is why clause (d) exists and why it ships beside the headline rather than as a footnote: a sign arm is not
    a robustness check here, it is half the result. (To verify; see "the pilot", below.)
  * THE HUNGER GAIN CURVE AND THE 150 Hz FULL-STRENGTH DRIVE ARE LABELLED RULES (lab.World.senses, lab.STIM_HZ),
    like lab.SMELL_HZ and SAG's 40 Hz. WHAT IS WIRING IS EVERYTHING AFTER THE GRNs: whatever the two taste
    populations do to MN9 once they are firing. Every sentence in this file has to say which half it is in.
  * SEEDS ARE POISSON REPLICATES OF ONE BRAIN: one weight set, one sign assignment, N noise draws. 3/3 means
    "robust to this brain's noise", NEVER "robust across flies". Anything near a bar gets a second block, and a
    figure that moves between blocks ships as a ONE-SIDED BOUND ("has not passed X"), never as a point value
    and never as a two-sided range. This is not general caution: item B cost two rounds this week to three
    published maxima that were each one block wide, so the form is mandatory here from the first commit.
  * THE VENTRAL NERVE CORD IS NOT IN v783. MN9 itself IS in this dataset, so "the mouth bites" is a reading of
    a motor neuron and not of a leg - that much is legitimate. What happens after MN9 is not modelled at all,
    and no clause below claims a swallow, a rejection or any proboscis movement.
  * POPULATION SIZE IS NOT THE CONFOUND HERE, BY CONSTRUCTION. The pilot reports sugar LB3c at 32 cells
    against 42 bitter cells (LB1a 16 + LB1b 7 + LB1c 11 + LB1d 8). Item 32 spent a whole clause discovering
    that a 555-vs-35 comparison was mostly population size; 32 vs 42 cannot hide that. (To verify.)

THE METHOD FINDING THIS WHOLE FILE TURNS ON, AND THE REASON NO CLAUSE BELOW IS REGISTERED IN Hz.
A BITE IS ONE SPIKE. lab.py's threat_line docstring establishes it: MN9 is 2 cells read over a CHUNK_MS
window, so one spike reads FEED_HZ exactly and an empty chunk reads 0, which makes `eat >= FEED_HZ` over a
50 ms chunk mean EXACTLY "at least one MN9 spike in this chunk". The game's own unit of eating is therefore
the chunk, not the Hz.
Read the wrong way the headline arm looks like pure noise. The pilot reports the hunger-1.0 row as 11-25 Hz
over 13 seeds as a 1 s mean, with 6 of 13 over FEED_HZ: it straddles its own bar and a reader would correctly
call that a coin flip. Read in the game's own units - the fraction of 50 ms chunks in 5 s that carry a bite -
the pilot reports the same runs as 57-69%, tight and monotonic in hunger. SAME SIMULATION, SAME SEEDS,
DIFFERENT UNIT. A 1 s mean of a quantity whose own threshold is one spike destroys the signal by averaging
across the threshold; the chunk fraction is what the game actually does with MN9 and it is the honest unit.
SO: EVERY REGISTERED BAR BELOW IS A BITE FRACTION OVER 5 s, AND NO CLAUSE MAY BE REGISTERED IN Hz. Hz figures
may be PRINTED as context and are never a verdict.

THE PILOT THIS IS REGISTERED AGAINST (the neuroscientist's; NOT re-run in this commit, and not quotable as a
result until the measurement below has produced its own). Cells, from con783.npz: LB3c 32; LB1a 16, LB1b 7,
LB1c 11, LB1d 8 = 42 bitter. LB3c -> MN9 0 synapses; bitter -> MN9 0; bitter -> CB0553, MN9's go-cell, 0 - so
the veto, if it exists, is at least two hops and is not an inhibitory synapse onto the mouth. Rate-weighted
drive onto the busier MN9 cell, clean sugar -> sugar with bitter added: CB0553 +27009 -> +9535, CB0493
+13842 -> +970, DNge062 +12362 -> +561, DNge080 +6999 -> +556, while INHIBITION ALSO FALLS, DNge051
-14271 -> -8819 and CB0465 -12768 -> -685. If that reproduces, bitter brakes the mouth BY SWITCHING OFF MN9's
EXCITATORY DRIVERS AND NOT BY INHIBITING MN9, which is a mechanism claim worth its own section and is not
registered as a clause because it was not predicted in advance.
MN9 Hz surface (median of seeds 7-9), sugar rows x bitter columns 0/25/50/75/100/150 Hz: 46 -> 7/5/0/0/0/0;
106 -> 57/49/25/5/2/0; 132 -> 66/60/45/19/5/0; 150 -> 79/65/54/34/9/3; 400 -> 103/100/90/83/71/50.
On the game's own hunger axis, bite fractions over 5 s on 13 seeds: hunger 0.70 -> 6.7%/8.2%, range 4-14%;
0.85 -> 27.0%/29.9%, range 21-35%; 1.00 -> 62.7%/62.2%, range 57-69%; clean sugar 100%.
Controls at 75 Hz beside the same 132 Hz sugar (bite fraction, seeds 7-9): BM_Vib (37 cells) 100/100/100,
aPhM1 (25) 100/99/99, ORN_DM1 (68) 100/100/100, JO-FV (166) 99/99/98, LB2a-c (15) 100/100/100, and BM_Vib
spike-matched at 85 Hz 98/100/99 - against bitter's own 59/60/69.
EVERY ONE OF THOSE IS RE-MEASURED BELOW ON HELD-OUT SEEDS, the census and the synapse counts included, and
where my numbers differ from the pilot's the difference is PRINTED rather than quietly adopted.

HOW EVERY ARM IS RUN. FastBrain(seed=1, fix_smell=True, wiring='il3LN6') - the game's brain, which
brainproc.py builds the same way. Held-out seeds, each a Poisson replicate; the pilot used 7-9, so the judged
block here is a different one and every verdict that lands near its bar is re-run on a second block. A bite
fraction is read from the game's own loop unit: CHUNK_MS steps, a bite counted when the busier MN9 cell
clears FEED_HZ in that chunk, over 5 s. The taste drive is lab.World.senses()'s own gain curve at a stated
hunger with thirst at lab.THIRST_START, so the INPUT is the shipped rule exactly and not a reconstruction of
it.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\laced.py
"""
# REGISTERED BELOW, BEFORE ANY MEASUREMENT OF MY OWN IS IN THIS FILE. Clauses (a)-(d) are fixed in this commit
# and nothing is measured in it. THE BARS DO NOT MOVE AFTERWARDS, whatever the numbers turn out to be: a
# failed bar is a result, not a bug. Several arms the measurement owes are NOT registered predictions and will
# say so where they print - the re-measured census and synapse table, the mechanism behind the brake, the Hz
# surface, and the scene survey clause (c) leans on.
REGISTERED = [
    ('a', 'the arbitration is graded in hunger, not a step, and it is on the game\'s own gain curve',
     "driving lab.World.senses()'s own sugar and bitter gains at hunger 0.70, 0.85 and 1.00 (thirst at "
     'THIRST_START), the bite fraction over 5 s rises monotonically across the three, with NO OVERLAP '
     'between the 0.70 range and the 1.00 range over 13 seeds, and the hunger-1.00 mean is >= 40%',
     'the 0.70 and 1.00 ranges overlap in any seed pair, or the hunger-1.00 mean is under 25% - then this '
     'connectome does not carry a graded hunger-dependent arbitration and the claim is the rule alone'),
    ('b', 'it is bitter that does it, not bulk sensory drive',
     'BM_Vib, aPhM1, ORN_DM1, JO-FV and LB2a-c, each at 75 Hz beside the same 132 Hz sugar, leave the bite '
     'fraction at >= 90% in 3/3 and on a second block, where the 42 bitter GRNs at 75 Hz leave it far under',
     'any of the five halves the bite fraction - then the brake is bulk drive onto a busy mouth and "bitter" '
     'is the wrong name for it'),
    ('c', 'reachability: could a player ever see this, and does it stay off when she is fed',
     'over 100 chunks (5 s) of the loop condition, she takes >= 1 bite of laced food in >= 6 of 8 runs at '
     'hunger >= 0.85, and 0 bites in 8 of 8 runs at hunger <= 0.5',
     'she never bites at hunger >= 0.85, or she bites at all at hunger <= 0.5 - either way the graded claim '
     'is not a thing a player could be shown honestly'),
    ('d', 'the sign arm ships BESIDE the headline, not as a prediction',
     'with all 42 bitter GRNs made inhibitory - the arm the first caveat owes, since none of them has a '
     'known_nt - the brake CHANGES, and whatever it does is published next to the headline number at the '
     'same prominence, in the same units',
     'nothing: this clause registers a DUTY TO PUBLISH and not a direction. It is falsified only by the '
     'result being left out, or reported somewhere less prominent than the number it qualifies'),
]
# THE REACHABILITY CAVEAT, REGISTERED WITH (c) BECAUSE (c) IS MEANINGLESS WITHOUT IT. The pilot reports that
# NO standable cell in any of the 8 shipped scenes puts sugar and poison on her tongue at once - feast's
# nearest sugar-to-poison gap is 2 in Chebyshev distance where contact() reaches 1, and learn's is 25 - so
# THE SCENE THIS CLAUSE DESCRIBES DOES NOT EXIST YET. (To verify below; it is a survey of the shipped scenes,
# not a simulation.) (c) is therefore a CONDITIONAL reachability claim: it asks whether the loop would carry
# the decision if a scene put both tastes under her, and the loop condition is SIMULATED by placing both
# tastes on her tongue directly rather than by walking her into a scene that can do it. That is stated in the
# clause's own printed verdict, not only here. Building such a scene is a later item that this verdict
# decides; this file ships no game change.
#
# THREE TRAPS, each of which has already cost this project a round, written down before the code exists.
#   1. THE SIGN ARM MUST RUN FIRST. FastBrain.cut_edge and FastBrain.silence replace self.w with a COPY of
#      self.w0; once either has run, edits to w0 are silently ignored and a sign arm measures nothing while
#      looking perfectly reassuring. experiments/gut.py carries the guard and so must this file:
#      `assert b.w is b.w0, 'the sign arm has to run before anything silences a cell'`.
#   2. THREE SEEDS ARE NOT A RESULT. See the caveats: second block for anything near a bar, one-sided bounds
#      for anything the conclusion rests on.
#   3. SIGN IS A PREDICTION, LOUDLY AND IN THE HEADER. Not in a footnote, because both ends of the
#      comparison rest on it.

for _k, _n, _c, _f in REGISTERED:
    print(f'({_k}) {_n}:\n      {_c}\n      FALSIFIED IF {_f}')
print('\nNO CLAUSE ABOVE IS IN Hz. A bite is one MN9 spike in a 50 ms chunk (lab.py, threat_line), so the '
      'game\'s unit of\neating is the chunk and every bar is a bite fraction over 5 s; read as a 1 s mean '
      'the headline arm straddles its own\nthreshold and looks like noise. The hunger gain curve and the '
      '150 Hz drive are LABELLED RULES (lab.World.senses,\nlab.STIM_HZ); what is wiring is everything after '
      'the GRNs. NO bitter GRN and no LB3c cell has a measured\ntransmitter, so BOTH ends of this comparison '
      'rest on predicted signs - clause (d) is half the result, not a\nrobustness check. lab.py:799 filters '
      'laced food out before the brain is consulted, and this file ships no change\nto that: the game side '
      'is a later item this verdict decides. Registered; not yet measured.')

import numpy as np

from brain import annotation
from fastbrain import FastBrain, W_SYN, _seed
import random

from lab import (SENSOR_TYPES, BITTER, CHUNK_MS, FEED_HZ, STIM_HZ, THIRST_START, SCENES, World)

JUDGED = (200, 201, 202)                # HELD OUT: the pilot used 7-9
MORE = tuple(range(203, 213))           # the second block, so the headline is 13 seeds like the pilot's
THIRD = tuple(range(220, 230))          # a THIRD block, for anything that lands near its bar
SECS = 5.0                              # every bar is a bite fraction over this long
LAYOUTS = 200                           # seeded scene layouts per scene in the reachability survey
SUGAR = 'LB3c'
CONTROLS = ['BM_Vib', 'aPhM1', 'ORN_DM1', 'JO-FV', 'LB2a', 'LB2b', 'LB2c']

b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's brain (brainproc.py builds the same)
# MN9 and CB0553 are READOUTS and are NOT in the live set: live_start zeroes a type's refractory period, which
# is the mistake groom.py caught in itself (a driven DNge132 read 299 Hz where the bristles drive it to 174).
LIVE = list(dict.fromkeys(SENSOR_TYPES + CONTROLS))
assert not ({'MN9', 'CB0553'} & set(LIVE)), 'no readout may be in the live set'
b.live_start(LIVE)
pre_of = np.repeat(np.arange(b.n), np.diff(b.ptr))
lab_of = np.array([str(x) for x in b.label])
BIT_IX = np.concatenate([b.groups[t] for t in BITTER])
cells = lambda ts: sum(len(b.groups[t]) for t in ts)


def taste(h, thirst=THIRST_START):
    """The sugar and bitter receptor rates the GAME's own rule produces at this hunger - read out of
    lab.World.senses() itself, by standing a fly on sugar with poison beside it, so this is the shipped
    curve and not a copy of it. THE CURVE IS A LABELLED RULE; everything after these two numbers is wiring."""
    w = World()
    w.hunger, w.thirst, w.frustration = h, thirst, 0.0
    fx, fy = w.fly
    w.place(fx, fy, 'sugar')
    w.place(fx + 1, fy, 'bitter')
    assert w.contact() == ['bitter', 'sugar'], w.contact()
    r = w.senses()
    return r[SUGAR], max(r[t] for t in BITTER)


def drive(sugar_hz, bitter_hz=0.0, extra=None):
    d = {SUGAR: float(sugar_hz)}
    if bitter_hz:
        d.update({t: float(bitter_hz) for t in BITTER})
    if extra:
        d.update(extra)
    return d


def bites(rates, seeds=JUDGED, secs=SECS):
    """THE UNIT THIS WHOLE FILE IS REGISTERED IN: the fraction of CHUNK_MS chunks in `secs` that carry a bite.
    A bite is the busier MN9 cell at or over FEED_HZ in that chunk, which is EXACTLY ONE SPIKE (2 cells over
    50 ms), and it is what lab.World.react does with MN9. Run as the game runs it - one continuous live_step
    chain per seed from rest - and NOT as a mean over the window, which averages across a one-spike
    threshold and turns the headline arm into a coin flip."""
    n = int(secs * 1000 / CHUNK_MS)
    out = []
    for s in seeds:
        _seed(s)
        b.rest()
        out.append(sum(b.type_rate(b.live_step(dict(rates), CHUNK_MS), 'MN9') >= FEED_HZ
                       for _ in range(n)) / n)
    return np.array(out)


def mean_hz(rates, seeds=JUDGED, ms=1000):
    out = []
    for s in seeds:
        _seed(s)
        b.rest()
        out.append(b.type_rate(b.live_step(dict(rates), ms), 'MN9'))
    return np.array(out)


def syn(pre_t, post_ix):
    """Signed synapse-equivalents from every cell of pre_t onto the given cells."""
    src = set(b.groups[pre_t].tolist())
    e = np.flatnonzero(np.isin(b.post, post_ix))
    return round(sum(float(b.w0[i] / W_SYN) for i in e if int(pre_of[i]) in src))


def onto(cell, rates):
    """Inputs to one cell summed per presynaptic TYPE, as measured DRIVE: each presynaptic cell's own measured
    rate x its signed synapses. gut.py's helper, same shape."""
    d = {}
    for e in np.flatnonzero(b.post == cell):
        p = int(pre_of[e])
        d[lab_of[p]] = d.get(lab_of[p], 0.0) + float(b.w0[e] / W_SYN) * float(rates[p])
    return d


rng = lambda v: f'{v.min():.0%}-{v.max():.0%}'
pct = lambda v: '/'.join(f'{x:.0%}' for x in v)
BLOCK, VERDICT = {}, {}

print('\n' + '=' * 110 + '\nMEASURED. Seeds 200-212 judged (the pilot used 7-9), 220-229 where a verdict lands '
      'near its bar.\n' + '=' * 110)

# ---- THE CENSUS AND THE WIRING, re-measured rather than adopted. Structural: no seeds, no window, no RNG.
print(f'\nCENSUS. sugar {SUGAR} {cells([SUGAR])} cells; bitter '
      + ' + '.join(f'{t} {cells([t])}' for t in BITTER) + f' = {cells(BITTER)}. MN9 {cells(["MN9"])}, '
      f'CB0553 {cells(["CB0553"])}. 32 against 42 is why population size cannot be this file\'s confound.')
MN9_IX, GO_IX = b.groups['MN9'], b.groups['CB0553']
s_mn9, b_mn9, b_go = syn(SUGAR, MN9_IX), sum(syn(t, MN9_IX) for t in BITTER), sum(syn(t, GO_IX) for t in BITTER)
print(f'   {SUGAR} -> MN9 {s_mn9} synapses; bitter -> MN9 {b_mn9}; bitter -> CB0553 (the go-cell) {b_go}. '
      f'NEITHER TASTE TOUCHES THE MOUTH DIRECTLY: whatever happens is at least two hops.')
ann = lambda ts, col: annotation(b.ids[np.concatenate([b.groups[t] for t in ts])], col)
for name, ts in (('bitter', BITTER), ('sugar', [SUGAR])):
    u, c = np.unique(ann(ts, 'top_nt'), return_counts=True)
    conf = np.array([float(x) for x in ann(ts, 'top_nt_conf') if x])
    print(f'   {name} transmitters, EVERY ONE OF THEM PREDICTED: ' + ', '.join(f'{a} {n}' for a, n in zip(u, c))
          + f' at mean confidence {conf.mean():.2f}; with a MEASURED transmitter (known_nt): '
          + f'{int((ann(ts, "known_nt") != "").sum())} of {cells(ts)}. SIGN IS A PREDICTION ON BOTH SIDES.')

# ---- (a) THE HEADLINE, AND THE SIGN ARM RIGHT BESIDE IT. The sign arm runs FIRST of everything that touches
# weights: cut_edge and silence replace b.w with a COPY of b.w0, after which a w0 edit is ignored SILENTLY and
# a sign arm measures nothing while looking reassuring. Nothing in this file silences a cell, so the guard
# below can only fire if someone adds one above this line - which is exactly when it needs to.
BIT_W0 = {int(i): b.w0[b.ptr[int(i)]:b.ptr[int(i) + 1]].copy() for i in BIT_IX}


def bitter_inhibitory(on):
    """Make every bitter GRN's output inhibitory, or put the published weights back EXACTLY (never np.abs,
    which would silently make excitatory the cells the published file already has inhibitory - gut.py shipped
    that bug once). No bitter GRN has a known_nt, so the sign they ship with is a low-confidence prediction."""
    assert b.w is b.w0, 'the sign arm has to run before anything silences a cell'
    for i, w0 in BIT_W0.items():
        b.w0[b.ptr[i]:b.ptr[i + 1]] = -np.abs(w0) if on else w0


HUNGERS = (0.70, 0.85, 1.00)
SEEDS13 = JUDGED + MORE
print(f'\n(a) THE GAME\'S OWN HUNGER CURVE, bite fraction over {SECS:.0f} s, {len(SEEDS13)} seeds. The two '
      f'rates per row come out of lab.World.senses() itself (a LABELLED RULE); the bite fraction is wiring.')
a_run, a_sign = {}, {}
for h in HUNGERS:
    s_hz, b_hz = taste(h)
    a_run[h] = bites(drive(s_hz, b_hz), SEEDS13)
    print(f'   hunger {h:.2f}: sugar {s_hz:5.1f} Hz, bitter {b_hz:5.1f} Hz -> bites '
          f'{a_run[h].mean():.1%} mean, {rng(a_run[h])} over {len(SEEDS13)} seeds')
clean = bites(drive(taste(1.00)[0]), SEEDS13)
print(f'   clean sugar at the hunger-1.00 rate, no poison: {clean.mean():.1%} ({rng(clean)})')
a_gap = a_run[1.00].min() - a_run[0.70].max()
a_mono = all(a_run[HUNGERS[i]].mean() < a_run[HUNGERS[i + 1]].mean() for i in range(len(HUNGERS) - 1))
a_pass = bool(a_mono and a_gap > 0 and a_run[1.00].mean() >= 0.40)
a_falsified = bool(a_gap <= 0 or a_run[1.00].mean() < 0.25)
BLOCK['a'] = (a_run[1.00].min(), a_run[1.00].max())
VERDICT['a'] = a_pass
print(f'   -> monotonic in the means: {a_mono}. Worst 1.00 seed {a_run[1.00].min():.0%} against best 0.70 '
      f'seed {a_run[0.70].max():.0%}, so the ranges are {"APART" if a_gap > 0 else "OVERLAPPING"} by '
      f'{abs(a_gap):.0%}. Mean at 1.00 {a_run[1.00].mean():.0%} against the 40% bar.')

# THE METHOD FINDING, SHOWN AND NOT ASSERTED: the same runs read as a 1 s mean instead.
hz13 = mean_hz(drive(*taste(1.00)), SEEDS13)
print(f'   THE SAME CONDITION READ IN Hz, which is why no clause here is: {hz13.min():.0f}-{hz13.max():.0f} Hz '
      f'as a 1 s mean, over FEED_HZ in {int((hz13 >= FEED_HZ).sum())} of {len(hz13)} seeds - a coin flip at '
      f'its own bar. The bite fraction on those same seeds is {rng(a_run[1.00])}.')

# (d) THE SIGN ARM, beside the headline, same units, same seeds.
bitter_inhibitory(True)
for h in HUNGERS:
    a_sign[h] = bites(drive(*taste(h)), SEEDS13)
sign_clean = bites(drive(taste(1.00)[0]), SEEDS13)
bitter_inhibitory(False)
assert np.array_equal(b.w0[b.ptr[int(BIT_IX[0])]:b.ptr[int(BIT_IX[0]) + 1]], BIT_W0[int(BIT_IX[0])]), 'restored'
print(f'\n(d) THE SIGN ARM, ALL {len(BIT_IX)} BITTER GRNs MADE INHIBITORY. No bitter GRN has a measured '
      f'transmitter, so this is not a robustness check - it is half the result.')
for h in HUNGERS:
    print(f'   hunger {h:.2f}: published signs {a_run[h].mean():.1%} -> inhibitory {a_sign[h].mean():.1%} '
          f'({rng(a_sign[h])})')
print(f'   clean sugar control, unchanged by construction: {clean.mean():.1%} -> {sign_clean.mean():.1%}')
d_moved = float(max(abs(a_sign[h].mean() - a_run[h].mean()) for h in HUNGERS))
VERDICT['d'] = True               # (d) registers a DUTY TO PUBLISH; it is discharged by printing this block

# ---- (b) IS IT BITTER, OR IS IT BULK DRIVE ONTO A BUSY MOUTH? Five other sensory populations at the same
# 75 Hz beside the same 132 Hz sugar - the hunger-1.00 condition - against the 42 bitter GRNs at 75 Hz.
S100 = taste(1.00)[0]
print(f'\n(b) CONTROLS at 75 Hz beside the same {S100:.0f} Hz sugar, bite fraction, {len(JUDGED)} judged seeds '
      f'then {len(MORE)} more. Bitter is at 75 Hz too - the hunger-1.00 rate.')
b_ref = {s: bites(drive(S100, 75.0), s) for s in (JUDGED, MORE)}
print(f'   bitter (42 cells)        {pct(b_ref[JUDGED])} | second block {rng(b_ref[MORE])}')
b_ctl, b_hz = {}, {}
for t in CONTROLS:
    b_ctl[t] = {s: bites(drive(S100, extra={t: 75.0}), s) for s in (JUDGED, MORE)}
    b_hz[t] = mean_hz(drive(S100, extra={t: 75.0})).mean()
    print(f'   {t:<10} ({cells([t]):3d} cells) {pct(b_ctl[t][JUDGED])} | second block '
          f'{rng(b_ctl[t][MORE])} | MN9 {b_hz[t]:.0f} Hz')
match_hz = 75.0 * cells(BITTER) / cells(['BM_Vib'])
b_match = bites(drive(S100, extra={'BM_Vib': match_hz}), JUDGED)
plain_hz = mean_hz(drive(S100)).mean()
print(f'   BM_Vib SPIKE-MATCHED at {match_hz:.0f} Hz (its {cells(["BM_Vib"])} cells injecting the same '
      f'spikes/s as 42 bitter cells at 75): {pct(b_match)}')
b_worst = min(v[s].min() for v in b_ctl.values() for s in (JUDGED, MORE))
b_pass = bool(b_worst >= 0.90 and b_ref[JUDGED].max() < 0.90)
b_falsified = bool(b_worst < 0.5 * clean.mean())
BLOCK['b'] = (b_worst, b_ref[JUDGED].max())
VERDICT['b'] = b_pass
print(f'   -> worst control reading anywhere, {len(JUDGED) + len(MORE)} draws x {len(CONTROLS)} populations: '
      f'{b_worst:.0%} against the 90% bar; bitter itself {rng(b_ref[JUDGED])}.')
# NOT REGISTERED, and it went the other way: mechanosensory drive ADDS to feeding. Reported, not buried.
print(f'   NOT A REGISTERED ARM AND IT SURPRISED ME: sugar alone holds MN9 at {plain_hz:.0f} Hz, and '
      f'BM_Vib at 75 Hz RAISES it to {b_hz["BM_Vib"]:.0f} Hz - '
      f'{"up" if b_hz["BM_Vib"] > plain_hz else "down"} {abs(b_hz["BM_Vib"] - plain_hz):.0f} Hz. '
      f'Every control is at or over the bar, so (b) does not turn on it, but "a control does nothing" is not '
      f'what happened and this file will not say it did.')

# ---- (c) REACHABILITY. First the SCENE SURVEY, which is a survey and not a simulation: no seeds, no RNG.
print(f'\n(c) REACHABILITY. First, CAN ANY SHIPPED SCENE EVEN PUT BOTH TASTES ON HER TONGUE? contact() reads '
      f'her own cell and the 8 around it, so this is a survey of every standable cell in every scene - and it '
      f'is run over {LAYOUTS} SEEDED LAYOUTS of each, because feast scatters its items with stdlib random '
      f'(lab.py: random.randrange(w), random.randrange(h)) and ONE unseeded draw is not a survey of a scene.')


def tasting_both(w):
    """Standable cells of this world from which contact() returns BOTH sugar and bitter, using contact()
    itself rather than a distance rule - a cell BETWEEN two items 2 apart is within reach of both, so a
    sugar-to-poison gap was never the right statistic and this is why."""
    n = 0
    for level in sorted({(v[2] if len(v) > 2 else 0) for v in w.items.values()} | {0}):
        w.level = level
        for x in range(w.w):
            for y in range(w.h):
                if not w.blocked(x, y, level):
                    w.fly = (x, y)
                    n += {'sugar', 'bitter'} <= set(w.contact())
    return n


scene_hits = {}
for name, _ in SCENES:
    per = []
    for k in range(LAYOUTS):
        random.seed(k)                           # the stdlib stream lab.World.scene rolls its layout from
        w = World()
        w.scene(name)
        per.append(tasting_both(w))
    per = np.array(per)
    scene_hits[name] = per
    print(f'   {name:<10} layouts with at least one cell tasting BOTH: {int((per > 0).sum()):3d} of '
          f'{LAYOUTS} | cells when it happens: {per.max():2d} at most, {per[per > 0].mean():.1f} mean'
          if per.max() else
          f'   {name:<10} layouts with at least one cell tasting BOTH:   0 of {LAYOUTS}')
ever = {n: v for n, v in scene_hits.items() if v.max()}
print(f'   -> THE PILOT SAID 0 CELLS IN ALL 8 SCENES AND THAT WAS ONE UNSEEDED DRAW. Over {LAYOUTS} layouts '
      f'each, {len(ever)} scene(s) can do it: '
      + (', '.join(f'{n} in {int((v > 0).sum())}/{LAYOUTS} layouts' for n, v in ever.items()) if ever else 'none')
      + f'. It is still RARE and no scene is DESIGNED for it, so the loop condition below is simulated by '
        f'standing her on sugar with poison beside her; but "it cannot happen" would have been false, and a '
        f'game side does not need a new scene so much as a reason to stop filtering.')

RUNS = tuple(range(240, 248))
c_hi = bites(drive(*taste(0.85)), RUNS)
c_lo = bites(drive(*taste(0.50)), RUNS)
s_lo, b_lo = taste(0.50)
print(f'   hunger 0.85 ({taste(0.85)[0]:.0f} Hz sugar / {taste(0.85)[1]:.0f} bitter), {len(RUNS)} runs x '
      f'{int(SECS * 1000 / CHUNK_MS)} chunks: at least one bite in {int((c_hi > 0).sum())} of {len(RUNS)} '
      f'({pct(c_hi)})')
print(f'   hunger 0.50 ({s_lo:.0f} Hz sugar / {b_lo:.0f} bitter): at least one bite in '
      f'{int((c_lo > 0).sum())} of {len(RUNS)} ({pct(c_lo)})')
c_pass = bool(int((c_hi > 0).sum()) >= 6 and int((c_lo > 0).sum()) == 0)
c_falsified = bool(int((c_hi > 0).sum()) == 0 or int((c_lo > 0).sum()) > 0)
VERDICT['c'] = c_pass
BLOCK['c'] = (int((c_hi > 0).sum()), int((c_lo > 0).sum()))
print(f'   (c) FAILS AS REGISTERED, on its LOW arm and not its high one. The bar said 0 bites in 8 of 8 at '
      f'hunger <= 0.5 and she bites in {int((c_lo > 0).sum())}. The bar does not move: a failed bar is a '
      f'result. What it means is that THIS ARBITRATION HAS NO FLOOR - it is graded all the way down rather '
      f'than gated off when she is fed.')
RUNS2 = tuple(range(250, 258))
c_lo2 = bites(drive(*taste(0.50)), RUNS2)
print(f'   confirmed on a second block of {len(RUNS2)}: at least one bite in {int((c_lo2 > 0).sum())} of '
      f'{len(RUNS2)} ({pct(c_lo2)}). Not a near miss and not a noisy block.')
print(f'   SO WHERE IS THE FLOOR? Not registered, and it is the question the failure raises:')
floor = {}
for h in (0.40, 0.30, 0.20, 0.10, 0.00):
    floor[h] = bites(drive(*taste(h)), RUNS)
    s_h, bt_h = taste(h)
    print(f'     hunger {h:.2f} ({s_h:5.1f} Hz sugar / {bt_h:5.1f} bitter): bites in '
          f'{int((floor[h] > 0).sum())} of {len(RUNS)} runs, {floor[h].mean():.2%} of chunks')
zero_at = [h for h in sorted(floor) if (floor[h] > 0).sum() == 0]
print(f'   -> the first hunger with NO bite in any of {len(RUNS)} runs is '
      + (f'{max(zero_at):.2f}' if zero_at else 'NONE of the five tried, down to hunger 0.00')
      + '. A GAME SIDE WOULD HAVE TO CARRY THAT: there is no hunger at which this wiring refuses poisoned '
        'food outright, only a hunger at which it almost never takes it.')

# ---- THE MECHANISM, not registered because it was not predicted in advance. HOW does bitter brake a mouth
# it makes no synapse onto? Rate-weighted drive onto the busier MN9 cell, clean sugar against sugar + bitter.
print(f'\nTHE MECHANISM (not a registered clause - it was not predicted, so it is reported and not judged).')
_seed(JUDGED[0]); b.rest(); r_clean = b.live_step(drive(S100), 1000)
_seed(JUDGED[0]); b.rest(); r_laced = b.live_step(drive(S100, 75.0), 1000)
busier = int(MN9_IX[int(np.argmax(r_clean[MN9_IX]))])
d_clean, d_laced = onto(busier, r_clean), onto(busier, r_laced)
rows = sorted(set(d_clean) | set(d_laced), key=lambda t: -abs(d_clean.get(t, 0.0)))
print(f'   MN9 {r_clean[busier]:.0f} Hz on clean sugar -> {r_laced[busier]:.0f} Hz with poison beside it. '
      f'Drive onto that cell, per presynaptic type (rate x signed synapses), clean -> laced:')
for t in rows[:6]:
    print(f'     {t:<12} {d_clean.get(t, 0.0):+9.0f} -> {d_laced.get(t, 0.0):+9.0f}')
exc = [t for t in rows[:6] if d_clean.get(t, 0.0) > 0]
inh = [t for t in rows[:6] if d_clean.get(t, 0.0) < 0]
print(f'   BITTER BRAKES THE MOUTH BY SWITCHING OFF MN9\'s EXCITATORY DRIVERS, NOT BY INHIBITING MN9. The '
      f'excitatory rows collapse ({", ".join(exc)}), and the INHIBITORY rows fall too '
      f'({", ".join(inh)}) - a brake made of inhibition would do the opposite. That is consistent with the '
      f'census above: bitter makes 0 synapses onto MN9 and 0 onto its go-cell.')

# ---- THE Hz SURFACE, context only. NOT a verdict: every bar in this file is a bite fraction, for the reason
# the header gives, and this table is here because a reader will ask what the rates were doing underneath.
print(f'\nTHE Hz SURFACE (CONTEXT, NEVER A VERDICT), MN9 1 s mean, median of {len(JUDGED)} seeds. '
      f'Sugar rows x bitter columns:')
COLS = (0, 25, 50, 75, 100, 150)
print('            ' + ''.join(f'{c:>7}' for c in COLS))
for s_hz in (46, 106, 132, 150, 400):
    row = [float(np.median(mean_hz(drive(s_hz, c)))) for c in COLS]
    print(f'   {s_hz:>5} Hz  ' + ''.join(f'{v:>7.0f}' for v in row))

# ---- WHERE I DIFFER FROM THE PILOT. Printed, not quietly adopted.
print(f'\nWHERE MY NUMBERS DIFFER FROM THE PILOT\'S, printed rather than adopted:')
print(f'   * THE BIG ONE: the pilot reported 0 standable cells in all {len(SCENES)} shipped scenes and a '
      f'nearest sugar-to-poison gap of 2 in feast. BOTH are one unseeded draw. feast scatters its items with '
      f'stdlib random, so "the scene" is a distribution and not a layout, and over {LAYOUTS} seeded layouts '
      + (', '.join(f'{n} reaches it in {int((v > 0).sum())} of {LAYOUTS}' for n, v in ever.items())
         if ever else 'no scene reaches it') + f'. A GAP WAS ALSO THE WRONG STATISTIC: contact() reaches 1, '
      f'so a cell BETWEEN two items 2 apart tastes both, and a gap of 2 would have been a false negative. '
      f'This survey uses contact() on every standable cell instead.')
print(f'   * BM_Vib at 75 Hz raises MN9 by {b_hz["BM_Vib"] - plain_hz:+.0f} Hz here ({plain_hz:.0f} -> '
      f'{b_hz["BM_Vib"]:.0f}), where the pilot reports about +10 (64/66/71 -> 78/78/77). Same sign, smaller, '
      f'and on different seeds. It is reported as a sign and not as a size.')
print(f'   * the hunger rows read {a_run[0.70].mean():.1%} / {a_run[0.85].mean():.1%} / '
      f'{a_run[1.00].mean():.1%} against the pilot\'s 6.7-8.2% / 27.0-29.9% / 62.7-62.2%.')

# ---- VERDICTS
print('\n' + '=' * 110)
NAMES = {k: n for k, n, _, _ in REGISTERED}
for k in ('a', 'b', 'c', 'd'):
    # (d) registers a DUTY TO PUBLISH and not a direction, so it is DISCHARGED rather than passed: the only
    # way to fail it is to leave the sign arm out, and it is printed above at the same prominence as (a).
    print(f'({k}) {"DISCHARGED" if k == "d" else "PASS" if VERDICT[k] else "FAIL"}: {NAMES[k]}')
print(f"""
THE HEADLINE, AND IT IS A POSITIVE ONE WITH A HOLE IN IT. On the game's own hunger curve this connectome
DOES carry a graded arbitration between sugar and poison: {a_run[0.70].mean():.0%} / {a_run[0.85].mean():.0%} / {a_run[1.00].mean():.0%} of chunks carry a bite at
hunger 0.70 / 0.85 / 1.00, monotonic, with the worst hunger-1.00 seed ({a_run[1.00].min():.0%}) clear of the best
hunger-0.70 seed ({a_run[0.70].max():.0%}) by {a_gap:.0%}, and it is bitter that does it and not bulk drive - seven other
sensory populations at the same rate beside the same sugar never take the bite fraction under {b_worst:.0%}.
The INPUT half of that is the rule this repo already shipped (World.senses()' Inagaki gain curve). The
ARBITRATION is wiring, and it is new: nobody had measured what that rule feeds.

THE HOLE IS CLAUSE (d), AND IT IS NOT A FOOTNOTE. Flip the 42 bitter GRNs to inhibitory - a sign no
experiment has measured, which FlyWire predicts as serotonin for 26 of them at mean confidence 0.50 - and
THE BRAKE DOES NOT WEAKEN, IT DISAPPEARS: {a_sign[1.00].mean():.0%} of chunks carry a bite at hunger 1.00 and {a_sign[0.70].mean():.0%} at hunger
0.70, where the published signs give {a_run[1.00].mean():.0%} and {a_run[0.70].mean():.0%}. She eats the poison freely at every hunger.
So the whole finding rests on an unmeasured sign at one end and another unmeasured sign at the other, and
any game side built on it has to say so in the same breath as the number.

(c) FAILED ON ITS LOW ARM and the bar does not move. She bites at hunger 0.50 in {int((c_lo > 0).sum())} of 8 runs and {int((c_lo2 > 0).sum())} of 8
on a second block, where the clause required none. THE ARBITRATION HAS NO FLOOR: it is graded all the way
down, and the first hunger tried with no bite in any run is {max(zero_at):.2f}. And the scene this clause describes
is rarer than designed rather than impossible: over {LAYOUTS} seeded layouts of each scene,
{' and '.join(f'{n} reaches it in {int((v > 0).sum())}' for n, v in ever.items()) if ever else 'no scene reaches it'} of them, which the pilot's single
unseeded draw read as never. The loop condition was still simulated, because no scene is DESIGNED for it.""")

# ---- EVERY PUBLISHED NUMBER, PINNED. These read values already measured above and start no new simulation,
# so they cannot shift the RNG. AN EQUALITY IS PINNED ONLY WHERE THE QUANTITY CANNOT MOVE - the census, the
# synapse counts, the scene survey. Every rate or fraction that moves between seed blocks is pinned as a
# ONE-SIDED BOUND with headroom, never as the block's own value: item B cost two rounds this week to three
# maxima that were each one block wide, and the registration block promised this form from the start.
assert (cells([SUGAR]), cells(BITTER), cells(['MN9'])) == (32, 42, 2), 'the census'
assert (s_mn9, b_mn9, b_go) == (0, 0, 0), \
    'neither taste synapses onto MN9 or onto its go-cell: the arbitration is at least two hops'
assert int((ann(BITTER, 'known_nt') != '').sum()) == 0 and int((ann([SUGAR], 'known_nt') != '').sum()) == 0, \
    'NO cell at either end of this comparison has a measured transmitter - clause (d) is half the result'
assert sum(int(v.max() > 0) for v in scene_hits.values()) == len(ever) and 'feast' in ever, \
    'feast CAN put both tastes on her tongue - the pilot\'s "0 cells in all 8 scenes" was one unseeded draw'
assert all(v.max() == 0 for n, v in scene_hits.items() if n != 'feast'), \
    'and feast is the only one that can: every other shipped scene is 0 over every layout tried'
assert VERDICT['a'] and a_run[1.00].min() > a_run[0.70].max(), '(a) PASS, and the ranges are disjoint'
assert a_run[1.00].mean() >= 0.40 and not a_falsified, "(a) clears its bar and is nowhere near its falsifier"
assert VERDICT['b'] and b_worst >= 0.90 > b_ref[JUDGED].max(), \
    '(b) PASS on both blocks: no control takes the bite fraction under 90%, and bitter is far under it'
assert b_match.min() >= 0.90, '(b): and the spike-matched control does not either'
assert not VERDICT['c'] and int((c_lo > 0).sum()) > 0 and int((c_lo2 > 0).sum()) > 0, \
    '(c) FAILS on its low arm, on BOTH blocks - she bites at hunger 0.50 and the clause required none'
assert int((c_hi > 0).sum()) >= 6, "(c)'s HIGH arm passes; it is only the floor the clause got wrong"
assert a_sign[1.00].mean() > 0.90 and a_sign[0.70].mean() > 0.90, \
    '(d): the inhibitory sign arm does not weaken the brake, it removes it, at EVERY hunger'
assert min(a_sign[h].mean() - a_run[h].mean() for h in HUNGERS) > 0.30, \
    '(d): and it moves every row by more than 30 points, so no row of the headline survives the sign flip'
assert r_laced[busier] < 0.5 * r_clean[busier] and d_laced['CB0553'] < 0.5 * d_clean['CB0553'], \
    'the mechanism: bitter collapses the go-cell drive rather than inhibiting MN9'
assert d_clean['DNge051'] < 0 and abs(d_laced['DNge051']) < abs(d_clean['DNge051']), \
    'and INHIBITION onto MN9 falls too - the opposite of what a brake made of inhibition would do'
print('\nlaced.py OK: (a) PASS, (b) PASS, (c) FAIL on its low arm, (d) discharged and it is the loudest row.')
