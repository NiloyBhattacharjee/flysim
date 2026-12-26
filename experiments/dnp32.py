"""DNp32: an innate smell line the mushroom body cannot touch.

Dolan, Frechter, Bates, Dan, Huoviala, Roberts, Schlegel, Dhawan, Tabano, Dionne, Christoforou, Close, Sutcliffe,
Giuliani, Li, Costa, Ihrke, Meissner, Bock, Aso, Rubin, Costa & Jefferis 2019 (eLife 8:e43079,
doi:10.7554/eLife.43079) traced the lateral horn as the innate-valence arm of olfaction and found ~30% of LH
projection neurons converging with mushroom-body output in the same neuropils. The question here is whether this
connectome has a descending neuron on the innate arm ALONE - driven by the lateral horn, untouched by the learned
arm, and unmoved by what the fly has learned.

CAVEATS THAT COME BEFORE THE NUMBERS
  * **WHAT DNp32 DOES TO THE BODY IS UNKNOWN.** It has no synonym in v783 and the ventral nerve cord is not in
    this dataset, so its output is not traced anywhere. The readout is "AN INNATE ODOUR LINE" and nothing else.
    It is NOT avoidance, NOT escape, NOT a turn, NOT any behaviour. No sentence in this file, the README or the
    game may imply she avoids, flees or rejects anything on the strength of this cell.
  * The receptor rates are a LABELLED RULE, not wiring: `lab.SMELL_HZ` and the receptor lists in lab.py say which
    ORNs an odour drives and how hard. The wiring is everything downstream of the ORNs.
  * DNp32 CARRIES NO DIRECTION. The pilot reports the same left bias whichever antenna the smell is on, so this
    line cannot be read as "which side the smell came from". Measured below, both ways round, because a
    side-labelled readout is exactly the thing a game would wrongly build on it.
  * "LH-driven" is expected to hold for the RIGHT cell and much less for the left, and the lesion is a NET
    figure either way: silencing every LH cell removes LH INHIBITION onto DNp32 as well as LH excitation, so a
    small net change can hide two large opposite ones. The ranked-drive arm, not the lesion, is what says which.
  * "Seeds" are POISSON REPLICATES OF ONE BRAIN - one wiring, one sign assignment, three noise draws. 3/3 means
    "robust to the brain's noise", never "robust across brains".
  * Dolan's ~30% convergence is a NEUROPIL-LEVEL figure (LH projection neurons whose arbours meet MB output
    neurons' in the same neuropil). The convergence this file measures is at the level of single DESCENDING
    NEURONS, which is a different and much narrower question. Whatever number comes out, IT IS NOT A REPLICATION
    OF 30% and must never be presented as one.

THE PILOT THIS IS REGISTERED AGAINST (the neuroscientist's, NOT re-run in this commit and not quoted as a result
anywhere until this file has measured it): FastBrain(fix_smell=True, wiring='il3LN6'), seeds 1-3, 1 s per
condition from rest, DNp32 read as the L/R mean of 3 seeds. DNp32 is 2 cells with 6,602 excitatory and -3,064
inhibitory synapse-equivalents in; LH* -> DNp32 is +499 over 212 edges against KC* +3 over 3 edges and MBON* +6
over 13 edges, so the whole mushroom body is 0.1% of its input. Musty 150 Hz gives L74/R35, CO2 L40/R10, vinegar
L14/R0, fruity L3/R3, cVA and geosmin 0/0. Silencing all 5,177 Kenyon cells leaves L74/R35 and silencing all 96
MBONs leaves L74/R35; silencing all 1,227 LH cells gives L65/R2. Twenty punish pairings move musty's odor_value
from 0.00 to -0.89 while DNp32 goes 72/74/75 -> 71/71/76 Hz.

REGISTERED FIRST, in commit 5dc1863, before anything below was measured. The bars judged here are the bars fixed
there, unmoved. Four arms are NOT registered predictions but controls this file owes anyway, and they say so
where they print: the side-of-origin arm, the ranked-drive arm, the whole-LH lesion, and the DN-level
convergence count.

RESULT: (a) and (c) PASS. (b) FAILS ITS OWN BAR BY ONE SPIKE IN ONE SEED OF THREE, because the bar was
registered BELOW THE NOISE FLOOR of the measurement it was registered for. Every figure here is from one run of
this file.

(a) PASS. Musty 150 Hz gives the left cell 72/74/75 Hz (bar: >= 60 in 3/3) and fruity 150 Hz gives it 2/4/3
    (bar: <= 10 in 3/3); the falsifier, fruity over 20 Hz, is nowhere near. The rest of the panel, same run:
    CO2 L40/41/40 R9/11/10, vinegar L14/14/15 R0/0/0, cVA 0/0/0 and geosmin 0/0/0 on both sides. The receptor
    counts are the OPPORTUNITY and they do not explain the ordering: fruity drives 290 ORNs to musty's 209 and
    gets 3 Hz out of this cell, geosmin drives 39 and gets none.
(b) FAIL as registered, NOT falsified, AND THE CLAUSE WAS THE WRONG INSTRUMENT. Silencing all 5,177 Kenyon cells
    moves the left cell by 3.0 Hz in its worst seed and all 96 MBONs by 3.0 Hz, against a bar of "< 3 Hz in 3/3":
    each fails in 1 of 3 seeds, by one spike. DNp32 IS ONE CELL A SIDE READ OVER 1 s, SO 1 Hz IS 1 SPIKE, and the
    SAME UNLESIONED CONDITION OVER 6 NOISE DRAWS SPREADS 4 Hz (72/74/75/76/73/74). A 3 Hz "change" is not
    distinguishable from a redraw, so the bar should never have been set there; it is not moved now. The
    falsifier (> 5 Hz) is met by neither lesion nor by both together (2.0 Hz). What the clause was about stands
    on the WIRING rather than on the lesion: KC* -> DNp32 is +3 synapses over 3 edges and MBON* -> DNp32 +6 over
    13, against 6,602 excitatory and -3,064 inhibitory over the 2,653 edges in - 0.1% of the absolute synaptic
    weight on this cell, from families of 5,177 and 96 cells.
(c) PASS. 20 x 50 ms of musty 150 Hz with punish=1.0 takes musty's odor_value from 0.00 to -0.93/-0.94/-0.93
    (bar: below -0.5) while DNp32 goes 72/74/75 -> 72/74/76 on the left and 36/35/35 -> 35/34/35 on the right:
    1 Hz in the worst of six readings, against a 5 Hz bar and that 4 Hz noise floor. Her memory moved; this line
    did not.

NOT REGISTERED, AND IT KILLS ANY DIRECTIONAL READING. Musty 150 Hz on the LEFT antenna alone gives L54/54/54
R29/28/29; on the RIGHT antenna alone L62/61/62 R26/26/27. The left cell leads by 25 Hz for a smell on the left
and by 35 Hz for a smell on the right - THE SAME LEFT BIAS EITHER WAY, in fact slightly stronger for the far
antenna. Nothing in this line says which side a smell came from, and no readout may suggest it does.

NOT REGISTERED: WHAT CARRIES IT, RANKED TWO WAYS, WHICH DISAGREE. By signed SYNAPSES the left cell's biggest
input is SLPpm3_P02 (+178) with LHAV2p1 second (+139); by measured DRIVE under musty 150 the order is
M_adPNm3 +6,655, LHAV2p1 +5,514, VM7d_adPN +4,280, ORN_VM7d +4,123, against lLN2F_b -4,199. The right cell is
LHAV2p1 by both measures (+280 synapses, +9,893 drive). Over both cells by family: LH +17,016, mushroom body -3,
everything else +17,766 - so THE LATERAL HORN IS A MINORITY OF THE DRIVE, and the biggest single pushes on the
left cell are a multiglomerular projection neuron and the musty ORNs themselves.

NOT REGISTERED, and it is why "LH-driven" is a one-sided claim here: silencing all 1,227 LH cells gives L65/65/66
R0/4/2 - the RIGHT cell loses 94% of its rate, the LEFT 11%. BOTH NUMBERS ARE NET: that lesion takes away LH
INHIBITION onto DNp32 along with LH excitation, so the left cell's 11% is not a measure of how hard the LH pushes
it. The ranked drive above, not the lesion, is what says the left cell is carried mostly by PNs and ORNs.

NOT REGISTERED, AND NOT A REPLICATION OF DOLAN'S ~30%, which is a NEUROPIL-level figure. Counted where this model
can count it - single DESCENDING NEURONS, >= 20 synapses as the bar - of 1,312 DN cells 95 take >= 20 synapses
from LH* and 37 from MBON*, and 8 take both: 8% of the LH-reached DNs, 6% of the 124 reached by either. DNp32 is
NOT one of the 8. Different question, different denominator; the 8% must never be printed as Dolan's 30%.

THE GAME SIDE, measured before anything shipped. Of the eight shipped scenes, FIVE have no musty source at all
('roam' has no odour; 'obstacles', 'threat', 'maze' and 'frustrate' have only fruity), so no line about this cell
can ever show in them. The other three ('pain', 'feast', 'learn') reach 87.8 Hz of musty at their loudest cell,
and over 3 seeds x 1,200 chunks of the shipped loop each, DNp32's left cell reaches >= 40 Hz in 148 of the 1,573
chunks that have any musty on her antennae AND IN 0 OF THE 9,227 THAT HAVE NONE. That zero is the denominator
that lets a line about musty be true: at a 40 Hz floor it cannot fire on anything else. The dose ladder behind it
(1 s from rest): musty 30 Hz gives L39/33/23, 45 L47/46/46, 60 L54/50/54, 90 L59/63/60, 150 L72/74/75. In the
loop DNp32 reaches 80 Hz, ABOVE anything that ladder gives for the 65.6 Hz of musty the scenes can deliver,
because in the loop she is not at rest and other senses reach this cell too: THE SHIPPED LINE IS THEREFORE NOT A
PURE MUSTY READOUT, and it says so.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\dnp32.py
"""
# Each clause: what it predicts, and what would falsify it. To be measured on FastBrain(fix_smell=True,
# wiring='il3LN6'), seeds 1-3 as Poisson replicates of ONE brain, 1 s per condition from rest, DNp32 read per
# side as the busier cell of that side, training = 20 chunks of 50 ms with punish=1.0 read live through run().
REGISTERED = [
    ('a', 'an innate odour line, and a selective one',
     'musty at 150 Hz drives the LEFT DNp32 to >= 60 Hz in 3/3 while fruity at 150 Hz leaves it <= 10 Hz in 3/3',
     'fruity drives it above 20 Hz - the line is not selective and "innate odour line" is the wrong name for it'),
    ('b', 'the mushroom body cannot touch it',
     'silencing all 5,177 Kenyon cells, and separately all 96 MBONs, changes DNp32 by < 3 Hz in 3/3',
     'either lesion moves DNp32 by more than 5 Hz - the learned arm does reach this cell'),
    ('c', 'learning moves her memory and not this line',
     '20 x 50 ms of musty + punish=1.0 leaves DNp32 within +-5 Hz while musty\'s odor_value falls below -0.5',
     'DNp32 moves by more than 5 Hz across training, or the odor_value does not fall below -0.5 (in which case '
     'nothing was taught and the clause is empty)'),
]

