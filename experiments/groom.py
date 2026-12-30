"""Aimed grooming: she cleans the spot that was touched.

Seeds, Ravbar, Chung, Hampel, Midgley, Mensh & Simpson 2014, "A suppression hierarchy among competing motor
programs drives sequential grooming in Drosophila" (eLife 3:e02951, doi:10.7554/eLife.02951), dusted flies and
found that the cleaning movements run in a fixed order because the earlier ones SUPPRESS the later ones, and
that cleaning a body part reduces that part's own sensory drive. Eye and head cleaning sit at the top of that
hierarchy. Eichler, Hampel, Alejandro-Garcia, Hanson, Bhandari, Farrell, Alvarez-Rivera, Sanchez, Clements,
Levine, Zlatic, Cardona & Seeds 2024, "Somatotopic organization among parallel sensory pathways that promote a
grooming sequence in Drosophila" (eLife 12:RP87602, doi:10.7554/eLife.87602), then reconstructed the head's
mechanosensory map at synaptic resolution IN FAFB - the same EM volume FlyWire segments, so that map and the
connectome in this repository are reconstructions OF THE SAME INDIVIDUAL ANIMAL. That provenance is unusually
strong and it is rare; almost everything else this project tests comes from a different fly in a different lab.
(The two citations are taken from the brief that commissioned this file. This machine is offline and nothing in
this repository can check a DOI, so they are quoted provenance and not verified provenance.)

The question here is whether THIS connectome aims: whether which head bristles are touched is readable one
synapse later in which descending neuron fires, whether the left-right place of the touch survives, and whether
Seeds' suppression shows up as wiring rather than as a rule.

CAVEATS THAT COME BEFORE THE NUMBERS, and that ship before them anywhere a player reads
  * **THERE IS NO PUBLISHED FUNCTION FOR DNg15, DNg35, DNg84, DNg85, DNge036, DNge054, DNge067 OR DNge132.**
    They are READOUTS, NOT CLAIMS - the same status this project gives DNa11 and DNp32. They are named here as
    channels because they separate the bristle classes, and for no other reason. NO SENTENCE IN THIS FILE, THE
    README OR THE GAME MAY ATTACH A BEHAVIOUR WORD TO ANY OF THEM: not cleaning, not grooming, not aiming, not
    sweeping, not avoiding. DNg12_e is the one type in this panel the brief reports as having a published
    grooming role; this file does not rely on that, cites no paper for it, and reads it exactly like the rest.
  * THE VENTRAL NERVE CORD IS NOT IN v783. Every cell read here is a descending neuron, which means the thing it
    does to the body is in the half of the animal this dataset does not contain. "A channel" is the strongest
    word available and it is the only one used.
  * THE 150 Hz DRIVE IS A LABELLED RULE (lab.STIM_HZ), like lab.SMELL_HZ and SAG's 40 Hz. Nothing measures how
    hard a real bristle fires when a real leg sweeps it. Which bristles a touch drives, and how hard, is this
    project's invention; EVERYTHING DOWNSTREAM OF THE BRISTLES IS WIRING.
  * MATCHING FlyWire's BM_* TYPES TO EICHLER'S MAP IS BY NAME AND ANATOMY, NOT SHOWN HERE. "Eye bristles" in
    this file means "FlyWire's BM_InOm type", never "the cells Eichler et al. traced".
  * SEEDS ARE POISSON REPLICATES OF ONE BRAIN: one weight set, one sign assignment, N noise draws. 3/3 means
    "robust to this brain's noise", NEVER "robust across flies".
  * A SIDE IS A MODEL SIDE. Cells are split by FlyWire's `side` annotation, and the drive is applied to one
    side's cells of a type. Nothing here measures where on a real head a bristle sits.

THE PILOT THIS IS REGISTERED AGAINST (the brief's, plus my own three-seed pilot on seeds 1-3; NOT re-run in this
commit, and not quotable as a result until the measurement below has produced its own). The brief reports 14
head-bristle classes and 2,667 mechanosensory cells, and sense -> DN in ONE synapse: BM_InOm -> DNg84 +2,763
ipsi / +1 contra, BM_Ant -> DNg15 +658 / +1,075, BM_Hau -> DNge067 +480, BM_Taste -> DNge036 +1,635, with gain
control running back the other way (BM_Ant <-> CB0496 +541 out / -624 back, BM_InOm <-> CB0109 +1,476 / -2,243).
Its rate pilot: BM_InOm@left -> DNg84 212/0 in 3/3; BM_Ant tops DNg15, BM_InOm tops DNge132, BM_Hau tops
DNge067; eye bristles added to antennal drive take DNg15 from 70/114 to 1/164 while the eye channel moves +5%;
at the spike-matched 5.4 Hz they leave DNg15 at 63/112; sugar, bitter, shadow and heat leave every one of these
DNs under 45 Hz; and all four TOUCH types at 150 Hz leave MDN at 0 and DNa02 at 22 Hz. EVERY ONE OF THOSE IS RE-
MEASURED BELOW ON HELD-OUT SEEDS, including the census and the synapse counts, and where my numbers differ from
the brief's the difference is printed rather than quietly adopted.

REGISTERED BELOW, BEFORE ANY MEASUREMENT OF MY OWN IS IN THIS FILE. Clauses (a)-(g) are fixed in this commit and
nothing is measured in it. THE BARS DO NOT MOVE AFTERWARDS, whatever the numbers turn out to be: a failed bar is
a result, not a bug. (a)-(f) are the brief's. (g) IS ONE THIS FILE ADDS, because (c) alone cannot tell Seeds'
hierarchy from "more bristle drive suppresses less bristle drive", and a hierarchy claim that cannot tell those
apart is not worth publishing. Several arms below are NOT registered predictions but controls this file owes
anyway, and they say so where they print: the re-measured census and wiring table, the cell-count-matched eye
subset that (g) needs and does not fix, the reverse direction of the hierarchy, where the suppression lands, and
the DNge132 -> MDN route driven to saturation.

HOW EVERY ARM IS RUN. FastBrain(seed=1, fix_smell=True, wiring='il3LN6') - the game's brain, which brainproc.py
builds the same way. 1 s per condition from rest, HELD-OUT seeds 7, 8, 9 (my pilot used 1-3; the brief's used
its own), each a Poisson replicate. Where a verdict lands near its bar it is re-run on a SECOND BLOCK of 10
seeds, 10-19, and the spread, mean and sd are published; a figure that moves between blocks ships as a bound and
never as a fact. A channel is read as THE BUSIEST CELL OF ITS TYPE ON ONE SIDE (the side-split form of
brain.type_rate, which the game uses everywhere), because laterality is the thing being measured.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\groom.py
"""
REGISTERED = [
    ('a', 'somatotopy survives: the side that was touched is the side that answers',
     'BM_InOm at 150 Hz on ONE side drives the DNg84 cell on that side to >= 150 Hz and the DNg84 cell on the '
     'other side to <= 10 Hz, in 3/3 seeds, and the mirror image when the drive is on the other side',
     'the contralateral reading exceeds 50% of the ipsilateral one in any seed of either side - the model has '
     'no left and right here'),
    ('b', 'the touched part is decodable one synapse later',
     'BM_Ant, BM_InOm, BM_Hau and BM_Taste, each at 150 Hz on the left, put four DIFFERENT channels on top - '
     'DNg15, DNge132, DNge067 and DNge036 respectively - in 3/3',
     'any two of the four put the same channel on top in any seed - the channels do not say which part was '
     'touched'),
    ('c', "Seeds' suppression hierarchy, in the wiring",
     'adding BM_InOm at 150 Hz to BM_Ant at 150 Hz ON THE SAME SIDE cuts the ipsilateral antennal channel '
     '(DNg15) by >= 50% per seed, while the ipsilateral eye channel (DNge132, against eye bristles alone) '
     'changes by < 20% per seed, in 3/3',
     'the ipsilateral antennal channel does not fall at all'),
    ('d', 'it is not a spike-count effect',
     'with the eye bristles at the SPIKE-MATCHED rate instead - 150 Hz x (left BM_Ant cells / left BM_InOm '
     'cells), so both populations inject the same drive spikes per second - the ipsilateral antennal channel '
     'stays at >= 85% of its undisturbed value per seed, in 3/3',
     'the matched rate cuts it by >= 50% as well - then (c) is a spike count and means nothing'),
    ('e', 'specificity: these channels are touch channels, not arousal readouts',
     "the game's own sugar, the game's own poison, a looming shadow (LPLC2 at 150 Hz) and heat (TRN_VP2 at 150 "
     'Hz) each leave ALL NINE descending readouts under 45 Hz, in 3/3',
     'any of the four puts any of the nine over 100 Hz in any seed - inside the range the bristles themselves '
     'produce, so the channel would not be reporting touch'),
    ('f', 'THE NEGATIVE ONE: touch does not reach the walking or steering commands',
     "the game's own touch set (lab.TOUCH: BM_Ant, BM_Fr, BM_FrOr, BM_Hau) at 150 Hz - on the left, on the "
     'right, and on both - leaves MDN under CMD_HZ (30 Hz) and both DNa02 cells and their left-right '
     'difference under TURN_HZ (60 Hz), in 3/3',
     'MDN reaches CMD_HZ or the DNa02 difference reaches TURN_HZ in any seed - then the back-off the game '
     'ships IS in the wiring and this file was wrong about it'),
    ('g', "THIS FILE ADDS IT, because (c) is confounded without it: the suppression is eye-bristle-specific "
     'and not "more bristle drive"',
     'BM_Taste, BM_Vib, BM_Hau, BM_Fr and BM_vOcci_vPoOr, each at 150 Hz on the same side as the antennal '
     'drive, leave the ipsilateral antennal channel at >= 75% of its undisturbed value per seed, in 3/3, '
     'where BM_InOm leaves it under 25%',
     'any of the five cuts it by >= 50% - the suppression is bulk bristle drive and Seeds is the wrong name '
     'for it'),
]

