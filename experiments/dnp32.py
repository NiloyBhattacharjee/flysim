"""DNp32: an innate smell line the mushroom body cannot touch.

Dolan, Frechter, Bates, Dan, Huoviala, Roberts, Schlegel, Dhawan, Tabano, Dionne, Christoforou, Close, Sutcliffe,
Giuliani, Li, Costa, Ihrke, Meissner, Bock, Aso, Rubin, Costa & Jefferis 2019 (eLife 8:e43079,
doi:10.7554/eLife.43079) traced the lateral horn as the innate-valence arm of olfaction and found ~30% of LH
projection neurons converging with mushroom-body output in the same neuropils. The question here is whether this
connectome has a descending neuron on the innate arm ALONE - driven by the lateral horn, untouched by the learned
arm, and unmoved by what the fly has learned.

CAVEATS THAT COME BEFORE THE NUMBERS
  * **WHAT DNp32 DOES TO THE BODY IS UNKNOWN - because the VENTRAL NERVE CORD IS NOT IN v783, not because the
    cell is untraced.** THIS CAVEAT WAS REGISTERED WRONG. It said "its output is not traced anywhere", and that
    is false: measured below, DNp32's 2 cells make 1,429 output edges onto 1,374 distinct cells of 1,043 types,
    +2,157 excitatory synapse-equivalents and no inhibitory ones, including 72 DN* and 36 AN_* target types.
    Inside the brain it is wired to plenty; this dataset simply stops at the neck. The guard rail is unchanged,
    because 1,374 targets inside the brain still say nothing about behaviour without the cord: the readout is
    "AN INNATE ODOUR LINE" and nothing else. It is NOT avoidance, NOT escape, NOT a turn, NOT any behaviour. No
    sentence in this file, the README or the game may imply she avoids, flees or rejects anything on it.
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
(b) FAIL as registered, NOT falsified, AND THE BAR WAS REGISTERED BELOW THE INSTRUMENT'S RESOLUTION. Silencing
    all 5,177 Kenyon cells moves the LEFT cell by 3.0 Hz in its worst seed (>= 3 Hz in 1 of 3 seeds) and all 96
    MBONs by 3.0 Hz (1 of 3); the right cell moves at most 1.0 Hz. The bar was "< 3 Hz in 3/3", so each fails by
    one spike in one seed. THE COMPARISON IS PAIRED, NOT A REDRAW: run() reseeds per seed and the kernel draws
    once per driven target per step, so the lesioned and unlesioned runs at the same seed get the same input
    spike train. An earlier version of this file called the 3 Hz "indistinguishable from a redraw" by comparing
    it against the spread over 6 DIFFERENT seeds; that was the wrong null for a paired measurement and is gone.
    WHAT THE 3 Hz IS, the paired arm with enough samples says. NOT REGISTERED, and labelled so where it prints:
    over 20 seeds x 1 s the means are KC* +0.85 Hz (sd 1.95, worst 5.0, >= 3 Hz in 4/20), MBON* +0.60 (sd 1.93,
    worst 4.0, 4/20), both +0.20 (sd 1.82, worst 3.0, 2/20) - while THE UNLESIONED BRAIN ALONE SPANS 5.0 Hz
    (71-76) over those same 20 seeds, which is the number the clause's own falsifier calls "more than".
    THE SHAM HAD TO BE REBUILT, AND REBUILT IT MAKES THE 1 s EFFECT DETERMINISTIC. The old sham silenced all
    77,530 cells FlyWire calls "optic", and this file called them cells "WITH NO PATH TO DNp32 UNDER A SMELL".
    THAT WAS FALSE TWICE OVER, and both halves are measured below: one of those cells (Sm41) FIRES under musty
    150 Hz, at 32 Hz, and one optic type (MeMe_e13) has a DIRECT +1 synapse onto the left DNp32. The old "null"
    was therefore a small real lesion - and silencing that ONE firing cell alone reproduces its whole effect to
    the decimal (+0.55 Hz over 20 x 1 s, -0.37 over 6 x 10 s). The sham here is now the 77,529 optic cells that
    DO NOT FIRE IN THE SELECTION WINDOW - the 3 seeds x 1 s of the baseline read, and nothing wider. THE WINDOW
    IS THE WHOLE SCOPE OF THAT "1": on the 20 seeds x 1 s the sham is actually published on, 8 of those 77,529
    do fire, and 8 again in each 10 s block. The set is still built correctly and DNp32 is still unmoved -
    exactly 0.00 Hz in ALL 20 paired seeds, the biggest change anywhere in the brain 1.00 Hz, which is one
    spike in each of 9 cells of 138,639 in 4 of the 20 seeds - but "optic cells that do not fire under musty"
    is a claim about that window and nowhere else, and it is scoped at every site now.
    WHAT THE SHAM SHOWS IS DETERMINISM, AND THAT IS HALF OF WHAT THIS FILE USED TO CLAIM FROM IT. Silencing
    cells that emit no spikes gives 0.00 BY CONSTRUCTION, so it cannot reveal an instrument floor either way;
    "not an instrument floor" is withdrawn. THE ACTIVITY-MATCHED CONTROL IS THE lit ARM, and it is the
    uncomfortable one: ONE optic cell with 0 synapses onto DNp32, firing at 32 Hz, moves DNp32 +0.55 Hz - 65%
    of KC*'s +0.85 - while removing 32 spikes/s against the Kenyon family's 2,922. PER SPIKE REMOVED THE
    IRRELEVANT CELL IS ABOUT 60x MORE EFFECTIVE than the whole mushroom body. It is reported separately, as
    the small real lesion it is.
    AT 10 s THE FIGURES ARE A BOUND AND NOT SIGNED ESTIMATES. Over 6 seeds x 10 s the unlesioned span falls to
    1.6 Hz and the effects collapse with it - KC* -0.18 (sd 0.35), MBON* -0.20 (sd 0.72), both +0.23 (sd 0.31) -
    but on a FRESH BLOCK, seeds 7-12 x 10 s, EVERY SIGN FLIPS: KC* +0.18, MBON* +0.22, both -0.15. The null
    drifts at this read length too - 0.13 Hz as a BLOCK MEAN, 0.8 Hz in its worst single seed - because the
    dark set was chosen on 3 seeds x 1 s and 8 of it fire outside that window. So what is published at 10 s is
    a BOUND over the pooled 12 seeds - |effect| <= 0.4 Hz, measured 0.23, with the null inside it - and never
    a signed number. The 3.0 Hz the registered clause
    tripped on is far above that bound. The clause's SUBSTANCE survives as the bound; its BAR did not survive
    its own instrument, and the verdict stays FAIL as registered.
    AND THE LESION WAS UNDERPOWERED TWICE OVER, which makes this null weaker and not stronger. Under musty 150
    the mushroom body is nearly silent to begin with - only 172 of the 5,177 Kenyon cells fire at all, population
    mean 0.56 Hz, MBONs 0.89 Hz - so there was very little there to take away. And silencing a family removes
    its INHIBITION onto DNp32 along with its excitation, exactly the caveat this file makes for the LH arm: a
    null can hide two cancelling effects as easily as a small one. What the null is NOT is a broken instrument -
    the positive controls run here gut the cell as they should: silencing the 209 musty ORNs gives L0/0/0 R0/0/0,
    the 17 uniglomerular musty ALPNs L0/0/0 R0/0/0, M_adPNm3 alone L28/24/26, LHAV2p1 alone R13/13/13.
    The anatomy is consistent with all that and is ANATOMY, not the functional test: KC* -> DNp32 is +3 synapses
    over 3 edges and MBON* -> DNp32 +6 over 13, against 6,602 excitatory and -3,064 inhibitory over the 2,653
    edges in - 0.1% of the absolute synaptic weight, from families of 5,177 and 96 cells. A synapse count that
    small CAN still matter functionally. CLAUSE (c) DOES NOT SETTLE THAT EITHER, and an earlier version of
    this file said it did, with the logic backwards. Learning in this model lives at the 62,261 KC->MBON
    synapses and NONE of them land on DNp32 (both measured below), so training can only reach this cell
    through the MBONs - and it can only DEPRESS those synapses, to a floor of 10% of w0. Removing MBON drive
    outright, which is the (b) lesion, is therefore the CEILING of the whole pathway, and (c) is a strictly
    SMALLER perturbation of it. (c) passing adds no evidence that (b)'s 13 MBON edges do not matter; (b)'s own
    bound is what says how little they can do.
(c) PASS. 20 x 50 ms of musty 150 Hz with punish=1.0 takes musty's odor_value from 0.00 to -0.93/-0.94/-0.93
    (bar: below -0.5) while DNp32 goes 72/74/75 -> 72/74/76 on the left and 36/35/35 -> 35/34/35 on the right:
    1 Hz in the worst of six readings, against a 5 Hz bar. Her memory moved; this line did not. THE CONTROL THE
    CLAUSE NEEDED, not registered and run here: the SAME 20 pairings with reward=1.0 instead of punish give
    DNp32 left 75/73/75 while musty's odor_value goes to +1.00/+1.00/+1.00 - the same small drift with the
    OPPOSITE memory, so what little drift there is is warm-up and not learning.

NOT REGISTERED, AND IT KILLS ANY DIRECTIONAL READING. Musty 150 Hz on the LEFT antenna alone gives L54/54/54
R29/28/29; on the RIGHT antenna alone L62/61/62 R26/26/27. The left cell leads by 25 Hz for a smell on the left
and by 35 Hz for a smell on the right: THE BIAS LEANS THE SAME WAY EITHER WAY, and is 39% LARGER for a smell on
the FAR antenna. THE RATES THEMSELVES ARE NOT THE SAME - the busier cell reads 54 Hz one way and 62 the other, a
change a player can make by moving the source - so the claim is only that the LEAN never reverses, and therefore
that this line cannot say which side a smell came from. No readout may suggest it can.

NOT REGISTERED: "MUSTY" IS REALLY TWO GLOMERULI. Each musty receptor alone at 150 Hz: ORN_VM7d L52/51/50 R0/0/0,
ORN_VM7v L33/34/33 R36/36/35, ORN_DL1 L5/5/5 R0/0/0, ORN_DL5 and ORN_DC1 nothing at all on either side. Drop VM7d
and VM7v and musty 150 gives L5/5/2 R0/0/0, so the musty-vs-fruity contrast in (a) is a 2-GLOMERULUS CONTRAST and
the "209 ORNs" denominator is generous to it. AND THE LEFT/RIGHT ASYMMETRY HANGS ON A HANDFUL OF SYNAPSES IN ONE
RECONSTRUCTION: VM7d_adPN makes +26 over 4 edges onto the left cell and +6 over 2 onto the right, while the RIGHT
cell takes more excitation overall (+3,750 against +2,852) and still fires less. "One brain" therefore means ONE
RECONSTRUCTION as well as one Poisson draw, and the first of those is the caveat that matters here.

NOT REGISTERED: WHAT CARRIES IT, RANKED TWO WAYS, WHICH DISAGREE. By signed SYNAPSES the left cell's biggest
input is SLPpm3_P02 (+178) with LHAV2p1 second (+139); by measured DRIVE under musty 150 the order is
M_adPNm3 +6,655, LHAV2p1 +5,514, VM7d_adPN +4,280, ORN_VM7d +4,123, against lLN2F_b -4,199. The right cell is
LHAV2p1 by both measures (+280 synapses, +9,893 drive). Over both cells by family: LH +17,016, mushroom body -3,
everything else +17,766 - so the lateral horn is 48.9% OF THE DRIVE, NEARLY HALF of it against every other
family combined. (This file used to call that "a minority", which is not what 48.9% conveys.) The biggest single
pushes on the left cell are still a multiglomerular projection neuron and the musty ORNs themselves, not an LH
cell, which is the thing the family split was there to say.

NOT REGISTERED, and it is why "LH-driven" is a one-sided claim here: silencing all 1,227 LH cells gives L65/65/66
R0/4/2 - the RIGHT cell loses 94% of its rate, the LEFT 11%. BOTH NUMBERS ARE NET: that lesion takes away LH
INHIBITION onto DNp32 along with LH excitation, so the left cell's 11% is not a measure of how hard the LH pushes
it. The ranked drive above, not the lesion, is what says the left cell is carried mostly by PNs and ORNs.

NOT REGISTERED, AND NOT A REPLICATION OF DOLAN'S ~30%, which is a NEUROPIL-level figure. Counted where this model
can count it - single DESCENDING NEURONS, >= 20 synapses as the bar - of 1,299 cells whose FlyWire super_class is
"descending", 90 take >= 20 synapses from LH* and 39 from MBON*, and 8 take both: 9% of the LH-reached DNs, 7% of
the 121 reached by either. DNp32 is NOT one of the 8. Different question, different denominator; the 9% must
never be printed as Dolan's 30%.
THE SET WAS WRONG IN THE FIRST MEASUREMENT AND THE PUBLISHED FIGURES WERE WRONG WITH IT. This file selected DNs
by a 'DN' NAME PREFIX, which gives 1,312 and errs both ways: it adds 25 cells of 8 types - including DN1a, DN1pA,
DN1pB and DN1-l, THE CIRCADIAN CLOCK CELLS THIS REPO MODELS SLEEP WITH - and drops 12 of 5, including MDN, the
moonwalk descending neuron this repo has a mission about. On the prefix set the figures read 1,312 / 95 / 37 / 8
= 8% and 6% of 124; on the real set they are 1,299 / 90 / 39 / 8 = 9% and 7% of 121, WHICH IS THE PILOT'S
ORIGINAL 90 / 39 / 9% - the pilot was right and the first measurement here was not. BOTH SETS ARE RE-MEASURED IN
THE SAME RUN below, because only the 1,312 used to be, and this file claims every figure in it comes from one.

THE GAME SIDE, measured before anything shipped, ON THE BUSIER CELL - the quantity the shipped gate reads
(b.type_rate is a max over the pair). AS SHIPPED, five of the eight scenes have no musty source at all ('roam'
has no odour; 'obstacles', 'threat', 'maze' and 'frustrate' have only fruity), so no line about this cell shows
in them unless the player makes one: the poison brush (lab.TOOLS) paints bitter and lab.ODOR_OF makes bitter
smell musty, so a musty source - and this line - can be put into any scene by hand. The other three ('pain',
'feast', 'learn') reach 87.8 Hz of musty at their loudest cell, and over
3 seeds x 1,200 chunks of the shipped loop each, the busier cell reaches >= 40 Hz in 148 of the 1,573 chunks
with any musty on her antennae AND IN 0 OF THE 9,227 WITH NONE. That zero is the denominator that lets a line
about musty be true.
THE FLOOR IS SPECIFIC WITHIN THE GAME'S SENSOR SET AND NOT ABOUT THE CELL. An earlier version of this file said
"at a 40 Hz floor it cannot fire on anything else", which its own tuning table contradicts: CO2 at 150 Hz gives
the left cell 40/41/40 Hz, exactly on the floor. What is true is scoped to lab.SENSOR_TYPES, which never drives
CO2, geosmin or cVA: every non-musty type in that set driven AT ONCE at 150 Hz reaches L23/25/22 (max 25), and
fruity + vinegar at 150 reaches L24/28/23. If the game ever wired CO2 in, this line would fire on it.
(Counted on the LEFT cell alone, as an earlier version of this file did, and re-measured here: the 40 Hz counts
are the same 148 and 0 - the right cell never crosses 40 without musty - but the 20 Hz count in 'pain' is 58
against the busier cell's 59, so the left cell was not the quantity that fires and is no longer what is
counted.) The dose ladder behind it (1 s from rest): musty 30 Hz gives L39/33/23, 45 L47/46/46, 60 L54/50/54,
90 L59/63/60, 150 L72/74/75.
IS THE SHIPPED Hz A PURE MUSTY READOUT? NOT MEASURABLY SO EITHER WAY, and this file used to claim an excess from
a bad measurement. The loop's 80 Hz peak is NOT evidence of extra drive: a 50 ms chunk reports counts x 20, so
80 Hz is 4 spikes, and it is THE MOST SEEN in these 10,800 chunks, reached in 3 of the 1,573 with musty on her.
IT IS NOT A CEILING OF THE READOUT, and "the QUANTISATION CEILING" is withdrawn with "the expected sampling
peak" that this file withdrew before it - two unjustified words in one sentence's history is enough. fastbrain's
refractory period is 2.2 ms, so a 50 ms chunk has room for about 22 spikes, which would print 440 Hz. Matched on
dose instead, the 36 chunks with musty 55-66 Hz at her antennae average 51.1 Hz on the busier cell against the
ladder's 52.7 Hz at musty 60 from rest: -1.6 Hz. THAT IS A WEAK TEST AND IT IS NOT "NO EXCESS": n = 36, sd 13.0
Hz, 95% CI -5.8..+2.7 Hz, so the smallest excess it could have found is about 6.1 Hz. It rules out a LARGE
excess and nothing smaller. What survives is anatomy, not a measurement: 2,653 edges reach this cell and most
are not olfactory, so the Hz on screen is the busier cell under everything reaching it that instant. The shipped
line says exactly that and claims no more.
AND THE SHIPPED NUMBER IS QUANTISED TO 20 Hz. lab.py reads DNp32 off one 50 ms step, so every value innate_line
can print is A MULTIPLE OF 20: THE 40 Hz GATE IS "2 SPIKES IN 50 ms" and the 80 Hz it shows at its loudest is 4.
At the shipped dose all 10,800 loop chunks measured here land in 0..80 - the multiple of 20 is the readout, the
0..80 is the dose. The line now prints the spike count beside the Hz, because a player reading "80 Hz" should
know what it rests on.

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
print('\nWhat DNp32 does to the BODY is unknown here - the ventral nerve cord is not in v783 - so this is an '
      'innate odour line,\nnever a behaviour. (The registration said "no traced output": that was FALSE, see '
      'the output census below.)')

import numpy as np

from brain import annotation
from fastbrain import DT, FastBrain, REFRACTORY, W_SYN, _seed
from lab import SENSOR_TYPES, ODOR_ORNS, FRUITY, MUSTY, VINEGAR, CVA, CHUNK_MS, SMELL_HZ, DNP32_HZ

SEEDS = (1, 2, 3)                      # POISSON REPLICATES OF ONE BRAIN (see the docstring), not three flies
MS = 1000                              # 1 s per read from rest, as the pilot
TRAIN_CHUNKS = 20                      # 20 x CHUNK_MS with punish=1.0: the game's own chunk and teaching rule
HI, MID = 150.0, 90.0                  # MID is lab.SMELL_HZ, the rate at a source in the game
CO2, GEOSMIN = ['ORN_V'], ['ORN_DA2']  # neither is learnable in this model (lab.py:41), both are driven here
ODOURS = [('musty', MUSTY), ('CO2', CO2), ('vinegar', VINEGAR), ('fruity', FRUITY), ('cVA', CVA),
          ('geosmin', GEOSMIN)]

b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')             # the game's brain (brainproc.py builds the same)
plast = b.enable_learning(ODOR_ORNS, rate=0.15)                    # the game's learning rate (sim.py, server.py)
# ONE live set for every arm: the lab's own (LabScreen.run_brain drives SENSOR_TYPES and nothing else) plus the
# three odours it never drives. live_start zeroes the refractory period of every type in the list, but a type
# that is never driven cannot notice: the musty panel reads the same to the decimal with them in or out.
b.live_start(SENSOR_TYPES + CO2 + GEOSMIN + CVA)
pre_of = np.repeat(np.arange(b.n), np.diff(b.ptr))
lab_of = np.array([str(x) for x in b.label])
D32 = {str(b.side[i]): int(i) for i in b.groups['DNp32']}          # 2 cells, one a side: read each by name
assert len(D32) == 2 == len(b.groups['DNp32']), 'the prose below says "one cell a side" - check it is true'
types = lambda p: [t for t in b.groups if str(t).startswith(p)]    # every type label in a family
cells = lambda p: int(sum(len(b.groups[t]) for t in types(p)))
per = lambda v: '/'.join(f'{x:.0f}' for x in v)


def run(rates, silent=(), ms=MS, seeds=SEEDS, silent_idx=None):
    """Every neuron's mean rate (Hz) per seed, `ms` from rest, driven by {type: Hz}.
    silent: type labels that cannot fire and whose synapses carry nothing.

    This is live_step, the TEACHING path, with reward=punish=0. That is a no-op on the weights only while
    b.w == b.w0 (fastbrain.learn: recovery and extinction both multiply by zero there), so every read before (c)
    is followed by an assert that the weights have not moved."""
    if silent:
        b.silence(list(silent))
    if silent_idx is not None:
        b.silence_idx(silent_idx)
    out = []
    for s in seeds:
        _seed(s)
        b.rest()
        out.append(b.live_step(dict(rates), ms))
    if silent:
        b.silence(list(silent), on=False)
    if silent_idx is not None:
        b.silence_idx(silent_idx, on=False)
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
# ITS OUTPUT, because an earlier version of this file said DNp32 "has no traced output in this dataset" and
# that was FALSE. What is true is narrower: the ventral nerve cord is not in v783, so its effect on the BODY
# is untraceable here. Inside the brain it is wired to plenty.
outs = np.concatenate([np.arange(b.ptr[i], b.ptr[i + 1]) for i in b.groups['DNp32']])
w_out = b.w0[outs] / W_SYN
tgt_lab = lab_of[b.post[outs]]
fam_out = {f: len({t for t in tgt_lab if t.startswith(f)}) for f in ('DN', 'AN_')}
print(f'    OUT: {len(outs):,} edges onto {len(set(b.post[outs].tolist())):,} distinct cells of '
      f'{len(set(tgt_lab.tolist())):,} types, {round(w_out[w_out > 0].sum()):+,} excitatory and '
      f'{round(w_out[w_out < 0].sum()):+,} inhibitory\n         synapse-equivalents, including '
      f'{fam_out["DN"]} DN* and {fam_out["AN_"]} AN_* target types. IT IS NOT AN UNTRACED CELL INSIDE THE '
      f'BRAIN;\n         what is missing is the ventral nerve cord, so what it does to the BODY is unknown.')

# the asymmetry is carried by a handful of synapses in ONE reconstruction
asym = {s: (round(sum(v for k, v in onto32(D32[s]) if k == 'VM7d_adPN')),
            round(sum(1 for e in np.flatnonzero(b.post == D32[s]) if lab_of[pre_of[e]] == 'VM7d_adPN'))) for s in D32}
side_w = {s: (round(sum(v for v in [float(b.w0[e] / W_SYN) for e in np.flatnonzero(b.post == D32[s])] if v > 0)),
              round(sum(v for v in [float(b.w0[e] / W_SYN) for e in np.flatnonzero(b.post == D32[s])] if v < 0)))
          for s in D32}
print(f'    THE LEFT/RIGHT ASYMMETRY HANGS ON A HANDFUL OF SYNAPSES IN ONE RECONSTRUCTION: VM7d_adPN makes '
      f'{asym["left"][0]:+} over {asym["left"][1]} edges onto the LEFT cell\n         and {asym["right"][0]:+} '
      f'over {asym["right"][1]} onto the right, while the right cell takes MORE excitation overall '
      f'({side_w["right"][0]:+,} against {side_w["left"][0]:+,})\n         and still fires less. One brain here '
      f'means ONE RECONSTRUCTION as well as one Poisson draw.')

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

# ---- NOT REGISTERED: "musty" is TWO glomeruli, and what the GAME's own sensor set can do to this cell
print(f'\n    NOT REGISTERED: which receptors "musty" really is, each alone at {HI:.0f} Hz, and what the rest '
      f'of the game\'s\n    sensor set can do to this cell - because "at a 40 Hz floor it cannot fire on '
      f'anything else" is only true\n    inside lab.SENSOR_TYPES, which never drives CO2, geosmin or cVA.')
glom = {t: run(smell([t], HI)) for t in MUSTY}
for t, a in glom.items():
    print(f'    {t:10s} alone  DNp32 {both(a)}')
no_vm7 = run(smell([t for t in MUSTY if 'VM7' not in t], HI))
print(f'    musty WITHOUT VM7d+VM7v   DNp32 {both(no_vm7)} - the musty-vs-fruity contrast is a 2-glomerulus '
      f'contrast')
rest = [t for t in SENSOR_TYPES if t not in MUSTY]
not_musty = run({t: HI for t in rest})
fr_vin = run(smell(FRUITY + VINEGAR, HI))
print(f'    every non-musty type in lab.SENSOR_TYPES ({len(rest)} types) at {HI:.0f} Hz AT ONCE   DNp32 '
      f'{both(not_musty)}\n    fruity + vinegar at {HI:.0f} Hz                                      DNp32 '
      f'{both(fr_vin)}\n    but CO2 (ORN_V), which lab.SENSOR_TYPES does NOT contain, reaches '
      f'{d32(tune["CO2", HI])[0].max():.0f} Hz on the left at {HI:.0f} Hz - ON the '
      f'{DNP32_HZ:.0f} Hz\n    floor. The floor is specific to MUSTY ONLY WITHIN THE SENSOR SET THE GAME '
      f'DRIVES; if CO2 were ever wired in, it would reach it.')

# ---- (b) the mushroom body, and (NOT REGISTERED) the lateral horn, lesioned whole under musty 150 Hz
print(f'\n(b) musty {HI:.0f} Hz with a whole family silenced. The LH arm is NOT REGISTERED and is a NET figure: '
      f'silencing\n    every LH cell takes away LH INHIBITION onto DNp32 as well as LH excitation.')
base = tune['musty', HI]
les = {}
for name, pre in (('KC* (all KCs)', 'KC'), ('MBON* (all MBONs)', 'MBON'), ('KC* + MBON*', None),
                  ('LH* (all LH cells)', 'LH')):
    ts = types('KC') + types('MBON') if pre is None else types(pre)
    les[name] = a = run(smell(MUSTY, HI), silent=ts)
    n = len(set(np.concatenate([b.groups[t] for t in ts])))
    worst = lambda k: (d32(a)[k] - d32(base)[k])[np.argmax(abs(d32(a)[k] - d32(base)[k]))]   # SIGNED
    print(f'    {name:20s} ({n:5,} cells)  DNp32 {both(a):22s} moved '
          f'L{worst(0):+5.1f} R{worst(1):+5.1f} Hz (worst seed, signed)')
lost = lambda a, s: 100 * (1 - d32(a)[s].mean() / max(1e-9, d32(base)[s].mean()))
print(f'    the LH lesion costs the RIGHT cell {lost(les["LH* (all LH cells)"], 1):.0f}% of its rate and the LEFT '
      f'cell {lost(les["LH* (all LH cells)"], 0):.0f}% - net, not a measure of LH excitation. SO IS THE KC/MBON '
      f'ONE:\n    silencing a family removes its INHIBITION onto DNp32 too, and a null can hide two cancelling '
      f'effects as easily as a small one.')
kc_ix = np.concatenate([b.groups[t] for t in types('KC')])
mb_ix = np.concatenate([b.groups[t] for t in types('MBON')])
print(f'    AND THE MB LESION WAS UNDERPOWERED: under musty {HI:.0f} Hz only '
      f'{int((base.mean(0)[kc_ix] > 0).sum()):,} of the {len(kc_ix):,} Kenyon cells fire at all (population '
      f'mean\n    {base.mean(0)[kc_ix].mean():.2f} Hz, MBONs {base.mean(0)[mb_ix].mean():.2f} Hz), so there was '
      f'little there to take away - which makes (b)\'s null weaker, not stronger.')

# ---- NOT REGISTERED: positive controls. A null needs proof the lesion machinery works at all.
print(f'\n    NOT REGISTERED: POSITIVE CONTROLS for that null - lesions that SHOULD gut this cell, same musty '
      f'{HI:.0f} Hz.')
alpn = [t for t in b.groups if str(t).endswith('_adPN') and any(g in str(t) for g in ('VM7d', 'VM7v', 'DL5',
                                                                                      'DC1', 'DL1'))]
for name, ts in (('the 209 musty ORNs', MUSTY), (f'the {sum(len(b.groups[t]) for t in alpn)} musty uni-ALPNs',
                                                 alpn), ('M_adPNm3', ['M_adPNm3']), ('LHAV2p1', ['LHAV2p1'])):
    print(f'    {name:24s} silenced   DNp32 {both(run(smell(MUSTY, HI), silent=ts))}')

# ---- NOT REGISTERED: does this line carry the side the smell came from? (A game would wrongly read it as if so.)
print(f'\n    NOT REGISTERED: musty {HI:.0f} Hz on ONE antenna. If DNp32 carried direction the bias would follow '
      f'the antenna.')
sides = {s: run(smell(MUSTY, HI, '@' + s)) for s in ('left', 'right')}
for s, a in sides.items():
    print(f'    musty on the {s:5s} antenna only   DNp32 {both(a)}')
bias = {s: d32(a)[0].mean() - d32(a)[1].mean() for s, a in sides.items()}
print(f'    the left cell leads by {bias["left"]:+.0f} Hz with the smell on the LEFT and {bias["right"]:+.0f} Hz '
      f'with it on the RIGHT - the bias LEANS THE SAME WAY either way (and is '
      f'{100 * bias["right"] / bias["left"] - 100:.0f}% larger\n    for a smell on the FAR antenna), so this line '
      f'cannot say which side a smell came from. The rates themselves are NOT the same:\n    the busier cell '
      f'reads {d32(sides["left"])[0].mean():.0f} Hz one way and {d32(sides["right"])[0].mean():.0f} Hz the other, '
      f'which a player can change by moving the source.')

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
lh_share = 100 * fam_both['LH'] / sum(fam_both.values())
print('    BOTH cells by family: ' + ', '.join(f'{k} {v:+,.0f}' for k, v in fam_both.items())
      + f' - the LH is {lh_share:.1f}% of the drive, which is\n    NEARLY HALF of it against every other family '
        f'combined (this file used to call that "a minority", which it is not),\n    and the two rankings above '
        f'disagree about who leads')

# ---- NOT REGISTERED: the noise floor, because (b)'s bar is 3 Hz and DNp32 is one cell a side read over 1 s
EXTRA = (4, 5, 6)
more = run(smell(MUSTY, HI), seeds=EXTRA)
floor_l = np.concatenate([d32(base)[0], d32(more)[0]])
floor_r = np.concatenate([d32(base)[1], d32(more)[1]])
print(f'\n    NOT REGISTERED: how big is a 3 Hz reading? DNp32 is ONE CELL A SIDE read over {MS} ms, so 1 Hz is '
      f'1 spike.\n    The same unlesioned condition over 6 noise draws (seeds {SEEDS + EXTRA}) gives '
      f'L{per(floor_l)} R{per(floor_r)}: {np.ptp(floor_l):.0f} Hz of spread on the left, {np.ptp(floor_r):.0f} '
      f'on the right, with nothing silenced.\n    THAT IS NOT THE YARDSTICK FOR THE LESION, and this file used '
      f'to misuse it as one: run() reseeds per seed and the\n    kernel draws once per driven target per step, '
      f'so a lesioned and an unlesioned run AT THE SAME SEED get the\n    SAME input spike train - the lesion '
      f'comparison is PAIRED and its 3 Hz is deterministic, not a redraw. What\n    the spread does say is that '
      f'3 seeds cannot resolve 3 Hz. The paired arm below is the one that settles it.')

# ---- NOT REGISTERED: the arm that settles (b) - the same paired comparison with enough samples and a longer read
# THE SHAM HAD TO BE REBUILT, because the old one was not a sham. It silenced EVERY cell FlyWire calls "optic"
# and this file called them cells "with no path to DNp32 under a smell". That was FALSE TWICE OVER, measured
# right below: exactly one optic cell fires under musty in the window the set is picked in, and an optic cell
# synapses DIRECTLY onto DNp32. So the null is now the optic cells that do NOT fire in that window, and the one
# that does is run SEPARATELY, as the small real lesion it is. How many of the dark set fire in the blocks the
# sham is actually published on is a different number, and it is measured below.
optic = np.flatnonzero(annotation(b.ids, 'super_class') == 'optic')
lit = optic[base.mean(0)[optic] > 0]                        # optic cells that DO fire under musty 150 Hz
dark = optic[base.mean(0)[optic] == 0]                      # the ones that do not: the genuine null
oset = set(optic.tolist())
on32 = sorted({str(lab_of[pre_of[e]]) for e in into if int(pre_of[e]) in oset})
on32_w = round(sum(float(b.w0[e] / W_SYN) for e in into if int(pre_of[e]) in oset))
print(f'\n    THE SHAM, REBUILT - THE OLD ONE WAS NOT A SHAM. IN THE SELECTION WINDOW - the {len(SEEDS)} seeds x '
      f'{MS} ms of the baseline\n    read above, and nowhere else - exactly {len(lit)} of the {len(optic):,} '
      f'cells FlyWire calls "optic" fires under musty {HI:.0f} Hz\n    (up to {base.mean(0)[lit].max():.0f} Hz: '
      f'{", ".join(sorted({str(lab_of[i]) for i in lit}))}), and {len(on32)} optic type synapses DIRECTLY onto '
      f'DNp32\n    ({", ".join(on32)}, {on32_w:+} synapse-equivalent). "Optic cells with no path to DNp32 under '
      f'a smell" was therefore\n    FALSE, and it is withdrawn. The sham below is the {len(dark):,} that DO NOT '
      f'FIRE IN THAT WINDOW, and the one that does is\n    run separately. THE WINDOW IS THE SCOPE OF THAT "1": '
      f'how many of the dark set fire in the blocks the sham is\n    published on is counted below, and it is '
      f'not 0.')
print(f'\n    NOT REGISTERED, AND IT IS THE ARM THAT SETTLES (b): the same lesions, PAIRED BY SEED (identical '
      f'input spike\n    trains), at 20 seeds x 1 s and at TWO SEPARATE BLOCKS of 6 seeds x 10 s. The registered '
      f'clause is judged on\n    its own 3 seeds x 1 s and stays FAILED; this says what the effect actually is.')
settle, whole, chg, darkfire = {}, {}, {}, {}
SETTLE = (('20 seeds x  1 s', tuple(range(1, 21)), MS), (' 6 seeds x 10 s', (1, 2, 3, 4, 5, 6), 10 * MS),
          ('FRESH 6 x  10 s', (7, 8, 9, 10, 11, 12), 10 * MS))
TEN = tuple(label for label, _, ms in SETTLE if ms > MS)    # the two 10 s blocks, pooled into a BOUND below
for label, seeds, ms in SETTLE:
    ref = run(smell(MUSTY, HI), ms=ms, seeds=seeds)
    settle[label, 'unlesioned'] = u = d32(ref)[0]
    darkfire[label] = int((ref[:, dark] > 0).any(0).sum())   # dark-set members that fire somewhere in THIS block
    print(f'    {label}: UNLESIONED, nothing silenced, left cell {u.min():.1f}-{u.max():.1f} Hz, '
          f'spread {np.ptp(u):.1f} Hz   ({darkfire[label]} of the {len(dark):,} "dark" optic cells fire in this '
          f'block)')
    for name, ts, ix in (('KC*  ', types('KC'), None), ('MBON*', types('MBON'), None),
                         ('both ', types('KC') + types('MBON'), None), ('sham ', (), dark), ('lit  ', (), lit)):
        a = run(smell(MUSTY, HI), silent=ts, ms=ms, seeds=seeds, silent_idx=ix)
        settle[label, name] = d = d32(a)[0] - u
        dif = np.abs(a - ref)                               # the SILENCED cells included: for 'lit' that is the
        whole[label, name] = float(dif.max())               # lesion itself
        chg[label, name] = (int((dif > 0).any(0).sum()), int((dif > 0).any(1).sum()))   # cells, seeds touched
        n = len(ix) if ix is not None else len(set(np.concatenate([b.groups[t] for t in ts])))
        print(f'        {name} paired, left cell: mean {d.mean():+.2f} Hz, sd {d.std(ddof=1):.2f}, worst '
              f'{max(abs(d)):.1f} Hz, >= 3 Hz in {int((abs(d) >= 3).sum())}/{len(d)} seeds   ({n:6,} silenced, '
              f'biggest change in ANY of the {b.n:,} cells {whole[label, name]:5.2f} Hz, in '
              f'{chg[label, name][0]:,} of them over {chg[label, name][1]}/{len(d)} seeds)')
bound10 = max(abs(settle[l, n].mean()) for l in TEN for n in ('KC*  ', 'MBON*', 'both '))
sham10 = max(abs(settle[l, 'sham '].mean()) for l in TEN)   # the null's OWN 10 s drift, for comparison
sham10w = max(max(abs(settle[l, 'sham '])) for l in TEN)    # ...which is a block MEAN; this is its worst seed
BOUND10 = 0.4                                               # what the 10 s arm is PUBLISHED as: |effect| <= this
sham1, lit1, kc1 = (settle['20 seeds x  1 s', n] for n in ('sham ', 'lit  ', 'KC*  '))
dark20, sham1n = darkfire['20 seeds x  1 s'], chg['20 seeds x  1 s', 'sham ']   # dark cells that fire; what moved
kc_spk = float(base.mean(0)[kc_ix].sum())                   # spikes/s the KC lesion takes away, whole family
lit_hz = float(base.mean(0)[lit].max())                     # spikes/s the lit lesion takes away: one cell
lit_on32 = int(np.isin(b.post[np.arange(b.ptr[lit[0]], b.ptr[lit[0] + 1])], b.groups['DNp32']).sum())
per_spike = (lit1.mean() / lit_hz) / (kc1.mean() / kc_spk)  # the irrelevant cell's effect PER SPIKE REMOVED
print(f'    THE REBUILT SHAM IS A TRUE NULL AT 1 s: over the 20 paired seeds those {len(dark):,} optic cells '
      f'move DNp32 by\n    exactly {max(abs(sham1)):.2f} Hz in EVERY ONE of them, and the biggest change '
      f'anywhere in the brain is {whole["20 seeds x  1 s", "sham "]:.2f} Hz -\n    one spike, in each of '
      f'{sham1n[0]} cells of {b.n:,}, in {sham1n[1]} of the '
      f'20 seeds. So the mushroom body\'s {kc1.mean():+.2f} and '
      f'{settle["20 seeds x  1 s", "MBON*"].mean():+.2f} Hz\n    at 1 s are REAL DETERMINISTIC EFFECTS. '
      f'DETERMINISTIC IS ALL THIS SHAM CAN SHOW, and it is half of what this file used to\n    claim from it: '
      f'silencing cells that emit no spikes gives 0.00 BY CONSTRUCTION, so a dark-set null cannot reveal an\n'
      f'    instrument floor, and none is claimed from it here.')
print(f'    THE ACTIVITY-MATCHED CONTROL IS THE lit ARM, AND IT IS THE UNCOMFORTABLE ONE. ONE optic cell with '
      f'{lit_on32} synapses onto\n    DNp32, firing at {lit_hz:.0f} Hz, moves DNp32 {lit1.mean():+.2f} Hz - '
      f'{100 * lit1.mean() / kc1.mean():.0f}% of KC*\'s {kc1.mean():+.2f} Hz - while removing {lit_hz:.0f} '
      f'spikes/s against\n    the Kenyon family\'s {kc_spk:,.0f} spikes/s. PER SPIKE REMOVED THE IRRELEVANT '
      f'CELL IS ABOUT {per_spike:.0f}x MORE EFFECTIVE than the whole\n    mushroom body. That one cell is also '
      f'the WHOLE of the old 77,530-cell sham effect ({lit1.mean():+.2f} Hz over 20 x 1 s,\n    '
      f'{settle[" 6 seeds x 10 s", "lit  "].mean():+.2f} over 6 x 10 s, the old figures to the decimal), and '
      f'it is reported here as the SMALL REAL LESION it is.')
print(f'    AT 10 s NOTHING SEPARATES, WHICH IS WHY THE 10 s FIGURES ARE A BOUND. The dark set was chosen on '
      f'{len(SEEDS)} seeds x 1 s and\n    IS NOT SILENT OUTSIDE THAT WINDOW: '
      f'{darkfire["20 seeds x  1 s"]} of it fire on the 20 fresh 1 s seeds and '
      f'{darkfire[" 6 seeds x 10 s"]} over 10 s.\n    So it moves DNp32 by up to {sham10:.2f} Hz as a BLOCK '
      f'MEAN ({sham10w:.1f} Hz in its worst single seed) across the 12 ten-second\n    seeds. '
      f'The mushroom body over those same seeds is within {bound10:.2f} Hz '
      f'and its SIGN DOES NOT HOLD (KC* '
      f'{settle[" 6 seeds x 10 s", "KC*  "].mean():+.2f} on seeds 1-6,\n    '
      f'{settle["FRESH 6 x  10 s", "KC*  "].mean():+.2f} on seeds 7-12). So what is published at 10 s is '
      f'|effect| <= {BOUND10} Hz with the null inside it, never a\n    signed estimate.')

assert np.array_equal(b.w, b.w0), 'every read above went through live_step: it must not have taught anything'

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
      f'R{per(d32(after)[1])}   worst seed moved '
      f'{max(abs(np.concatenate(d32(after)) - np.concatenate(d32(base)))):.0f} Hz')
print(f'    musty odor_value 0.00 -> ' + '/'.join(f'{v:.2f}' for v in value)
      + ' over the same training, read by the same brain')
# WHERE THE PLASTICITY IS. (c) is a WEAKER perturbation than (b), not a functional proof that (b)'s anatomy does
# not matter - an earlier version of this file had that logic backwards.
kc_mbon, on_32 = plast['kc_mbon_synapses'], int(np.isin(b.post[b.ls], b.groups['DNp32']).sum())
mbon10 = max(abs(settle[l, 'MBON*'].mean()) for l in TEN)
print(f'    WHERE THAT PLASTICITY IS, AND WHY (c) IS THE WEAKER TEST OF THE TWO. Learning in this model is '
      f'confined to the\n    {kc_mbon:,} KC->MBON synapses (fastbrain.enable_learning), and {on_32} of them '
      f'land on DNp32. Training can therefore reach this\n    cell ONLY through the MBONs, and it can only '
      f'DEPRESS those synapses (to a floor of 10% of w0) - so whatever it does to\n    MBON drive onto DNp32 is '
      f'strictly less than removing that drive entirely, which is the MBON lesion of (b): '
      f'{settle["20 seeds x  1 s", "MBON*"].mean():+.2f} Hz\n    at 1 s, within {mbon10:.2f} Hz at 10 s. (c) '
      f'PASSING IS THEREFORE NOT EVIDENCE THAT (b)\'S 13 MBON EDGES DO NOT MATTER: it is a\n    smaller '
      f'perturbation of the same pathway, and (b) had already bounded it.')

# ---- NOT REGISTERED: the control (c) needs - is the drift learning, or is it warm-up?
rew = []
for s in SEEDS:
    b.forget()
    _seed(s)
    b.rest()
    for _ in range(TRAIN_CHUNKS):
        b.live_step(smell(MUSTY, HI), CHUNK_MS, reward=1.0)
    v = b.odor_values()['musty']
    _seed(s)
    b.rest()
    rew.append((float(b.live_step(smell(MUSTY, HI), MS)[D32['left']]), v))
b.forget()
print(f'    NOT REGISTERED, and it is the control (c) needs: the SAME {TRAIN_CHUNKS} pairings with reward=1.0 '
      f'instead of punish.\n    DNp32 left {per([r[0] for r in rew])} (punished: {per(d32(after)[0])}, '
      f'unpaired baseline {per(d32(base)[0])}) while musty\'s odor_value goes to '
      + '/'.join(f'{r[1]:+.2f}' for r in rew) + ' instead of\n    '
      + '/'.join(f'{v:.2f}' for v in value) + ' - the same small drift with the OPPOSITE memory, so the drift '
      f'is warm-up and not learning.')

# ---- NOT REGISTERED: Dolan's convergence, at the level this model can count it
print(f'\n    NOT REGISTERED, AND NOT A REPLICATION OF DOLAN\'S ~30%: that is a NEUROPIL-level figure (LH '
      f'projection\n    neurons whose arbours meet MBON arbours in the same neuropil). This is a DN-level count, '
      f'a different question.')
# BY FLYWIRE'S OWN super_class, NOT by a 'DN' string prefix: the prefix counts this repo's circadian clock
# cells (DN1a, DN1pA, DN1pB, DN1-l - the morning wake vote in lab.py) as descending neurons and misses MDN,
# the moonwalk descending neuron this repo has a mission about.
sc = annotation(b.ids, 'super_class')
dn = [i for i in range(b.n) if sc[i] == 'descending']
pref = [i for i in range(b.n) if lab_of[i].startswith('DN')]
print(f'    the set: {len(dn):,} cells with super_class "descending". A \'DN\' NAME PREFIX GIVES {len(pref):,} '
      f'AND IS WRONG BOTH WAYS -\n    it adds {len(set(pref) - set(dn))} cells of '
      f'{len({lab_of[i] for i in set(pref) - set(dn)})} types ('
      + ', '.join(sorted({str(lab_of[i]) for i in set(pref) - set(dn)})[:4])
      + f', ...) and drops {len(set(dn) - set(pref))} of '
      + f'{len({lab_of[i] for i in set(dn) - set(pref)})} ('
      + ', '.join(sorted({str(lab_of[i]) for i in set(dn) - set(pref)})) + ').')
reached, tot_of = {}, {}
for fam_name, pre in (('LH', 'LH'), ('MBON', 'MBON')):
    src = np.array([lab_of[pre_of[e]].startswith(pre) for e in range(len(b.post))])
    tot = {}
    for e in np.flatnonzero(src):
        tot[int(b.post[e])] = tot.get(int(b.post[e]), 0.0) + abs(float(b.w0[e] / W_SYN))
    tot_of[fam_name] = tot
    reached[fam_name] = {i for i in dn if tot.get(i, 0) >= 20}
shared = reached['LH'] & reached['MBON']
print(f'    of {len(dn):,} DN cells, {len(reached["LH"])} get >= 20 synapses from LH* and {len(reached["MBON"])} '
      f'from MBON*; {len(shared)} get both.\n    That is {100 * len(shared) / len(reached["LH"]):.0f}% of the '
      f'LH-reached DNs and {100 * len(shared) / len(reached["LH"] | reached["MBON"]):.0f}% of the '
      f'{len(reached["LH"] | reached["MBON"])} reached by either. DNp32 is '
      f'{"IN" if any(i in shared for i in D32.values()) else "NOT in"} the shared set.')
# the WRONG (prefix) set's figures, re-measured in this same run rather than quoted from the commit that made
# the mistake - the file claims every figure in it comes from one run, so these have to come from one too.
pr = {f: {i for i in pref if t.get(i, 0) >= 20} for f, t in tot_of.items()}
pr_sh = pr['LH'] & pr['MBON']
print(f'    ON THE PREFIX SET, re-measured here: {len(pref):,} / {len(pr["LH"])} / {len(pr["MBON"])} / '
      f'{len(pr_sh)} = {100 * len(pr_sh) / len(pr["LH"]):.0f}% and '
      f'{100 * len(pr_sh) / len(pr["LH"] | pr["MBON"]):.0f}% of {len(pr["LH"] | pr["MBON"])} - those are the '
      f'figures this file\n    published before the set was fixed, and the super_class ones above are what '
      f'replaces them.')

# ---- THE GAME SIDE, measured BEFORE anything ships: can a DNp32 readout ever show? (Items 28 and 30 both shipped
# a line that could not fire; the count of OPPORTUNITIES goes next to the count of firings.)
import random
import re

import valence
from lab import World, SCENES, SPEEDS, TOUCH, ODOR_OF, innate_line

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
# THE BUSIER CELL, because that is what the shipped gate reads (lab.py: b.type_rate(rates, 'DNp32') is a max
# over the pair). Counting the left cell alone, as this file first did, measures a quantity that never fires.
busier = lambda a: a[:, :2].max(1)
hi = lambda a, k: int((busier(a) >= k).sum())
for n, a in loop.items():
    on, off = a[a[:, 2] > 0], a[a[:, 2] == 0]
    print(f'    {n:10s} musty on her antennae in {len(on):5,} of {len(a):,} chunks (loudest {a[:, 2].max():5.1f} Hz)'
          f'\n               DNp32 busier cell, musty ON : max {busier(on).max() if len(on) else 0:3.0f} Hz, '
          f'>= 20 in {hi(on, 20):4,}, >= {DNP32_HZ:.0f} in {hi(on, DNP32_HZ):4,}, >= 60 in {hi(on, 60):4,} '
          f'of {len(on):,}'
          f'\n               DNp32 busier cell, musty OFF: max {busier(off).max() if len(off) else 0:3.0f} Hz, '
          f'>= 20 in {hi(off, 20):4,}, >= {DNP32_HZ:.0f} in {hi(off, DNP32_HZ):4,}, >= 60 in '
          f'{hi(off, 60):4,} of {len(off):,}')
allrows = np.concatenate(list(loop.values()))
_on, _off = allrows[allrows[:, 2] > 0], allrows[allrows[:, 2] == 0]
print(f'    over all three scenes: {len(allrows):,} chunks, musty on her in {len(_on):,}. The BUSIER CELL is >= '
      f'{DNP32_HZ:.0f} Hz in {hi(_on, DNP32_HZ):,} of those\n    and in {hi(_off, DNP32_HZ):,} of the '
      f'{len(_off):,} with NO musty at all - the denominator that says whether a line about musty would be '
      f'telling the truth.')
# COUNTED ON THE LEFT CELL ALONE, as this file first did, for the record - the figure that said to stop doing so
left = lambda a, k: int((a[:, 0] >= k).sum())
pain_on = loop['pain'][loop['pain'][:, 2] > 0]
print(f'    (on the LEFT CELL ALONE, as this file first counted: the >= {DNP32_HZ:.0f} Hz counts are the same '
      f'{left(_on, DNP32_HZ)} and {left(_off, DNP32_HZ)} - the right cell\n    never crosses {DNP32_HZ:.0f} '
      f'without musty - but in \'pain\' the >= 20 Hz count is {left(pain_on, 20)} against the busier cell\'s '
      f'{hi(pain_on, 20)}, so the left cell\n    was not the quantity that fires and is not what is counted.)')
# A 50 ms chunk can only report a multiple of 20 Hz (counts x 20), so the loop's 80 Hz peak is 4 spikes in 50 ms
# and is no evidence of extra drive. IT IS NOT A CEILING OF THE READOUT: fastbrain's refractory period leaves
# room for far more spikes than 4 in a chunk (computed below). It is only the MOST SEEN at the shipped dose, and
# "the expected sampling peak" was withdrawn before it - two unjustified words in one sentence's history is enough.
# The dose-matched mean is the test: compare the loop's own chunks near a ladder rung against that rung.
CAP = int(CHUNK_MS / (REFRACTORY * DT))                             # spikes a chunk can hold: the real bound
LO, UP = 55.0, 66.0
band = _on[(_on[:, 2] >= LO) & (_on[:, 2] <= UP)]
lad = d32(dose[60.0])[0].mean()
exc = busier(band).mean() - lad                                     # the dose-matched excess, if there is one
se = busier(band).std(ddof=1) / np.sqrt(len(band))
ci, mde = (exc - 1.96 * se, exc + 1.96 * se), 2.8 * se              # 2.8 = 1.96 + 0.84: 80% power, two-sided .05
print(f'    IS IT A PURE MUSTY READOUT? Matched on dose, not on the peak: the {len(band):,} chunks with musty '
      f'{LO:.0f}-{UP:.0f} Hz at her\n    antennae give a mean busier-cell rate of {busier(band).mean():.1f} Hz '
      f'against the ladder\'s {lad:.1f} Hz at musty 60 Hz from rest ({exc:+.1f} Hz).\n    THAT IS A WEAK TEST '
      f'AND IT IS NOT "NO EXCESS": n = {len(band)}, sd {busier(band).std(ddof=1):.1f} Hz, 95% CI '
      f'{ci[0]:+.1f}..{ci[1]:+.1f} Hz, so the smallest excess it\n    could have detected is about {mde:.1f} Hz. '
      f'It rules out a LARGE excess and nothing smaller. The loop\'s '
      f'{busier(_on).max():.0f} Hz peak settles\n    nothing either way: a {CHUNK_MS} ms chunk reports counts '
      f'x 20, so that is 4 spikes, and it is the MOST SEEN in these {len(allrows):,}\n    chunks - reached in '
      f'{hi(_on, 80)} of the {len(_on):,} - not a ceiling of the readout. THE READOUT\'S OWN BOUND IS FAR '
      f'HIGHER: fastbrain\'s\n    refractory period is {REFRACTORY * DT:.1f} ms, so a chunk has room for about '
      f'{CAP} spikes, which would print {20 * CAP:,} Hz. What does hold\n    whatever this comes to: 2,653 '
      f'edges reach this cell and most of them are not olfactory, so the Hz on screen is its\n    busier cell '
      f'under EVERYTHING reaching it that instant - which is why the shipped line says so.')
print(f'    AND THE SHIPPED NUMBER IS QUANTISED THE SAME WAY: lab.py reads DNp32 off one {CHUNK_MS} ms step, so '
      f'innate_line can\n    only ever print a MULTIPLE OF 20 - the {DNP32_HZ:.0f} Hz gate IS "2 spikes in '
      f'{CHUNK_MS} ms" and the 80 Hz it shows at its loudest is 4.\n    AT THE SHIPPED DOSE every one of the '
      f'{len(allrows):,} loop chunks measured here lands in '
      f'{sorted(set(np.unique(allrows[:, :2]).astype(int).tolist()))}; the multiple of 20 is\n    the readout, '
      f'the 0..80 is the dose.')
k = int(np.argmax(busier(_on)))                     # ONE real chunk, not two maxima from different chunks
print('    THE SHIPPED LINE (lab.innate_line, gated on musty at her antennae AND the busier DNp32 cell over '
      f'lab.DNP32_HZ\n    = {DNP32_HZ:.0f} Hz) therefore shows in {hi(_on, DNP32_HZ):,} of {len(allrows):,} '
      f'chunks of these three scenes and in none of the other five AS SHIPPED.\n    AS SHIPPED is the whole of '
      f'that claim: the poison brush (lab.TOOLS) paints bitter, lab.ODOR_OF makes bitter smell\n    musty, so '
      f'a player can put a musty source - and this line - into any scene.'
      f'\n    At its loudest real chunk it reads:'
      '\n    ' + re.sub(r'\[/?[^\]]*\]', '', innate_line(busier(_on)[k], _on[k, 2])))

# ---- the verdicts, against the bars registered in 5dc1863 and not moved since
move = lambda a: float(max(abs(np.concatenate(d32(a)) - np.concatenate(d32(base)))))
LES3 = ('KC* (all KCs)', 'MBON* (all MBONs)', 'KC* + MBON*')
mv = {k: move(les[k]) for k in LES3}
# per SIDE and per SEED, because the verdict says "the left cell, in 1 of 3 seeds" and that has to be computed
mv_l = {k: np.abs(d32(les[k])[0] - d32(base)[0]) for k in LES3}
mv_r = {k: np.abs(d32(les[k])[1] - d32(base)[1]) for k in LES3}
trained = move(after)
got = {
    'a': (d32(tune['musty', HI])[0].min() >= 60 and d32(tune['fruity', HI])[0].max() <= 10,
          d32(tune['fruity', HI])[0].max() > 20,
          f'musty {HI:.0f} Hz left {per(d32(tune["musty", HI])[0])}, fruity {HI:.0f} Hz left '
          f'{per(d32(tune["fruity", HI])[0])}'),
    'b': (max(mv.values()) < 3, max(mv.values()) > 5,
          'the LEFT cell\'s worst seed moves by '
          + ', '.join(f'{k.split(" (")[0]} {mv_l[k].max():.1f} Hz (>= 3 Hz in {int((mv_l[k] >= 3).sum())}/'
                      f'{len(mv_l[k])} seeds)' for k in LES3)
          + f'; the right cell at most {max(v.max() for v in mv_r.values()):.1f} Hz. The comparison is PAIRED '
            f'(same seed, same input spike train), so that is not a redraw. KC* and MBON* TOGETHER move it LESS '
            f'({mv["KC* + MBON*"]:.1f} Hz) than either alone, but that is sub-additivity and says nothing on '
            f'its own: it is routine in a saturating spiking network, and this file\'s own caveat - that a null '
            f'can hide two cancelling effects - applies to it too. Paired over 20 seeds the means are '
          + ', '.join(f'{n.strip()} {settle["20 seeds x  1 s", n].mean():+.2f}'
                      for n in ('KC*  ', 'MBON*', 'both ')) + f' Hz against a null ({len(dark):,} optic '
            f'cells that do not fire in the {len(SEEDS)} x 1 s window they are selected in, {dark20} of which '
            f'do fire somewhere in the 20) of exactly '
          + f'{max(abs(sham1)):.2f} Hz in all 20, so at 1 s those are real deterministic effects. At 10 s the '
            f'SIGN DOES NOT HOLD between seed blocks (KC* '
          + f'{settle[" 6 seeds x 10 s", "KC*  "].mean():+.2f} on seeds 1-6, '
          + f'{settle["FRESH 6 x  10 s", "KC*  "].mean():+.2f} on seeds 7-12) and the null itself drifts '
            f'{sham10:.2f} Hz as a block mean ({sham10w:.1f} Hz in its worst seed), so the 10 s result is '
            f'published as a BOUND over the 12 seeds - |effect| <= '
            f'{BOUND10} Hz, measured {bound10:.2f} - and never as a signed estimate'),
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

r1 = lambda x: round(float(x), 1)                 # pin a figure at the precision it is PRINTED at, not tighter
r2 = lambda x: round(float(x), 2)
# every figure this file publishes, pinned: these fail if the number moves, not if it merely drifts in spirit
assert fams == {'LH*': (499, 212, 1227), 'KC*': (3, 3, 5177), 'MBON*': (6, 13, 96)}, fams
assert len(into) == 2653 and round(w_in[w_in > 0].sum()) == 6602 and round(w_in[w_in < 0].sum()) == -3064
assert round(100 * mb_share, 1) == 0.1, 'the whole mushroom body is 0.1% of the weight onto DNp32'
assert list(d32(tune['musty', HI])[0]) == [72, 74, 75] and list(d32(tune['fruity', HI])[0]) == [2, 4, 3]
assert [list(d32(tune[o, HI])[s]) for o in ('cVA', 'geosmin') for s in (0, 1)] == [[0, 0, 0]] * 4, 'silent odours'
assert list(d32(tune['CO2', HI])[0]) == [40, 41, 40] and list(d32(tune['vinegar', HI])[1]) == [0, 0, 0]
assert mv['KC* (all KCs)'] == mv['MBON* (all MBONs)'] == 3.0 and mv['KC* + MBON*'] == 2.0, mv
assert mv_l['KC* (all KCs)'].max() == mv_l['MBON* (all MBONs)'].max() == 3.0, 'the LEFT cell, as the prose says'
assert all(int((mv_l[k] >= 3).sum()) == (1 if k != 'KC* + MBON*' else 0) for k in LES3), 'in 1 of 3 seeds'
assert np.ptp(floor_l) == 4 and np.ptp(floor_r) == 2, '3 seeds cannot resolve 3 Hz (NOT the lesion yardstick)'
assert np.array_equal(dose[MID], tune['musty', MID]), 'musty 90 Hz reads the same before (c) trains and after'
assert round(lost(les['LH* (all LH cells)'], 1)) == 94 and round(lost(les['LH* (all LH cells)'], 0)) == 11
assert round(bias['left']) == 25 and round(bias['right']) == 35, 'the bias leans the same way either way'
assert round(100 * bias['right'] / bias['left'] - 100) == 39, '39% larger for the FAR antenna'
assert {k: round(v) for k, v in fam_both.items()} == {'LH': 17016, 'MB': -3, 'other': 17766}, fam_both
assert r1(lh_share) == 48.9, 'the LH is NEARLY HALF of the drive, not "a minority" of it'
assert onto32(D32['left'])[0][0] == 'SLPpm3_P02' and onto32(D32['left'], rates)[0][0] == 'M_adPNm3', \
    'by synapses and by drive the left cell disagrees about who leads it'
assert onto32(D32['right'])[0][0] == onto32(D32['right'], rates)[0][0] == 'LHAV2p1', 'the right cell agrees'
assert trained == 1 and [round(v, 2) for v in value] == [-0.93, -0.94, -0.93], 'the memory moved, the line did not'
assert (len(dn), len(reached['LH']), len(reached['MBON']), len(shared)) == (1299, 90, 39, 8), 'by super_class'
assert len(pref) == 1312 and len(set(pref) - set(dn)) == 25 and len(set(dn) - set(pref)) == 12, 'the prefix bug'
assert (len(pr['LH']), len(pr['MBON']), len(pr_sh)) == (95, 37, 8), 'the prefix set re-measured in THIS run'
assert not any(i in shared for i in D32.values()), 'DNp32 is not one of the 8'
assert [n for n, _ in SCENES if geo[n] > 0] == ['pain', 'feast', 'learn'] and round(max(geo.values()), 1) == 87.8
assert len(_on) == 1573 and len(_off) == 9227, 'the game side: the opportunity, and its denominator'
assert hi(_on, DNP32_HZ) == 148 and hi(_off, DNP32_HZ) == 0, 'the shipped gate: reachable, and specific'
assert hi(_on, 20) == 273 and hi(pain_on, 20) == 59, 'the busier cell, not the left'
assert left(_on, DNP32_HZ) == 148 and left(_off, DNP32_HZ) == 0 and left(pain_on, 20) == 58, \
    'the left cell alone: same 40 Hz counts, but 58 at 20 Hz in pain - it is not the quantity that fires'
assert on_32 == 0 and kc_mbon == 62261, 'learning is KC->MBON only, and none of those synapses land on DNp32'
assert r1(busier(band).mean()) == 51.1 and len(band) == 36 and r1(lad) == 52.7, 'the dose-matched arm'
assert (r1(ci[0]), r1(ci[1]), r1(mde)) == (-5.8, 2.7, 6.1), \
    'and it is a WEAK test: it could not have detected an excess under about 6 Hz, so it is not "none"'
assert hi(_on, 80) == 3 and CAP == 22, 'the 80 Hz peak is 4 spikes in 3 chunks - the most seen, not a ceiling'
assert np.all(allrows[:, :2] % 20 == 0), 'a 50 ms chunk reports counts x 20: there is no finer rate in the loop'
assert sorted(set(np.unique(allrows[:, :2]).astype(int).tolist())) == [0, 20, 40, 60, 80], 'at the SHIPPED dose'
# the arm that settles (b): paired by seed, and the unlesioned span over 20 seeds reaches the falsifier's own 5 Hz
assert r1(np.ptp(settle['20 seeds x  1 s', 'unlesioned'])) == 5.0, 'the unlesioned span reaches the falsifier'
assert r1(np.ptp(settle[' 6 seeds x 10 s', 'unlesioned'])) == 1.6, 'and a 10 s read brings it down to 1.6 Hz'
assert all(r2(settle['20 seeds x  1 s', n].mean()) == v
           for n, v in (('KC*  ', 0.85), ('MBON*', 0.6), ('both ', 0.2))), 'the paired arm at 1 s'
assert len(dark) + len(lit) == len(optic) and len(lit) == 1 and on32 == ['MeMe_e13'] and on32_w == 1, \
    'the old sham was not a null: one optic cell fires in the window, and an optic cell synapses onto DNp32'
assert max(abs(sham1)) == 0.0 and whole['20 seeds x  1 s', 'sham '] == 1.0 and sham1n == (9, 4), \
    'the rebuilt sham IS a null at 1 s: DNp32 unmoved in all 20 seeds, 9 cells by one spike in 4 of them'
assert dark20 == 8 and all(darkfire[l] == 8 for l in TEN), \
    'and "do not fire" is scoped to the 3 x 1 s SELECTION WINDOW: 8 of the dark set fire in every block after it'
assert r2(settle['20 seeds x  1 s', 'lit  '].mean()) == 0.55 and \
    r2(settle[' 6 seeds x 10 s', 'lit  '].mean()) == -0.37, \
    'and that ONE firing optic cell carries the WHOLE of the old 77,530-cell sham effect, to the decimal'
assert lit_on32 == 0 and round(lit_hz) == 32 and round(kc_spk) == 2922 and round(per_spike) == 60, \
    'the activity-matched control: 32 spikes/s from an unconnected cell beats 2,922 from the KCs, 60x per spike'
assert r1(sham10w) == 0.8, 'the null\'s 0.13 Hz at 10 s is a BLOCK MEAN; its worst single seed is 0.8 Hz'
# at 10 s the SIGN flips between seed blocks and the null drifts too, so nothing signed is pinned: it is a BOUND
assert bound10 <= BOUND10 and sham10 <= BOUND10, \
    f'the 10 s arm is published as |effect| <= {BOUND10} Hz, measured {bound10:.2f} with the null at {sham10:.2f}'
assert (settle[' 6 seeds x 10 s', 'KC*  '].mean() * settle['FRESH 6 x  10 s', 'KC*  '].mean()) < 0, \
    'and it is published as a bound BECAUSE the sign does not survive a fresh block of seeds'
# the 10 s signed means are PUBLISHED (as the halves of that bound), so they are pinned like everything else
assert all(r2(settle[' 6 seeds x 10 s', n].mean()) == v
           for n, v in (('KC*  ', -0.18), ('MBON*', -0.2), ('both ', 0.23))), 'the 10 s block, seeds 1-6'
assert all(r2(settle['FRESH 6 x  10 s', n].mean()) == v
           for n, v in (('KC*  ', 0.18), ('MBON*', 0.22), ('both ', -0.15))), 'and the fresh block, seeds 7-12'
assert [list(d32(dose[x])[0]) for x in (30.0, 45.0, 60.0, MID)] == [[39, 33, 23], [47, 46, 46], [54, 50, 54],
                                                                   [59, 63, 60]], 'the dose ladder'

print(f'\ndnp32 OK: the mushroom body is {100 * mb_share:.1f}% of this cell\'s input and {TRAIN_CHUNKS} punishments '
      f'moved it {trained:.0f} Hz.\n          What it does to her body is NOT in this dataset.')