for _k, _n, _c, _f in REGISTERED:
    print(f'({_k}) {_n}: {_c}\n      FALSIFIED IF {_f}')
print('\nDNp32 has NO TRACED OUTPUT in this dataset (no v783 synonym, no ventral nerve cord): this is an innate '
      'odour line,\nnever a behaviour. Registered; not yet measured.')

import numpy as np

from fastbrain import FastBrain, W_SYN, _seed
from lab import SENSOR_TYPES, ODOR_ORNS, FRUITY, MUSTY, VINEGAR, CVA, CHUNK_MS, SMELL_HZ

SEEDS = (1, 2, 3)                      # POISSON REPLICATES OF ONE BRAIN (see the docstring), not three flies
MS = 1000                              # 1 s per read from rest, as the pilot
TRAIN_CHUNKS = 20                      # 20 x CHUNK_MS with punish=1.0: the game's own chunk and teaching rule
HI, MID = 150.0, 90.0                  # MID is lab.SMELL_HZ, the rate at a source in the game
CO2, GEOSMIN = ['ORN_V'], ['ORN_DA2']  # neither is learnable in this model (lab.py:41), both are driven here
ODOURS = [('musty', MUSTY), ('CO2', CO2), ('vinegar', VINEGAR), ('fruity', FRUITY), ('cVA', CVA),
          ('geosmin', GEOSMIN)]

