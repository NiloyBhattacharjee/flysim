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
# and everything below it is what the measurement found, on held-out seeds 7-9, with a second block of 10 and
# - for (d), whose verdict inverts - a third of 13. EVERY FIGURE HERE THAT MOVES BETWEEN BLOCKS IS THE BOUND
# OVER ALL OF THEM, never the judged three's point value; the file prints both and the README quotes the bound.
#   (a) PASS. BM_InOm at 150 Hz on the left puts the left DNg84 at 213/214/213 Hz and the right at 0/0/0; on
#       the right, 203/204/202 and 0/0/0. The quiet side is SILENT, not merely low, both ways round. The
#       wiring says why and it was re-measured: BM_InOm -> DNg84 is +2,763 ipsilateral and +1 contralateral.
#   (b) PASS. Four bristle classes, four different channels on top, 3/3 seeds, and the same when the channels
#       are read on the driven side alone: BM_Ant -> DNg15 112 Hz, BM_InOm -> DNge132 174, BM_Hau -> DNge067
#       95, BM_Taste -> DNge036 213. The worst margin over a runner-up channel is 55-118 Hz over 52 class-
#       draws on two seed blocks; the falsifier needs it at or under zero.
#   (c) PASSED ITS BAR, AND ITS REGISTERED TITLE IS THE WRONG NAME FOR WHAT IT MEASURED. Eye bristles added
#       to antennal drive on the same side cut the ipsilateral antennal channel by 82-99% over 13 draws while
#       the eye channel moves +7 to +10%. THE CLAUSE IS NOT SEEDS' SUPPRESSION HIERARCHY. IT IS POPULATION
#       SIZE: the dose curve below rises with N and with nothing else. THE DOSE CURVE NOW RUNS ON ALL 13
#       SEEDS, not the three it shipped on, with the per-draw means shown WITHIN each seed block and the
#       five matched counts - and the two sizes the 400-vs-555 claim rests on - replicated on FRESH
#       SUBSETS, a third block of 13 and its own denominator, and that moved things
#       this comment said about it. "FLAT IN THE NOISE UNDER 30 EYE BRISTLES" IS RETRACTED, BUT ONLY AS FAR
#       AS 27: from 27 cells up every bound is wholly above zero on every block and on fresh subsets (27
#       +1..+15%, 35 +4..+20%), so the cut there is small and REAL. AT 18 IT IS NOT SAFE: -1..+9%, which
#       reaches zero as soon as the subsets are redrawn on the held-out block, so 18 ships straddling zero
#       with 5 (-2..+10%) and 6 (-3..+10%). "SATURATING BY 400 OF THE 555" STAYS RETRACTED, the other way
#       round, read on the pooled 13-seed means because the two sides must be averaged the same way: 400
#       reads +87..+91% over 8 subsample means and all 555 reads +94% - ONE DRAW, because there is only one
#       way to take the whole population - above every draw at 400, so the curve is still climbing there and
#       the block that had the order REVERSED was reading three seeds. Inside the 3-seed block alone 400
#       (+89..+95%) and 555 (+89%) do not separate at all. "At EVERY matched cell count
#       the eye subset sits inside or below that class's own range" was called false off a comparison that
#       read the class on three seeds and the eye on thirteen; the like-for-like counts are printed below
#       and the claim that ships is still OVERLAP at matched count. The
#       synapse-matched arm says the same from the other end. SEEDS' HIERARCHY IS NEITHER CONFIRMED NOR
#       REFUTED BY THIS FILE: it motivated the clause and it is not the result of it. The registered title
#       and bar do not move, because the registration does not move - only the name this comment reads it by.
#       AND THE CONTRALATERAL ANTENNAL CHANNEL RISES +40 to +50%, which an earlier draft of this comment
#       called "switched off on the touched side". That understates it by half. BM_InOm -> DNg15 is +10
#       ipsilateral and +1,045 CONTRALATERAL - the only class with a thousand synapses onto DNg15 and
#       essentially none of them near-side. THE NEAR DNg15 IS INHIBITED THROUGH CB0443 AND THE FAR ONE IS
#       DIRECTLY EXCITED: two mechanisms, and the far side is driven, not merely spared. The same table is
#       why BM_Vib RAISES the channel in (g) (+523/+882 onto DNg15). The other direction was run too and the
#       eye channel is not suppressed; it rises 8% - which is also what population size predicts on its own.
#   (d) FAIL AS REGISTERED ON SEEDS 7-9, AND THE VERDICT INVERTS ON SEEDS 50-52, WHERE THE SAME ARM UNDER THE
#       SAME RULE PASSES 93/90/97%. The spike-matched eye drive (5.41 Hz, the rate at which 555 eye bristles
#       inject what 20 antennal bristles do) reads 103/99/82% on the registered seeds against a >= 85% bar:
#       one seed misses by 3 points, which is 12 spikes on a 70 Hz reading. THE BAR DOES NOT MOVE AND THE
#       REGISTERED VERDICT STAYS FAIL - and a verdict that flips with the seed block is a coin flip at the
#       bar, so WHAT SHIPS IS THE 26-DRAW BOUND, 79-117% (mean 97, sd 9.9, 3 of 26 under the bar), AND NOT
#       EITHER BLOCK'S POINT VERDICT. The falsifier - a 50% cut on spike count alone - is met on no draw: the
#       eye bristles' own 150 Hz arm cuts 89%, and 79-117% and 6-18% do not overlap.
#       AND SPIKE COUNT WAS NEVER THE CONFOUND. SYNAPSE COUNT WAS: at 63.7 Hz, the rate at which the eye
#       bristles put BM_Ant's own +624 of CB0443 drive on CB0443, the channel comes back to 21-47% of
#       undisturbed instead of 6-18%. Match on the mediating variable and much of the effect returns.
#   (e) PASS. The busiest reading in the whole panel under sugar, poison, a looming shadow or heat is DNg84
#       under the game's own sugar, 30-39 Hz over 13 draws against a 45 Hz bar. SAG IS IN THE LIVE SET: as
#       first shipped this clause said it drove taste, smell AND SAG and live_step dropped the SAG key
#       silently, so SAG read 0 Hz. run() now asserts every rate key reaches cells. The verdict survives the
#       fix (sugar DNg84 38 -> 39, poison DNg35 25 -> 10 and DNg84 20 -> 8) and (a)-(d), (f) and (g) do not
#       move at all. The cross-talk is real and it is published rather than rounded away.
#   (f) PASS, AND IT IS THE NEGATIVE FINDING. The game's own touch set at 150 Hz leaves MDN at EXACTLY ZERO on
#       every seed and every side, and the DNa02 left-right difference at 31 Hz at worst against a 60 Hz gate.
#       The best case touch can have - all 15 bristle types at once - puts MDN at 10-16 Hz over 13 draws,
#       still under CMD_HZ. The two-hop route the brief points at carries +19 synapse-equivalents over 6 edges,
#       not the +299 it reports, and holding DNge132 at twice the rate the bristles drive it to leaves MDN at
#       0. SO THE GAME'S "backing off an obstacle" IS A RULE, NOT THE BRAIN - and the rule reads the BRISTLES'
#       OWN rate (lab.py: `if touch_hz >= TOUCH_HZ`), which is a real measured sensory rate, so what is
#       scripted is the step from afferent to action and nothing before it. THE VENTRAL NERVE CORD IS NOT IN
#       v783: this is touch not reaching MDN or DNa02 INSIDE THE BRAIN, and the legs cannot be read here.
#   (g) PASS, AND THE WORD "SPECIFIC" IS NOT WHAT WAS MEASURED. Five other bristle classes at 150 Hz leave the
#       antennal channel at 80-190% of undisturbed over 65 draws where the eye bristles leave 6-18%. But the
#       eye bristles are 555 cells on a side against 35, 18, 5, 6 and 27. THE DOSE CURVE, 8 INDEPENDENT
#       SUBSET DRAWS AT EACH SIZE, READ ON ALL 13 SEEDS, THE PER-DRAW MEANS TAKEN WITHIN EACH SEED BLOCK,
#       AND EVERY ENTRY THE BOUND OVER ALL OF THEM AND NOT A POINT VALUE: -2..+10% of the channel at 5
#       cells, -3..+10% at 6, -1..+9% at 18, +1..+15% at 27, +4..+20% at 35, +20..+33% at 72, +29..+38% at
#       100, +56..+75% at 200, +86..+95% at 400, +89..+95% at all 555. The last entry is ONE DRAW - the
#       whole population, read on each block - and not a spread over subsets; there is only one way to take
#       all 555. THE SHAPE IS WHAT REPRODUCED AND IT STILL DOES: a floor, then a rise in N.
#       A BOUND OVER 8 DRAWS IS NOT A CONFIDENCE INTERVAL. The 8 subsets are independent; the readings are
#       not, because they share a seed block and a denominator, so a tight bound says "which cells you pick
#       barely matters" and never "the cut is real". That is why the five matched counts, and the two
#       sizes the 400-vs-555 claim rests on, are REPLICATED on fresh subsets, a third seed block and its
#       own denominator - held out on all three axes - and why the verdict below is the one that survives.
#       WHAT DOES NOT SURVIVE IS THIS COMMENT'S OWN LAST CORRECTION, "every sub-72 value FLIPS SIGN ON A
#       FRESH BLOCK, so read the whole low half as WITHIN NOISE OF ZERO" - it was 8 draws on three seeds.
#       From 27 up the cut is small and REAL on every block and every subset set tried. At 18 it is NOT:
#       -1..+9%, which reaches zero on the replication. 5 and 6 are nothing. The retraction runs from 27.
#       An earlier draft drew the matched subset ONCE and concluded the eye bristles had "at most a small
#       edge this instrument cannot resolve"; that same first draw, re-read on 13 seeds, is 90%, and over
#       8 draws the per-draw means span 87-95% of undisturbed against BM_Taste's own 91-116%, which is a
#       few spikes on a 67 Hz reading - small, not zero, and not what settles the clause.
#       SO MOST OF THE 89% CUT IS POPULATION SIZE, NOT IDENTITY. "Seeds' hierarchy is in this wiring" is NOT
#       what was measured.
#   WHERE IT LANDS, not registered: on CB0443, 2 cells with -228 synapses onto the left DNg15 cell. Silenced -
#       and judged against its OWN undisturbed arm, because silencing an inhibitory cell raises the channel
#       either way - the eye bristles take the antennal channel to 52-71% over 13 draws instead of 11%.
#       CB0109, which the brief names as the eye bristles' gain control, has -104 real synapses onto the same
#       cell and rescues nothing: that arm could have come out either way and did not. Per cell onto CB0443
#       the eye bristles are the WEAK path, +1.32 against BM_Ant's +15.22 and BM_Vib's +15.70; they win the
#       total (+1,470 against +624) only by being 27 times as many.
#   AND THE BRIEF'S GAIN CONTROL, RECONCILED BY MEASUREMENT RATHER THAN BY ASSERTION, because an earlier draft
#       of this file claimed both figures were one-sided slices of its totals and only one of them is.
#       BM_InOm <-> CB0109 reconciles exactly: +1,476 out and -2,243 back ARE the left->left pair. BM_Ant <->
#       CB0496 does NOT: the side pairs out are +267/+266/+235/+275 (ipsi +542) and back -322/-256/-255/-369
#       (ipsi -691, contra -511, left-source -578). No slice of mine is +541 and none is -624.
#   AND A METHODS NOTE, WITHOUT THE DRAMA AN EARLIER DRAFT PUT ON IT: NO READOUT MAY BE IN THE LIVE SET.
#       live_start zeroes a type's refractory period, so a DNge132 listed there reads 297-301 Hz where the
#       bristles drive it to 174, and that alone moves the all-bristles MDN arm from 13 Hz to 23 against a 30
#       Hz gate. But that row is NOT REGISTERED. All three of (f)'s registered rows are bit-identical under
#       the bad live set (MDN 0/0/0 three times, |DNa02 L-R| moving at most 4 Hz on a 60 Hz gate), so (f)
#       would have passed either way. Keep the rule; it is a reason, not a near miss. It is measured at the
#       bottom of this file rather than asserted from memory.