for _k, _n, _c, _f in REGISTERED:
    print(f'({_k}) {_n}:\n      {_c}\n      FALSIFIED IF {_f}')
print('\nNONE of DNg15, DNg35, DNg84, DNg85, DNge036, DNge054, DNge067 or DNge132 has a published function. They '
      'are READOUTS,\nnot claims, and no sentence anywhere may attach a behaviour to them. The 150 Hz bristle '
      'drive is a LABELLED RULE\n(lab.STIM_HZ); everything downstream of the bristles is wiring. The ventral '
      'nerve cord is not in v783, so what any\nof these descending neurons does to the body cannot be read '
      'here at all. Registered; not yet measured.')

# RESULT, from one run of this file. The registration above is byte-identical to commit d19cfd1; this comment
# and everything below it is what the measurement found, on held-out seeds 7-9 with a second block of 10.
#   (a) PASS. BM_InOm at 150 Hz on the left puts the left DNg84 at 213/214/213 Hz and the right at 0/0/0; on
#       the right, 203/204/202 and 0/0/0. The quiet side is SILENT, not merely low, both ways round. The
#       wiring says why and it was re-measured: BM_InOm -> DNg84 is +2,763 ipsilateral and +1 contralateral.
#   (b) PASS. Four bristle classes, four different channels on top, 3/3 seeds, and the same when the channels
#       are read on the driven side alone: BM_Ant -> DNg15 112 Hz, BM_InOm -> DNge132 174, BM_Hau -> DNge067
#       95, BM_Taste -> DNge036 213. Worst seed's margin over the runner-up channel: 55 Hz.
#   (c) PASS. Eye bristles added to antennal drive on the same side cut the ipsilateral antennal channel by
#       82/92/94% while the eye channel moves +7.4 to +8.1%. AND THE CONTRALATERAL ANTENNAL CHANNEL RISES BY
#       47%: what was measured is not "the antennal channel is switched off" but "it is switched off on the
#       touched side". The other direction was run too and the eye channel is not suppressed; it rises 8%.
#   (d) FAIL AS REGISTERED, NOT FALSIFIED, AND THE BAR SITS INSIDE ITS OWN CONDITION'S NOISE. The spike-matched
#       eye drive (5.41 Hz, the rate at which 555 eye bristles inject what 20 antennal bristles do) leaves the
#       antennal channel at 103/99/82% of undisturbed against a >= 85% bar: one seed misses by 3 points, which
#       is 12 spikes on a 70 Hz reading. Over 13 draws the same ratio spans 82-117% (sd 10.9), so 3 seeds
#       cannot resolve that bar; 2 of 13 draws fall under it. THE BAR DOES NOT MOVE AND THE VERDICT STAYS FAIL.
#       The falsifier - a 50% cut on spike count alone - is nowhere near: the eye bristles' own 150 Hz arm cuts
#       89%. What survives as a bound is that 82-117% and 6-18% do not overlap.
#   (e) PASS. The busiest reading in the whole panel under sugar, poison, a looming shadow or heat is DNg84 at
#       38 Hz under the game's own sugar (33-39 Hz over 13 draws), against a 45 Hz bar. The cross-talk is real
#       and it is published rather than rounded away.
#   (f) PASS, AND IT IS THE NEGATIVE FINDING. The game's own touch set at 150 Hz leaves MDN at EXACTLY ZERO on
#       every seed and every side, and the DNa02 left-right difference at 31 Hz at worst against a 60 Hz gate.
#       The best case touch can have - all 15 bristle types at once - puts MDN at 10-16 Hz over 13 draws,
#       still under CMD_HZ. The two-hop route the brief points at carries +19 synapse-equivalents over 6 edges,
#       not the +299 it reports, and holding DNge132 at twice the rate the bristles drive it to leaves MDN at
#       0. SO THE GAME'S "backing off an obstacle" IS A RULE, NOT THE BRAIN - and the rule reads the BRISTLES'
#       OWN rate (lab.py: `if touch_hz >= TOUCH_HZ`), which is a real measured sensory rate, so what is
#       scripted is the step from afferent to action and nothing before it.
#   (g) PASS, AND READ THE COUNT-MATCHED ARM BEFORE BELIEVING THE WORD "SPECIFIC". Five other bristle classes
#       at 150 Hz leave the antennal channel at 84-165% of undisturbed where the eye bristles leave 6-18%. But
#       the eye bristles are 555 cells on a side against 35, 18, 5, 6 and 27, and a RANDOM 35 of them suppress
#       12% where 35 taste bristles suppress 5% - 5 spikes apart on a 70 Hz reading, spreads overlapping -
#       while 200 of them suppress 70%. THE SUPPRESSION IS GRADED IN THE NUMBER OF EYE BRISTLES, so most of the
#       92% wipe is population size, not identity. "Seeds' hierarchy is in this wiring" is NOT what was
#       measured.
#   WHERE IT LANDS, not registered: on CB0443, 2 cells with -228 synapses onto the left DNg15 cell. Silenced -
#       and judged against its OWN undisturbed arm, because silencing an inhibitory cell raises the channel
#       either way - the eye bristles take the antennal channel to 65% instead of 11%. CB0109, which the brief
#       names as the eye bristles' gain control, has -104 real synapses onto the same cell and rescues
#       nothing: that arm could have come out either way and did not.
#   AND A METHODS NOTE THAT NEARLY COST THIS FILE ITS (f): NO READOUT MAY BE IN THE LIVE SET. live_start zeroes
#       a type's refractory period, so a DNge132 listed there reads 297-301 Hz where the bristles drive it to
#       174, and that alone moves the all-bristles MDN arm from 13 Hz to 23 Hz against a 30 Hz gate. It is
#       measured at the bottom of this file rather than asserted from memory.