b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')             # the game's brain (brainproc.py builds the same)
b.enable_learning(ODOR_ORNS, rate=0.15)                            # the game's learning rate (sim.py, server.py)
b.live_start(SENSOR_TYPES + CO2 + GEOSMIN + CVA)                   # the lab's own set plus the three it never drives
pre_of = np.repeat(np.arange(b.n), np.diff(b.ptr))
lab_of = np.array([str(x) for x in b.label])
D32 = {str(b.side[i]): int(i) for i in b.groups['DNp32']}          # 2 cells, one a side: read each by name
types = lambda p: [t for t in b.groups if str(t).startswith(p)]    # every type label in a family
cells = lambda p: int(sum(len(b.groups[t]) for t in types(p)))
per = lambda v: '/'.join(f'{x:.0f}' for x in v)


def run(rates, silent=(), ms=MS, seeds=SEEDS):
    """Every neuron's mean rate (Hz) per seed, `ms` from rest, driven by {type: Hz}.
    silent: type labels that cannot fire and whose synapses carry nothing."""
    if silent:
        b.silence(list(silent))
    out = []
    for s in seeds:
        _seed(s)
        b.rest()
        out.append(b.live_step(dict(rates), ms))
    if silent:
        b.silence(list(silent), on=False)
    return np.array(out)