import numpy as np

from brain import annotation
from fastbrain import FastBrain, W_SYN, _seed, tonic_mv
from lab import SENSOR_TYPES, TOUCH, STIM_HZ, TEMP_TYPES, World, CMD_HZ, TURN_HZ, SAG

SEEDS = (7, 8, 9)                       # HELD OUT: my pilot used 1-3, the brief's used its own
MORE = tuple(range(10, 20))             # the second block, for every verdict that lands near its bar
THIRD = tuple(range(50, 63))            # a THIRD block: (d)'s verdict inverts on it, and the dose curve's
                                        # held-out replication is read on it at seven of its ten sizes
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
# SAG IS IN IT BECAUSE CLAUSE (e) PUTS IT IN THE CONDITION: lab.World.senses() returns a SAG rate with food,
# SAG is lab.SAG = 'AN_SMP_2' and SENSOR_TYPES does not contain it, and live_step SILENTLY IGNORES a rate key
# it has no slice for - so as first shipped (e) read SAG at 0 Hz while claiming to drive it. run() now asserts
# every key reaches cells, so that cannot happen again; experiments/mated.py lists SAG the same way.
b.live_start(list(dict.fromkeys(SENSOR_TYPES + BM + HEAT + ['LPLC2', SAG])))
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
    assert not [t for t in rates if t not in b.slices], \
        f'rate keys that reach no cells - live_step DROPS THESE SILENTLY: {[t for t in rates if t not in b.slices]}'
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


def syn4(pre_t, post_t):
    """Signed synapse-equivalents pre_t -> post_t, keyed by (source side, target side) - the four side pairs,
    because a 'one-sided slice' is one of these and not a derived total."""
    src = set(b.groups[pre_t].tolist())
    out = {}
    for e in np.flatnonzero(np.isin(b.post, b.groups[post_t])):
        p = int(pre_of[e])
        if p in src:
            k = (b.side[p], b.side[int(b.post[e])])
            out[k] = out.get(k, 0.0) + float(b.w0[e] / W_SYN)
    return {k: round(v) for k, v in sorted(out.items())}


def syn(pre_t, post_t):
    """Signed synapse-equivalents pre_t -> post_t, as (ipsilateral, contralateral)."""
    d = syn4(pre_t, post_t)
    return (sum(v for k, v in d.items() if k[0] == k[1]), sum(v for k, v in d.items() if k[0] != k[1]))


# ---- NOT REGISTERED: the census, re-measured rather than trusted
mech = np.array([x == 'mechanosensory' for x in annotation(b.ids, 'cell_class')])
BM_IX = np.concatenate([b.groups[t] for t in BM])
sub = list(annotation(b.ids[BM_IX], 'cell_sub_class'))
_mech_mix = {}                          # what the 2,655 are MADE OF, by label, so the brief's 2,667 is checkable
for _x in lab_of[mech]:
    _k = 'BM_*' if _x.startswith('BM_') else ('JO-*' if _x.startswith('JO') else _x)
    _mech_mix[_k] = _mech_mix.get(_k, 0) + 1
print(f'\nFLYWIRE\'S HEAD-BRISTLE TYPES, RE-MEASURED: {len(BM)} BM_* types, {len(BM_IX):,} cells - '
      + ', '.join(f'{t} {len(b.groups[t])}' for t in BM)
      + f'\n    super_class {sorted(set(annotation(b.ids[BM_IX], "super_class")))}, cell_class '
      f'{sorted(set(annotation(b.ids[BM_IX], "cell_class")))}, cell_sub_class '
      + ', '.join(f'{k} {sub.count(k)}' for k in sorted(set(sub)))
      + f'\n    THE BRIEF SAYS 14 CLASSES AND 2,667 MECHANOSENSORY CELLS. I measure {len(BM)} BM_* classes and '
      f'{len(BM_IX):,} cells in them; the whole\n    `mechanosensory` cell_class is {int(mech.sum()):,} cells, '
      f'which is the figure 2,667 is near - and here is what it is made of, by label, so the\n    '
      f'reconciliation is checkable: '
      + ', '.join(f'{k} {v:,}' for k, v in sorted(_mech_mix.items(), key=lambda kv: -kv[1])[:4])
      + f' and {len(_mech_mix) - 4} smaller labels '
      f'({int(mech.sum()) - sum(sorted(_mech_mix.values())[::-1][:4]):,} cells).\n    So it is Johnston\'s '
      f'organ, the pharyngeal and taste-peg mechanosensors and the bristles together, not the head bristles. '
      f'Every clause is a rate\n    and none of them moves.\n    known_nt: '
      + ', '.join(f'{k or "(none)"} {list(annotation(b.ids[BM_IX], "known_nt")).count(k)}'
                  for k in sorted({x for x in annotation(b.ids[BM_IX], 'known_nt')}))
      + f', so the bristles\' sign is the published prediction, like every other cell in this model.')

# ---- NOT REGISTERED: sense -> DN in ONE synapse, and the gain control running back the other way
print(f'\n    NOT REGISTERED: THE WIRING, re-measured. Signed synapse-equivalents, ipsilateral and '
      f'contralateral. My ipsi+contra totals\n    come out equal to the brief\'s, which quotes totals for '
      f'these four. ITS GAIN-CONTROL FIGURES ARE A DIFFERENT STORY AND AN EARLIER DRAFT\n    OF THIS FILE '
      f'RECONCILED THEM WITHOUT MEASURING THEM: all four side pairs are printed below. BM_InOm <-> CB0109 '
      f'reconciles exactly\n    - the brief\'s +1,476/-2,243 IS the left->left pair. BM_Ant <-> CB0496 DOES '
      f'NOT: no side pair of mine is +541 and NONE IS -624.')