import numpy as np

from brain import annotation
from fastbrain import FastBrain, W_SYN, _seed, tonic_mv
from lab import SENSOR_TYPES, TOUCH, STIM_HZ, TEMP_TYPES, World, CMD_HZ, TURN_HZ

SEEDS = (7, 8, 9)                       # HELD OUT: my pilot used 1-3, the brief's used its own
MORE = tuple(range(10, 20))             # the second block, for every verdict that lands near its bar
MS = 1000                               # 1 s per read from rest
HI = float(STIM_HZ)                     # the game's full-strength rule, 150 Hz
BAR_E = 45.0                            # clause (e)'s bar
PAIRS = [('BM_Ant', 'DNg15'), ('BM_InOm', 'DNge132'), ('BM_Hau', 'DNge067'), ('BM_Taste', 'DNge036')]
CHANNELS = [c for _, c in PAIRS]
READOUTS = ['DNg15', 'DNg35', 'DNg84', 'DNg85', 'DNge036', 'DNge054', 'DNge067', 'DNge132', 'DNg12_e']
OTHERS = ['BM_Taste', 'BM_Vib', 'BM_Hau', 'BM_Fr', 'BM_vOcci_vPoOr']     # clause (g): the five other classes
HEAT = TEMP_TYPES['heat']

b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')      # the game's brain (brainproc.py builds the same)
BM = sorted(t for t in b.groups if str(t).startswith('BM_'))
# ONE live set for every arm, and NO READOUT IS IN IT: live_start zeroes a type's refractory period, so a
# DNge132 in the live set is a different cell (measured at the bottom: 299 Hz where the bristles drive it to
# 174). The saturation arm uses set_bias instead, which leaves the refractory period alone.
b.live_start(list(dict.fromkeys(SENSOR_TYPES + BM + HEAT + ['LPLC2'])))
pre_of = np.repeat(np.arange(b.n), np.diff(b.ptr))
lab_of = np.array([str(x) for x in b.label])
per = lambda v: '/'.join(f'{x:.0f}' for x in v)
hz = lambda a, t: a[:, b.groups[t]].max(axis=1)             # brain.type_rate, per seed: the busiest cell
def sh(a, t, s):                                            # the same, restricted to one side's cells
    ix = b.groups[t]
    return a[:, ix[b.side[ix] == s]].max(axis=1)
nside = lambda t, s: int((b.side[b.groups[t]] == s).sum())
ratio = lambda on, off: on / np.maximum(off, 1e-9)          # per seed, paired: run() reseeds per seed


def run(rates, seeds=SEEDS, ms=MS, silent=(), extra=None):
    """Every neuron's mean rate (Hz) per seed, `ms` from rest, driven by {type: Hz}. Reseeds per seed, so a
    block inserted anywhere in this file reads exactly the same."""
    if silent:
        b.silence(list(silent))
    out = []
    for s in seeds:
        _seed(s)
        b.rest()
        out.append(b.live_step(dict(rates), ms, extra=extra))
    if silent:
        b.silence(list(silent), on=False)
    return np.array(out)


def syn(pre_t, post_t):
    """Signed synapse-equivalents pre_t -> post_t, as (ipsilateral, contralateral)."""
    src = set(b.groups[pre_t].tolist())
    out = {}
    for e in np.flatnonzero(np.isin(b.post, b.groups[post_t])):
        p = int(pre_of[e])
        if p in src:
            k = 'ipsi' if b.side[p] == b.side[int(b.post[e])] else 'contra'
            out[k] = out.get(k, 0.0) + float(b.w0[e] / W_SYN)
    return round(out.get('ipsi', 0.0)), round(out.get('contra', 0.0))


# ---- NOT REGISTERED: the census, re-measured rather than trusted
mech = np.array([x == 'mechanosensory' for x in annotation(b.ids, 'cell_class')])
BM_IX = np.concatenate([b.groups[t] for t in BM])
sub = list(annotation(b.ids[BM_IX], 'cell_sub_class'))
print(f'\nFLYWIRE\'S HEAD-BRISTLE TYPES, RE-MEASURED: {len(BM)} BM_* types, {len(BM_IX):,} cells - '
      + ', '.join(f'{t} {len(b.groups[t])}' for t in BM)
      + f'\n    super_class {sorted(set(annotation(b.ids[BM_IX], "super_class")))}, cell_class '
      f'{sorted(set(annotation(b.ids[BM_IX], "cell_class")))}, cell_sub_class '
      + ', '.join(f'{k} {sub.count(k)}' for k in sorted(set(sub)))
      + f'\n    THE BRIEF SAYS 14 CLASSES AND 2,667 MECHANOSENSORY CELLS. I measure {len(BM)} BM_* classes and '
      f'{len(BM_IX):,} cells in them; the whole\n    `mechanosensory` cell_class is {int(mech.sum()):,} cells, '
      f'which is the figure 2,667 is near - but that class is Johnston\'s organ, the\n    pharyngeal and '
      f'taste-peg mechanosensors and the bristles together, not the head bristles. Every clause is a rate and '
      f'none of them moves.\n    known_nt: '
      + ', '.join(f'{k or "(none)"} {list(annotation(b.ids[BM_IX], "known_nt")).count(k)}'
                  for k in sorted({x for x in annotation(b.ids[BM_IX], 'known_nt')}))
      + f', so the bristles\' sign is the published prediction, like every other cell in this model.')

# ---- NOT REGISTERED: sense -> DN in ONE synapse, and the gain control running back the other way
print(f'\n    NOT REGISTERED: THE WIRING, re-measured. Signed synapse-equivalents, ipsilateral and '
      f'contralateral. My ipsi+contra totals\n    come out equal to the brief\'s, which quotes totals for '
      f'these four; its gain-control figures below (+541/-624 and\n    +1,476/-2,243) are ONE-SIDED SLICES of '
      f'the two-sided totals printed here, not different numbers.')
for pre_t, post_t in PAIRS + [('BM_InOm', 'DNg84')]:
    i, c = syn(pre_t, post_t)
    print(f'    {pre_t:9s} -> {post_t:8s} ipsi {i:+6,d}  contra {c:+6,d}  (total {i + c:+6,d})   '
          f'{nside(pre_t, "left")}+{nside(pre_t, "right")} cells -> {nside(post_t, "left")}+'
          f'{nside(post_t, "right")}')
print('    gain control, BOTH directions - Seeds\' "cleaning a part reduces that part\'s own sensory drive", '
      'as wiring:')
for pre_t, post_t in (('BM_Ant', 'CB0496'), ('BM_InOm', 'CB0109')):
    print(f'    {pre_t:9s} -> {post_t:8s} ipsi {syn(pre_t, post_t)[0]:+6,d}  contra '
          f'{syn(pre_t, post_t)[1]:+6,d}   and back {post_t} -> {pre_t}: ipsi {syn(post_t, pre_t)[0]:+6,d}  '
          f'contra {syn(post_t, pre_t)[1]:+6,d}')

# ---- (a) somatotopy, both ways round
print(f'\n(a) SOMATOTOPY. BM_InOm at {HI:.0f} Hz on one side, 1 s from rest, seeds {SEEDS}. DNg84 is a READOUT '
      f'with no published function.')