smell = lambda ts, hz, side='': {t + side: hz for t in ts}
d32 = lambda a: (a[:, D32['left']], a[:, D32['right']])
both = lambda a: f'L{per(d32(a)[0])} R{per(d32(a)[1])}'


def onto32(cell, rates=None):
    """Inputs to one DNp32 cell summed per presynaptic type: by SIGNED SYNAPSES if rates is None, otherwise by
    MEASURED DRIVE (each presynaptic cell's own measured rate x its signed synapses). The two disagree."""
    d = {}
    for e in np.flatnonzero(b.post == cell):
        p = int(pre_of[e])
        w = float(b.w0[e] / W_SYN) * (1.0 if rates is None else float(rates[p]))
        d[lab_of[p]] = d.get(lab_of[p], 0.0) + w
    return sorted(d.items(), key=lambda kv: -kv[1])


# ---- the wiring census: who reaches DNp32 at all, with the denominator next to every count
into = np.flatnonzero(np.isin(b.post, b.groups['DNp32']))
w_in = b.w0[into] / W_SYN
print(f'\nDNp32 is {len(b.groups["DNp32"])} cells ({", ".join(sorted(D32))}), {round(w_in[w_in > 0].sum()):,} '
      f'excitatory and {round(w_in[w_in < 0].sum()):,} inhibitory synapse-equivalents in over {len(into):,} edges.')
fams = {}
for name, pre in (('LH*', 'LH'), ('KC*', 'KC'), ('MBON*', 'MBON')):
    m = np.array([lab_of[pre_of[e]].startswith(pre) for e in into])
    fams[name] = (round(w_in[m].sum()), int(m.sum()), cells(pre))
    print(f'    {name:6s} -> DNp32 {fams[name][0]:+6,} synapses over {fams[name][1]:4,} of the {len(into):,} edges '
          f'in, from a family of {fams[name][2]:,} cells')
mb_share = (abs(fams['KC*'][0]) + abs(fams['MBON*'][0])) / abs(w_in).sum()
print(f'    the whole mushroom body is {100 * mb_share:.1f}% of the absolute synaptic weight onto DNp32, '
      f'the lateral horn {100 * abs(fams["LH*"][0]) / abs(w_in).sum():.1f}%')

# ---- (a) the tuning: six odours, at the pilot's 150 Hz and at the game's own source rate
print(f'\n(a) six odours, 1 s from rest, seeds {SEEDS}, DNp32 per side (it is one cell a side, so this is that '
      f'cell).\n    The receptor counts are the OPPORTUNITY: a bigger odour drives more ORNs, which is a '
      f'labelled rule, not wiring.')
tune = {}
for hz in (HI, MID):
    for name, ts in ODOURS:
        tune[name, hz] = a = run(smell(ts, hz))
        n = sum(len(b.groups[t]) for t in ts if t in b.groups)
        print(f'    {name:8s} {hz:5.0f} Hz x {n:3d} ORNs   DNp32 {both(a)}')

# ---- (b) the mushroom body, and (NOT REGISTERED) the lateral horn, lesioned whole under musty 150 Hz
print(f'\n(b) musty {HI:.0f} Hz with a whole family silenced. The LH arm is NOT REGISTERED and is a NET figure: '
      f'silencing\n    every LH cell takes away LH INHIBITION onto DNp32 as well as LH excitation.')
base = tune['musty', HI]
les = {'nothing silenced': base}
for name, pre in (('KC* (all KCs)', 'KC'), ('MBON* (all MBONs)', 'MBON'), ('KC* + MBON*', None),
                  ('LH* (all LH cells)', 'LH')):
    ts = types('KC') + types('MBON') if pre is None else types(pre)
    les[name] = a = run(smell(MUSTY, HI), silent=ts)
    n = len(set(np.concatenate([b.groups[t] for t in ts])))
    print(f'    {name:20s} ({n:5,} cells)  DNp32 {both(a):22s} moved '
          f'L{max(abs(d32(a)[0] - d32(base)[0])):+5.1f} R{max(abs(d32(a)[1] - d32(base)[1])):+5.1f} Hz (worst seed)')
