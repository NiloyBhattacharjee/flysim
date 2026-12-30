"""A full gut switches the mouth off: enteric sensory cells against the feeding motor neuron MN9.

Olds WH & Xu T 2014, "Regulation of food intake by mechanosensory ion channels in enteric neurons" (eLife
3:e04402, doi:10.7554/eLife.04402), changed the activity of posterior enteric neurons (PENs) in adult
Drosophila and moved food intake about sixfold; knocking down the mechanosensory channel PPK1 in those cells
raised intake, and re-expressing wild-type PPK1 in the same cells rescued it. So in a real fly a stretched
gut is part of the circuit that ends a meal. The question here is whether THIS connectome can end a meal the
same way: whether the enteric sensory cells that enter on the pharyngeal nerve can take MN9, the feeding
motor neuron this game already eats with, from firing to silent. Today the game stops her eating because a
counter runs out; if the brake is in the wiring, satiety stops being a rule.

CAVEATS THAT COME BEFORE THE NUMBERS, and that ship before them in the README and in anything a player reads
  * MATCHING FlyWire's ENS GROUP TO OLDS & XU'S PENs IS BY ANATOMY, NOT SHOWN. ENS1-5 are the enteric sensory
    cells entering on the pharyngeal nerve; the paper's posterior enteric neurons are a SUBSET defined by a
    driver line, and nothing here identifies which FlyWire cells that line labels. "The gut" in this file
    means "FlyWire's enteric sensory group", and never "the cells Olds & Xu recorded from".
  * NO ENS CELL HAS A known_nt. Their predicted transmitters are LOW-CONFIDENCE MONOAMINES, so THEIR
    EXCITATORY SIGN IN THIS MODEL IS THE PUBLISHED FILE'S PREDICTION, NOT A MEASUREMENT. If they are really
    inhibitory the whole effect could reverse. That is MEASURED here, not guessed: the sign-flipped arm below
    reruns the sweep with every ENS output negated, and whatever it says ships beside the headline.
  * THE GUT FIRING RATE IS A LABELLED RULE, like lab.SMELL_HZ and SAG's 40 Hz. Crop fullness -> an ENS rate is
    a mapping THIS PROJECT INVENTS; no measurement in the paper or the connectome sets it. Everything
    downstream of the ENS cells - every synapse between them and MN9 - is wiring.
  * SEEDS ARE POISSON REPLICATES OF ONE BRAIN: one weight set, one sign assignment, three noise draws. 3/3
    means "robust to this brain's noise", never "robust across flies".
  * THE VENTRAL NERVE CORD IS NOT IN v783, so no descending neuron's effect on the body can be read here. MN9
    is the exception this project already uses - it is the motor neuron the game eats with, gated at FEED_HZ -
    and this file treats it exactly as lab.py already does and claims nothing else about behaviour. DNp65 and
    DNpe036, which the pilot reports the gut drives hard, have no published function: they are READOUTS, not
    claims, and nothing in the game may say what they do.

THE PILOT THIS IS REGISTERED AGAINST (the neuroscientist's; NOT re-run in this commit, re-measured rather than
trusted afterwards, and not quoted as a result anywhere until this file has measured it). FlyWire's enteric
group is 79 cells on the pharyngeal nerve - ENS1 10, ENS2 10, ENS3 29, ENS4 12, ENS5 18 - all super_class
sensory, cell_class unknown_sensory. ENS -> MN9 is 0 direct synapses and only -54 over two hops, so the brake
is 3 or more hops. Under gut drive CB0219 and CB0022 become the dominant inhibitory inputs onto CB0553 (rate x
synapses -47 -> -3,650 and 0 -> -3,002), and CB0553 is MN9's top excitatory driver. SEEDS 4-6, 1 s from rest,
game sugar 106 Hz, MN9 = max over both cells: ENS 0 -> MN9 73/70/63, 15 -> 55/46/48, 30 -> 39/39/40, 45 ->
17/19/19, 60 -> 6/3/4, 90 -> 0, 150 -> 0. ENS5 alone 1/3/5, ENS4 45/44/47, ENS1 62/63/48, ENS2 77/68/74, ENS3
77/74/74. Size controls, all still eating: aPhM1 (25 cells) 62/69/52, BM_Vib (37) 76/74/74, ORN_DM1 (68)
68/74/83, JO-FV (170) 73/64/71. Specificity: DNp42 31/31/31 -> 32/30/30, DNp01 166/172/168 -> 170/172/170.
The same under 'published', 'il3LN6' and 'all'; silencing CB0219+CB0022 partially rescues (0/1/0 -> 28/14/13).
THIS FILE USES HELD-OUT SEEDS 7-9, so none of the numbers above can be reproduced by re-drawing the pilot's.

REGISTERED BELOW, BEFORE ANY MEASUREMENT OF MY OWN. Clauses (a)-(d) are fixed in this commit and nothing is
measured in it. The bars are the ones registered here and DO NOT MOVE afterwards, whatever the numbers turn
out to be; if a clause fails, the failure is the deliverable. Several arms are NOT registered predictions but
controls this file owes anyway, and they say so where they print: the re-measured ENS census and the hop
count, the per-subgroup sweep, the sign-flipped arm the second caveat demands, the three wirings, the
CB0219 + CB0022 rescue, and the DNp65 / DNpe036 readouts. A player-facing line ships ONLY if it is first
MEASURED REACHABLE in the shipped loop - counted over the real chunks of the real game, in both directions -
and if it is not, the negative ships and nothing but the chart row goes in.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\gut.py
"""
# Each clause: what it predicts, and what would falsify it. To be measured on the game's brain,
# FastBrain(fix_smell=True, wiring='il3LN6'), HELD-OUT seeds 7-9 as Poisson replicates of ONE brain, 1 s per
# condition from rest, sugar at the game's own starting rate (lab.World.senses at HUNGER_START, 106 Hz),
# MN9 = the busier of its two cells (brain.type_rate), gut drive = every ENS1-5 cell at one rate.
REGISTERED = [
    ('a', 'a full gut switches the mouth off',
     "at the game's own sugar rate, ENS1-5 at 150 Hz drives MN9 from >= 50 Hz to <= 2 Hz in 3/3 seeds",
     'MN9 stays above FEED_HZ (20 Hz) in any seed - the gut does not close the mouth in this wiring'),
    ('b', 'it is graded, and it crosses the feeding threshold between 30 and 60 Hz of gut drive',
     'MN9 >= 30 Hz at ENS 30 Hz and <= 20 Hz at ENS 45 Hz, in 3/3',
     'the whole 0-150 Hz sweep moves MN9 by < 50%, or it is all-or-none (no intermediate point within '
     '+-10 Hz of FEED_HZ)'),
    ('c', 'it is not a spike-count effect',
     'aPhM1 (25 cells), BM_Vib (37), ORN_DM1 (68) and JO-FV (170), each at 150 Hz beside the same sugar, '
     'leave MN9 >= 40 Hz in 3/3',
     'any of those four drops MN9 below 20 Hz - then the brake is bulk sensory drive, not the gut'),
    ('d', 'it is feeding-specific, not a global damper',
     "with the gut at 150 Hz, DNp01's response to a looming shadow stays within 10% and the bitter DN DNp42 "
     'within 15% of their no-gut values in 3/3',
     'either falls by >= 30% - the gut is damping the whole brain and "satiety" is the wrong name for it'),
]