a_lat = {}
for s in ('left', 'right'):
    a = run({f'BM_InOm@{s}': HI})
    a_lat[s] = (sh(a, 'DNg84', s), sh(a, 'DNg84', 'right' if s == 'left' else 'left'))
    print(f'    drive on the {s:5s}  DNg84 ipsi {per(a_lat[s][0]):12s} contra {per(a_lat[s][1])}')
a_pass = all((i >= 150).all() and (c <= 10).all() for i, c in a_lat.values())
a_falsified = any((c > 0.5 * i).any() for i, c in a_lat.values())

# ---- (b) the touched part is decodable
print(f'\n(b) DECODABLE. Each class at {HI:.0f} Hz on the LEFT; every channel read both ways - the busiest cell '
      f'of the type (brain.type_rate,\n    which is what the game uses and what the verdict is judged on) and '
      f'the busiest cell on the LEFT alone. All nine readouts print.')
drive = {t: run({f'{t}@left': HI}) for t, _ in PAIRS}
for t, _ in PAIRS:
    a = drive[t]
    print(f'    {t:9s} ({nside(t, "left"):3d} left cells)  '
          + '  '.join(f'{c} {hz(a, c).mean():5.0f}' for c in CHANNELS)
          + '   | left only ' + '  '.join(f'{c} {sh(a, c, "left").mean():5.0f}' for c in CHANNELS))
    print(f'              all nine: ' + '  '.join(f'{r} {hz(a, r).mean():.0f}' for r in READOUTS))
top = {t: [max(CHANNELS, key=lambda c: hz(drive[t], c)[k]) for k in range(len(SEEDS))] for t, _ in PAIRS}
top_l = {t: [max(CHANNELS, key=lambda c: sh(drive[t], c, 'left')[k]) for k in range(len(SEEDS))] for t, _ in PAIRS}
b_pass = all(set(top[t]) == {c} for t, c in PAIRS)
runner = {t: np.max([hz(drive[t], o) for o in CHANNELS if o != c], axis=0) for t, c in PAIRS}
b_worst = {t: int(np.argmin(hz(drive[t], c) - runner[t])) for t, c in PAIRS}
b_margin = {t: float((hz(drive[t], c) - runner[t])[b_worst[t]]) for t, c in PAIRS}
print(f'    EACH CLASS PUTS ITS OWN CHANNEL ON TOP IN {sum(set(top[t]) == {c} for t, c in PAIRS)}/4 CLASSES, '
      f'3/3 SEEDS, and the same read on the LEFT alone\n    '
      f'({"same tops" if top_l == top else "DIFFERENT - see the table"}). Worst seed\'s margin over the '
      f'runner-up channel, in Hz: '
      + ', '.join(f'{t} {b_margin[t]:+.0f} (runner-up {runner[t][b_worst[t]]:.0f} Hz on that seed)'
                  for t, _ in PAIRS) + '.')

# ---- (c) the hierarchy
print(f'\n(c) THE HIERARCHY. BM_Ant@left {HI:.0f} Hz alone, BM_InOm@left {HI:.0f} Hz alone, and the two '
      f'together. The antennal channel is\n    judged ON THE SIDE THE EYE BRISTLES ARE ON; the other side is '
      f'printed because it does NOT do the same thing.')
ANT, EYE = {'BM_Ant@left': HI}, {'BM_InOm@left': HI}
c_ant, c_eye, c_both = run(ANT), run(EYE), run({**ANT, **EYE})
for r, lab in (('DNg15', 'antennal channel'), ('DNge132', 'eye channel'), ('DNg84', 'DNg84')):
    print(f'    {r:8s} ({lab:17s}) ant alone L {per(sh(c_ant, r, "left")):11s} R {per(sh(c_ant, r, "right")):11s}'
          f' | eye alone L {per(sh(c_eye, r, "left")):11s} | BOTH L {per(sh(c_both, r, "left")):11s} R '
          f'{per(sh(c_both, r, "right"))}')
c_sup = 1 - ratio(sh(c_both, 'DNg15', 'left'), sh(c_ant, 'DNg15', 'left'))
c_eyech = ratio(sh(c_both, 'DNge132', 'left'), sh(c_eye, 'DNge132', 'left')) - 1
c_contra = ratio(sh(c_both, 'DNg15', 'right'), sh(c_ant, 'DNg15', 'right')) - 1
c_pass = bool((c_sup >= 0.5).all() and (abs(c_eyech) < 0.2).all())
print(f'    ipsilateral antennal channel {100 * c_sup.min():.0f}-{100 * c_sup.max():.0f}% DOWN per seed (bar '
      f'>= 50%), eye channel {100 * c_eyech.min():+.1f} to {100 * c_eyech.max():+.1f}%\n    (bar < 20%). AND '
      f'THE CONTRALATERAL ANTENNAL CHANNEL DOES THE OPPOSITE: {100 * c_contra.min():+.0f} to '
      f'{100 * c_contra.max():+.0f}% per seed. The suppression is\n    one-sided, so what is measured is NOT '
      f'"the antennal channel is switched off" but "it is switched off on the touched side".')

# ---- (d) the spike-matched control
MATCH = HI * nside('BM_Ant', 'left') / nside('BM_InOm', 'left')
print(f'\n(d) NOT A SPIKE COUNT. BM_Ant@left has {nside("BM_Ant", "left")} cells and BM_InOm@left '
      f'{nside("BM_InOm", "left")}, so the spike-matched eye rate is\n    {HI:.0f} x '
      f'{nside("BM_Ant", "left")}/{nside("BM_InOm", "left")} = {MATCH:.2f} Hz: the same drive spikes per second '
      f'into the brain from both populations.')
c_match = run({**ANT, 'BM_InOm@left': MATCH})
d_r = ratio(sh(c_match, 'DNg15', 'left'), sh(c_ant, 'DNg15', 'left'))
d_pass = bool((d_r >= 0.85).all())
print(f'    antennal channel L {per(sh(c_match, "DNg15", "left")):11s} against {per(sh(c_ant, "DNg15", "left"))}'
      f' undisturbed = {100 * d_r.min():.0f}-{100 * d_r.max():.0f}% (bar >= 85%),\n    where the eye bristles '
      f'at {HI:.0f} Hz leave {100 * (1 - c_sup).min():.0f}-{100 * (1 - c_sup).max():.0f}%. The eye channel at '
      f'the matched rate is DNge132 L {per(sh(c_match, "DNge132", "left"))} Hz, so the matched arm\n    barely '
      f'drives the channel it is a control for: IT IS A FLOOR AND NOT A CEILING. It says the suppression is '
      f'not bought with spike\n    count, and it CANNOT separate "needs eye bristles" from "needs this many '
      f'cells". The count-matched arm below goes at that,\n    and does not settle it either.')

# ---- (e) specificity
w_s, w_p = World(), World()
w_s.give('sugar')
w_p.give('bitter')
print(f'\n(e) SPECIFICITY. The game\'s own sugar and poison, read out of lab.World.senses (taste, the smell '
      f'that goes with it and SAG -\n    exactly what she gets when she steps on it), a looming shadow and '
      f'heat, against all nine readouts. Bar: under {BAR_E:.0f} Hz in 3/3.')
e_cond = [('sugar  (game)', w_s.senses()), ('poison (game)', w_p.senses()), ('loom   (LPLC2 150)', {'LPLC2': HI}),
          ('heat   (TRN_VP2 150)', {t: HI for t in HEAT})]
e_run = {n: run(r) for n, r in e_cond}
for n, _ in e_cond:
    a = e_run[n]
    print(f'    {n:22s} ' + '  '.join(f'{r} {hz(a, r).max():3.0f}' for r in READOUTS))