lost = lambda a, s: 100 * (1 - d32(a)[s].mean() / max(1e-9, d32(base)[s].mean()))
print(f'    the LH lesion costs the RIGHT cell {lost(les["LH* (all LH cells)"], 1):.0f}% of its rate and the LEFT '
      f'cell {lost(les["LH* (all LH cells)"], 0):.0f}% - net, not a measure of LH excitation')

# ---- NOT REGISTERED: does this line carry the side the smell came from? (A game would wrongly read it as if so.)
print(f'\n    NOT REGISTERED: musty {HI:.0f} Hz on ONE antenna. If DNp32 carried direction the bias would follow '
      f'the antenna.')
sides = {s: run(smell(MUSTY, HI, '@' + s)) for s in ('left', 'right')}
for s, a in sides.items():
    print(f'    musty on the {s:5s} antenna only   DNp32 {both(a)}')
bias = {s: d32(a)[0].mean() - d32(a)[1].mean() for s, a in sides.items()}
print(f'    the left cell leads by {bias["left"]:+.0f} Hz with the smell on the LEFT and {bias["right"]:+.0f} Hz '
      f'with it on the RIGHT: the SAME left bias either way, so this line cannot say which side a smell came from')

# ---- NOT REGISTERED: ranked by SYNAPSES and by DRIVE, which disagree (the game's inspector prints drive)
print(f'\n    NOT REGISTERED: what carries DNp32 under musty {HI:.0f} Hz. RANKED TWO WAYS, because they disagree: '
      f'by signed\n    SYNAPSES (wiring alone) and by measured DRIVE (that type\'s own measured rate x its signed '
      f'synapses).')
rates = base.mean(axis=0)
top = lambda kv, n=4: ', '.join(f'{k} {v:+,.0f}' for k, v in kv[:n])
for s in ('left', 'right'):
    cell = D32[s]
    by_syn, by_drive = onto32(cell), onto32(cell, rates)
    print(f'    {s:5s} cell  by synapses: {top(by_syn)} | {top(by_syn[::-1], 2)}')
    print(f'    {s:5s} cell  by drive:    {top(by_drive)} | {top(by_drive[::-1], 2)}')
    if s == 'left':
        fam_drive = {'LH': 0.0, 'MB': 0.0, 'other': 0.0}
        for k, v in by_drive:
            fam_drive['LH' if k.startswith('LH') else 'MB' if k.startswith(('KC', 'MBON')) else 'other'] += v
        print(f'    {s:5s} cell  by family:   ' + ', '.join(f'{k} {v:+,.0f}' for k, v in fam_drive.items()))
fam_both = {'LH': 0.0, 'MB': 0.0, 'other': 0.0}
for s in ('left', 'right'):
    for k, v in onto32(D32[s], rates):
        fam_both['LH' if k.startswith('LH') else 'MB' if k.startswith(('KC', 'MBON')) else 'other'] += v
print('    BOTH cells by family: ' + ', '.join(f'{k} {v:+,.0f}' for k, v in fam_both.items())
      + ' - the LH is a MINORITY of the drive, and the two rankings above disagree about who leads')

# ---- NOT REGISTERED: the noise floor, because (b)'s bar is 3 Hz and DNp32 is one cell a side read over 1 s
EXTRA = (4, 5, 6)
more = run(smell(MUSTY, HI), seeds=EXTRA)
floor_l = np.concatenate([d32(base)[0], d32(more)[0]])
floor_r = np.concatenate([d32(base)[1], d32(more)[1]])
print(f'\n    NOT REGISTERED, and (b) needs it: THE NOISE FLOOR. DNp32 is ONE CELL A SIDE read over {MS} ms, so '
      f'1 Hz is 1 spike.\n    The SAME unlesioned condition over 6 noise draws (seeds {SEEDS + EXTRA}) gives '
      f'L{per(floor_l)} R{per(floor_r)}: a spread of {np.ptp(floor_l):.0f} Hz on the left and '
      f'{np.ptp(floor_r):.0f} '
      f'on the right with nothing silenced at all.')

# ---- (c) 20 punish pairings: her memory moves, and this line does not
print(f'\n(c) {TRAIN_CHUNKS} x {CHUNK_MS} ms of musty {HI:.0f} Hz with punish=1.0 (lab.World.teaching hands the '
      f'punishment straight to the\n    plasticity: no taste reaches a dopamine cell in this model). Read before '
      f'and after through the same 1 s run.')