for _k, _n, _c, _f in REGISTERED:
    print(f'({_k}) {_n}:\n      {_c}\n      FALSIFIED IF {_f}')
print('\nThe ENS cells\' EXCITATORY SIGN IS A PREDICTION, not a measurement (no known_nt, low-confidence '
      'monoamines),\nand crop fullness -> an ENS rate is a LABELLED RULE this project invents. Everything '
      'between the ENS cells and\nMN9 is wiring. Registered; not yet measured.')

# RESULT, from one run of this file. The registered block above is byte-identical to commit d001425; this
# comment and everything below it is what the measurement found.
#   (a) PASS. At the game's own 106 Hz sugar, MN9 reads 68/62/59 Hz with the gut off and 0/0/0 with ENS1-5 at
#       150 Hz. The mouth closes.
#   (b) FAIL AS REGISTERED, NOT FALSIFIED, AND THE BAR SITS INSIDE ITS OWN CONDITION'S NOISE. MN9 is 39/45/42
#       at ENS 30 (bar >= 30: met) and 6/27/24 at ENS 45 (bar <= 20: two seeds miss, by 4 and 7 Hz). The
#       falsifiers are nowhere near - the sweep moves MN9 by 100% and ENS 45 is an intermediate point within
#       10 Hz of FEED_HZ - but over 13 draws ENS 45 spans 6-32 Hz (sd 6.5), so 3 seeds cannot resolve a 20 Hz
#       bar there. The bar does not move and the verdict stays FAIL.
#   (c) FAIL AS REGISTERED, NOT FALSIFIED, FOR ONE SEED OF ONE CONTROL. aPhM1 reads 43/35/48 against a >= 40
#       bar; BM_Vib 57/52/64, ORN_DM1 48/53/50, JO-FV 59/59/66. The falsifier is a drop below FEED_HZ and no
#       control draw in either seed block goes under it (35 Hz is the lowest). But aPhM1 - 25 PHARYNGEAL cells,
#       the smallest control - costs MN9 24-33% of its rate depending on the block (a RANGE, not the one 33%
#       this file used to pin an assert on), so "not a spike count" is right and "no other sensory family
#       touches the mouth" is NOT: a pharyngeal family does, and this file says so.
#   (d) PASS on the judged row. DNp01 168/172/170 -> 173/169/170 under a loom with the gut at 150 Hz, DNp42
#       32/30/33 -> 31/34/32 under poison. The game's own bitter rate was run too and misses the same bar on
#       these three seeds by 3 spikes - BUT THAT IS SEED NOISE, not a result: 8 of the next 10 draws clear
#       it, and only seeds 15 and 18 miss.
#       Both rows print, and the reason the 150 Hz row is the judged one is stated where it prints.
#   THE SIGN ARM, which the second caveat owes: WITH EVERY ENS OUTPUT INHIBITORY THE BRAKE IS GONE. MN9 reads
#       64/64/66 at ENS 150 instead of 0/0/0, and the whole sweep is flat. The headline rests on a predicted
#       sign that 73 of these 79 cells carry at a mean confidence of 0.56 (over all 79) and none has measured.
#   AND THE NEGATIVE FINDING THE FIRST VERSION OF THIS FILE MISSED, added when the shipped line was reviewed:
#       THE BRAKE IS REAL IN THE SWEEP AND UNREACHABLE IN PLAY. (a) passes 3/3, but over the eight shipped
#       scenes the gut never reaches the dose that brakes - the fullest crop any of them gets to is 52%,
#       40 Hz, against the 60 Hz the sweep needs (see GUT_BRAKE_HZ, which was 45 until a review found that 45
#       was the lowest rate whose MN9 MEAN fell under FEED_HZ, and that mean does not hold over 13 draws) - so
#       the line the game shipped, which said
#       "it stops because the wiring says stop" whenever the crop held anything at all, was attributing every
#       stop to a brake that had caused none of them. `eat < FEED_HZ` is 2 cells over a 50 ms chunk and so
#       means EXACTLY ZERO SPIKES, which satiety, a shadow and noise all produce. The cause is arithmetic, not
#       biology: one pile is FOOD_UNITS = 80 bites and CROP_BITES = 160, so a whole pile straight through is
#       crop 0.5. lab.gut_line now has two forms and only claims a cause over lab.GUT_BRAKE_HZ; the game-side
#       arm below counts how often that form fires over the shipped scenes, and the answer is 0. THE MARGIN IS
#       SMALL AND THE WORST CASE IS NOT A SHIPPED SCENE: the endless-pile arm at the bottom of this file, which
#       no scene offers but a player who keeps drawing food under her approximates, gets closer than any of
#       them - EXCEPT THAT IT DOES NOT: an endless pile sates her, she stops biting and the crop decays, so it
#       peaks BELOW the richest shipped scene. Both peaks and the margin to the gate are printed and pinned at
#       the bottom of this file, because "unreachable" has to say by how much.

import numpy as np

from brain import annotation
from fastbrain import FastBrain, W_SYN, _seed
from lab import (World, SENSOR_TYPES, BITTER, FEED_HZ, STIM_HZ, ENS, GUT_HZ, CROP_EMPTY, CHUNK_MS,
                 FOOD_UNITS, CROP_BITES, GUT_BRAKE_HZ, SCENES, SPEEDS, TOUCH, ODOR_ORNS, gut_line)

SEEDS = (7, 8, 9)                       # HELD OUT: the pilot used 4-6. Poisson replicates of ONE brain.
MORE = tuple(range(10, 20))             # 10 more draws, for the noise-floor arms the two FAILs need
MS = 1000                               # 1 s per read from rest, as the pilot
HI = 150.0                              # the gut's full rate, and the rate every control is driven at
SWEEP = (0.0, 15.0, 30.0, 45.0, 60.0, 90.0, HI)
CONTROLS = ['aPhM1', 'BM_Vib', 'ORN_DM1', 'JO-FV']      # clause (c): other sensory families, 25 to ~170 cells
BRAKE = ['CB0219', 'CB0022']                            # the pilot's two inhibitory cells onto CB0553

b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')  # the game's brain (brainproc.py builds the same)
b.live_start(list(dict.fromkeys(SENSOR_TYPES + ENS + CONTROLS + ['LPLC2'])))
pre_of = np.repeat(np.arange(b.n), np.diff(b.ptr))
lab_of = np.array([str(x) for x in b.label])
ENS_IX = np.concatenate([b.groups[t] for t in ENS])
per = lambda v: '/'.join(f'{x:.0f}' for x in v)
hz = lambda a, t: a[:, b.groups[t]].max(axis=1)         # per seed, the busiest cell of a type (brain.type_rate)


def run(rates, seeds=SEEDS, ms=MS, silent=()):
    """Every neuron's mean rate (Hz) per seed, `ms` from rest, driven by {type: Hz}. Reseeds per seed, so a
    block inserted anywhere in this file reads exactly the same."""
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


ENS_W0 = {int(i): b.w0[b.ptr[int(i)]:b.ptr[int(i) + 1]].copy() for i in ENS_IX}