e_worst = max((hz(e_run[n], r).max(), r, n) for n, _ in e_cond for r in READOUTS)
e_pass = e_worst[0] < BAR_E

# ---- (f) THE NEGATIVE ONE
print(f'\n(f) DOES TOUCH REACH THE WALKING COMMANDS? lab.TOUCH is the game\'s own set, and the rule it ships '
      f'reads the BRISTLES\' OWN rate\n    (lab.py: `if touch_hz >= TOUCH_HZ: self.back_off()`, where touch_hz '
      f'is the max type_rate over lab.TOUCH), not a descending\n    neuron. MDN gate CMD_HZ {CMD_HZ} Hz, DNa02 '
      f'gate TURN_HZ {TURN_HZ} Hz on the left-right difference (lab.World.react).\n    THE VENTRAL NERVE CORD '
      f'IS NOT IN v783: what this arm can say is that touch does not reach MDN or DNa02 INSIDE THE BRAIN. '
      f'Whether a\n    real fly backs off through circuitry in the cord is not a question this dataset can be '
      f'asked.')
f_cond = [('lab.TOUCH @left', {f'{t}@left': HI for t in TOUCH}),
          ('lab.TOUCH @right', {f'{t}@right': HI for t in TOUCH}),
          ('lab.TOUCH both', {t: HI for t in TOUCH}),
          ('the 4 mapped classes', {t: HI for t, _ in PAIRS}),
          (f'ALL {len(BM)} BM_* types', {t: HI for t in BM})]
f_run = {n: run(r) for n, r in f_cond}
for n, _ in f_cond:
    a = f_run[n]
    d = sh(a, 'DNa02', 'left') - sh(a, 'DNa02', 'right')
    print(f'    {n:21s} MDN {per(hz(a, "MDN")):9s} DNp09 {per(hz(a, "DNp09")):9s} DNa02 L '
          f'{per(sh(a, "DNa02", "left")):9s} R {per(sh(a, "DNa02", "right")):9s} |L-R| {per(abs(d))}')
f_judged = [n for n, _ in f_cond[:3]]
f_worst = max(abs(sh(f_run[n], 'DNa02', 'left') - sh(f_run[n], 'DNa02', 'right')).max() for n in f_judged)
f_pass = all((hz(f_run[n], 'MDN') < CMD_HZ).all()
             and (np.maximum(sh(f_run[n], 'DNa02', 'left'), sh(f_run[n], 'DNa02', 'right')) < TURN_HZ).all()
             and (abs(sh(f_run[n], 'DNa02', 'left') - sh(f_run[n], 'DNa02', 'right')) < TURN_HZ).all()
             for n in f_judged)

# ---- (g) is the suppression eye-specific?
print(f'\n(g) IS IT THE EYE BRISTLES, OR IS IT MORE BRISTLES? Each other class at {HI:.0f} Hz on the same side '
      f'as the antennal drive.\n    Undisturbed antennal channel: L {per(sh(c_ant, "DNg15", "left"))}.')
g_run = {t: run({**ANT, f'{t}@left': HI}) for t in OTHERS}
g_r = {t: ratio(sh(g_run[t], 'DNg15', 'left'), sh(c_ant, 'DNg15', 'left')) for t in OTHERS}
for t in OTHERS:
    print(f'    +{t:16s} ({nside(t, "left"):3d} left cells)  antennal channel L '
          f'{per(sh(g_run[t], "DNg15", "left")):11s} = {100 * g_r[t].min():3.0f}-{100 * g_r[t].max():3.0f}% of '
          f'undisturbed')
print(f'    +{"BM_InOm":16s} ({nside("BM_InOm", "left"):3d} left cells)  antennal channel L '
      f'{per(sh(c_both, "DNg15", "left")):11s} = {100 * (1 - c_sup).min():3.0f}-{100 * (1 - c_sup).max():3.0f}%')
g_pass = all((g_r[t] >= 0.75).all() for t in OTHERS)

print('\n' + '=' * 118 + f'\nVERDICTS, against the bars registered in commit d19cfd1 and NOT MOVED. Each is '
      f'judged per seed, 3/3, on seeds {SEEDS}.')
for (k, name, _c, _f), ok in zip(REGISTERED, (a_pass, b_pass, c_pass, d_pass, e_pass, f_pass, g_pass)):
    print(f'  ({k}) {"PASS" if ok else "FAIL"}  {name}')
print(f'  (a) DNg84 ipsi {per(a_lat["left"][0])} / contra {per(a_lat["left"][1])} with the drive on the left, '
      f'{per(a_lat["right"][0])} / {per(a_lat["right"][1])} on the right\n      (bars >= 150 and <= 10 in 3/3). '
      f'Falsifier (contra over half of ipsi) {"MET" if a_falsified else "not met in any seed"}.')
print(f'  (b) tops: ' + ', '.join(f'{t} -> {top[t][0]}' for t, _ in PAIRS) + ', in 3/3 and the same read on '
      f'the left alone.\n      Falsifier (two classes sharing a top channel) not met.')
print(f'  (c) ipsilateral antennal channel down {100 * c_sup.min():.0f}-{100 * c_sup.max():.0f}% (bar >= 50%), '
      f'eye channel {100 * c_eyech.min():+.1f} to {100 * c_eyech.max():+.1f}% (bar < 20%); the '
      f'CONTRALATERAL\n      one rises {100 * c_contra.mean():+.0f}%.')
print(f'  (d) FAIL AS REGISTERED, NOT FALSIFIED, AND THE BAR SITS INSIDE ITS OWN CONDITION\'S NOISE. The '
      f'spike-matched arm leaves the\n      antennal channel at {100 * d_r[0]:.0f}, {100 * d_r[1]:.0f} and '
      f'{100 * d_r[2]:.0f}% of undisturbed against a >= 85% bar: one seed of three misses by '
      f'{85 - 100 * d_r.min():.0f} points,\n      which is '
      f'{abs(sh(c_match, "DNg15", "left") - sh(c_ant, "DNg15", "left")).max():.0f} spikes on a '
      f'{sh(c_ant, "DNg15", "left").mean():.0f} Hz reading. The falsifier is a 50% cut; the eye bristles\' own '
      f'{HI:.0f} Hz arm cuts {100 * c_sup.mean():.0f}%.\n      See the 13-draw block below. THE BAR DOES NOT '
      f'MOVE AND THE VERDICT STAYS FAIL.')
print(f'  (e) the busiest reading anywhere in the panel is {e_worst[1]} {e_worst[0]:.0f} Hz under '
      f'{" ".join(e_worst[2].split())} (bar < {BAR_E:.0f} Hz in 3/3).')
print(f'  (f) MDN {per(hz(f_run["lab.TOUCH both"], "MDN"))} and |DNa02 L-R| '
      f'{per(abs(sh(f_run["lab.TOUCH both"], "DNa02", "left") - sh(f_run["lab.TOUCH both"], "DNa02", "right")))}'
      f' with lab.TOUCH on both sides, against gates {CMD_HZ} and {TURN_HZ}; over the three judged\n      rows '
      f'the worst is MDN {max(hz(f_run[n], "MDN").max() for n in f_judged):.0f} Hz and |L-R| '
      f'{f_worst:.0f} Hz. THE GAME\'S BACK-OFF IS A RULE, NOT THE BRAIN.')
print(f'  (g) the five other classes leave the antennal channel at '
      f'{100 * min(g_r[t].min() for t in OTHERS):.0f}-{100 * max(g_r[t].max() for t in OTHERS):.0f}% (bar '
      f'>= 75%), the eye bristles at {100 * (1 - c_sup).min():.0f}-{100 * (1 - c_sup).max():.0f}%.\n      Read '
      f'the count-matched arm below before believing the word "specific".')