for pre_t, post_t in PAIRS + [('BM_InOm', 'DNg84')]:
    i, c = syn(pre_t, post_t)
    print(f'    {pre_t:9s} -> {post_t:8s} ipsi {i:+6,d}  contra {c:+6,d}  (total {i + c:+6,d})   '
          f'{nside(pre_t, "left")}+{nside(pre_t, "right")} cells -> {nside(post_t, "left")}+'
          f'{nside(post_t, "right")}')
print('    gain control, BOTH directions - Seeds\' "cleaning a part reduces that part\'s own sensory drive", '
      'as wiring:')
for pre_t, post_t in (('BM_Ant', 'CB0496'), ('BM_InOm', 'CB0109')):
    for x, y in ((pre_t, post_t), (post_t, pre_t)):
        print(f'    {x:9s} -> {y:8s} ipsi {syn(x, y)[0]:+6,d}  contra {syn(x, y)[1]:+6,d}   by side pair '
              + '  '.join(f'{s[0][0]}->{s[1][0]} {v:+6,d}' for s, v in syn4(x, y).items()))
_ac, _ca = syn4('BM_Ant', 'CB0496'), syn4('CB0496', 'BM_Ant')
print(f'    SO: the brief\'s BM_Ant <-> CB0496 +541/-624 matches NO slice of mine. Out, the nearest is the '
      f'ipsilateral total {syn("BM_Ant", "CB0496")[0]:+,} (the\n    side pairs are '
      + ', '.join(f'{v:+,}' for v in _ac.values()) + f'); back, the three candidates are ipsi '
      f'{syn("CB0496", "BM_Ant")[0]:+,}, contra {syn("CB0496", "BM_Ant")[1]:+,} and left-source '
      f'{sum(v for k, v in _ca.items() if k[0] == "left"):+,},\n    and -624 is none of them. BM_InOm <-> '
      f'CB0109 reconciles exactly: left->left {syn4("BM_InOm", "CB0109")[("left", "left")]:+,} out and '
      f'{syn4("CB0109", "BM_InOm")[("left", "left")]:+,} back, as quoted. ONE OF THE TWO RECONCILES.')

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
      f'{100 * c_contra.max():+.0f}% per seed. The suppression is ONE-SIDED,\n    and an earlier draft of this '
      f'file called the far side "switched off on the other side only", which understates it by half. THE ONE '
      f'SYNAPSE SAYS WHY:')
_g15 = {t: syn(t, 'DNg15') for t in dict.fromkeys(['BM_InOm', 'BM_Vib', 'BM_Ant'] + OTHERS)}
for t, (i, c) in sorted(_g15.items(), key=lambda kv: kv[1][0] / max(sum(kv[1]), 1)):
    print(f'    {t:16s} -> DNg15  ipsi {i:+6,d}  contra {c:+6,d}   ({100 * i / max(i + c, 1):4.0f}% of it '
          f'ipsilateral, {len(b.groups[t]):4d} cells)')
print(f'    THE EYE BRISTLES ARE THE ONLY CLASS WITH A THOUSAND SYNAPSES ONTO DNg15 AND ESSENTIALLY NONE OF '
      f'THEM IPSILATERAL: {_g15["BM_InOm"][0]:+,} of\n    {sum(_g15["BM_InOm"]):+,}, '
      f'{100 * _g15["BM_InOm"][0] / sum(_g15["BM_InOm"]):.0f}%, where BM_Ant and BM_Vib put '
      f'{_g15["BM_Ant"][0]:+,} and {_g15["BM_Vib"][0]:+,} on the near side. (Three small classes - '
      f'BM_vOcci_vPoOr, BM_dOcci,\n    BM_dPoOr - are as contralateral or more, on a hundredth of the '
      f'synapses; the claim is about size AND sidedness together.) So the\n    TRUE SENTENCE IS NOT "it is '
      f'switched off on the touched side" but THE NEAR DNg15 IS INHIBITED THROUGH CB0443 WHILE THE FAR ONE IS '
      f'\n    DIRECTLY EXCITED ({_g15["BM_InOm"][1]:+,} straight onto it) - two mechanisms, not one, and the far '
      f'side is driven and not merely spared. The same\n    table is why BM_Vib RAISES the channel in (g): '
      f'{_g15["BM_Vib"][0]:+,}/{_g15["BM_Vib"][1]:+,} onto DNg15 is excitation on both sides.')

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
      f'at {HI:.0f} Hz leave {100 * (1 - c_sup).min():.0f}-{100 * (1 - c_sup).max():.0f}% on these three seeds '
      f'(the 13-draw bound is in the block table below). The eye channel at '
      f'the matched rate is DNge132 L {per(sh(c_match, "DNge132", "left"))} Hz, so the matched arm\n    barely '
      f'drives the channel it is a control for: IT IS A FLOOR AND NOT A CEILING. It says the suppression is '
      f'not bought with spike\n    count, and it CANNOT separate "needs eye bristles" from "needs this many '
      f'cells". The count-matched arm below goes at that,\n    and does not settle it either.')

# ---- NOT REGISTERED, AND IT IS THE CONTROL (d) AND (g) ACTUALLY OWED: spike count was never the confound.
# The mediating variable is SYNAPSES ONTO CB0443, the cell the suppression lands on, so match on THAT.
SYNM = HI * sum(syn('BM_Ant', 'CB0443')) / sum(syn('BM_InOm', 'CB0443'))
print(f'\n    NOT REGISTERED, AND IT IS THE CONTROL (d) AND (g) OWED. (d) matches SPIKES, which was never the '
      f'confounded variable. What\n    mediates the suppression is SYNAPSES ONTO CB0443 (the cell the next '
      f'block shows it lands on): the eye bristles put '
      f'{sum(syn("BM_InOm", "CB0443")):+,} there\n    and the antennal bristles {sum(syn("BM_Ant", "CB0443")):+,}'
      f', so the SYNAPSE-MATCHED eye rate is {HI:.0f} x {sum(syn("BM_Ant", "CB0443")):,}/'
      f'{sum(syn("BM_InOm", "CB0443")):,} = {SYNM:.1f} Hz - at which the eye bristles\n    lay down exactly '
      f'what BM_Ant itself lays on CB0443. If the suppression were eye-bristle identity this arm would still '
      f'wipe the channel.')
c_synm = run({**ANT, 'BM_InOm@left': SYNM})
s_r = ratio(sh(c_synm, 'DNg15', 'left'), sh(c_ant, 'DNg15', 'left'))
print(f'    antennal channel L {per(sh(c_synm, "DNg15", "left")):11s} = {100 * s_r.min():.0f}-'
      f'{100 * s_r.max():.0f}% of undisturbed, against {100 * (1 - c_sup).min():.0f}-'
      f'{100 * (1 - c_sup).max():.0f}% at {HI:.0f} Hz and {100 * d_r.min():.0f}-{100 * d_r.max():.0f}% '
      f'spike-matched.\n    MATCH ON THE MEDIATING VARIABLE AND MUCH OF THE CHANNEL COMES BACK: THE SAME '
      f'{nside("BM_InOm", "left")} CELLS, at the rate that puts BM_Ant\'s own CB0443\n    load on CB0443, '
      f'cut {100 * (1 - s_r.max()):.0f}-{100 * (1 - s_r.min()):.0f}% on these seeds instead of '
      f'{100 * c_sup.min():.0f}-{100 * c_sup.max():.0f}% (the two-block bound is in the block table below, '
      f'and it is what ships).\n    So most of the suppression goes with the CB0443 SYNAPSE COUNT, which the '
      f'eye bristles accumulate by BEING MANY and not by being eyes -\n    AND A RESIDUAL IS LEFT THAT THIS '
      f'FILE DOES NOT EXPLAIN. One arm, not a theory.')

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

# ---- NOT REGISTERED, and the house rule items 29 and 31 were lost on owes it: 3 SEEDS CANNOT RESOLVE A BAR.
# EVERY FIGURE THE VERDICTS QUOTE IS A BOUND OVER THESE BLOCKS, never one block's point value - so the blocks
# are run HERE, before the verdicts, and not after them. A SECOND BLOCK of 10 seeds for every verdict that
# lands near its bar, and for (d), whose verdict INVERTS between blocks, a THIRD of 13 more. The cached block
# is NAMED, never sniffed out of a row label, so renaming a row cannot silently concatenate the wrong
# condition's seeds. run() reseeds per seed, so running these before the verdicts changes nothing.
m_ant, m_eye, m_both = run(ANT, seeds=MORE), run(EYE, seeds=MORE), run({**ANT, **EYE}, seeds=MORE)
m_match = run({**ANT, 'BM_InOm@left': MATCH}, seeds=MORE)
m_synm = run({**ANT, 'BM_InOm@left': SYNM}, seeds=MORE)
m_e = run(dict(e_cond[[n for n, _ in e_cond].index(e_worst[2])][1]), seeds=MORE)
m_g = {t: run({**ANT, f'{t}@left': HI}, seeds=MORE) for t in OTHERS}
m_drive = {t: run({f'{t}@left': HI}, seeds=MORE) for t, _ in PAIRS}
m_f = run({t: HI for t in BM}, seeds=MORE)
t_ant, t_match = run(ANT, seeds=THIRD), run({**ANT, 'BM_InOm@left': MATCH}, seeds=THIRD)
d_third = 100 * ratio(sh(t_match, 'DNg15', 'left'), sh(t_ant, 'DNg15', 'left'))
d_pass_50 = bool((d_third[:3] >= 85).all())          # seeds 50-52, judged under the registered rule exactly
d_block = np.concatenate([100 * ratio(sh(m_match, 'DNg15', 'left'), sh(m_ant, 'DNg15', 'left')),
                          100 * d_r, d_third])