after, value = [], []
for s in SEEDS:
    b.forget()
    _seed(s)
    b.rest()
    for _ in range(TRAIN_CHUNKS):
        b.live_step(smell(MUSTY, HI), CHUNK_MS, punish=1.0)
    value.append(b.odor_values()['musty'])
    _seed(s)
    b.rest()
    after.append(b.live_step(smell(MUSTY, HI), MS))
b.forget()
after = np.array(after)
print(f'    DNp32 before L{per(d32(base)[0])} R{per(d32(base)[1])}   after L{per(d32(after)[0])} '
      f'R{per(d32(after)[1])}   worst seed moved {max(abs(np.concatenate(d32(after)) - np.concatenate(d32(base)))):.0f} Hz')
print(f'    musty odor_value 0.00 -> ' + '/'.join(f'{v:.2f}' for v in value)
      + ' over the same training, read by the same brain')

# ---- NOT REGISTERED: Dolan's convergence, at the level this model can count it
print(f'\n    NOT REGISTERED, AND NOT A REPLICATION OF DOLAN\'S ~30%: that is a NEUROPIL-level figure (LH '
      f'projection\n    neurons whose arbours meet MBON arbours in the same neuropil). This is a DN-level count, '
      f'a different question.')
dn = [i for i in range(b.n) if lab_of[i].startswith('DN')]
reached = {}
for fam_name, pre in (('LH', 'LH'), ('MBON', 'MBON')):
    src = np.array([lab_of[pre_of[e]].startswith(pre) for e in range(len(b.post))])
    tot = {}
    for e in np.flatnonzero(src):
        tot[int(b.post[e])] = tot.get(int(b.post[e]), 0.0) + abs(float(b.w0[e] / W_SYN))
    reached[fam_name] = {i for i in dn if tot.get(i, 0) >= 20}
shared = reached['LH'] & reached['MBON']
print(f'    of {len(dn):,} DN cells, {len(reached["LH"])} get >= 20 synapses from LH* and {len(reached["MBON"])} '
      f'from MBON*; {len(shared)} get both.\n    That is {100 * len(shared) / len(reached["LH"]):.0f}% of the '
      f'LH-reached DNs and {100 * len(shared) / len(reached["LH"] | reached["MBON"]):.0f}% of the '
      f'{len(reached["LH"] | reached["MBON"])} reached by either. DNp32 is '
      f'{"IN" if any(i in shared for i in D32.values()) else "NOT in"} the shared set.')

# ---- THE GAME SIDE, measured BEFORE anything ships: can a DNp32 readout ever show? (Items 28 and 30 both shipped
# a line that could not fire; the count of OPPORTUNITIES goes next to the count of firings.)
import random
import re

import valence
from lab import World, SCENES, SPEEDS, TOUCH, ODOR_OF, DNP32_HZ, innate_line

WALK_S = dict(SPEEDS)['normal']                  # the lab's own walker: one step per 0.12 s
LOOP_SEEDS, CHUNKS = (1, 2, 3), 1200             # 60 s of her life per seed
val = valence.load()
hz = lambda r, t: float(r[b.groups[t]].max())

print(f'\n    THE GAME SIDE. First the DOSE: DNp32 against the musty rate the receptors actually get (senses() '
      f'scales\n    every rate by arousal(), so these are receptor Hz, not source Hz).')
dose = {}
for x in (10.0, 20.0, 30.0, 45.0, 60.0, MID, HI):
    dose[x] = a = run(smell(MUSTY, x))
    print(f'    musty {x:5.1f} Hz   DNp32 {both(a)}')

print(f'\n    Then the GEOMETRY of each shipped scene: the loudest musty any cell of the arena can give her, '
      f'awake\n    (arousal 1.0), over {len(LOOP_SEEDS)} layout seeds - the opportunity, before she walks anywhere.')
geo = {}
for name, _ in SCENES:
    best, kinds = 0.0, set()
    for s in LOOP_SEEDS:
        w = World()
        random.seed(s)
        w.scene(name)
        kinds |= {ODOR_OF[v[0]] for v in w.items.values() if v[0] in ODOR_OF}
        keep = w.fly
        for y in range(w.h):
            for x in range(w.w):
                w.fly = (x, y)
                best = max(best, SMELL_HZ * max(w.odor_sides().get('musty', (0.0,))) * w.arousal())
        w.fly = keep
    geo[name] = best
    print(f'    {name:10s} odours in the scene: {",".join(sorted(kinds)) or "none":14s} loudest musty '
          f'{best:5.1f} Hz on {w.w * w.h:,} cells')