print('=' * 118)

# ---- NOT REGISTERED, and the house rule items 29 and 31 were lost on owes it: 3 SEEDS CANNOT RESOLVE A BAR.
# Every verdict whose margin is under about 15 points of its bar is re-run on a SECOND BLOCK of 10 seeds, and
# what gets published is the spread over all 13 draws, not the first 3. The cached block is NAMED, never
# sniffed out of a row label, so renaming a row cannot silently concatenate the wrong condition's seeds.
print(f'\n    NOT REGISTERED: THE SECOND SEED BLOCK, seeds {MORE[0]}-{MORE[-1]}, for every verdict that lands '
      f'near its bar, published with the\n    judged three as one spread. A figure that moves between blocks '
      f'is a bound and not a fact.')
m_ant, m_eye, m_both = run(ANT, seeds=MORE), run(EYE, seeds=MORE), run({**ANT, **EYE}, seeds=MORE)
m_match = run({**ANT, 'BM_InOm@left': MATCH}, seeds=MORE)
m_e = run(dict(e_cond[[n for n, _ in e_cond].index(e_worst[2])][1]), seeds=MORE)
m_tight = min(OTHERS, key=lambda t: g_r[t].min())
m_g = run({**ANT, f'{m_tight}@left': HI}, seeds=MORE)
m_f = run({t: HI for t in BM}, seeds=MORE)
BLOCK = {
    'c_cut': ('(c) antennal channel cut, % (bar >= 50)',
              np.concatenate([100 * (1 - ratio(sh(m_both, 'DNg15', 'left'), sh(m_ant, 'DNg15', 'left'))),
                              100 * c_sup])),
    'c_eye': ('(c) eye channel, both vs eye alone, % (bar < 20)',
              np.concatenate([100 * (ratio(sh(m_both, 'DNge132', 'left'), sh(m_eye, 'DNge132', 'left')) - 1),
                              100 * c_eyech])),
    'd': ('(d) spike-matched, % of undisturbed (bar >= 85)',
          np.concatenate([100 * ratio(sh(m_match, 'DNg15', 'left'), sh(m_ant, 'DNg15', 'left')), 100 * d_r])),
    'e': (f'(e) {e_worst[1]} under {" ".join(e_worst[2].split())}, Hz (bar < {BAR_E:.0f})',
          np.concatenate([hz(m_e, e_worst[1]), hz(e_run[e_worst[2]], e_worst[1])])),
    'g': (f'(g) +{m_tight}, % of undisturbed (bar >= 75)',
          np.concatenate([100 * ratio(sh(m_g, 'DNg15', 'left'), sh(m_ant, 'DNg15', 'left')), 100 * g_r[m_tight]])),
    'f': (f'    all {len(BM)} BM_* types -> MDN, Hz (gate {CMD_HZ}; NOT a registered row)',
          np.concatenate([hz(m_f, 'MDN'), hz(f_run[f'ALL {len(BM)} BM_* types'], 'MDN')])),
}
for lab, v in BLOCK.values():
    print(f'    {lab:55s} {v.min():6.1f} to {v.max():6.1f}, mean {v.mean():6.1f}, sd {v.std(ddof=1):5.1f}, '
          f'over {len(v)} draws')
d_block = BLOCK['d'][1]
print(f'    (d) IS THE ONE THAT MATTERS: its 85% bar sits at the {100 * (d_block < 85).mean():.0f}th '
      f'percentile of its own condition - {int((d_block < 85).sum())} of {len(d_block)} draws fall under it, '
      f'{int((d_block >= 85).sum())} clear it.\n    3 seeds cannot resolve that bar, and the verdict stays '
      f'FAIL because the bar was registered and does not move. What the 13 draws DO\n    support is a bound: '
      f'the spike-matched arm leaves the antennal channel between {d_block.min():.0f}% and '
      f'{d_block.max():.0f}% of undisturbed, and the eye\n    bristles at {HI:.0f} Hz leave it at '
      f'{100 * (1 - c_sup).min():.0f}-{100 * (1 - c_sup).max():.0f}%. Those two do not overlap, and nothing '
      f'about that depends on where the bar was put.')

# ---- NOT REGISTERED, AND (g) OWES IT: the eye bristles are 555 cells against 35, 18, 5, 6 and 27, so (g) as
# registered cannot tell "eye bristles" from "that many cells". A RANDOM SUBSET of the left eye bristles,
# drawn once outside every run with its own generator so the kernel's RNG is untouched.
print(f'\n    NOT REGISTERED, AND (g) OWES IT: the eye bristles are {nside("BM_InOm", "left")} cells against '
      + ', '.join(str(nside(t, 'left')) for t in OTHERS) + f', so (g) as registered cannot\n    tell "eye '
      f'bristles" from "that many cells". The same {HI:.0f} Hz on a RANDOM SUBSET of the left eye bristles:')
sl = b.slices['BM_InOm@left']
rng = np.random.default_rng(0)
sub_r = {}
for n in (nside('BM_Taste', 'left'), 100, 200, nside('BM_InOm', 'left')):
    pick = np.sort(rng.choice(np.arange(sl.start, sl.stop), n, replace=False)) if n < sl.stop - sl.start \
        else np.arange(sl.start, sl.stop)
    a = run(ANT, extra=(pick, HI))
    sub_r[n] = ratio(sh(a, 'DNg15', 'left'), sh(c_ant, 'DNg15', 'left'))
    print(f'    {n:3d} of {nside("BM_InOm", "left")} left eye bristles   antennal channel L '
          f'{per(sh(a, "DNg15", "left")):11s} = {100 * sub_r[n].min():3.0f}-{100 * sub_r[n].max():3.0f}% of '
          f'undisturbed,  eye channel {per(sh(a, "DNge132", "left"))}')
_m = nside('BM_Taste', 'left')
print(f'    THE SUPPRESSION IS GRADED IN THE NUMBER OF EYE BRISTLES, and at {_m} cells - BM_Taste\'s own count '
      f'- it is {100 * (1 - sub_r[_m].mean()):.0f}% against\n    BM_Taste\'s '
      f'{100 * (1 - g_r["BM_Taste"].mean()):.0f}%: '
      f'{abs(sub_r[_m].mean() - g_r["BM_Taste"].mean()) * sh(c_ant, "DNg15", "left").mean():.0f} spikes apart '
      f'on a {sh(c_ant, "DNg15", "left").mean():.0f} Hz reading, with the two spreads '
      f'({100 * sub_r[_m].min():.0f}-{100 * sub_r[_m].max():.0f}% and '
      f'{100 * g_r["BM_Taste"].min():.0f}-{100 * g_r["BM_Taste"].max():.0f}%)\n    overlapping. SO (g) PASSES '
      f'ITS BAR AND THIS IS THE SIZE OF WHAT IT BUYS: at equal cell count the eye bristles have at most a '
      f'small\n    edge this instrument cannot resolve, and the {100 * c_sup.mean():.0f}% wipe is mostly '
      f'POPULATION SIZE. "Seeds\' hierarchy is in this wiring" is NOT what\n    was measured. "The eye '
      f'bristles outnumber every other head-bristle class by {nside("BM_InOm", "left") / _m:.0f} to 1, and '
      f'that is most of why they win" is -\n    and the synapse table further down says the same thing from '
      f'the wiring side.')