margin = lambda a, c: hz(a, c) - np.max([hz(a, o) for o in CHANNELS if o != c], axis=0)
print(f'\n    NOT REGISTERED: THE SECOND SEED BLOCK, seeds {MORE[0]}-{MORE[-1]}, for every verdict that lands '
      f'near its bar, published with the\n    judged three as one spread - and for (d), whose verdict '
      f'INVERTS, a THIRD block of {len(THIRD)} more (seeds {THIRD[0]}-{THIRD[-1]}), {len(d_block)} draws in '
      f'all.\n    A FIGURE THAT MOVES BETWEEN BLOCKS SHIPS AS A BOUND AND NEVER AS A FACT - here, in the '
      f'verdicts below, and in the README.')
BLOCK = {
    'b': ('(b) worst margin over the runner-up channel, Hz (falsified at <= 0)',
          np.concatenate([margin(a[t], c) for a in (drive, m_drive) for t, c in PAIRS])),
    'c_cut': ('(c) antennal channel cut, % (bar >= 50)',
              np.concatenate([100 * (1 - ratio(sh(m_both, 'DNg15', 'left'), sh(m_ant, 'DNg15', 'left'))),
                              100 * c_sup])),
    'c_eye': ('(c) eye channel, both vs eye alone, % (bar < 20)',
              np.concatenate([100 * (ratio(sh(m_both, 'DNge132', 'left'), sh(m_eye, 'DNge132', 'left')) - 1),
                              100 * c_eyech])),
    'c_con': ('(c) CONTRALATERAL antennal channel, % change (no bar - a direction)',
              np.concatenate([100 * (ratio(sh(m_both, 'DNg15', 'right'), sh(m_ant, 'DNg15', 'right')) - 1),
                              100 * c_contra])),
    'd': ('(d) spike-matched, % of undisturbed (bar >= 85; THREE blocks)', d_block),
    'e': (f'(e) {e_worst[1]} under {" ".join(e_worst[2].split())}, Hz (bar < {BAR_E:.0f})',
          np.concatenate([hz(m_e, e_worst[1]), hz(e_run[e_worst[2]], e_worst[1])])),
    'g': ('(g) the five other classes, % of undisturbed (bar >= 75)',
          np.concatenate([100 * ratio(sh(m_g[t], 'DNg15', 'left'), sh(m_ant, 'DNg15', 'left')) for t in OTHERS]
                         + [100 * g_r[t] for t in OTHERS])),
    's': (f'    synapse-matched at {SYNM:.1f} Hz, % of undisturbed (NOT a registered row)',
          np.concatenate([100 * ratio(sh(m_synm, 'DNg15', 'left'), sh(m_ant, 'DNg15', 'left')), 100 * s_r])),
    'f': (f'    all {len(BM)} BM_* types -> MDN, Hz (gate {CMD_HZ}; NOT a registered row)',
          np.concatenate([hz(m_f, 'MDN'), hz(f_run[f'ALL {len(BM)} BM_* types'], 'MDN')])),
}
bound = lambda k, u='': f'{BLOCK[k][1].min():.0f}-{BLOCK[k][1].max():.0f}{u}'
for lab, v in BLOCK.values():
    print(f'    {lab:62s} {v.min():6.1f} to {v.max():6.1f}, mean {v.mean():6.1f}, sd {v.std(ddof=1):5.1f}, '
          f'over {len(v)} draws')
print(f'    (d) IS THE ONE THAT MATTERS, AND ITS VERDICT INVERTS ON A HELD-OUT BLOCK. Run exactly as '
      f'registered - 3/3 seeds over the 85%\n    bar - on seeds {THIRD[0]}-{THIRD[2]} instead of {SEEDS}, '
      f'the same arm reads {"/".join(f"{x:.0f}" for x in d_third[:3])}% and '
      f'{"PASSES" if d_pass_50 else "FAILS"}. On {SEEDS} it reads '
      f'{"/".join(f"{100 * x:.0f}" for x in d_r)}% and {"PASSES" if d_pass else "FAILS"}.\n    THE BAR DOES '
      f'NOT MOVE AND THE REGISTERED VERDICT STAYS WHAT THE REGISTERED SEEDS GAVE: FAIL. But a verdict that '
      f'flips with the seed\n    block is a coin flip at the bar and must not be published as a finding on '
      f'its own. Over all {len(d_block)} draws the bar sits at the\n    '
      f'{100 * (d_block < 85).mean():.0f}th percentile of its own condition: '
      f'{int((d_block < 85).sum())} of {len(d_block)} fall under it, {int((d_block >= 85).sum())} clear it, '
      f'mean {d_block.mean():.0f}%, sd {d_block.std(ddof=1):.1f}.\n    WHAT SHIPS IS THE '
      f'{len(d_block)}-DRAW BOUND AND NOT EITHER BLOCK\'S POINT VERDICT: the spike-matched arm leaves the '
      f'antennal channel between\n    {d_block.min():.0f}% and {d_block.max():.0f}% of undisturbed, and the '
      f'eye bristles at {HI:.0f} Hz leave it at {100 - BLOCK["c_cut"][1].max():.0f}-'
      f'{100 - BLOCK["c_cut"][1].min():.0f}% over {len(BLOCK["c_cut"][1])} draws. Those two do not overlap, '
      f'and nothing about\n    THAT depends on '
      f'where the bar was put. The falsifier - a 50% cut on spike count alone - is not met on any of the '
      f'{len(d_block)} draws.')


print('\n' + '=' * 118 + f'\nVERDICTS, against the bars registered in commit d19cfd1 and NOT MOVED. Each '
      f'is judged per seed, 3/3, on seeds {SEEDS}; EVERY FIGURE\nQUOTED BELOW IS THE BOUND OVER THE BLOCKS '
      f'ABOVE, not the judged three\'s point value.')
for (k, name, _c, _f), ok in zip(REGISTERED, (a_pass, b_pass, c_pass, d_pass, e_pass, f_pass, g_pass)):
    print(f'  ({k}) {"PASS" if ok else "FAIL"}  {name}')
print(f'  (a) DNg84 ipsi {per(a_lat["left"][0])} / contra {per(a_lat["left"][1])} with the drive on the left, '
      f'{per(a_lat["right"][0])} / {per(a_lat["right"][1])} on the right\n      (bars >= 150 and <= 10 in 3/3). '
      f'Falsifier (contra over half of ipsi) {"MET" if a_falsified else "not met in any seed"}.')
print(f'  (b) tops: ' + ', '.join(f'{t} -> {top[t][0]}' for t, _ in PAIRS) + ', in 3/3 and the same read on '
      f'the left alone.\n      Falsifier (two classes sharing a top channel) not met on any of the '
      f'{len(BLOCK["b"][1])} class-draws; the worst margin over a runner-up channel is {bound("b", " Hz")}.')
print(f'  (c) ipsilateral antennal channel down {bound("c_cut", "%")} over {len(BLOCK["c_cut"][1])} draws '
      f'(bar >= 50%), eye channel {bound("c_eye", "%")} (bar < 20%); the\n      CONTRALATERAL one RISES '
      f'{bound("c_con", "%")}, because the eye bristles excite the far '
      f'DNg15 DIRECTLY ({_g15["BM_InOm"][1]:+,} synapses) while inhibiting the near one\n      through '
      f'CB0443. THE CLAUSE PASSED ITS BAR AND ITS REGISTERED TITLE IS THE WRONG NAME FOR WHAT IT MEASURED. '
      f'Registered as "Seeds\'\n      suppression hierarchy, in the wiring" - and the title stays in the '
      f'block above, because the block does not move - but the\n      dose curve below rules that reading '
      f'out: READ IT AS "A BIGGER BRISTLE POPULATION SUPPRESSES A SMALLER ONE". At every cell count\n      '
      f'one of the five other classes actually has, a random eye subset of that size overlaps that class\'s '
      f'own range rather than beating it at the four\n      classes that CUT the channel - BM_Vib RAISES it '
      f'by half as much again, so a matched eye subset is of course below it and that\n      comparison '
      f'carries nothing - and the cut rises with N alone from {nside("BM_Taste", "left")} cells up. '
      f'SEEDS\' HIERARCHY IS '
      f'NEITHER CONFIRMED NOR REFUTED BY THIS FILE: it is the motivation for the\n      clause and it is not '
      f'the result of it. What IS in the wiring is a population-size effect with a named inhibitory relay.')