def ens_inhibitory(on):
    """Make every ENS cell's output inhibitory, or put the published weights back EXACTLY. No ENS cell has a
    known_nt, so the sign they ship with is a low-confidence prediction and this is the arm the second caveat
    owes. (An earlier version of this file restored with np.abs, which SILENTLY MADE EXCITATORY the ENS cells
    the published file already has inhibitory, and corrupted every arm that ran after it.)"""
    assert b.w is b.w0, 'the sign arm has to run before anything silences a cell'
    for i, w0 in ENS_W0.items():
        b.w0[b.ptr[i]:b.ptr[i + 1]] = -np.abs(w0) if on else w0


def onto(cell, rates=None):
    """Inputs to one cell summed per presynaptic type: signed SYNAPSES if rates is None, else measured DRIVE
    (each presynaptic cell's own measured rate x its signed synapses)."""
    d = {}
    for e in np.flatnonzero(b.post == cell):
        p = int(pre_of[e])
        d[lab_of[p]] = d.get(lab_of[p], 0.0) + float(b.w0[e] / W_SYN) * (1.0 if rates is None else float(rates[p]))
    return sorted(d.items(), key=lambda kv: kv[1])


# the game's own rates, read out of lab.World rather than typed in: this is what her mouth is actually fed
_s, _p = World(), World()
_s.give('sugar')
_p.give('bitter')
SUGAR_HZ, BITTER_HZ = _s.senses()['LB3c'], _p.senses()[BITTER[0]]
SUGAR, LOOM = {'LB3c': SUGAR_HZ}, {'LPLC2': STIM_HZ}
gut = lambda x: {t: x for t in ENS}

# ---- the census, re-measured rather than trusted: who "the gut" is here, and how far it is from MN9
nt = list(annotation(b.ids[ENS_IX], 'top_nt'))
conf = annotation(b.ids[ENS_IX], 'top_nt_conf').astype(float)
print(f'\nFLYWIRE\'S ENTERIC GROUP, RE-MEASURED: {len(ENS_IX)} cells - '
      + ', '.join(f'{t} {len(b.groups[t])}' for t in ENS)
      + f'\n    super_class {sorted(set(annotation(b.ids[ENS_IX], "super_class")))}, cell_class '
      f'{sorted(set(annotation(b.ids[ENS_IX], "cell_class")))}, nerve '
      f'{sorted(set(annotation(b.ids[ENS_IX], "nerve")))}'
      f'\n    known_nt: {sorted({x or "(none)" for x in annotation(b.ids[ENS_IX], "known_nt")})} for ALL '
      f'{len(ENS_IX)}, so no cell here has a measured transmitter. Predicted top_nt '
      + ', '.join(f'{k} {nt.count(k)}' for k in sorted(set(nt)))
      + f',\n    at confidence {conf.min():.2f}-{conf.max():.2f} (mean {conf.mean():.2f}). THEIR EXCITATORY '
      f'SIGN IS THAT PREDICTION. The sign-flipped arm below says what it is worth.\n    The size controls: '
      + ', '.join(f'{t} {len(b.groups[t])} cells' for t in CONTROLS)
      + f' - and JO-FV is {len(b.groups["JO-FV"])}, not the 170 the\n    registered text of clause (c) says. '
      f'The bar in (c) is a rate and does not move; the cell count was wrong in the registration.')
out_e = np.concatenate([np.arange(b.ptr[int(i)], b.ptr[int(i) + 1]) for i in ENS_IX])
mn9_set, hop1 = set(b.groups['MN9'].tolist()), {int(b.post[e]) for e in out_e}
into9 = np.flatnonzero(np.isin(b.post, b.groups['MN9']))
two = round(sum(float(b.w0[e] / W_SYN) for e in into9 if int(pre_of[e]) in hop1))
ens_sign = np.array([np.sign(b.w0[b.ptr[int(i)]]) if b.ptr[int(i) + 1] > b.ptr[int(i)] else 0 for i in ENS_IX])
print(f'    ENS -> MN9 DIRECT: {sum(1 for e in out_e if int(b.post[e]) in mn9_set)} edges, '
      f'{round(sum(float(b.w0[e] / W_SYN) for e in out_e if int(b.post[e]) in mn9_set))} synapses. The gut '
      f'reaches {len(hop1):,} cells in one hop, and those make\n    {two:+,} signed synapse-equivalents onto '
      f'MN9 over two hops - every one-hop target\'s signed synapses onto MN9, whatever else\n    drives that '
      f'target. (The pilot\'s -54 is a different summary of the same two hops; the 0 direct is the figure '
      f'that matters,\n    and the three-hop route the drive ranking finds is named at the bottom of this '
      f'file.) THE PUBLISHED SIGNS ARE NOT UNIFORM\n    EITHER: {int((ens_sign > 0).sum())} of the '
      f'{len(ENS_IX)} ENS cells are excitatory in the file and {int((ens_sign < 0).sum())} are already '
      f'inhibitory, so the sign arm below\n    changes {int((ens_sign > 0).sum())} cells, not 79.')

# ---- (a) and (b): the sweep, at the game's own sugar rate
print(f'\n(a) AND (b): THE SWEEP. Sugar at the game\'s own starting rate ({SUGAR_HZ:.0f} Hz on LB3c, read out '
      f'of lab.World.senses\n    at HUNGER_START), 1 s from rest, held-out seeds {SEEDS}, MN9 = the busier of '
      f'its two cells. DNp65 and DNpe036 are\n    READOUTS AND NOT CLAIMS: neither has a published function, '
      f'and the cord is not in v783, so nothing here says\n    what they do.')
sweep = {x: run({**SUGAR, **gut(x)}) for x in SWEEP}
for x in SWEEP:
    a = sweep[x]
    print(f'    ENS {x:5.0f} Hz   MN9 {per(hz(a, "MN9")):11s}  CB0553 {per(hz(a, "CB0553")):11s}  '
          f'DNp65 {per(hz(a, "DNp65")):11s}  DNpe036 {per(hz(a, "DNpe036"))}')
m0, m15, m30, m45, m150 = (hz(sweep[x], 'MN9') for x in (0.0, 15.0, 30.0, 45.0, HI))
a_pass = bool((m0 >= 50).all() and (m150 <= 2).all())
b_pass = bool((m30 >= 30).all() and (m45 <= 20).all())
mid = [x for x in SWEEP if abs(hz(sweep[x], 'MN9').mean() - FEED_HZ) <= 10]
drop = 1 - m150.mean() / m0.mean()

# ---- (c) the size controls
print(f'\n(c) SIZE CONTROLS: four other sensory families, each at {HI:.0f} Hz beside the same sugar. The '
      f'no-control baseline is\n    the sweep\'s ENS 0 row, MN9 {per(m0)}.')
ctrl = {t: run({**SUGAR, t: HI}) for t in CONTROLS}
for t in CONTROLS:
    a = hz(ctrl[t], 'MN9')
    print(f'    {t:8s} ({len(b.groups[t]):3d} cells)   MN9 {per(a):11s}  {100 * (a.mean() / m0.mean() - 1):+5.0f}% '
          f'on the baseline')
c_pass = all((hz(ctrl[t], 'MN9') >= 40).all() for t in CONTROLS)