# ---- NOT REGISTERED: the other direction. A hierarchy is a direction, and (c) measures only one of them.
e_rev = ratio(sh(c_both, 'DNge132', 'left'), sh(c_eye, 'DNge132', 'left'))
print(f'\n    NOT REGISTERED: THE OTHER DIRECTION, which a hierarchy needs and (c) does not measure. Antennal '
      f'bristles added to EYE drive:\n    eye channel {per(sh(c_eye, "DNge132", "left"))} -> '
      f'{per(sh(c_both, "DNge132", "left"))} ({100 * (e_rev.mean() - 1):+.0f}%), DNg84 '
      f'{per(sh(c_eye, "DNg84", "left"))} -> {per(sh(c_both, "DNg84", "left"))}. The eye channel is not '
      f'suppressed; it rises.\n    The suppression runs ONE WAY, eye over antennal, which is the direction '
      f'Seeds reports - measured here as two numbers on two\n    descending cells, NOT as a sequence of '
      f'movements, which this dataset cannot show at all.')

# ---- NOT REGISTERED: where the suppression lands, and whether taking it away gives the channel back
cell = int(b.groups['DNg15'][b.side[b.groups['DNg15']] == 'left'][0])
def onto(c, rates):
    d = {}
    for e in np.flatnonzero(b.post == c):
        q = int(pre_of[e])
        d[lab_of[q]] = d.get(lab_of[q], 0.0) + float(b.w0[e] / W_SYN) * float(rates[q])
    return sorted(d.items(), key=lambda kv: kv[1])
on0, on1 = dict(onto(cell, c_ant.mean(0))), dict(onto(cell, c_both.mean(0)))
chg = sorted(((k, on1.get(k, 0.0) - on0.get(k, 0.0)) for k in {**on0, **on1}), key=lambda kv: kv[1])
wire = dict(onto(cell, np.ones(b.n)))
print(f'\n    NOT REGISTERED: WHERE IT LANDS. Measured DRIVE onto the LEFT DNg15 cell (each presynaptic cell\'s '
      f'own measured rate x its\n    signed synapses onto it), and how that drive CHANGES when the eye '
      f'bristles are added to the antennal drive:\n    biggest increases in inhibitory drive: '
      + ', '.join(f'{k} {v:+,.0f}' for k, v in chg[:4])
      + f'\n    by SYNAPSES alone (wiring, no rates): '
      + ', '.join(f'{k} {v:+,.0f}' for k, v in sorted(wire.items(), key=lambda kv: kv[1])[:4])
      + f'\n    SILENCED, AND PAIRED: each cell is taken out under eye+antennal drive AND under the antennal '
        f'drive alone, because silencing an\n    inhibitory cell raises the channel either way and the '
        f'undisturbed arm is what separates the two.')
sil = {}
for t in [str(k) for k, _ in chg[:2]] + ['CB0109']:
    on, off = run({**ANT, **EYE}, silent=[t]), run(ANT, silent=[t])
    sil[t] = (sh(on, 'DNg15', 'left'), sh(off, 'DNg15', 'left'))
    print(f'    {t:8s} ({len(b.groups[t])} cells, {wire.get(t, 0.0):+,.0f} syn onto it) ant+eye '
          f'{per(sil[t][0]):11s} ant alone {per(sil[t][1]):11s} -> '
          f'{100 * ratio(sil[t][0], sil[t][1]).mean():3.0f}% of its OWN undisturbed arm '
          f'(intact: {100 * (1 - c_sup.mean()):.0f}%)')
print(f'    SO THE SUPPRESSION LANDS ON CB0443: with those {len(b.groups["CB0443"])} cells gone the eye '
      f'bristles take the antennal channel to '
      f'{100 * ratio(sil["CB0443"][0], sil["CB0443"][1]).mean():.0f}% of its own\n    undisturbed arm instead '
      f'of {100 * (1 - c_sup.mean()):.0f}%. CB0109, which the brief names as the eye bristles\' own gain '
      f'control ({syn("BM_InOm", "CB0109")[0]:+,} out, {syn("CB0109", "BM_InOm")[0]:+,} back),\n    has '
      f'{wire.get("CB0109", 0.0):+,.0f} real synapses onto this cell and rescues nothing. That arm COULD have '
      f'come out the other way and did not, which is\n    what keeps it from being uninformative by '
      f'construction - unlike a silence of a cell with no edge onto the channel at all.')

# ---- NOT REGISTERED: (g)'s question, asked of the wiring instead of the rates
INHIB = ['CB0443', 'DNge122', 'CB0496']
per_cell = {t: [sum(syn(t, c)) for c in INHIB] for t in ['BM_InOm', 'BM_Ant'] + OTHERS}
print(f'\n    NOT REGISTERED, AND IT IS (g)\'S QUESTION ASKED OF THE WIRING: signed synapses from each '
      f'bristle class onto the three cells whose\n    inhibition of DNg15 rises most, as a total and PER '
      f'PRESYNAPTIC CELL:')
for t, v in per_cell.items():
    print(f'    {t:16s} ({len(b.groups[t]):4d} cells)  '
          + '  '.join(f'{c} {x:+6,.0f} ({x / len(b.groups[t]):+6.2f}/cell)' for c, x in zip(INHIB, v)))
print(f'    THE EYE BRISTLES\' PER-CELL PATH TO CB0443 IS THE WEAK ONE: '
      f'{per_cell["BM_InOm"][0] / len(b.groups["BM_InOm"]):+.2f} synapses a cell against the antennal '
      f'bristles\'\n    {per_cell["BM_Ant"][0] / len(b.groups["BM_Ant"]):+.2f} and BM_Vib\'s '
      f'{per_cell["BM_Vib"][0] / len(b.groups["BM_Vib"]):+.2f}. They win the TOTAL '
      f'({per_cell["BM_InOm"][0]:+,.0f} against {per_cell["BM_Ant"][0]:+,.0f}) only by being '
      f'{len(b.groups["BM_InOm"]) / len(b.groups["BM_Ant"]):.0f} times as many,\n    which is the answer the '
      f'count-matched arm gave. AND THE FIGURE THAT ARGUES AGAINST ANY SIMPLE STORY IS PRINTED TOO:\n    '
      f'BM_Vib drives CB0443 at {per_cell["BM_Vib"][0]:+,.0f} and RAISES the antennal channel to '
      f'{100 * g_r["BM_Vib"].mean():.0f}%, so drive onto CB0443 is not on its own enough to suppress, and '
      f'this\n    file does not know what else is needed. BM_Ant\'s own {per_cell["BM_Ant"][0]:+,.0f} onto '
      f'the cell that inhibits its own channel has the shape Seeds\n    describes - a part reducing its own '
      f'drive - but it is a synapse count here and nothing in this file measured it doing that.')

# ---- NOT REGISTERED, AND (f) OWES IT: the two-hop route, by synapses and driven to saturation
i132, c132 = syn('DNge132', 'MDN')
n132 = int((np.isin(b.post, b.groups['MDN']) & np.isin(pre_of, b.groups['DNge132'])).sum())
print(f'\n    NOT REGISTERED, AND (f) OWES IT: the two-hop route BM_InOm -> DNge132 -> MDN. THE BRIEF CALLS '
      f'THE SECOND HOP +299 SYNAPSES;\n    I MEASURE {i132 + c132:+,} ({i132:+,} ipsi, {c132:+,} contra) over '
      f'{n132} edges. The first hop is {syn("BM_InOm", "DNge132")[0]:+,}; BM_InOm -> MDN direct is '
      f'{sum(syn("BM_InOm", "MDN")):+,}.\n    DRIVEN TO SATURATION with set_bias, which leaves the refractory '
      f'period alone:')