print(f'  (d) FAIL AS REGISTERED ON SEEDS {SEEDS}, AND THE VERDICT INVERTS ON SEEDS {THIRD[:3]}, WHERE THE '
      f'SAME ARM UNDER THE SAME RULE\n      {"PASSES" if d_pass_50 else "FAILS"} '
      f'({"/".join(f"{x:.0f}" for x in d_third[:3])}%). On the registered seeds it reads '
      f'{100 * d_r[0]:.0f}, {100 * d_r[1]:.0f} and {100 * d_r[2]:.0f}% against a >= 85% bar - one seed of '
      f'three missing by\n      {85 - 100 * d_r.min():.0f} points, '
      f'{abs(sh(c_match, "DNg15", "left") - sh(c_ant, "DNg15", "left")).max():.0f} spikes on a '
      f'{sh(c_ant, "DNg15", "left").mean():.0f} Hz reading. THE BAR DOES NOT MOVE AND THE REGISTERED VERDICT '
      f'STAYS FAIL, BUT IT IS A COIN FLIP\n      AT THE BAR AND WHAT SHIPS IS THE {len(d_block)}-DRAW '
      f'BOUND, {d_block.min():.0f}-{d_block.max():.0f}% (mean {d_block.mean():.0f}, '
      f'{int((d_block < 85).sum())} of {len(d_block)} under the bar), NOT EITHER BLOCK\'S POINT '
      f'VERDICT.\n      The falsifier is a 50% cut and is met on no draw; the eye bristles\' own {HI:.0f} Hz '
      f'arm cuts {bound("c_cut", "%")} over {len(BLOCK["c_cut"][1])} draws. See the three-block section below.')
print(f'  (e) the busiest reading anywhere in the panel is {e_worst[1]} under '
      f'{" ".join(e_worst[2].split())}, {bound("e", " Hz")} over {len(BLOCK["e"][1])} draws (bar < '
      f'{BAR_E:.0f} Hz in 3/3).\n      SAG IS IN THE LIVE SET, so lab.World.senses() reaches the brain whole '
      f'- as first shipped this clause drove it at 0 Hz and said otherwise.')
print(f'  (f) MDN {per(hz(f_run["lab.TOUCH both"], "MDN"))} and |DNa02 L-R| '
      f'{per(abs(sh(f_run["lab.TOUCH both"], "DNa02", "left") - sh(f_run["lab.TOUCH both"], "DNa02", "right")))}'
      f' with lab.TOUCH on both sides, against gates {CMD_HZ} and {TURN_HZ}; over the three judged\n      rows '
      f'the worst is MDN {max(hz(f_run[n], "MDN").max() for n in f_judged):.0f} Hz and |L-R| '
      f'{f_worst:.0f} Hz. THE GAME\'S BACK-OFF IS A RULE, NOT THE BRAIN.')
print(f'  (g) the five other classes leave the antennal channel at {bound("g", "%")} over '
      f'{len(BLOCK["g"][1])} draws (bar >= 75%), the eye bristles at\n      '
      f'{100 - BLOCK["c_cut"][1].max():.0f}-{100 - BLOCK["c_cut"][1].min():.0f}% over '
      f'{len(BLOCK["c_cut"][1])} draws. BUT THE WORD "SPECIFIC" IS NOT WHAT '
      f'WAS MEASURED: at the synapse-matched rate the SAME eye cells leave\n      {bound("s", "%")}, and a '
      f'random eye subset the size of each of those five classes OVERLAPS that class\'s own range instead of '
      f'beating it. Read the\n      dose curve and the synapse-matched arm before believing it.')
print('=' * 118)

# ---- NOT REGISTERED, AND (g) OWES IT, AND IT IS THE CLAIM THIS WHOLE FILE TURNS ON: the eye bristles are
# 555 cells against 35, 18, 5, 6 and 27, so (g) as registered cannot tell "eye bristles" from "that many
# cells". RANDOM SUBSETS of the left eye bristles - DRAWS of them at each size, because an earlier draft drew
# ONE and read a conclusion off it, and the per-draw means still move between draws at the matched count. The
# generator is its own and lives outside every run, so the kernel's RNG is untouched.
# A BOUND OVER 8 DRAWS IS NOT A CONFIDENCE INTERVAL AND THIS ARM DOES NOT TREAT IT AS ONE. The 8 subsets are
# independent of each other; the 8 READINGS are not, because they share one seed block and one `d_ant`
# denominator. A tight bound over draws says "which cells you pick barely matters", NEVER "the cut is real".
# So the per-draw means are shown WITHIN EACH SEED BLOCK, and the low half - the part clause (g) leans on -
# is replicated on FRESH SUBSETS AND A THIRD SEED BLOCK, varying both axes at once. The published bound is
# over every per-draw, per-block mean there is, which is what this file's own rule at the top demands.
DRAWS = 8
sl = b.slices['BM_InOm@left']
rng = np.random.default_rng(0)
NS = sorted({nside(t, 'left') for t in OTHERS} | {72, 100, 200, 400, nside('BM_InOm', 'left')})
DOSE = SEEDS + MORE                     # THE SAME 8 SUBSETS, READ ON 13 SEEDS. This arm shipped on 3 until
                                        # item 32's re-check, while every other headline arm published a
                                        # bound over both blocks - and it is the arm (c) and (g) lean on.
BLK = [(f'{SEEDS[0]}-{SEEDS[-1]}', slice(0, len(SEEDS))), (f'{MORE[0]}-{MORE[-1]}', slice(len(SEEDS), None))]
LOW = sorted({nside(t, 'left') for t in OTHERS})    # the five matched counts: the contested half of the curve
REP = LOW + [400, nside('BM_InOm', 'left')]         # replicated too: the two sizes the "still climbing at
                                                    # 400" claim rests on, so that claim is held out as well
rng2 = np.random.default_rng(1)         # a SECOND, SEPARATE generator - it cannot perturb `rng`'s stream
d_ant = np.concatenate([sh(c_ant, 'DNg15', 'left'), sh(m_ant, 'DNg15', 'left')])    # paired, same seed order
t_ant_l = sh(t_ant, 'DNg15', 'left')                # and the third block's own undisturbed arm, already run
g13 = {t: np.concatenate([g_r[t], ratio(sh(m_g[t], 'DNg15', 'left'), sh(m_ant, 'DNg15', 'left'))])
       for t in OTHERS}                 # and the class each size is matched to, on the SAME 13 seeds
print(f'\n    NOT REGISTERED, AND (g) OWES IT: the eye bristles are {nside("BM_InOm", "left")} cells against '
      + ', '.join(str(nside(t, 'left')) for t in OTHERS) + f', so (g) as registered cannot\n    tell "eye '
      f'bristles" from "that many cells". The same {HI:.0f} Hz on RANDOM SUBSETS of the left eye bristles, '
      f'{DRAWS} INDEPENDENT DRAWS at each size,\n    at every cell count one of the five other classes '
      f'actually has, and up the curve beyond them. THE PER-DRAW MEANS ARE SHOWN WITHIN EACH SEED BLOCK, '
      f'because {DRAWS}\n    draws sharing one block share its noise and a bound over them is NOT a '
      f'confidence interval. The five matched counts, and the two sizes\n    the "still climbing at '
      f'{NS[-2]}" claim rests on, are replicated on FRESH SUBSETS (a second generator) AND a third block of '
      f'{len(THIRD)} seeds,\n    {THIRD[0]}-{THIRD[-1]}, with its own undisturbed denominator - held out on '
      f'all three axes at once:')
sub_r, sub_draws, sub_blk = {}, {}, {}
for n in NS:
    picks = ([np.arange(sl.start, sl.stop)] if n >= sl.stop - sl.start else
             [np.sort(rng.choice(np.arange(sl.start, sl.stop), n, replace=False)) for _ in range(DRAWS)])
    v = [ratio(sh(run(ANT, seeds=DOSE, extra=(p, HI)), 'DNg15', 'left'), d_ant) for p in picks]
    sub_r[n], sub_draws[n] = np.concatenate(v), np.array([x.mean() for x in v])
    sub_blk[n] = {k: np.array([x[s].mean() for x in v]) for k, s in BLK}
    same = [t for t in OTHERS if nside(t, 'left') == n]
    print(f'    {n:3d} of {nside("BM_InOm", "left")} left eye bristles  antennal channel '
          f'{100 * sub_r[n].min():3.0f}-{100 * sub_r[n].max():3.0f}% of undisturbed, per-draw means by block '
          + ', '.join(f'{100 * a.min():3.0f}-{100 * a.max():3.0f}% ({k})' for k, a in sub_blk[n].items())
          + ('   ONE DRAW: THE WHOLE POPULATION' if len(picks) == 1 else '')
          + (f'   vs {same[0]} itself {100 * g13[same[0]].min():3.0f}-{100 * g13[same[0]].max():3.0f}%'
             if same else ''))