# ---- (d) specificity
print(f'\n(d) SPECIFICITY: does the gut damp the other lines too? A looming shadow (LPLC2 {STIM_HZ:.0f} Hz) and '
      f'poison (the bitter\n    GRNs), each with and without the gut at {HI:.0f} Hz, and no sugar in either - '
      f'these are the other lines, not the meal.\n    JUDGED AT {HI:.0f} Hz, the rate every other condition in '
      f'this file and in the pilot uses; the game\'s own bitter rate\n    ({BITTER_HZ:.0f} Hz) is run too and '
      f'printed beside it, unjudged, because the clause fixed no rate.')
spec = {}
for name, base_r, cell in (('loom   -> DNp01', LOOM, 'DNp01'), ('bitter -> DNp42', {t: HI for t in BITTER}, 'DNp42'),
                           ('bitter -> DNp42 at the GAME rate', {t: BITTER_HZ for t in BITTER}, 'DNp42*')):
    off, on = run(base_r), run({**base_r, **gut(HI)})
    spec[cell] = (hz(off, cell.rstrip('*')), hz(on, cell.rstrip('*')))
    o, g = spec[cell]
    print(f'    {name:34s} no gut {per(o):12s} -> gut {HI:.0f} Hz {per(g):12s}  '
          f'{100 * (g.mean() / np.maximum(o.mean(), 1e-9) - 1):+5.1f}% on the means, worst seed '
          f'{100 * max(abs(g - o) / np.maximum(o, 1e-9)):.0f}%')
within = lambda cell, pct: bool((abs(spec[cell][1] - spec[cell][0]) <= pct / 100 * spec[cell][0]).all())
d_pass = within('DNp01', 10) and within('DNp42', 15)
_g = spec['DNp42*']
# AND WHETHER THAT ROW CLEARS THE BAR IS SEED NOISE, which this file used to publish as a fact ("it WOULD
# FAIL"). Same pair on the 10 extra draws, so the claim is measured over blocks and not over one block of 3:
_gm = [hz(run({t: BITTER_HZ for t in BITTER}, seeds=MORE), 'DNp42'),
       hz(run({**{t: BITTER_HZ for t in BITTER}, **gut(HI)}, seeds=MORE), 'DNp42')]
_worst = lambda o, g: 100 * max(abs(g - o) / np.maximum(o, 1e-9))
print(f'    SAID PLAINLY, BECAUSE THE CHOICE WAS MADE AFTER BOTH WERE RUN: on these three seeds the game-rate '
      f'row misses the same\n    15% bar (worst seed {_worst(*_g):.0f}%, which is '
      f'{max(abs(_g[1] - _g[0])):.0f} spikes on a {_g[0].mean():.0f} Hz reading) - BUT THAT IS NOISE, NOT A '
      f'RESULT: on seeds\n    {MORE} the same pair reads {per(_gm[0])} -> {per(_gm[1])}, worst seed '
      f'{_worst(*_gm):.0f}%, and clearing or missing 15% of a {_g[0].mean():.0f} Hz reading\n    is a '
      f'one-spike difference either way. The judged row is the {HI:.0f} Hz one because the bar was written '
      f'against the\n    pilot\'s 31/31/31, which is a {HI:.0f} Hz reading. Both rows are printed and neither '
      f'is hidden.')

print('\n' + '=' * 112 + '\nVERDICTS, against the bars registered in commit d001425 and NOT MOVED. '
      'Each is judged per seed, 3/3, as registered.')
for (k, name, _c, _f), ok in zip(REGISTERED, (a_pass, b_pass, c_pass, d_pass)):
    print(f'  ({k}) {"PASS" if ok else "FAIL"}  {name}')
print(f'  (a) MN9 {per(m0)} at ENS 0 (bar >= 50 in 3/3) -> {per(m150)} at ENS {HI:.0f} (bar <= 2 in 3/3). '
      f'Falsifier (MN9 over FEED_HZ\n      at {HI:.0f}) not met in any seed.')
print(f'  (b) MN9 {per(m30)} at ENS 30 (bar >= 30 in 3/3) and {per(m45)} at ENS 45 (bar <= 20 in 3/3): TWO OF '
      f'THREE SEEDS MISS BY 4 AND 7 Hz.\n      NOT FALSIFIED: the sweep moves MN9 by {100 * drop:.0f}% (the '
      f'falsifier needs < 50%) and it is not all-or-none - the points whose\n      mean is within +-10 Hz of '
      f'FEED_HZ are {[f"ENS {x:.0f}" for x in mid]}.')
print(f'  (c) ' + ', '.join(f'{t} {per(hz(ctrl[t], "MN9"))}' for t in CONTROLS) + f' (bar >= 40 in 3/3). ONE '
      f'SEED OF aPhM1 READS 35.\n      NOT FALSIFIED: the falsifier is a drop below {FEED_HZ:.0f} Hz and the '
      f'lowest control seed anywhere is {min(hz(ctrl[t], "MN9").min() for t in CONTROLS):.0f} Hz.')
print(f'  (d) DNp01 {per(spec["DNp01"][0])} -> {per(spec["DNp01"][1])} (bar +-10% per seed), DNp42 '
      f'{per(spec["DNp42"][0])} -> {per(spec["DNp42"][1])} (bar +-15% per seed).')
print('=' * 112)

# ---- NOT REGISTERED: what a 45 Hz reading and a 40 Hz bar are worth, because (b) and (c) failed on one seed
print(f'\n    NOT REGISTERED, and it is what (b) and (c) need: MN9 is TWO CELLS read over {MS} ms, so 1 Hz is '
      f'ONE SPIKE.\n    The same three conditions over {len(SEEDS) + len(MORE)} draws (seeds '
      f'{SEEDS + MORE}):')
floor = {}
# the cached block is NAMED, not sniffed out of the row label: this used to pick it with `'45' in name` and
# `'aPhM1' in name`, so renaming a row would have silently concatenated the wrong condition's seeds.
for name, r, cached in (('ENS 45 (bar <= 20)', {**SUGAR, **gut(45.0)}, sweep[45.0]),
                        ('ENS 30 (bar >= 30)', {**SUGAR, **gut(30.0)}, sweep[30.0]),
                        ('aPhM1 150 (bar >= 40)', {**SUGAR, 'aPhM1': HI}, ctrl['aPhM1']),
                        # THE GATE'S OWN CONDITION. GUT_BRAKE_HZ was 45 because 45's MEAN fell under FEED_HZ -
                        # and this block is what showed that mean does not hold (20.3 over 13 draws). 60 has to
                        # face the same test rather than rest on the sweep's 3 seeds, or it is fitted the same way.
                        (f'ENS {GUT_BRAKE_HZ:.0f} (the gate)', {**SUGAR, **gut(GUT_BRAKE_HZ)}, sweep[60.0]),
                        ('no gut, nothing added', SUGAR, sweep[0.0])):
    floor[name] = v = np.concatenate([hz(run(r, seeds=MORE), 'MN9'), hz(cached, 'MN9')])
    print(f'    {name:22s} MN9 {v.min():3.0f}-{v.max():3.0f} Hz, mean {v.mean():5.1f}, sd {v.std(ddof=1):4.1f}, '
          f'spread {np.ptp(v):3.0f} Hz over {len(v)} draws')