def play(scene, seed, chunks):
    """The lab's own loop (LabScreen.run_brain + after_chunk + its 0.12 s walker) on a shipped scene, every field
    read AFTER react() exactly as explain() reads them. The brain LEARNS here, as it does in the game."""
    w = World()
    random.seed(seed)                            # scene layout, react(), the walker: all the global RNG
    w.scene(scene)
    _seed(seed)
    b.forget()
    b.rest()
    rows, walked, hurt = [], 0.0, 0.0
    for k in range(chunks):
        while walked <= k * CHUNK_MS / 1000:
            w.step()
            walked += WALK_S
        r = b.live_step(w.senses(), CHUNK_MS, *w.teaching())
        lvl = lambda key: r[val[key]].mean() / float(val[key + '_ref'])
        hurt += 0.35 * (min(1.0, max(lvl('pain_bitter'), lvl('pain_threat'))) - hurt)
        w.react(hz(r, 'MN9'), hz(r, 'DNp01'), max(hz(r, t) for t in TOUCH), hurt, b.odor_values())
        rows.append((float(r[D32['left']]), float(r[D32['right']]),
                     SMELL_HZ * max(w.odor_sides().get('musty', (0.0,))) * w.arousal()))
    return np.array(rows)


runnable = [n for n, _ in SCENES if geo[n] > 0]
print(f'\n    Then the SHIPPED LOOP on every scene whose geometry allows any musty at all ({", ".join(runnable)}): '
      f'{len(LOOP_SEEDS)} seeds x\n    {CHUNKS:,} chunks of {CHUNK_MS} ms, DNp32 read off the same step the game '
      f'reads MN9 and DNp01 off.')
loop = {n: np.concatenate([play(n, s, CHUNKS) for s in LOOP_SEEDS]) for n in runnable}
b.forget()
hi = lambda a, k: int((a[:, 0] >= k).sum())
for n, a in loop.items():
    on, off = a[a[:, 2] > 0], a[a[:, 2] == 0]
    print(f'    {n:10s} musty on her antennae in {len(on):5,} of {len(a):,} chunks (loudest {a[:, 2].max():5.1f} Hz)'
          f'\n               DNp32 left with musty ON : max {on[:, 0].max() if len(on) else 0:3.0f} Hz, '
          f'>= 20 in {hi(on, 20):4,}, >= {DNP32_HZ:.0f} in {hi(on, DNP32_HZ):4,}, >= 50 in {hi(on, 50):4,} '
          f'of {len(on):,}'
          f'\n               DNp32 left with musty OFF: max {off[:, 0].max() if len(off) else 0:3.0f} Hz, '
          f'>= 20 in {hi(off, 20):4,}, >= {DNP32_HZ:.0f} in {hi(off, DNP32_HZ):4,}, >= 50 in '
          f'{hi(off, 50):4,} of {len(off):,}')
allrows = np.concatenate(list(loop.values()))
_on, _off = allrows[allrows[:, 2] > 0], allrows[allrows[:, 2] == 0]
print(f'    over all three scenes: {len(allrows):,} chunks, musty on her in {len(_on):,}. DNp32 left >= '
      f'{DNP32_HZ:.0f} Hz in {hi(_on, DNP32_HZ):,} of those\n    and in {hi(_off, DNP32_HZ):,} of the '
      f'{len(_off):,} with NO musty at all - the denominator that says whether a line about musty would be '
      f'telling the truth.\n    THE SHIPPED LINE (lab.innate_line, gated on musty on her antennae AND DNp32 '
      f'over lab.DNP32_HZ = {DNP32_HZ:.0f} Hz) therefore\n    shows in {hi(_on, DNP32_HZ):,} of {len(allrows):,} '
      f'chunks of these three scenes and in none of the other five, which have no musty source at all:\n    '
      + re.sub(r'\[/?[^\]]*\]', '', innate_line(_on[:, 0].max(), _on[:, 2].max())))