# THE HELD-OUT REPLICATION of the low half: fresh subsets from rng2 AND the third seed block. rng2 is walked
# over every size in NS so the subsets at a given size do not depend on which sizes are replicated.
rep = {}
for n in NS:
    p2 = ([np.arange(sl.start, sl.stop)] if n >= sl.stop - sl.start else
          [np.sort(rng2.choice(np.arange(sl.start, sl.stop), n, replace=False)) for _ in range(DRAWS)])
    if n in REP:
        rep[n] = np.array([ratio(sh(run(ANT, seeds=THIRD, extra=(p, HI)), 'DNg15', 'left'), t_ant_l).mean()
                           for p in p2])
        print(f'    {n:3d} REPLICATED on fresh subsets x seeds {THIRD[0]}-{THIRD[-1]}: per-draw means '
              f'{100 * rep[n].min():3.0f}-{100 * rep[n].max():3.0f}% of undisturbed, cut '
              f'{100 * (1 - rep[n].max()):+.0f}..{100 * (1 - rep[n].min()):+.0f}%')
_m = nside('BM_Taste', 'left')
_ov = sum(g13['BM_Taste'].min() <= d <= g13['BM_Taste'].max() for d in sub_draws[_m])
_all = {n: np.concatenate(list(sub_blk[n].values()) + ([rep[n]] if n in rep else [])) for n in NS}
_dose = [(100 * (1 - _all[n].max()), 100 * (1 - _all[n].min())) for n in NS]
_zero = [n for n, (lo, hi) in zip(NS, _dose) if lo <= 0 <= hi]                  # bounds that straddle zero
_rise = next((n for i, n in enumerate(NS) if all(lo > 0 for lo, _ in _dose[i:])), NS[-1])   # and from here up
_edge_n = _zero[-1] if _zero else NS[0]         # the largest size whose bound still reaches zero
_top2 = (NS[-2], NS[-1])                        # the four readings the "still climbing at 400" claim has,
_sep = [(f'pooled {len(DOSE)}', {m: sub_draws[m] for m in _top2}),          # each with both sides averaged
        (BLK[1][0], {m: sub_blk[m][BLK[1][0]] for m in _top2}),             # the same way. Three separate
        (f'fresh subsets x {THIRD[0]}-{THIRD[-1]}', {m: rep[m] for m in _top2})]      # them; BLK[0] does not
print(f'    THE SUPPRESSION IS GRADED IN THE NUMBER OF EYE BRISTLES AND THE ONE-DRAW VERSION OF THIS ARM WAS '
      f'NOT SAFE TO READ. At {_m} cells -\n    BM_Taste\'s own count - the {DRAWS} per-draw means span '
      f'{100 * sub_draws[_m].min():.0f}-{100 * sub_draws[_m].max():.0f}% of undisturbed against BM_Taste\'s '
      f'own {100 * g13["BM_Taste"].min():.0f}-{100 * g13["BM_Taste"].max():.0f}%, and {_ov} of the {DRAWS} '
      f'draws\n    land inside that spread. AN EARLIER DRAFT DREW ONCE and concluded "at equal cell count '
      f'the eye bristles have at most a small edge\n    this instrument cannot resolve"; that same first '
      f'draw, re-read on {len(DOSE)} seeds, is {100 * sub_draws[_m][0]:.0f}%. It was a ONE-DRAW fact on this '
      f'file\'s flagship control, '
      f'and this file\'s own rule says a figure that moves\n    between draws ships as a bound. THE BOUND IS: '
      f'at {_m} cells the eye bristles cut {_dose[NS.index(_m)][0]:+.0f}..'
      f'{_dose[NS.index(_m)][1]:+.0f}% where {_m} taste bristles cut '
      f'{100 * (1 - g13["BM_Taste"].max()):+.0f}..{100 * (1 - g13["BM_Taste"].min()):+.0f}%, which is about '
      f'{abs(sub_draws[_m].mean() - g13["BM_Taste"].mean()) * d_ant.mean():.0f}\n    '
      f'spikes on a {d_ant.mean():.0f} Hz reading: SMALL, AND NOT ZERO, AND NOT WHAT '
      f'SETTLES THE CLAUSE. THE DOSE CURVE SETTLES IT, AND EVERY ENTRY IN IT IS\n    THE BOUND OVER EVERY '
      f'PER-DRAW, PER-BLOCK MEAN THERE IS AND NOT A POINT VALUE - cut in % of the undisturbed channel, over '
      f'{DRAWS} draws x 2 blocks,\n    and over the fresh-subset replication on seeds {THIRD[0]}-{THIRD[-1]} '
      f'as well at the five matched counts and the top two: '
      + ', '.join(f'{n} {lo:+.0f}..{hi:+.0f}%'
                  + (' (ONE DRAW - THE WHOLE POPULATION - read on each block)' if n == NS[-1] else '')
                  for n, (lo, hi) in zip(NS, _dose))
      + f'.\n    THE WIDTH OF THOSE BOUNDS IS MOSTLY SEED BLOCK AND NOT SUBSET CHOICE: at {_m} cells the '
      f'{len(SEEDS)}-seed draw-means give '
      f'{100 * (1 - sub_blk[_m][BLK[0][0]].max()):+.0f}..{100 * (1 - sub_blk[_m][BLK[0][0]].min()):+.0f}% '
      f'where the {len(MORE)}-seed ones\n    give '
      f'{100 * (1 - sub_blk[_m][BLK[1][0]].max()):+.1f}..{100 * (1 - sub_blk[_m][BLK[1][0]].min()):+.1f}%, '
      f'so the top of the published {_dose[NS.index(_m)][0]:+.0f}..{_dose[NS.index(_m)][1]:+.0f}% comes from '
      f'the smallest block.\n    "FLAT IN THE NOISE UNDER 30 EYE BRISTLES" IS RETRACTED, BUT ONLY AS FAR AS '
      f'THE REPLICATION GOES. The bound straddles zero at '
      + ', '.join(str(n) for n in _zero) + f' cells;\n    from {_rise} up every bound is WHOLLY above zero on '
      f'every block and on fresh subsets, and that is where the claim is safe. AT {_edge_n} CELLS\n    '
      f'THE CUT IS A FEW POINTS ON THE MEAN AND COMPATIBLE WITH ZERO: it is {_dose[NS.index(_edge_n)][0]:+.0f}'
      f'..{_dose[NS.index(_edge_n)][1]:+.0f}% here, and it only takes a different {DRAWS} subsets on a '
      f'held-out seed\n    block to put its low end under zero. THE SHAPE IS WHAT REPRODUCED AND IT STILL '
      f'DOES. What does NOT survive is this file\'s own last\n    correction, "every sub-72 value flips sign '
      f'on a fresh block, so read the WHOLE low half as within noise of zero": from {_rise} up it is a\n    '
      f'small REAL cut on every block and every subset set tried. And "{NS[-2]} already does what all '
      f'{NS[-1]} do" stays retracted, the other way\n    round - BUT THE PUBLISHED BOUND DOES NOT SEPARATE '
      f'THEM AND THAT HAS TO BE SAID FIRST: at this resolution {NS[-2]} is '
      f'{_dose[-2][0]:+.0f}..{_dose[-2][1]:+.0f}% and\n    {NS[-1]} is {_dose[-1][0]:+.0f}..'
      f'{_dose[-1][1]:+.0f}%, which overlap almost completely, and {NS[-1]}\'s is not a spread over subsets '
      f'at all - there is\n    ONE way to take the whole population, so its width is block-to-block noise on '
      f'a single draw. THE SEPARATION RESTS ON THREE READINGS OUT OF FOUR,\n    OF WHICH TWO ARE '
      f'INDEPENDENT - the pooled {len(DOSE)} CONTAINS the {len(MORE)}-seed sub-block, so they are the same '
      f'family and not two votes. Each has both\n    sides averaged the same way: '
      + ' / '.join(f'{NS[-2]} {100 * (1 - a[NS[-2]].max()):+.0f}..{100 * (1 - a[NS[-2]].min()):+.0f}% vs '
                   f'{NS[-1]} {100 * (1 - a[NS[-1]].mean()):+.0f}% ({k})' for k, a in _sep)
      + f'.\n    THE FOURTH, the {len(SEEDS)}-seed sub-block, does NOT separate them ({NS[-2]} '
      f'{100 * (1 - sub_blk[NS[-2]][BLK[0][0]].max()):+.0f}..'
      f'{100 * (1 - sub_blk[NS[-2]][BLK[0][0]].min()):+.0f}% against {NS[-1]}\'s '
      f'{100 * (1 - sub_blk[NS[-1]][BLK[0][0]][0]):+.0f}%), and a draw-mean\n    over {len(SEEDS)} seeds '
      f'carries about twice the sampling error of one over {len(MORE)}. So: the {SEEDS[0]}-{MORE[-1]} family '
      f'agrees with itself except in its\n    smallest sub-block, and the held-out {THIRD[0]}-{THIRD[-1]} '
      f'block agrees independently. TWO INDEPENDENT AGREEMENTS AND ONE DISSENT FROM THE\n    SMALLEST BLOCK '
      f'is what the claim is kept on, and not the bound. SO THE '
      f'{100 * c_sup.mean():.0f}% CUT IS POPULATION SIZE. "Seeds\' hierarchy is in this wiring" is NOT what '
      f'was\n    measured. "The eye bristles outnumber the LARGEST other head-bristle class '
      f'{nside("BM_InOm", "left") / _m:.0f} to 1 and the smallest '
      f'{nside("BM_InOm", "left") / min(nside(t, "left") for t in OTHERS):.0f} to 1, and that is why they '
      f'win" is -\n    and the synapse table below says the same from the wiring side.')