print(f'    So the bars (b) and (c) failed on sit INSIDE the spread of their own conditions. THE BARS DO NOT '
      f'MOVE and the verdicts\n    stay FAIL; what this says is that 3 seeds cannot resolve them, and that '
      f'neither falsifier is anywhere near.')
# and the same for "aPhM1 costs MN9 about a third": that is a RANGE over blocks, not the one figure this file
# used to assert a 0.60-0.72 band on (a fresh block reads outside it).
cost = lambda a, base: 100 * (1 - a.mean() / base.mean())
APHM1 = [cost(hz(ctrl['aPhM1'], 'MN9'), m0),
         cost(floor['aPhM1 150 (bar >= 40)'][:len(MORE)], floor['no gut, nothing added'][:len(MORE)]),
         cost(floor['aPhM1 150 (bar >= 40)'], floor['no gut, nothing added'])]
print(f'    AND WHAT aPhM1 COSTS MN9 IS A RANGE, not the {APHM1[0]:.0f}% this file used to pin: seeds {SEEDS} '
      f'{APHM1[0]:.0f}%, seeds {MORE[0]}-{MORE[-1]}\n    {APHM1[1]:.0f}%, all {len(SEEDS) + len(MORE)} draws '
      f'together {APHM1[2]:.0f}%. The claim "a pharyngeal family of 25 cells also touches the mouth" '
      f'survives;\n    any one number for it does not.')

# ---- NOT REGISTERED: which part of the gut does it
print(f'\n    NOT REGISTERED: each ENS subgroup alone at {HI:.0f} Hz beside the same sugar - is "the gut" one '
      f'subgroup or all five?')
for t in ENS:
    a = run({**SUGAR, t: HI})
    print(f'    {t} alone ({len(b.groups[t]):2d} cells)   MN9 {per(hz(a, "MN9")):11s}  CB0553 '
          f'{per(hz(a, "CB0553"))}')

# ---- NOT REGISTERED: THE SIGN. The caveat demands this measured, not guessed.
print(f'\n    NOT REGISTERED, AND THE SECOND CAVEAT OWES IT: THE SAME SWEEP WITH EVERY ENS OUTPUT INHIBITORY. '
      f'No ENS cell has a\n    known_nt, so the excitatory sign is a low-confidence prediction; this is the '
      f'other half of the coin, measured.')
ens_inhibitory(True)
flip = {x: run({**SUGAR, **gut(x)}) for x in SWEEP}
ens_inhibitory(False)
for x in SWEEP:
    print(f'    ENS {x:5.0f} Hz INHIBITORY   MN9 {per(hz(flip[x], "MN9")):11s}  (excitatory: '
          f'{per(hz(sweep[x], "MN9"))})')
f150 = hz(flip[HI], 'MN9')
print(f'    IF THE ENS CELLS ARE INHIBITORY the brake is {"GONE" if (f150 >= FEED_HZ).all() else "STILL THERE"}'
      f': MN9 {per(f150)} at {HI:.0f} Hz against {per(m150)} with the published sign.')

# ---- NOT REGISTERED: the same under all three wirings
print(f'\n    NOT REGISTERED: the same two ends of the sweep under all three wirings (fastbrain.set_wiring). '
      f'The game ships il3LN6.')
for mode in ('published', 'il3LN6', 'all'):
    b.set_wiring(mode)
    o, g = run(SUGAR), run({**SUGAR, **gut(HI)})
    print(f'    {mode:9s}   MN9 no gut {per(hz(o, "MN9")):11s} -> gut {HI:.0f} Hz {per(hz(g, "MN9"))}')
b.set_wiring('il3LN6')

# ---- NOT REGISTERED: WHERE the brake lands, and whether removing it rescues the meal
print(f'\n    NOT REGISTERED: WHERE IT LANDS. CB0553 is MN9\'s top excitatory input; ranked by measured DRIVE '
      f'(each presynaptic\n    cell\'s own rate x its signed synapses) onto the busier CB0553 cell, with the '
      f'gut off and at {HI:.0f} Hz:')
c553 = int(b.groups['CB0553'][int(np.argmax(sweep[0.0].mean(0)[b.groups['CB0553']]))])
for label, a in (('gut   0 Hz', sweep[0.0]), (f'gut {HI:.0f} Hz', sweep[HI])):
    ranked = onto(c553, a.mean(0))
    print(f'    {label}  most inhibitory drive: ' + ', '.join(f'{k} {v:+,.0f}' for k, v in ranked[:4])
          + f' | strongest excitatory: {ranked[-1][0]} {ranked[-1][1]:+,.0f}')
syn = {k: v for k, v in onto(c553)}
from_ens = {t: round(sum(float(b.w0[e] / W_SYN) for e in out_e if int(b.post[e]) in set(b.groups[t].tolist())))
            for t in BRAKE}
to_mn9 = round(sum(float(b.w0[e] / W_SYN) for e in into9 if lab_of[pre_of[e]] == 'CB0553'))
print(f'    by SYNAPSES alone (wiring, no rates): ' + ', '.join(f'{t} {syn.get(t, 0):+,.0f}' for t in BRAKE)
      + f' onto that CB0553 cell, and CB0553 {to_mn9:+,} onto MN9.\n    ENS -> those two: '
      + ', '.join(f'{t} {from_ens[t]:+,}' for t in BRAKE) + '. ONLY THE CB0219 HALF IS A THREE-HOP ROUTE: '
      f'ENS -> CB0219 ({from_ens["CB0219"]:+,})\n    -> CB0553 -> MN9. ENS\'s direct synapses onto CB0022 are '
      f'NET {from_ens["CB0022"]:+,}, so the gut CANNOT be driving CB0022 up through that edge, and this file '
      f'used to\n    publish "ENS -> CB0219/CB0022 -> CB0553" as if it were. What does drive CB0022 up, ranked '
      f'by the CHANGE in measured drive onto\n    its busier cell between gut 0 and gut {HI:.0f} Hz:')
# which is the honest version of the half-route above: CB0022 rises, but not off an ENS synapse.
c22 = int(b.groups['CB0022'][int(np.argmax(sweep[HI].mean(0)[b.groups['CB0022']]))])
_on0, _on150 = dict(onto(c22, sweep[0.0].mean(0))), dict(onto(c22, sweep[HI].mean(0)))
_gain = sorted(((k, _on150.get(k, 0.0) - _on0.get(k, 0.0)) for k in {**_on0, **_on150}),
               key=lambda kv: -abs(kv[1]))
print(f'    CB0022 itself {per(hz(sweep[0.0], "CB0022"))} -> {per(hz(sweep[HI], "CB0022"))} Hz.  biggest '
      f'drive changes onto it: ' + ', '.join(f'{k} {v:+,.0f}' for k, v in _gain[:4])
      + f'\n    (ENS itself contributes ' + ', '.join(f'{t} {_on150.get(t, 0.0) - _on0.get(t, 0.0):+,.0f}'
                                                      for t in ENS) + f'). THE BIGGEST CHANGE IS '
      f'{_gain[0][0]} {_gain[0][1]:+,.0f}, not an ENS edge,\n    so the route this file publishes is CB0219\'s '
      f'and CB0022\'s rise is NOT explained by a direct synapse from the gut.')