# ---- the verdicts, against the bars registered in 5dc1863 and not moved since
move = lambda a: float(max(abs(np.concatenate(d32(a)) - np.concatenate(d32(base)))))
mv = {k: move(les[k]) for k in ('KC* (all KCs)', 'MBON* (all MBONs)', 'KC* + MBON*')}
trained = move(after)
got = {
    'a': (d32(tune['musty', HI])[0].min() >= 60 and d32(tune['fruity', HI])[0].max() <= 10,
          d32(tune['fruity', HI])[0].max() > 20,
          f'musty {HI:.0f} Hz left {per(d32(tune["musty", HI])[0])}, fruity {HI:.0f} Hz left '
          f'{per(d32(tune["fruity", HI])[0])}'),
    'b': (max(mv.values()) < 3, max(mv.values()) > 5,
          'the worst seed moves by ' + ', '.join(f'{k.split(" (")[0]} {v:.1f} Hz' for k, v in mv.items())
          + f' - and the UNLESIONED condition spreads {np.ptp(floor_l):.0f} Hz over 6 noise draws, so the 3 Hz '
            f'bar was registered under this measurement\'s own noise floor'),
    'c': (trained <= 5 and max(value) < -0.5, trained > 5 or max(value) >= -0.5,
          f'DNp32 moved {trained:.0f} Hz at worst while musty\'s odor_value went 0.00 -> '
          + '/'.join(f'{v:.2f}' for v in value)),
}
print()
for key, name, claim, falsifier in REGISTERED:
    ok, falsified, detail = got[key]
    print(f'{"FALSIFIED" if falsified else "PASS" if ok else "FAIL":10s}({key}) {name}: {detail}')
    if falsified:
        print(f'          falsifier met: {falsifier}')

# every figure this file publishes, pinned: these fail if the number moves, not if it merely drifts in spirit
assert fams == {'LH*': (499, 212, 1227), 'KC*': (3, 3, 5177), 'MBON*': (6, 13, 96)}, fams
assert len(into) == 2653 and round(w_in[w_in > 0].sum()) == 6602 and round(w_in[w_in < 0].sum()) == -3064
assert round(100 * mb_share, 1) == 0.1, 'the whole mushroom body is 0.1% of the weight onto DNp32'
assert list(d32(tune['musty', HI])[0]) == [72, 74, 75] and list(d32(tune['fruity', HI])[0]) == [2, 4, 3]
assert [list(d32(tune[o, HI])[s]) for o in ('cVA', 'geosmin') for s in (0, 1)] == [[0, 0, 0]] * 4, 'silent odours'
assert list(d32(tune['CO2', HI])[0]) == [40, 41, 40] and list(d32(tune['vinegar', HI])[1]) == [0, 0, 0]
assert mv['KC* (all KCs)'] == mv['MBON* (all MBONs)'] == 3.0 and mv['KC* + MBON*'] == 2.0, mv
assert np.ptp(floor_l) == 4 and np.ptp(floor_r) == 2, 'the noise floor the 3 Hz bar sits under'
assert round(lost(les['LH* (all LH cells)'], 1)) == 94 and round(lost(les['LH* (all LH cells)'], 0)) == 11
assert round(bias['left']) == 25 and round(bias['right']) == 35, 'the same left bias from either antenna'
assert {k: round(v) for k, v in fam_both.items()} == {'LH': 17016, 'MB': -3, 'other': 17766}, fam_both
assert onto32(D32['left'])[0][0] == 'SLPpm3_P02' and onto32(D32['left'], rates)[0][0] == 'M_adPNm3', \
    'by synapses and by drive the left cell disagrees about who leads it'
assert onto32(D32['right'])[0][0] == onto32(D32['right'], rates)[0][0] == 'LHAV2p1', 'the right cell agrees'
assert trained == 1 and [round(v, 2) for v in value] == [-0.93, -0.94, -0.93], 'the memory moved, the line did not'
assert (len(dn), len(reached['LH']), len(reached['MBON']), len(shared)) == (1312, 95, 37, 8), 'DN-level, not 30%'
assert not any(i in shared for i in D32.values()), 'DNp32 is not one of the 8'
assert [n for n, _ in SCENES if geo[n] > 0] == ['pain', 'feast', 'learn'] and round(max(geo.values()), 1) == 87.8
assert hi(_on, DNP32_HZ) == 148 and hi(_off, DNP32_HZ) == 0 and len(_on) == 1573 and len(_off) == 9227, \
    'the game side: reachable in the shipped loop, and specific'
assert [list(d32(dose[x])[0]) for x in (30.0, 45.0, 60.0, MID)] == [[39, 33, 23], [47, 46, 46], [54, 50, 54],
                                                                   [59, 63, 60]], 'the dose ladder'
assert _on[:, 0].max() == 80 > d32(tune['musty', HI])[0].max(), 'the loop is not a pure musty readout'
print(f'\ndnp32 OK: the mushroom body is {100 * mb_share:.1f}% of this cell\'s input and {TRAIN_CHUNKS} punishments '
      f'moved it {trained:.0f} Hz.\n          What it does to her body is NOT in this dataset.')