# ---- NOT REGISTERED: the other direction. A hierarchy is a direction, and (c) measures only one of them.
e_rev = ratio(sh(c_both, 'DNge132', 'left'), sh(c_eye, 'DNge132', 'left'))
print(f'\n    NOT REGISTERED: THE OTHER DIRECTION, which a hierarchy needs and (c) does not measure. Antennal '
      f'bristles added to EYE drive:\n    eye channel {per(sh(c_eye, "DNge132", "left"))} -> '
      f'{per(sh(c_both, "DNge132", "left"))} ({100 * (e_rev.mean() - 1):+.0f}%), DNg84 '
      f'{per(sh(c_eye, "DNg84", "left"))} -> {per(sh(c_both, "DNg84", "left"))}. The eye channel is not '
      f'suppressed; it rises.\n    The suppression runs ONE WAY, eye over antennal. That is the direction '
      f'Seeds reports, and it is ALSO what population size predicts\n    on its own - '
      f'{nside("BM_InOm", "left")} cells pushing on {nside("BM_Ant", "left")} is not the same experiment as '
      f'{nside("BM_Ant", "left")} pushing on {nside("BM_InOm", "left")} - so the asymmetry is NOT independent '
      f'evidence for the\n    hierarchy. It is two numbers on two descending cells, NOT a sequence of '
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
m_sil = 100 * ratio(sh(run({**ANT, **EYE}, seeds=MORE, silent=['CB0443']), 'DNg15', 'left'),
                    sh(run(ANT, seeds=MORE, silent=['CB0443']), 'DNg15', 'left'))
cb_block = np.concatenate([m_sil, 100 * ratio(sil['CB0443'][0], sil['CB0443'][1])])
print(f'    SO THE SUPPRESSION LANDS ON CB0443: with those {len(b.groups["CB0443"])} cells gone the eye '
      f'bristles take the antennal channel to {cb_block.min():.0f}-{cb_block.max():.0f}%\n    of its own '
      f'undisturbed arm (mean {cb_block.mean():.0f}, over {len(cb_block)} draws on two seed blocks) instead '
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

# ---- NOT REGISTERED, A METHODS NOTE: no readout may be in the live set. The rule is real; the drama an
# earlier draft put on it ("nearly cost this file its (f)") is not, and the three registered (f) rows are
# re-run here under the bad live set to show exactly that.
print(f'\n    NOT REGISTERED, A METHODS NOTE, AND MEASURED RATHER THAN REMEMBERED: NO READOUT MAY BE IN THE '
      f'LIVE SET. live_start zeroes the\n    refractory period of every type it is given '
      f'(fastbrain.live_start), so a readout listed there is a different cell. The same conditions\n    '
      f'with DNge132 added to the live set and nothing else changed:')
b.live_start(list(dict.fromkeys(SENSOR_TYPES + BM + HEAT + ['LPLC2', SAG, 'DNge132'])))
bad_eye, bad_f = run(EYE), run({t: HI for t in BM})
bad_judged = {n: run(dict(r)) for n, r in f_cond[:3]}
print(f'    DNge132 under eye bristles   {per(sh(bad_eye, "DNge132", "left")):11s} against '
      f'{per(sh(c_eye, "DNge132", "left")):11s} with the live set this file uses\n    MDN under all '
      f'{len(BM)} BM_* types    {per(hz(bad_f, "MDN")):11s} against '
      f'{per(hz(f_run[f"ALL {len(BM)} BM_* types"], "MDN")):11s} - a '
      f'{hz(bad_f, "MDN").mean() - hz(f_run[f"ALL {len(BM)} BM_* types"], "MDN").mean():+.0f} Hz shift on an '
      f'arm read against a {CMD_HZ} Hz gate.\n    BUT THE ROW THAT MOVES IS NOT A REGISTERED ONE. (f)\'s '
      f'three judged rows are BIT-IDENTICAL under the bad live set: '
      + ', '.join(f'{n} MDN {per(hz(bad_judged[n], "MDN"))}' for n, _ in f_cond[:3])
      + f'\n    their worst |DNa02 L-R| bad vs good, against the {TURN_HZ} Hz gate: '
      + ', '.join(f'{abs(sh(bad_judged[n], "DNa02", "left") - sh(bad_judged[n], "DNa02", "right")).max():.0f} '
                  f'vs {abs(sh(f_run[n], "DNa02", "left") - sh(f_run[n], "DNa02", "right")).max():.0f}'
                  for n, _ in f_cond[:3])
      + f'.\n    KEEP THE RULE, DROP THE DRAMA: an earlier draft of this file said the mistake NEARLY COST IT '
      f'ITS (f). It did not. MDN is bit-identical\n    on all three registered rows, the DNa02 differences '
      f'move by at most {max(abs(abs(sh(bad_judged[n], "DNa02", "left") - sh(bad_judged[n], "DNa02", "right")).max() - abs(sh(f_run[n], "DNa02", "left") - sh(f_run[n], "DNa02", "right")).max()) for n, _ in f_cond[:3]):.0f} Hz on a {TURN_HZ} Hz gate, and (f) passes either '
      f'way. What moves is the\n    NON-registered all-BM_* row, 13 -> 23 Hz against 30 - which is a reason '
      f'to keep readouts out of the live set, not a near miss.')
b.live_start(list(dict.fromkeys(SENSOR_TYPES + BM + HEAT + ['LPLC2', SAG])))


# ---- EVERY PUBLISHED NUMBER, PINNED. These run on values already measured above and start no new simulation,
# so they cannot shift the RNG: the file reads the same with them and without them. AN EQUALITY IS PINNED ONLY
# WHERE THE QUANTITY CANNOT MOVE - the census, the synapse counts, MDN == 0, the silent contralateral side.
# Every rate that moves between seed blocks is pinned as the BOUND THE README QUOTES, with headroom, because
# an earlier draft pinned eight of them to the judged three seeds' exact values and seven of those eight were
# quoted in the README as facts. A reproducibility pin on one block is legitimate; quoting it is not.
assert len(BM) == 15 and len(BM_IX) == 1417 and int(mech.sum()) == 2655, \
    "the census: 15 BM_* types, 1,417 cells in them, 2,655 in the whole mechanosensory class"
assert set(annotation(b.ids[BM_IX], 'known_nt')) == {''}, 'no bristle here has a measured transmitter'
assert syn('BM_InOm', 'DNg84') == (2763, 1) and syn('BM_Ant', 'DNg15') == (658, 1075) \
    and syn('BM_Hau', 'DNge067') == (323, 157) and syn('BM_Taste', 'DNge036') == (1586, 49), \
    'sense -> DN in ONE synapse, ipsilateral and contralateral'
assert (i132, c132, n132) == (14, 5, 6), \
    "the second hop of (f)'s route: +19 over 6 edges, not the brief's +299"
assert a_pass and not a_falsified, '(a) PASS'
assert min(i.min() for i, _ in a_lat.values()) >= 150 and max(c.max() for _, c in a_lat.values()) == 0, \
    "(a): the driven side clears its bar and the quiet side is SILENT on both sides, not merely low"
assert b_pass and BLOCK['b'][1].min() > 25, \
    "(b) PASS, and no class comes within 25 Hz of sharing a top channel on any of the 52 class-draws"
assert c_pass and BLOCK['c_cut'][1].min() > 75 and BLOCK['c_eye'][1].max() < 15, \
    '(c) PASS on both blocks, with headroom over bars of 50% and 20%'
assert BLOCK['c_con'][1].min() > 25, '(c): the CONTRALATERAL antennal channel RISES; it is not suppressed'
assert syn('BM_InOm', 'DNg15') == (10, 1045), \
    '(c): and the far DNg15 is DIRECTLY EXCITED, not merely spared - the sentence this corrects'
assert not d_pass and d_pass_50 and d_block.min() < 85 <= d_block.max() and d_block.std(ddof=1) > 5, \
    "(d) FAILS as registered on 7-9, PASSES on 50-52: a coin flip at a bar that sits inside its own noise"
assert d_block.min() > 50, "(d) is nowhere near its 50% falsifier on any of the 26 draws"
assert e_pass and e_worst[1] == 'DNg84' and BLOCK['e'][1].max() < BAR_E, \
    "(e) PASS, sugar's DNg84 is the busiest row, and it clears the bar on all 13 draws, not just the judged 3"
assert SAG in b.slices and run.__doc__, "(e): SAG reaches cells - the condition is what the clause says it is"
assert f_pass and max(hz(f_run[n], 'MDN').max() for n in f_judged) == 0, \
    "(f) PASS: MDN does not fire AT ALL under the game's own touch set, on any side or seed"
assert 10 <= BLOCK['f'][1].max() < CMD_HZ, \
    'and the best case touch can have - all 15 bristle types at once - stays under the gate on all 13 draws'
assert g_pass and BLOCK['g'][1].min() > 75 and g_r['BM_Vib'].min() > 1.5, \
    '(g) PASS on both blocks, and BM_Vib RAISES the antennal channel by half as much again'
# THIS USED TO ASSERT "at every matched count the eye subsets sit inside or below that class's own range"
# as `min(draws) <= max(class)`, which cannot fail when a draw sits ABOVE the class's top - and draws do.
# ITS REPLACEMENT, `max(draws above the class's top) < 5`, IS RETIRED HERE, AND IT IS RETIRED BECAUSE IT
# COULD NOT FAIL EITHER. The two sides are different statistics: a draw-mean is an average over 13 seeds and
# a class's range is 13 RAW single-seed readings, so the class's top is a noisiest-seed value the averaged
# eye draws cannot reach. The two figures that say so are DERIVED AND PRINTED below rather than written
# here, because the last draft wrote one of them from the rounded table and got it wrong. Five draws above
# was unreachable while the dose curve held at all, and the failure message ("if they ever are, the
# population-size reading is the one in trouble") promised a tripwire with no wire. The first conjunct was
# the exact unfailable form the paragraph above mocks.
# WHAT IS PRINTED INSTEAD IS THE LIKE-FOR-LIKE COMPARISON - the eye draw-means against the class's own
# 13-seed MEAN - and a guard that can actually fail.
_above = {t: int((sub_draws[nside(t, 'left')] > g13[t].max()).sum()) for t in OTHERS}
_amean = {t: int((sub_draws[nside(t, 'left')] > g13[t].mean()).sum()) for t in OTHERS}
print(f'    AT MATCHED CELL COUNT, BOTH SIDES ON THE SAME {len(DOSE)} SEEDS. Eye draws above the class\'s own '
      f'MEAN (like for like, the comparison that can go\n    either way): '
      + ', '.join(f'{t} {v} of {len(sub_draws[nside(t, "left")])}' for t, v in _amean.items())
      + f'.\n    Above the class\'s raw 13-seed TOP, which is the form the retired assert used: '
      + ', '.join(f'{t} {v}' for t, v in _above.items())
      + f'. THAT FORM COULD NOT FAIL: the highest eye draw-mean\n    at any matched count is '
      f'{max(sub_draws[nside(t, "left")].max() for t in OTHERS):.3f} and the LOWEST of the five classes\' '
      f'13-seed tops is {min(g13[t].max() for t in OTHERS):.3f} (three decimals, because the table above '
      f'rounds\n    this to 114% and a draft of this file read the wrong bound off it), so an averaged draw '
      f'cannot reach a single noisy seed.\n    ABOVE MEANS THE EYE SUBSET SUPPRESSES LESS, so where the count is high the population-size '
        'reading is STRENGTHENED, not threatened;\n    where it is 0 the eye subset has a few-point edge on '
        'that class, which is the "small, not zero" already published. Either way\n    the matched-count arm '
        'does not settle the clause. THE OLD 3-SEED-vs-3-SEED LINE, which is this file\'s actual history, '
        'read at most 1 of 8\n    (BM_vOcci_vPoOr) against the same < 5 guard, so that guard was never near '
        'tripping then either. A count of the new 13-seed\n    draw-means against the OLD 3-seed class range '
        'would be a hybrid this commit invented and no past version ever printed, so it is not\n    shown: '
        'both sides must be the same seeds, which is the whole reason g13 exists.')
_deep = {t: 100 * (1 - sub_draws[nside(t, 'left')].min()) for t in OTHERS}    # both sides pooled 13-seed
_whole = 100 * (1 - sub_draws[NS[-1]].mean())                                # means, so like for like
assert max(_deep.values()) < 0.25 * _whole, \
    ('the population-size reading, and this one can fail: at every matched cell count the DEEPEST eye subset '
     'cut stays under a quarter of what the whole population cuts - if a matched subset ever did most of the '
     f'work it would be identity and not size (deepest matched {max(_deep.values()):.0f}%, whole population '
     f'{_whole:.0f}%)')
_mono = [n for n in NS if n >= _m]
assert all(sub_draws[a].mean() > sub_draws[c].mean() for a, c in zip(_mono, _mono[1:])), \
    (f'and the cut is monotone in N from {_m} cells up, which is the part of the curve above the floor. '
     f'{", ".join(str(n) for n in NS if n < _m)} are deliberately skipped: their bounds overlap each other '
     f'and {len(_zero)} of them ({", ".join(str(n) for n in _zero)}) reach zero, so ordering them would be '
     f'reading noise')
assert BLOCK['s'][1].max() < 60 and BLOCK['s'][1].min() > 100 * (1 - c_sup).max(), \
    'the synapse-matched arm: much of the channel comes back on every draw, and none comes all the way'
assert cb_block.min() > 40 and cb_block.mean() > 100 * (1 - c_sup.mean()) * 3, \
    'CB0443 carries most of the suppression, judged against its OWN undisturbed arm, over two seed blocks'
assert ratio(sil['CB0109'][0], sil['CB0109'][1]).mean() < 0.25, \
    "and CB0109, the brief's gain-control cell, rescues nothing - an arm that could have gone either way"
assert not any(v.any() for v in sat.values()) and max(v.max() for v in nulls.values()) == 0, \
    'the saturated route carries nothing, and nothing in this panel fires on its own'
assert per_cell['BM_InOm'][0] == 1470 and per_cell['BM_Ant'][0] == 624 and per_cell['BM_Vib'][0] == 581, \
    "the wiring side of (g): the eye bristles win CB0443 on the total and lose it per cell"
assert syn4('BM_InOm', 'CB0109')[('left', 'left')] == 1476 \
    and syn4('CB0109', 'BM_InOm')[('left', 'left')] == -2243 \
    and 541 not in syn4('BM_Ant', 'CB0496').values() \
    and -624 not in list(syn4('CB0496', 'BM_Ant').values()) + list(syn('CB0496', 'BM_Ant')), \
    "the brief's gain control: CB0109 reconciles as a one-sided slice exactly, CB0496 does not reconcile"
assert per_cell['BM_InOm'][0] / len(b.groups['BM_InOm']) < per_cell['BM_Ant'][0] / len(b.groups['BM_Ant']) / 10, \
    'and the per-cell gap is an order of magnitude, which is the whole reason to print it'
assert hz(bad_f, 'MDN').min() > BLOCK['f'][1].max() \
    and all((hz(bad_judged[n], 'MDN') == hz(f_run[n], 'MDN')).all() for n, _ in f_cond[:3]), \
    'the methods note: the NON-registered MDN row moves clear of its spread and all three registered rows ' \
    'stay bit-identical - keep the rule, drop the drama'
print(f'\n    PASS (a), (b), (c), (e), (f) and (g); FAIL (d) AS REGISTERED ON SEEDS {SEEDS} - and (d) '
      f'PASSES on seeds {THIRD[:3]}, so what\n    ships from it is the {len(d_block)}-draw bound '
      f'{d_block.min():.0f}-{d_block.max():.0f}% and not the verdict. (c) PASSED ITS BAR UNDER A TITLE THAT '
      f'IS THE WRONG NAME FOR\n    WHAT IT MEASURED: the dose curve makes it POPULATION SIZE, and Seeds\' '
      f'hierarchy is neither confirmed nor refuted here.\n    THE NEGATIVE FINDING IS (f): the game\'s touch '
      f'set drives '
      f'MDN to exactly 0 Hz and the DNa02 difference to\n    {f_worst:.0f} '
      f'Hz against a {TURN_HZ} Hz gate, so "backing off an obstacle" is a rule applied to a real sensory rate '
      f'and not a path\n    through the two command neurons the game steers with. Every figure above is from '
      f'this one run, and the asserts '
      f'that pin them have just passed.')