print(f'    SILENCING {" + ".join(BRAKE)} at three gut rates. The pilot reports a partial rescue; here it '
      f'depends entirely on WHERE\n    on the sweep it is tried:')
resc = {}
for x in (45.0, 60.0, HI):
    resc[x] = r = hz(run({**SUGAR, **gut(x)}, silent=BRAKE), 'MN9')
    print(f'    gut {x:5.0f} Hz   MN9 {per(r):11s} with those two silenced, against '
          f'{per(hz(sweep[x], "MN9")):11s} intact and {per(m0)} with no gut at all')
print(f'    A LARGE PARTIAL RESCUE WHERE THE BRAKE IS NOT SATURATED - back over FEED_HZ in '
      f'{int((resc[45.0] >= FEED_HZ).sum())}/3 seeds at 45 Hz and '
      f'{int((resc[60.0] >= FEED_HZ).sum())}/3 at 60 - and NONE AT {HI:.0f} Hz,\n    where MN9 reads '
      f'{per(resc[HI])} with the two cells gone. So those two carry part of the brake and the rest of the gut '
      f'carries the rest.')

print(f'\n    THE GUT ALSO DRIVES DNp65 AND DNpe036 to about {hz(sweep[HI], "DNp65").mean():.0f} and '
      f'{hz(sweep[HI], "DNpe036").mean():.0f} Hz (the sweep table). NEITHER HAS A PUBLISHED\n    FUNCTION and '
      f'the ventral nerve cord is not in v783, so they are READOUTS. Nothing in this file, the README or the '
      f'game\n    may say what they do.')


# ---- THE GAME SIDE, measured BEFORE the player-facing line is believed. The house rule from items 28-30: count
# the chunks of the REAL shipped loop in which the line would fire, and the chunks in which it must not.
import random

import valence

WALK_S = dict(SPEEDS)['normal']                 # the lab's own walker: one step per 0.12 s
LOOP_SEEDS, CHUNKS = (7, 8, 9), 1200            # 60 s of her life per seed, on the held-out seeds
val = valence.load()
b.enable_learning(ODOR_ORNS, rate=0.15)         # the shipped loop learns; this arm runs last, after the sign arm

print(f'\n    THE GAME SIDE. First THE DOSE IN THE GAME\'S OWN UNITS: lab.World.crop is 0..1, one bite fills '
      f'1/{CROP_BITES} of it\n    ({CROP_BITES} bites = {CROP_BITES // FOOD_UNITS} food piles), it empties at '
      f'{CROP_EMPTY:.5f} a chunk, and it drives all 79 ENS cells at {GUT_HZ:.0f} Hz x crop SQUARED - a stretch\n'
      f'    receptor reports distension, and a crop with a little in it is not distended. Sugar at the game\'s '
      f'{SUGAR_HZ:.0f} Hz, 1 s from rest:')
ladder = {}
for bites in (0, 20, 40, 60, 80, 100, 120, CROP_BITES):
    crop = min(1.0, bites / CROP_BITES)
    ladder[bites] = a = hz(run({**SUGAR, **gut(GUT_HZ * crop ** 2)}), 'MN9')
    print(f'    {bites:3d} bites  crop {100 * crop:3.0f}%  ENS {GUT_HZ * crop ** 2:5.1f} Hz   MN9 {per(a):11s}  '
          f'{"EATS" if a.mean() >= FEED_HZ else "STOPS"}'
          f'{"   <- the most ONE PILE can reach" if bites == FOOD_UNITS else ""}')
print(f'    THIS LADDER IS NOT MONOTONIC - MN9\'s mean goes '
      + '/'.join(f'{ladder[x].mean():.0f}' for x in (0, 20, 40, 60))
      + f' over the first four rungs - so read it as a dose RANGE,\n    not a dose-response curve: 1 Hz is one '
      f'spike from two cells over {MS} ms, and the sd of these conditions is '
      f'{floor["ENS 45 (bar <= 20)"].std(ddof=1):.1f} Hz (the noise-floor block\n    above). '
      f'AND THE ROW THAT MATTERS IS {FOOD_UNITS} BITES: one pile is lab.FOOD_UNITS = {FOOD_UNITS} '
      f'bites against CROP_BITES = {CROP_BITES}, so eating a whole pile\n    straight through reaches crop 0.5 '
      f'and {GUT_HZ * 0.25:.1f} Hz - UNDER the {GUT_BRAKE_HZ:.0f} Hz the sweep needs. The bites counted here '
      f'are also back-to-back and ignore\n    CROP_EMPTY; with the decay a bite nets '
      f'1/{round(1 / (1 / CROP_BITES - CROP_EMPTY))} of a crop, so it takes about '
      f'{(GUT_BRAKE_HZ / GUT_HZ) ** 0.5 / (1 / CROP_BITES - CROP_EMPTY):.0f} continuous bites, more than one '
      f'pile, to reach crop {(GUT_BRAKE_HZ / GUT_HZ) ** 0.5:.3f}.')


def play(scene, seed, chunks, endless=False, no_gut=False):
    """The lab's own loop (LabScreen.run_brain + after_chunk + its 0.12 s walker) on a shipped scene, every
    field read AFTER react() exactly as LabScreen.explain reads them. The brain learns here, as in the game."""
    w = World()
    random.seed(seed)                           # scene layout, react(), the walker: all the global RNG
    w.scene(scene)
    _seed(seed)
    b.forget()
    b.rest()
    rows, walked, hurt = [], 0.0, 0.0
    for k in range(chunks):
        while walked <= k * CHUNK_MS / 1000:
            w.step()
            walked += WALK_S
        if endless:
            w.items[w.fly] = ['sugar', FOOD_UNITS]
        if no_gut:
            w.crop = 0.0
        r = b.live_step(w.senses(), CHUNK_MS, *w.teaching())
        lvl = lambda key: r[val[key]].mean() / float(val[key + '_ref'])
        hurt += 0.35 * (min(1.0, max(lvl('pain_bitter'), lvl('pain_threat'))) - hurt)
        eat = float(r[b.groups['MN9']].max())
        w.react(eat, float(r[b.groups['DNp01']].max()), max(float(r[b.groups[t]].max()) for t in TOUCH), hurt,
                b.odor_values())
        tastes = set(w.contact())
        rows.append((eat, w.crop, w.hunger, w.eaten,
                     float(bool(tastes - {'water', 'bitter'}) and 'bitter' not in tastes)))
    return np.array(rows)


print(f'\n    THEN THE SHIPPED LOOP: every scene, {len(LOOP_SEEDS)} seeds x {CHUNKS:,} chunks of {CHUNK_MS} ms '
      f'({CHUNKS * CHUNK_MS / 1000:.0f} s of her life each).\n    "line" = the exact gate LabScreen.explain '
      f'and Sim.explain both use, which is lab.gut_line returning anything: food under her that is not poison\n'
      f'    or water, MN9 under FEED_HZ, and a gut rate that does not round to 0 Hz. "CAUSAL" is the subset '
      f'where the gut is over\n    GUT_BRAKE_HZ ({GUT_BRAKE_HZ:.0f} Hz, crop '
      f'{(GUT_BRAKE_HZ / GUT_HZ) ** 0.5:.3f}) and the line may say the gut stopped her. "tail" is the chunks '
      f'with a crop\n    too thin to report, where the old bare-`if w.crop` gate printed "0% full, 0 Hz" and '
      f'this one says nothing.')