sat = {}
for t_hz in (round(sh(c_eye, 'DNge132', 'left').mean()), 2 * round(sh(c_eye, 'DNge132', 'left').mean())):
    b.set_bias(b.groups['DNge132'], tonic_mv(t_hz))
    a = run({})
    sat[t_hz] = hz(a, 'MDN')
    print(f'    DNge132 held at {t_hz:4.0f} Hz, nothing else driven: measured {per(hz(a, "DNge132")):11s} -> '
          f'MDN {per(hz(a, "MDN")):8s} DNa02 {per(hz(a, "DNa02")):8s} DNp09 {per(hz(a, "DNp09"))}')
    b.set_bias(b.groups['DNge132'], 0.0)
print(f'    The route carries nothing even with the relay held at twice the rate the bristles ever drive it to.')

# ---- NOT REGISTERED: the null arm, and the scope of "do not fire" is the window these cells were read in
null = run({})
nulls = {r: hz(null, r) for r in READOUTS + ['MDN', 'DNa02', 'DNp09']}
print(f'\n    NOT REGISTERED: THE NULL ARM. Nothing driven at all, the same {MS} ms from rest on the same '
      f'seeds: all {len(nulls)} of these types\n    read {max(v.max() for v in nulls.values()):.0f} Hz - and '
      f'"does not fire" here means exactly "does not fire in this 1 s window from rest", which is the\n    '
      f'window every reading in this file was taken in. Nothing in this panel is spontaneously active, so '
      f'every rate above is driven.')

# ---- NOT REGISTERED, A METHODS NOTE, MEASURED because it nearly cost this file its (f)
print(f'\n    NOT REGISTERED, A METHODS NOTE, AND MEASURED RATHER THAN REMEMBERED: NO READOUT MAY BE IN THE '
      f'LIVE SET. live_start zeroes the\n    refractory period of every type it is given '
      f'(fastbrain.live_start), so a readout listed there is a different cell. The same two\n    conditions '
      f'with DNge132 added to the live set and nothing else changed:')
b.live_start(list(dict.fromkeys(SENSOR_TYPES + BM + HEAT + ['LPLC2', 'DNge132'])))
bad_eye, bad_f = run(EYE), run({t: HI for t in BM})
print(f'    DNge132 under eye bristles   {per(sh(bad_eye, "DNge132", "left")):11s} against '
      f'{per(sh(c_eye, "DNge132", "left")):11s} with the live set this file uses\n    MDN under all '
      f'{len(BM)} BM_* types    {per(hz(bad_f, "MDN")):11s} against '
      f'{per(hz(f_run[f"ALL {len(BM)} BM_* types"], "MDN")):11s} - a '
      f'{hz(bad_f, "MDN").mean() - hz(f_run[f"ALL {len(BM)} BM_* types"], "MDN").mean():+.0f} Hz shift on an '
      f'arm read against a {CMD_HZ} Hz gate.')
b.live_start(list(dict.fromkeys(SENSOR_TYPES + BM + HEAT + ['LPLC2'])))


# ---- EVERY PUBLISHED NUMBER, PINNED. These run on values already measured above and start no new simulation,
# so they cannot shift the RNG: the file reads the same with them and without them.
assert len(BM) == 15 and len(BM_IX) == 1417 and int(mech.sum()) == 2655, \
    "the census: 15 BM_* types, 1,417 cells in them, 2,655 in the whole mechanosensory class"
assert set(annotation(b.ids[BM_IX], 'known_nt')) == {''}, 'no bristle here has a measured transmitter'
assert syn('BM_InOm', 'DNg84') == (2763, 1) and syn('BM_Ant', 'DNg15') == (658, 1075) \
    and syn('BM_Hau', 'DNge067') == (323, 157) and syn('BM_Taste', 'DNge036') == (1586, 49), \
    'sense -> DN in ONE synapse, ipsilateral and contralateral'
assert (i132, c132, n132) == (14, 5, 6), \
    "the second hop of (f)'s route: +19 over 6 edges, not the brief's +299"
assert a_pass and not a_falsified, '(a) PASS'
assert min(i.min() for i, _ in a_lat.values()) == 202 and max(c.max() for _, c in a_lat.values()) == 0, \
    "(a): the quiet side is SILENT on both sides, not merely low"
assert b_pass and min(b_margin.values()) == 55, "(b) PASS, and its worst margin over a runner-up channel"
assert c_pass and [round(100 * x) for x in c_sup] == [82, 92, 94] and c_eyech.max() < 0.09, \
    '(c) PASS, and its numbers'
assert (c_contra > 0.4).all(), '(c): the CONTRALATERAL antennal channel RISES ~47%; it is not suppressed'
assert not d_pass and int((d_r < 0.85).sum()) == 1 and d_r.min() > 0.8, \
    '(d) FAILS on one seed of three, and is nowhere near its 50% falsifier'
assert d_block.min() < 85 <= d_block.max() and d_block.std(ddof=1) > 5, \
    "(d)'s bar sits inside the spread of its own condition: 3 seeds cannot resolve it"
assert e_pass and e_worst[1] == 'DNg84' and e_worst[0] == 38, "(e) PASS, and sugar's DNg84 is the busiest row"
assert BLOCK['e'][1].max() < BAR_E, "and (e)'s busiest row clears its bar on all 13 draws, not just the judged 3"
assert f_pass and max(hz(f_run[n], 'MDN').max() for n in f_judged) == 0, \
    "(f) PASS: MDN does not fire AT ALL under the game's own touch set, on any side or seed"
assert 10 <= BLOCK['f'][1].max() < CMD_HZ, \
    'and the best case touch can have - all 15 bristle types at once - stays under the gate on all 13 draws'
assert g_pass and min(g_r[t].min() for t in OTHERS) > 0.83 and g_r['BM_Vib'].min() > 1.5, \
    '(g) PASS, and BM_Vib RAISES the antennal channel by half as much again'
assert sub_r[200].max() < g_r['BM_Taste'].min() and sub_r[_m].mean() > 0.8, \
    'the count-matched arm: 35 eye bristles do about what 35 taste bristles do, 200 of them do not'
assert ratio(sil['CB0443'][0], sil['CB0443'][1]).mean() > 0.6 > (1 - c_sup.mean()), \
    'CB0443 carries most of the suppression, judged against its OWN undisturbed arm'
assert ratio(sil['CB0109'][0], sil['CB0109'][1]).mean() < 0.25, \
    "and CB0109, the brief's gain-control cell, rescues nothing - an arm that could have gone either way"
assert not any(v.any() for v in sat.values()) and max(v.max() for v in nulls.values()) == 0, \
    'the saturated route carries nothing, and nothing in this panel fires on its own'
assert per_cell['BM_InOm'][0] == 1470 and per_cell['BM_Ant'][0] == 624 and per_cell['BM_Vib'][0] == 581, \
    "the wiring side of (g): the eye bristles win CB0443 on the total and lose it per cell"
assert per_cell['BM_InOm'][0] / len(b.groups['BM_InOm']) < per_cell['BM_Ant'][0] / len(b.groups['BM_Ant']) / 10, \
    'and the per-cell gap is an order of magnitude, which is the whole reason to print it'
assert hz(bad_f, 'MDN').min() > BLOCK['f'][1].max(), \
    'the methods note: a readout in the live set moves the MDN arm clear of its whole 13-draw spread'
print(f'\n    PASS (a), (b), (c), (e), (f) and (g); FAIL (d), as registered and not falsified, on a bar that '
      f'sits inside its own\n    condition\'s noise. THE NEGATIVE FINDING IS (f): the game\'s touch set drives '
      f'MDN to exactly 0 Hz and the DNa02 difference to\n    {f_worst:.0f} '
      f'Hz against a {TURN_HZ} Hz gate, so "backing off an obstacle" is a rule applied to a real sensory rate '
      f'and not a path\n    through the two command neurons the game steers with. Every figure above is from '
      f'this one run, and the asserts '
      f'that pin them have just passed.')