say = lambda crop, eat: gut_line(crop, GUT_HZ * crop ** 2, eat)
tot, scene_fire = {'line': 0, 'causal': 0, 'food': 0, 'shut0': 0, 'tail': 0, 'chunks': 0}, {}
peak_crop = {}
for name, _ in SCENES:
    fire = causal = food = shut0 = tail = bites = 0
    top = 0.0
    for sd in LOOP_SEEDS:
        a = play(name, sd, CHUNKS)
        shut = (a[:, 4] > 0) & (a[:, 0] < FEED_HZ)             # food under her, mouth shut: the gate's other half
        shown = np.array([bool(say(c, e)) for c, e in zip(a[:, 1], a[:, 0])]) & shut
        fire += int(shown.sum())
        causal += int((shown & (GUT_HZ * a[:, 1] ** 2 >= GUT_BRAKE_HZ)).sum())
        shut0 += int((shut & (a[:, 1] == 0)).sum())
        tail += int((shut & (a[:, 1] > 0) & ~shown).sum())
        food += int((a[:, 4] > 0).sum())
        bites += int(a[-1, 3])
        top = max(top, float(a[:, 1].max()))
    scene_fire[name], peak_crop[name] = (fire, food, bites, causal), top
    for k, v in (('line', fire), ('causal', causal), ('food', food), ('shut0', shut0), ('tail', tail),
                 ('chunks', CHUNKS * len(LOOP_SEEDS))):
        tot[k] += v
    print(f'    {name:10s} line {fire:5,} of {CHUNKS * len(LOOP_SEEDS):,} chunks, CAUSAL FORM {causal:5,}; '
          f'{food:5,} had food under her, {bites:4,} bites, fullest crop {100 * top:3.0f}%')
print(f'    ALL SCENES: the line fires in {tot["line"]:,} of {tot["chunks"]:,} chunks, which is '
      f'{100 * tot["line"] / max(1, tot["food"]):.0f}% of the {tot["food"]:,} with food under her.\n'
      f'    THE CAUSAL FORM FIRES IN {tot["causal"]:,} OF THEM. The fullest crop reached in ANY shipped scene '
      f'is {100 * max(peak_crop.values()):.0f}% ({GUT_HZ * max(peak_crop.values()) ** 2:.0f} Hz), '
      f'under\n    the {GUT_BRAKE_HZ:.0f} Hz the sweep needs, so AS SHIPPED THE GUT IS NEVER WHAT STOPS A MEAL '
      f'and the line says so {tot["line"]:,} times instead of\n    claiming otherwise. That is a consequence '
      f'of CROP_BITES = 2 x FOOD_UNITS, a calibration choice, not a fact about flies.')
print(f'    THE CONTROLS, AND WHICH OF THEM ARE REAL. '
      + ', '.join(f'{n} {scene_fire[n][1]:,} food chunks' for n in ('roam', 'obstacles', 'pain', 'frustrate'))
      + f':\n    only `frustrate` is informative - food under her all day and never a bite, so the gate is '
      f'live and stays silent. roam/obstacles/pain\n    reach the gate 0 times for an unrelated reason (no '
      f'food under her at all), so their 0s are VACUOUS. So is the old\n    "{tot["shut0"]:,} chunks with the '
      f'mouth shut on an EMPTY crop and no line": crop == 0 and the gate\'s crop > 0 are DISJOINT BY\n    '
      f'CONSTRUCTION. The non-vacuous version is the tail: {tot["tail"]:,} chunks hold a crop too thin to '
      f'report ({100 * (0.5 / GUT_HZ) ** 0.5:.1f}% or less,\n    the '
      f'{round((0.5 / GUT_HZ) ** 0.5 / CROP_EMPTY)} chunks of decay at the end of every meal) where the old '
      f'gate printed "0% full, 0 Hz ... it stops because the wiring\n    says stop" and this one is silent.')
print('    THE SENTENCE ITSELF, printed from lab.gut_line so the file and the game cannot drift apart. BOTH '
      f'FORMS, at the fullest crop\n    any shipped scene reaches and at the 120 bites it would take to brake:'
      f'\n    IN PLAY ({100 * max(peak_crop.values()):.0f}%): ' + say(max(peak_crop.values()), 0.0)
      + f'\n    NEVER IN PLAY ({100 * 120 / CROP_BITES:.0f}%): ' + say(120 / CROP_BITES, ladder[120].mean()))

# ---- the regression the crop rule could cause: can she still eat herself full?
print(f'\n    DOES SHE STILL EAT HERSELF FULL? The "Full up" mission needs hunger under 0.25 with her mouth '
      f'shut on sugar.\n    An endless sugar pile under her, {CHUNKS:,} chunks, with the gut and with the crop '
      f'held at 0:')
full = {}
for label, no_gut in (('with the gut', False), ('crop held at 0', True)):
    full[label] = out = []
    for sd in LOOP_SEEDS:
        a = play('roam', sd, CHUNKS, endless=True, no_gut=no_gut)
        under = np.flatnonzero(a[:, 2] < 0.25)
        out.append((int(a[-1, 3]), float(a[:, 2].min()), int(under[0]) if len(under) else -1,
                    float(a[:, 1].max())))
    print(f'    {label:15s} bites {"/".join(str(x[0]) for x in out)}, lowest hunger '
          f'{"/".join(f"{x[1]:.2f}" for x in out)}, first chunk under 0.25 '
          f'{"/".join(str(x[2]) if x[2] >= 0 else "never" for x in out)}, fullest crop '
          f'{"/".join(f"{100 * x[3]:.1f}%" for x in out)}')

# HOW CLOSE DOES "UNREACHABLE" COME? An endless pile SOUNDS like the worst case and IS NOT: it sates her in
# about 160 chunks, after which she stops biting and the crop decays, so it peaks LOWER than the richest shipped
# scene. Print both and let the bigger one be the margin. One net bite is 1/CROP_BITES - CROP_EMPTY of a crop
# and the rate goes as crop SQUARED, so near the peak a bite is worth about 2 x GUT_HZ x crop x that.
# AND THE ENDLESS PILE HAS TO GO ON THE RIGHT FLOOR. The regression arm above lays it on `roam`, an empty
# floor, where she sates and stops; a judge measuring the SAME arm on `feast` got a HIGHER crop, because a
# mixed buffet keeps her eating after `roam` has sated her. Both numbers are right; they are different
# conditions, and the margin belongs to the larger. "Unreachable" is a claim about the BEST case for the brake.
endless_peak = {'roam': max(x[3] for x in full['with the gut'])}
endless_peak['feast'] = max(float(play('feast', sd, CHUNKS, endless=True)[:, 1].max()) for sd in LOOP_SEEDS)
print(f'    AN ENDLESS PILE ON EACH FLOOR, {len(LOOP_SEEDS)} seeds: '
      + ', '.join(f'{k} peaks at crop {100 * v:.1f}% = {GUT_HZ * v ** 2:.1f} Hz' for k, v in endless_peak.items())
      + f'.\n    `roam` sates her and the crop then decays; `feast` keeps her eating, so the EMPTY FLOOR IS NOT '
        f'THE WORST CASE.')
endless_top = max(endless_peak.values())
endless_hz = GUT_HZ * endless_top ** 2
closest = max(endless_top, max(peak_crop.values()))
closest_hz = GUT_HZ * closest ** 2
_bite = 2 * GUT_HZ * closest * (1 / CROP_BITES - CROP_EMPTY)
print(f'    HOW CLOSE IT COMES. The closest ANY arm here gets to GUT_BRAKE_HZ '
      f'{GUT_BRAKE_HZ:.0f} is crop {100 * closest:.1f}% = {closest_hz:.1f} Hz,\n    short by '
      f'{GUT_BRAKE_HZ - closest_hz:.1f} Hz - about {(GUT_BRAKE_HZ - closest_hz) / _bite:.0f} net bites, a margin '
      f'of {100 * (GUT_BRAKE_HZ - closest_hz) / GUT_BRAKE_HZ:.0f}%. That margin is a property of CROP_BITES,'
      f'\n    which nothing anchors: it is not a measured distance between a fly and its brake.')


# ---- EVERY PUBLISHED NUMBER, PINNED. These run on values already measured above and start no new simulation, so
# they cannot shift the RNG: the file reads the same with them and without them.
assert len(ENS_IX) == 79 and [len(b.groups[t]) for t in ENS] == [10, 10, 29, 12, 18], 'the ENS census'
assert set(annotation(b.ids[ENS_IX], 'known_nt')) == {''}, 'no ENS cell may have a measured transmitter'
assert int((ens_sign > 0).sum()) == 73 and int((ens_sign < 0).sum()) == 6, 'the published ENS signs'
assert sum(1 for e in out_e if int(b.post[e]) in mn9_set) == 0, 'ENS -> MN9 must be 0 direct edges'
assert [len(b.groups[t]) for t in CONTROLS] == [25, 37, 68, 166], 'the control families (JO-FV is 166, not 170)'
assert a_pass and list(m0.round()) == [68, 62, 59] and list(m150) == [0, 0, 0], '(a) PASS, and its numbers'
assert not b_pass and (m30 >= 30).all() and int((m45 <= 20).sum()) == 1, '(b) FAILS on two seeds of ENS 45'
assert drop > 0.5 and mid == [45.0], '(b) is NOT falsified: graded, and with a point at the threshold'
assert not c_pass and int((hz(ctrl['aPhM1'], 'MN9') < 40).sum()) == 1, '(c) FAILS on one aPhM1 seed'
# `== 35 >= FEED_HZ` used to be one chain, and its second half compared two literals and could never fail.
assert min(hz(ctrl[t], 'MN9').min() for t in CONTROLS) == 35, "(c)'s lowest judged control reading"
assert min(floor['aPhM1 150 (bar >= 40)'].min(), *(hz(ctrl[t], 'MN9').min() for t in CONTROLS)) >= FEED_HZ, \
    '(c) is NOT falsified: no control draw, in either block, takes MN9 under FEED_HZ'
assert 20 < min(APHM1) and max(APHM1) < 50, 'what aPhM1 costs MN9, as a range over blocks and not one figure'
assert d_pass and list(spec['DNp01'][0].round()) == [168, 172, 170], '(d) PASS, and the loom is untouched'
# NOT `assert not (the game-rate row clears 15%)`: that pinned seed noise as a fact. On these three seeds it
# misses by 3 spikes; of the next 10 draws 8 clear it and 2 do not. Pin the SIZE of the move, not the side, so
# the README can say "too few spikes to judge either way" and stay true.
assert max(abs(spec['DNp42*'][1] - spec['DNp42*'][0])) <= 6 and _g[0].mean() < 20, \
    'the game-rate bitter row moves by a few spikes on a low reading: too few for a 15% bar either way'
assert floor['ENS 45 (bar <= 20)'].min() == 6 and floor['ENS 45 (bar <= 20)'].max() == 32, "(b)'s own noise"
# THE GATE, PINNED ON THE SAME 13 DRAWS THAT RETIRED 45 - not on the sweep's 3. 45's MEAN is 20.3 here, ABOVE
# FEED_HZ, which is why it is no longer the gate; GUT_BRAKE_HZ has to be under FEED_HZ on EVERY one of them.
assert floor[f'ENS {GUT_BRAKE_HZ:.0f} (the gate)'].max() < FEED_HZ, \
    'GUT_BRAKE_HZ must take MN9 under FEED_HZ on every draw, not on average'
assert floor['ENS 45 (bar <= 20)'].mean() > FEED_HZ, \
    "and 45 must not: this is the measurement that retired it, so if it ever flips, say so"
assert (f150 >= FEED_HZ).all() and list(f150) == [64, 64, 66], 'INHIBITORY ENS: the brake is gone'
# THE GAME-SIDE COUNTS DRIFT WHENEVER lab.py CHANGES, unlike every brain-side figure above, which depends only
# on the connectome and the seeds and reproduces to the digit. These are counted over lab.World's own loop, so a
# merge that adds a few hundred lines to lab.py moves them (1,698/5,766/906 when this file shipped, on a tree
# ~440 lines of lab.py ago). Re-measure and re-pin them; never hand-edit them toward an older number.
assert tot['line'] == 1371 and tot['food'] == 5459 and tot['shut0'] == 910 and tot['chunks'] == 28800, \
    'the shipped-loop counts'
assert tot['causal'] == 0 and GUT_HZ * max(peak_crop.values()) ** 2 < GUT_BRAKE_HZ, \
    'THE NEGATIVE FINDING: the causal form of the line is unreachable at the shipped pile size'
# The same finding against the most food this loop can put under her. If a change to CROP_BITES, to the walker
# or to the scenes ever takes this over the gate, THIS assert is what must fail: the negative finding would end.
assert closest_hz < GUT_BRAKE_HZ, \
    'not even an endless pile reaches the gate - and the README publishes by how little'
assert tot['tail'] == 20, 'the decay tail the old bare-truthiness gate used to print "0% full, 0 Hz" in'
assert all(scene_fire[n][1] == 0 for n in ('roam', 'obstacles', 'pain')), \
    'and their 0 lines are VACUOUS: no food under her at all, so the gate is never reached in them'
assert scene_fire['frustrate'][1] > 2000 and scene_fire['frustrate'][2] == 0 and scene_fire['frustrate'][0] == 0, \
    'frustrate is the ONLY real control: food under her all day, never a bite, so never the line'
assert all(x[2] >= 0 and x[2] < 240 for x in full['with the gut']), 'she must still be able to eat herself full'
assert all(x[2] < y[2] for x, y in zip(full['crop held at 0'], full['with the gut'])), 'and the gut must slow it'
print(f'\n    PASS (a) and (d); FAIL (b) and (c), both as registered and neither falsified - AND THE BRAKE THAT '
      f'(a) PASSES ON IS\n    UNREACHABLE IN THE SHIPPED GAME: its causal line fires {tot["causal"]} times in '
      f'{tot["chunks"]:,} chunks, because CROP_BITES = 2 x FOOD_UNITS\n    puts one whole pile at crop 0.5 and '
      f'the sweep needs {(GUT_BRAKE_HZ / GUT_HZ) ** 0.5:.3f}. Every figure above is from this one run, and the '
      f'asserts that pin them\n    have just passed.')
