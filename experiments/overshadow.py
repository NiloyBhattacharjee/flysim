"""Overshadowing: with two smells in the air she only learns the louder one.

THIS IS A PREDICTION OF THIS MODEL, NOT A REPLICATION. Overshadowing is not established in adult Drosophila, and
the one larval mixture study points the other way: Chen, Mishra, Glaess & Gerber 2017 (Frontiers in Psychology
8:1923, doi:10.3389/fpsyg.2017.01923) trained larvae on binary mixtures and found the MINOR component weighted
MORE than linearly. THAT READING IS OURS, NOT THEIRS: the paper never uses the word overshadowing and frames its
result as elemental rather than configural processing, but a minor component that counts for more than its share
is the opposite of one being drowned out. Nothing below should be read as "flies do this". It is what this
connectome plus this teaching rule do, and it is falsifiable at the bench.

What IS replicated is the mechanism it rests on. Lin, Bygrave, de Calignon, Lee & Miesenbock 2014 (Nature
Neuroscience 17:559, doi:10.1038/nn.3660): the single giant APL neuron takes input from the whole Kenyon-cell
population and inhibits it back, which keeps odour codes sparse and decorrelated, and breaking that feedback costs
learned discrimination. In v783 that loop is here: APL is 2 cells (1 left, 1 right), KC->APL is +116,878
synapse-equivalents and APL->KC is -98,654 over 5,194 edges onto 5,177 Kenyon cells. The prediction is what that
loop does to a MIXTURE: if the louder odour's Kenyon cells win the inhibition, the quieter odour has almost no
Kenyon cells left to carry a memory, so a punishment paired with the pair teaches the loud smell and not the
quiet one.

CAVEATS THAT COME BEFORE THE NUMBERS
  * `odor_values()` scores each odour against a FIXED Kenyon-cell set measured once by `probe()` at 80 Hz. So
    "musty learned -0.01" means "the Kenyon cells that DEFINE musty were not depressed". That is the claim being
    made here, and it is the whole claim: it is NOT a behavioural preference and must not be charted as one. No
    fly in this repo was given a choice between two smells.
  * The receptor rates and the teaching signal are LABELLED RULES. `lab.SMELL_HZ` (90 Hz at the source) is a rule;
    `lab.World.teaching()` hands punishment straight to the plasticity because in this model no taste reaches a
    dopamine cell strongly enough to do it (see lab.py). The dopamine is not earned, it is delivered.
  * "Seeds" are POISSON REPLICATES OF ONE BRAIN. `enable_learning` runs once, builds `odor_kc` once, and
    `forget()` resets only the weights, so the wiring and each odour's Kenyon-cell map are identical in all three
    seeds. Read 3/3 as "robust to the brain's noise", never as "robust across brains".
  * Reads go through `run()` with the learned weights live. `probe()` swaps in w0 and is blind to learning;
    `live_step()` teaches. Neither is used for a read.
  * THE ODOUR PAIR IS CHOSEN. lab.py:38 picks the musty receptors for near-zero Kenyon-cell overlap with fruity,
    so every headline figure here is for one hand-picked pair. The control for that is run below (musty 30
    against VINEGAR at the same cells x Hz as the fruity background): the Kenyon-cell masking generalises -
    musty keeps 2 of its 23 - but the learned value does not, because vinegar's own cells sit inside musty's
    fixed 81-cell probe set, so odor_values() reads -0.062 there instead of -0.009.
  * `listen()` drives BOTH antennae of a type at the full rate; the game drives each side on its own and reports
    only the louder (lab.World.odor_sides). Every threshold in (e) is therefore an UPPER bound on the drive a
    given placement delivers - conservative for a negative result, and generous to the floor OVERSHADOW_MIN_HZ.

THE PILOT THIS IS REGISTERED AGAINST (the neuroscientist's, not re-run here): FastBrain(fix_smell=True,
wiring='il3LN6'), seeds 1-3, 1 s per condition, a Kenyon cell counted "on" if it fires in >= 2 of 3 seeds. Musty
30 Hz alone lights 23 Kenyon cells and a fruity 90 Hz background leaves 1 of them; musty 90 alone lights 109 and
the same background leaves 55. With both APL cells silenced those become 22 of 34 and 292 of 294. Trained with
punish=1.0, musty 90 alone reaches -0.87 and in the mixture -0.39 while fruity takes -0.69; musty 30 alone -0.13,
in the mixture -0.01 while fruity takes -0.82. Upstream the mixture barely compresses - the projection-neuron
population sum reaches 90-96% of the sum of the parts (THE ONE PILOT FIGURE THAT DOES NOT REPRODUCE HERE - this
file measures 82%, and says so where it measures it) - so the winner is picked at the Kenyon-cell layer, not by
divisive normalisation in the antennal lobe (Olsen et al. 2010's normalisation is not in this model).

REGISTERED FIRST, in commit 0990b48, before anything below was measured. Clauses (a)-(d) are as they were fixed
there, each with a falsifier that can actually happen. The matched-dose control is NOT a registered prediction
but a control the pilot did not run and this file must.

RESULT: all four clauses PASS, and the matched-dose control says this is about TWO SMELLS, not about the
Kenyon-cell budget. Every figure here is from one run of this file.

(a) PASS. Musty 30 Hz + fruity 90 Hz, 20 x 50 ms of punish=1.0: musty -0.01/-0.01/-0.01 while fruity takes
    -0.82/-0.84/-0.84. The bridge is countable: of musty's fixed 81-cell probe set, 20/24/18 cells spike during
    training when musty is alone and 2/2/2 do in the mixture. Musty alone at 30 Hz lights 23 Kenyon cells; one
    of those 23 survives the fruity background.
(b) PASS, and it is the tight one. Musty 30 Hz alone reaches -0.132/-0.135/-0.086 against a registered bar of
    0.08 - the tightest seed clears it by 0.006, which is the whole margin this clause has. The mixture reaches
    8% of that.
(c) PASS as registered, AND THE PASS IS NEARLY EMPTY - read the second half of this clause. With both APL cells
    silenced the mixture gives musty -0.24/-0.24/-0.20, over half the APL-on trained-alone value in 3/3, and the
    matched comparison is better still: the fruity background costs musty 92% of what it learns alone with APL
    on and NOTHING with APL off (-0.24/-0.24/-0.20 against the APL-off alone -0.22/-0.23/-0.20; 33/34/28 of
    musty's probe cells spike in training against 35/38/29 alone). BUT silencing APL does not hand musty back
    its own code, it un-sparsens everything: the mixture goes from 264 Kenyon cells on to 1,086, 1,050-1,087 of
    them spike while the punishment is on, and VINEGAR AND CVA, which are not in the air in any arm, fall to
    -0.39 and -0.23 (against -0.09 and -0.06 with APL on). THE ORDERING IS WHAT GUTS THE CLAUSE: vinegar, which
    is in the air in NO arm, is taught 1.6-1.9x MORE STRONGLY than the "recovered" musty that IS in the air, and
    cva about as strongly. So (c) shows APL is NECESSARY for the masking and CANNOT tell a recovery of musty's
    own code from global disinhibition. It passes as registered; that is all it does.
(d) PASS. Against a fruity 90 Hz background musty keeps 4% of its own Kenyon cells at musty 30 (ratio 0.33), 50%
    at musty 90 (1.00) and 66% at musty 150 (1.67); against fruity 150, 4% at musty 30 (0.20) and 31% at musty
    90 (0.60). Mostly the ratio, not entirely: held at ratio 1.00 the fraction still slides 65% -> 50% -> 45%
    as the pair goes 30+30 -> 90+90 -> 150+150 Hz, 20 points over a 5x change in level, against the 62 points
    the ratio moves it (4% at ratio 0.33 to 66% at 1.67, the same fruity 90 background throughout).

MATCHED-DOSE CONTROL (not registered; the pilot did not run it). The mixture puts 209 x 30 + 290 x 90 = 32,370
cells x Hz on the receptors; the same total delivered as MUSTY ALONE is 154.9 Hz. A LOUDER MUSTY COSTS MUSTY 30
NONE OF ITS OWN KENYON CELLS: 23 of 23 survive at 154.9 Hz, against 1 of 23 under the fruity background - and
musty 154.9 lights FEWER Kenyon cells in total (166) than the mixture does (264). So this is not "a second loud
input takes the budget": the budget is bigger in the mixture and musty still loses its cells. Had it gone the
other way, the finding would have been about the Kenyon-cell budget and not about two smells, and this file
would say so here instead.

UPSTREAM, and THE MEASURE THAT ACTUALLY PLACES THE WINNER IS EACH ODOUR'S OWN CHANNEL, not the population sum.
A population sum is preserved if musty's channel were crushed and fruity's boosted by as much, so it cannot say
where the winner is picked. Of the ALPN cells MUSTY 30 ALONE drives in >= 2 of 3 seeds, 32 of 33 are still on in
the mixture (97%), carrying 89.3% of their alone rate; musty 90, 37 of 40 (92%) at 102.2%; fruity 90's own
channel, 50 of 53 (94%) at 102.0%. Each odour's projection-neuron channel survives the mixture nearly whole
while 96% of musty's own Kenyon cells go, so the winner is picked at the Kenyon-cell layer (Olsen et al. 2010's
divisive normalisation is not in this model).
THE POPULATION SUM, which is the pilot's measure, is printed too and DOES NOT REPRODUCE the pilot's range: the
mixture reaches 82% (musty 30 + fruity 90) and 90% (90 + 90) of the sum of the parts against the registered
pilot's 90-96%. Leaving the WEDPN (auditory) family in - the one difference in this file's ALPN set, line 140 -
moves it by at most a point (82% / 89%), so that exclusion is NOT the explanation; the musty-30 arm is simply
below the pilot's range. The conclusion does not rest on this measure.

(e) NOT REGISTERED, and A NEGATIVE RESULT FOR THE GAME, measured before the line shipped. Of the eight shipped
    scenes, SEVEN can never put two smells on her antennae at once. 'learn' is one of those seven: it holds both
    a musty poison and a fruity sugar and still cannot, because the two piles are 25 cells apart against
    SMELL_RANGE 3.0, so not one of the 1,248 cells she could stand on smells both. The eighth, 'feast', can, and
    over 6 seeds x 1200 chunks of the shipped loop it does in 1,059 chunks of 7,200, lopsided (ratio <= 0.40) in
    524, with the teaching signal on in 453 - which is when lab.overshadow_line shows, 6.3% of that scene and 0%
    of the other seven. BUT IN ALL 453 THE QUIET SMELL IS BETWEEN 5.8 AND 22.9 Hz (median 10, against a loud
    56-88; that band is computed over the 453 and not over the 524), and at 10 Hz musty lights 0 Kenyon cells ON
    ITS OWN: trained, it reads +0.00/+0.00/+0.00 in the mixture and +0.00/+0.00/+0.00 alone, while fruity takes
    -0.66/-0.64/-0.65. So at the distances the shipped scenes produce, the quiet smell is not overshadowed - it
    is under the Kenyon-cell threshold, with nothing to lose. The line therefore carries its reason and switches
    on OVERSHADOW_MIN_HZ, and says in so many words when it is NOT showing the registered prediction.

    THE PREDICTION IS DEMONSTRATED AT MUSTY >= 30 Hz ONLY, and that is where the floor sits. The floor is
    justified by a MEMORY, not by a cell count: musty 20 Hz alone lights 8 Kenyon cells, so the cell ladder
    (0 at 10, 1 at 15, 8 at 20, 23 at 30) would have allowed a 20 Hz floor, but trained alone at 20 Hz musty
    reaches only -0.025/-0.023/-0.023, under clause (b)'s registered 0.08 bar in 3/3 - there is no memory to
    take there. At the shipped floor there is: the closest placement a player can make that clears it is poison
    3 cells from sugar under her feet (musty 33.1 Hz against fruity 87.8, ratio 0.377, which is why
    OVERSHADOW_RATIO is 0.40 and not 0.35 - at 0.35 NO integer placement reaches the masking branch at all), and
    there musty alone trains to -0.177/-0.181/-0.165 and in the mixture to -0.027/-0.024/-0.018 while fruity
    takes -0.81/-0.82/-0.82, keeping 3 of the 25 Kenyon cells it lights alone. That is the placement the
    'overshadow' mission asks for and what sim.py's self_check builds.

    MEASURED BOTH WAYS ROUND, because the line fires for either odour as the quiet one while every keeps()
    denominator above is a musty-alone set. The two odours do NOT share one threshold: fruity has 290 receptor
    cells to musty's 209 and lights 0 / 2 / 7 / 25 Kenyon cells alone at 5 / 10 / 15 / 20 Hz against musty's
    0 / 0 / 1 / 8. At the median shipped pair (10 Hz against 64) the quiet smell trains to +0.00 whichever it
    is, while the loud one takes -0.66/-0.64/-0.65 (fruity loud) or -0.76/-0.73/-0.72 (musty loud). AT THE FLOOR
    (30 Hz quiet against a 90 Hz background) both directions hold: musty keeps 1 of its own 23 Kenyon cells and
    trains to -0.008/-0.008/-0.012 against -0.132/-0.135/-0.086 alone; FRUITY keeps 10 of its own 82 and trains
    to -0.053/-0.052/-0.055 against -0.222/-0.234/-0.203 alone. Both ladders travel with the shipped line.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\overshadow.py      (about 3 minutes)
"""
# Each clause: what it predicts, and what would falsify it. Measured on FastBrain(fix_smell=True,
# wiring='il3LN6') with lab's own learning (enable_learning(ODOR_ORNS, rate=0.15)), seeds 1-3 as Poisson
# replicates of ONE brain, training = 20 chunks of 50 ms with punish=1.0, read = odor_values() per seed.
REGISTERED = [
    ('a', 'overshadowing',
     'training musty 30 Hz with punish=1.0 in a fruity 90 Hz background leaves |musty| <= 0.05 in 3/3 while '
     'fruity reaches <= -0.6 in 3/3',
     'musty in the mixture learns within 25% of musty alone - the quiet smell was taught after all'),
    ('b', 'there was something to lose',
     'training musty 30 Hz ALONE gives |musty| >= 0.08 in 3/3',
     'musty 30 Hz alone teaches nothing either, in which case (a) is about the dose and not about the mixture'),
    ('c', 'it is APL',
     'with both APL cells silenced, musty in the mixture recovers to at least half its trained-alone value in 2/3',
     'APL silencing does not recover it - APL is not the cause and this is just the Kenyon-cell threshold'),
    ('d', 'graded, and on the RATIO not the absolute level',
     'musty 30 + fruity 90 keeps a SMALLER fraction of musty\'s own Kenyon cells than musty 150 + fruity 90 does',
     'the fraction does not rise with musty\'s share of the mixture'),
]

import numpy as np

from fastbrain import FastBrain, W_SYN, _seed
from lab import SENSOR_TYPES, ODOR_ORNS, FRUITY, MUSTY, VINEGAR, CVA, CHUNK_MS, SMELL_HZ, KC_CELLS

for _k, _n, _c, _f in REGISTERED:
    print(f'({_k}) {_n}: {_c}\n      FALSIFIED IF {_f}')
print('\nPREDICTION OF THIS MODEL, unverified in adult Drosophila.')

SEEDS = (1, 2, 3)                      # POISSON REPLICATES OF ONE BRAIN (see the docstring), not three flies
MS = 1000                              # 1 s per read, as the pilot
TRAIN_CHUNKS = 20                      # 20 x CHUNK_MS with punish=1.0: the game's own chunk and teaching rule
F_HI, M_LOW, M_MID, M_HI = 90.0, 30.0, 90.0, 150.0      # F_HI is lab.SMELL_HZ, the rate at a source in the game

b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')             # the game's brain (brainproc.py builds the same)
b.enable_learning(ODOR_ORNS, rate=0.15)                            # the game's learning rate (sim.py, server.py)
# ONE live set for every arm: the lab's own (LabScreen.run_brain drives SENSOR_TYPES and nothing else) plus CVA.
# live_start zeroes the refractory period of every type in it, but a type that is never driven cannot notice.
b.live_start(SENSOR_TYPES + CVA)
kc = np.flatnonzero(b.is_kc)
# ALPN here = every projection-neuron type except the WEDPN (wedge, auditory) family; its cell count is printed.
# `pn_all` keeps WEDPN in so the population ratio can be printed BOTH ways and reconciled against the registered
# pilot's "90-96%", which does not say which set it used.
_pn_types = [t for t in b.groups if 'PN' in t]
pn_all = np.concatenate([b.groups[t] for t in _pn_types])
is_alpn = np.concatenate([np.full(len(b.groups[t]), not t.startswith('WEDPN')) for t in _pn_types])
alpn = pn_all[is_alpn]
pre_of = np.repeat(np.arange(b.n), np.diff(b.ptr))
N_F, N_M = (sum(len(b.groups[t]) for t in ts) for ts in (FRUITY, MUSTY))
N_V = sum(len(b.groups[t]) for t in VINEGAR)
N_KC = {k: int(v.sum()) for k, v in b.odor_kc.items()}     # the FIXED probe-at-80-Hz set per odour
MATCHED = round(M_LOW + F_HI * N_F / N_M, 1)       # the same receptor drive (cells x Hz), delivered as MORE MUSTY
V_HZ = round(N_F * F_HI / N_V, 1)       # vinegar at the same cells x Hz as the fruity background: the pair control


def syn(pre, post):
    """Signed synapse-equivalents from one index set onto another, and how many edges carry them."""
    a, c = np.zeros(b.n, bool), np.zeros(b.n, bool)
    a[pre], c[post] = True, True
    m = a[pre_of] & c[b.post]
    return int(round(b.w0[m].sum() / W_SYN)), int(m.sum())


def mix(m, f, v=0.0):
    return dict(**{t: m for t in MUSTY}, **{t: f for t in FRUITY}, **({t: v for t in VINEGAR} if v else {}))


def listen(m, f, silent=(), v=0.0):
    """1 s from rest per seed on the UNTRAINED brain - learning never touches Kenyon-cell spiking, it only moves
    KC->MBON weights. A Kenyon cell counts ON if it fires in >= 2 of the 3 seeds (the pilot's rule). Returns that
    mask, the projection-neuron population rate (the ALPN cells' summed rate, Hz), the same >= 2 of 3 rule over
    the projection neurons, and their per-cell rate - the last two are what locate the winner (a population SUM
    survives musty's channel being crushed and fruity's boosted; its own channel does not).

    CAVEAT ON THE SCALE: this drives BOTH antennae of each type at the full rate, while the game drives each side
    on its own and reports only the louder (lab.World.odor_sides). So every threshold below is an UPPER bound on
    the drive a given placement in the game delivers - conservative for a negative result, which is what (e) is,
    and generous to the floor OVERSHADOW_MIN_HZ sits at."""
    if silent:
        b.silence(list(silent))
    r = np.zeros(len(b.targets))
    for t, hz in mix(m, f, v).items():
        r[b.slices[t]] = hz
    on, pn = [], []
    for s in SEEDS:
        _seed(s)
        b.rest()
        c = b.run(MS * 10, r)                                      # run(), not live_step(): a read cannot teach
        on.append(c[kc] > 0)
        pn.append(c[pn_all] / (MS / 1000))
    if silent:
        b.silence(list(silent), on=False)
    rate = np.mean(pn, 0)
    return np.sum(on, 0) >= 2, float(rate[is_alpn].sum()), np.sum([p > 0 for p in pn], 0) >= 2, rate


def taught(m, f, silent=(), v=0.0):
    """Train on this mixture with punish=1.0 and read odor_values() per seed. Also counts, per seed, how many of
    each odour's FIXED probe-at-80-Hz Kenyon cells ever spiked while the teaching signal was on: those are the
    only cells a punishment can reach, and they are the bridge from the masking to the learned value."""
    if silent:
        b.silence(list(silent))
    vals, hit = [], []
    for s in SEEDS:
        _seed(s)
        b.forget()
        b.rest()
        fired = np.zeros(b.n, bool)
        for _ in range(TRAIN_CHUNKS):
            fired |= b.live_step(mix(m, f, v), CHUNK_MS, punish=1.0) > 0
        vals.append(b.odor_values())
        hit.append((int((fired & b.odor_kc['musty']).sum()), int((fired & b.odor_kc['fruity']).sum()),
                    int((fired & b.is_kc).sum())))
    if silent:
        b.silence(list(silent), on=False)
    b.forget()
    return vals, hit


def label(m, f):
    return (f'musty {m:5.1f} + fruity {f:5.1f} Hz' if m and f else
            f'musty {m:5.1f} Hz alone        ' if m else f'fruity {f:5.1f} Hz alone       ')


apl_syn, apl_edges = syn(b.groups['APL'], kc)
print(f'\nv783 wiring this rests on: APL {len(b.groups["APL"])} cells '
      f'({" / ".join(sorted(set(b.side[b.groups["APL"]])))}), KC->APL {syn(kc, b.groups["APL"])[0]:+,} '
      f'synapse-equivalents,\nAPL->KC {apl_syn:+,} over {apl_edges:,} edges onto {len(kc):,} Kenyon cells. '
      f'Receptors: fruity {N_F} cells, musty {N_M}, ALPN {len(alpn)}.\nThe game drives a source at '
      f'lab.SMELL_HZ = {SMELL_HZ} Hz, so every rate below is on the scale the game actually uses.')

# ---- (d) the masking ladder, and the Kenyon-cell side of the matched-dose control
LADDER = [(10.0, 0.0), (20.0, 0.0), (M_LOW, 0.0), (M_MID, 0.0), (M_HI, 0.0), (MATCHED, 0.0),
          (0.0, F_HI), (0.0, 150.0), (M_LOW, F_HI), (M_LOW, 150.0), (M_MID, F_HI), (M_MID, 150.0),
          (M_HI, F_HI), (M_LOW, 30.0), (M_HI, 150.0), (10.0, F_HI), (20.0, F_HI)]
APL_OFF = [(M_LOW, 0.0), (M_LOW, F_HI), (M_MID, 0.0), (M_MID, F_HI)]
heard = {(m, f, True): listen(m, f) for m, f in LADDER}
heard.update({(m, f, False): listen(m, f, silent=['APL']) for m, f in APL_OFF})
alone = {m: heard[m, 0.0, True][0] for m in (10.0, 20.0, M_LOW, M_MID, M_HI, MATCHED)}


def keeps(m, f, apl=True):
    """Of the Kenyon cells MUSTY ALONE at m Hz lights (APL on), how many are still on in this condition."""
    own = alone[m]
    return int((own & heard[m, f, apl][0]).sum()), int(own.sum())


def row(m, f, apl=True):
    tot = int(heard[m, f, apl][0].sum())
    k, n = keeps(m, f, apl)
    return (f'    {label(m, f)}  {"ratio " + format(m / f, "5.2f") if m and f else "           "}  '
            f'{tot:5d} KCs on   keeps {k:4d} of musty {m:5.1f} alone\'s {n:4d} ({100 * k / max(n, 1):5.1f}%)')


print(f'\n(d) the masking ladder. A Kenyon cell is ON if it fires in >= 2 of 3 seeds, 1 s from rest, untrained '
      f'brain.\n    "keeps" = of the cells musty ALONE at that rate lights, how many are still on here.')
for m, f in LADDER:
    print(row(m, f) if m else f'    {label(m, f)}                {int(heard[m, f, True][0].sum()):5d} KCs on')
print('    both APL cells silenced (same seeds, same brain, nothing rebuilt). The last column uses the APL-OFF '
      'musty-alone\n    set as its denominator, which is the pilot\'s:')
for m, f in APL_OFF:
    off_own = heard[m, 0.0, False][0]
    print(row(m, f, False) + f'   | {int((off_own & heard[m, f, False][0]).sum()):4d} of {int(off_own.sum()):4d}')

same = sorted((m, f) for m, f in LADDER if m and f and abs(m / f - 1.0) < 1e-9)   # by level, as the prose reads
pct = lambda m, f: 100 * keeps(m, f)[0] / max(keeps(m, f)[1], 1)
spread = max(pct(m, f) for m, f in same) - min(pct(m, f) for m, f in same)
print(f'    RATIO, NOT LEVEL: at ratio 1.00 the surviving fraction is '
      + ', '.join(f'{100 * keeps(m, f)[0] / max(keeps(m, f)[1], 1):.0f}% at {m:.0f} + {f:.0f} Hz'
                  for m, f in same)
      + f' - {spread:.0f} points apart over a 5x change in absolute\n    level, against '
      + ', '.join(f'{100 * keeps(M_LOW, f)[0] / max(keeps(M_LOW, f)[1], 1):.0f}% at ratio {M_LOW / f:.2f}'
                  for f in (F_HI, 150.0))
      + '. So the ratio does most of it, NOT all of it: at a fixed ratio of 1.00 the fraction still\n    falls '
        'from 65% to 45% as the level goes up 5x, and clause (d) is read as "mostly the ratio".')

# ---- upstream: is the mixture already compressed before the Kenyon cells?
# THE MEASURE THAT ESTABLISHES THIS IS THE SECOND ONE. A population SUM is preserved if musty's channel were
# crushed and fruity's boosted by the same amount, so it cannot locate the winner. EACH ODOUR'S OWN channel -
# the projection neurons that odour alone drives in >= 2 of 3 seeds - can, and it is what the conclusion rests on.


def channel(own_key, mix_key):
    """Of the projection neurons this odour ALONE drives, how many are still on in the mixture and what fraction
    of their alone rate they carry."""
    own = heard[own_key][2]
    return int((own & heard[mix_key][2]).sum()), int(own.sum()), \
        heard[mix_key][3][own].sum() / max(heard[own_key][3][own].sum(), 1e-9)


print('\n    upstream, the same reads. First EACH ODOUR\'S OWN projection-neuron channel: the ALPN cells that\n'
      '    odour alone drives in >= 2 of 3 seeds, and what is left of them in the mixture.')
for name, own_key, m, f in (('musty  30', (M_LOW, 0.0, True), M_LOW, F_HI),
                            ('musty  90', (M_MID, 0.0, True), M_MID, F_HI),
                            ('fruity 90', (0.0, F_HI, True), M_LOW, F_HI)):
    k, n, frac = channel(own_key, (m, f, True))
    print(f'    {name} alone drives {n:3d} ALPN cells; in {label(m, f)} {k:3d} of them are still on '
          f'({100 * k / max(n, 1):.0f}%), carrying {100 * frac:.1f}% of their alone rate')
print('    and the POPULATION SUM, which is the pilot\'s measure and cannot locate the winner on its own:')
for m, f in ((M_LOW, F_HI), (M_MID, F_HI)):
    parts = heard[m, 0.0, True][1] + heard[0.0, f, True][1]
    w_mix = heard[m, f, True][3].sum()
    w_parts = heard[m, 0.0, True][3].sum() + heard[0.0, f, True][3].sum()
    print(f'    {label(m, f)}: mixture {heard[m, f, True][1]:7.0f} against the sum of the parts {parts:7.0f} '
          f'({100 * heard[m, f, True][1] / parts:.0f}%), so the antennal lobe loses '
          f'{100 - 100 * heard[m, f, True][1] / parts:.0f}% of the\n'
          f'    sum - nothing like the {100 - 100 * keeps(m, f)[0] / max(keeps(m, f)[1], 1):.0f}% of musty\'s own '
          f'Kenyon cells that go. With the WEDPN (auditory) family left in, {100 * w_mix / w_parts:.0f}%.\n'
          f'    Olsen et al. 2010\'s divisive normalisation is not in this model; the winner is picked at the '
          f'Kenyon-cell layer.')

# ---- (a) (b) (c): what a punishment actually teaches
ARMS = [('musty 30 alone', M_LOW, 0.0, ()), ('musty 30 + fruity 90', M_LOW, F_HI, ()),
        ('musty 90 alone', M_MID, 0.0, ()), ('musty 90 + fruity 90', M_MID, F_HI, ()),
        ('fruity 90 alone', 0.0, F_HI, ()),
        (f'musty {MATCHED} alone (matched dose)', MATCHED, 0.0, ()),
        ('musty 30 alone, APL silent', M_LOW, 0.0, ('APL',)),
        ('musty 30 + fruity 90, APL silent', M_LOW, F_HI, ('APL',)),
        ('musty 90 + fruity 90, APL silent', M_MID, F_HI, ('APL',))]
train = {}
print(f'\n(a)(b)(c) training: {TRAIN_CHUNKS} x {CHUNK_MS} ms of the mixture with punish=1.0, then odor_values() '
      f'per seed.\n    vinegar and cva are NOT in the air in any arm: they are the "nothing should move" control.\n'
      f'    "taught" = how many of each odour\'s fixed {N_KC["musty"]}-cell (musty) / '
      f'{N_KC["fruity"]}-cell (fruity) probe set ever spiked during training.')
for name, m, f, silent in ARMS:
    train[name] = vals, hit = taught(m, f, silent)
    print(f'    {name:34s} musty ' + '/'.join(f'{v["musty"]:+5.2f}' for v in vals)
          + '  fruity ' + '/'.join(f'{v["fruity"]:+5.2f}' for v in vals)
          + '  vinegar ' + '/'.join(f'{v["vinegar"]:+5.2f}' for v in vals)
          + '  cva ' + '/'.join(f'{v["cva"]:+5.2f}' for v in vals))
    print(f'    {"":34s} taught: musty KCs ' + '/'.join(f'{h[0]:4d}' for h in hit)
          + '  fruity KCs ' + '/'.join(f'{h[1]:4d}' for h in hit)
          + '  all KCs that spiked ' + '/'.join(f'{h[2]:5d}' for h in hit))

mv = lambda name: np.array([v['musty'] for v in train[name][0]])
fv = lambda name: np.array([v['fruity'] for v in train[name][0]])
ALONE, MIXED = 'musty 30 alone', 'musty 30 + fruity 90'
OFF_ALONE, OFF = 'musty 30 alone, APL silent', 'musty 30 + fruity 90, APL silent'
# The clause's own comparison is against the APL-ON trained-alone value. The MATCHED one - musty in the mixture
# against musty alone WITHIN each APL condition - is the one that answers the question, and both are printed.
cost_on = abs(mv(MIXED)).mean() / max(abs(mv(ALONE)).mean(), 1e-9)
cost_off = abs(mv(OFF)).mean() / max(abs(mv(OFF_ALONE)).mean(), 1e-9)

# ---- the matched-dose control: is the masking about TWO SMELLS, or about the Kenyon-cell budget?
mk, mn = keeps(M_LOW, F_HI)
dk = int((alone[M_LOW] & alone[MATCHED]).sum())
print(f'\nMATCHED-DOSE CONTROL (not registered; the pilot did not run it). The mixture puts '
      f'{N_M} x {M_LOW:.0f} + {N_F} x {F_HI:.0f} =\n{N_M * M_LOW + N_F * F_HI:,.0f} cells x Hz on the receptors. '
      f'The same total delivered as MUSTY ALONE is {MATCHED} Hz. If a louder MUSTY costs musty 30\'s own\n'
      f'Kenyon cells as much as a fruity background does, this finding is about the Kenyon-cell BUDGET and not '
      f'about two smells.\n    musty 30 alone lights {mn} Kenyon cells. A fruity {F_HI:.0f} Hz background leaves '
      f'{mk} of them ({100 * mk / max(mn, 1):.0f}%); musty at the matched {MATCHED} Hz\n    leaves {dk} of them '
      f'({100 * dk / max(mn, 1):.0f}%), while lighting {int(alone[MATCHED].sum())} Kenyon cells of its own against '
      f'the mixture\'s {int(heard[M_LOW, F_HI, True][0].sum())}.')
print(f'    trained: musty {MATCHED} Hz alone reaches musty '
      + '/'.join(f'{v:+.2f}' for v in mv(f'musty {MATCHED} alone (matched dose)'))
      + ', the mixture ' + '/'.join(f'{v:+.2f}' for v in mv(MIXED)) + '.')

# ---- THE SELECTION CAVEAT, and a control for it. This odour PAIR is CHOSEN: lab.py:38 picks the musty
# receptors for near-zero Kenyon-cell overlap with fruity, so fruity-against-musty is a pre-settled case and
# every figure above inherits that choice. Vinegar is the odour that was NOT chosen for it, so run the same
# masking against vinegar at the same cells x Hz as the fruity background.
v_mix = listen(M_LOW, 0.0, v=V_HZ)[0]
v_val, v_hit = taught(M_LOW, 0.0, v=V_HZ)
vk = int((alone[M_LOW] & v_mix).sum())
print(f'\nTHE ODOUR PAIR IS CHOSEN (lab.py:38 picks musty for near-zero Kenyon-cell overlap with fruity), so the '
      f'same masking\nagainst an UNCHOSEN odour: vinegar at {V_HZ} Hz on its {N_V} receptor cells is the same '
      f'{N_F * F_HI:,.0f} cells x Hz as the fruity background.\n    musty 30 keeps {vk} of its {mn} Kenyon cells '
      f'beside it (against {mk} of {mn} beside fruity 90), and trains to '
      + '/'.join(f'{v["musty"]:+.3f}' for v in v_val) + ' (against '
      + '/'.join(f'{v:+.3f}' for v in mv(MIXED)) + f' beside fruity).\n    So the Kenyon-cell masking '
      f'generalises past the chosen pair, but NOT the learned value: vinegar\'s own cells overlap musty\'s fixed '
      f'{N_KC["musty"]}-cell\n    probe set, so odor_values() still reads a depression there. The caveat stands - '
      f'every headline figure above is for one chosen pair.')

# ---- the graded verdict, computed from the numbers above
half = sum(abs(x) >= 0.5 * abs(y) for x, y in zip(mv(OFF), mv(ALONE)))
spill = abs(np.array([v['vinegar'] for v in train[OFF][0]])) / abs(mv(OFF))   # the absent odour against the present
got = {
    'a': ((abs(mv(MIXED)) <= 0.05).all() and (fv(MIXED) <= -0.6).all(), cost_on >= 0.75,
          'musty 30 + fruity 90, punished: musty ' + '/'.join(f'{v:+.2f}' for v in mv(MIXED)) + ' while fruity '
          + '/'.join(f'{v:+.2f}' for v in fv(MIXED)) + f'. Musty keeps {mk} of its own {mn} Kenyon cells in that '
          f'mixture, and ' + '/'.join(f'{h[0]}' for h in train[MIXED][1]) + ' of its fixed '
          f'{N_KC["musty"]}-cell probe set ever spiked while the punishment was on (against '
          + '/'.join(f'{h[0]}' for h in train[ALONE][1]) + ' alone)'),
    'b': ((abs(mv(ALONE)) >= 0.08).all(), not (abs(mv(ALONE)) >= 0.08).all(),
          'musty 30 alone, punished: musty ' + '/'.join(f'{v:+.3f}' for v in mv(ALONE))
          + f' - the mixture reaches {100 * cost_on:.0f}% of it. THE TIGHTEST SEED CLEARS THE 0.08 BAR BY '
          f'{abs(mv(ALONE)).min() - 0.08:.3f} ({abs(mv(ALONE)).min():.3f}), which is the whole margin this '
          f'clause has'),
    'c': (half >= 2, half < 2,
          'APL silenced, musty 30 + fruity 90: musty ' + '/'.join(f'{v:+.2f}' for v in mv(OFF))
          + ' against the registered yardstick, the APL-ON trained-alone '
          + '/'.join(f'{v:+.2f}' for v in mv(ALONE)) + f' - at least half in {half}/3. MATCHED WITHIN EACH APL '
          f'CONDITION, which is the comparison that answers it: the fruity background costs musty '
          f'{100 * (1 - cost_on):.0f}% of what it learns alone with APL on, and {100 * (1 - cost_off):+.0f}% of '
          f'it with APL off - no cost at all (alone ' + '/'.join(f'{v:+.2f}' for v in mv(OFF_ALONE)) + f'), and '
          + '/'.join(f'{h[0]}' for h in train[OFF][1]) + ' of musty\'s probe-set Kenyon cells spike during '
          f'training against ' + '/'.join(f'{h[0]}' for h in train[OFF_ALONE][1]) + ' alone (APL on: '
          + '/'.join(f'{h[0]}' for h in train[MIXED][1]) + ' against '
          + '/'.join(f'{h[0]}' for h in train[ALONE][1]) + '). BUT THE RECOVERY IS NOT CLEAN: with APL gone the '
          f'mixture lights {int(heard[M_LOW, F_HI, False][0].sum())} Kenyon cells against '
          f'{int(heard[M_LOW, F_HI, True][0].sum())}, '
          + '/'.join(f'{h[2]}' for h in train[OFF][1]) + ' of them spike while the punishment is on, and vinegar '
          f'and cva, which are NOT IN THE AIR AT ALL, go to '
          + '/'.join(f'{v["vinegar"]:+.2f}' for v in train[OFF][0]) + ' and '
          + '/'.join(f'{v["cva"]:+.2f}' for v in train[OFF][0]) + ' (APL on: '
          + '/'.join(f'{v["vinegar"]:+.2f}' for v in train[MIXED][0]) + ' and '
          + '/'.join(f'{v["cva"]:+.2f}' for v in train[MIXED][0]) + f'). AND THE ORDERING IS WHAT GUTS THE '
          f'CLAUSE: vinegar, which is in the air in NO arm, is taught {spill.min():.1f}-{spill.max():.1f}x more '
          f'strongly than the "recovered" musty that IS in the air, and cva about as strongly. Silencing APL '
          'does not restore musty alone, it un-sparsens everything, so (c) shows APL is NECESSARY for the '
          'masking and CANNOT tell recovery from global disinhibition - it passes as registered, and the pass '
          'is nearly empty'),
    'd': (keeps(M_LOW, F_HI)[0] / max(keeps(M_LOW, F_HI)[1], 1) < keeps(M_HI, F_HI)[0] / max(keeps(M_HI, F_HI)[1], 1),
          keeps(M_LOW, F_HI)[0] / max(keeps(M_LOW, F_HI)[1], 1) >= keeps(M_HI, F_HI)[0] / max(keeps(M_HI, F_HI)[1], 1),
          'against a fruity 90 Hz background musty keeps, of its own Kenyon cells, '
          + ', '.join(f'{100 * keeps(m, F_HI)[0] / max(keeps(m, F_HI)[1], 1):.0f}% at musty {m:.0f} '
                      f'(ratio {m / F_HI:.2f})' for m in (M_LOW, M_MID, M_HI))
          + '; against fruity 150 Hz '
          + ', '.join(f'{100 * keeps(m, 150.0)[0] / max(keeps(m, 150.0)[1], 1):.0f}% at musty {m:.0f}'
                      for m in (M_LOW, M_MID))),
}
print()
for key, name, _claim, falsifier in REGISTERED:
    ok, falsified, detail = got[key]
    print(f'{"FALSIFIED" if falsified else "PASS" if ok else "FAIL":10s}({key}) {name}: {detail}')
    if falsified:
        print(f'          falsifier met: {falsifier}')


# every figure this file publishes, pinned: these fail if the number moves, not if it merely drifts in spirit
assert (len(b.groups['APL']), len(kc)) == (2, KC_CELLS) and syn(kc, b.groups['APL'])[0] == 116878
assert (apl_syn, apl_edges) == (-98654, 5194) and (N_F, N_M, len(alpn)) == (290, 209, 594)
assert (N_KC['musty'], N_KC['fruity']) == (81, 208), 'the FIXED probe-at-80-Hz sets odor_values() scores against'
assert [int(alone[m].sum()) for m in (M_LOW, M_MID, M_HI, MATCHED)] == [23, 109, 156, 166], 'musty alone'
assert keeps(M_LOW, F_HI) == (1, 23) and keeps(M_MID, F_HI) == (55, 109) and keeps(M_HI, F_HI) == (103, 156)
assert keeps(M_LOW, 150.0) == (1, 23) and keeps(M_MID, 150.0) == (34, 109), 'the ladder against a louder fruity'
assert [round(pct(m, f)) for m, f in same] == [65, 50, 45] and 19 <= spread <= 21, 'ratio 1.00 at three levels'
assert int(heard[M_LOW, F_HI, True][0].sum()) == 264 and int(heard[M_LOW, F_HI, False][0].sum()) == 1086
assert (int((heard[M_LOW, 0.0, False][0] & heard[M_LOW, F_HI, False][0]).sum()) == 22
        and int(heard[M_LOW, 0.0, False][0].sum()) == 34), "APL off, the pilot's denominator"
assert (int((heard[M_MID, 0.0, False][0] & heard[M_MID, F_HI, False][0]).sum()) == 292
        and int(heard[M_MID, 0.0, False][0].sum()) == 294), 'APL off, musty 90'
# THE MATCHED-DOSE CONTROL, the one that decides whether this is about two smells or about the Kenyon-cell budget
assert (dk, mn) == (23, 23) and (mk, mn) == (1, 23), 'a louder MUSTY costs musty 30 none of its own cells'
assert int(alone[MATCHED].sum()) == 166 < 264 == int(heard[M_LOW, F_HI, True][0].sum()), 'and lights FEWER cells'
assert [round(x, 2) for x in mv(ALONE)] == [-0.13, -0.14, -0.09], '(b) the control that says there was a loss'
assert [round(x, 2) for x in mv(MIXED)] == [-0.01, -0.01, -0.01], '(a) musty in the mixture'
assert [round(x, 2) for x in fv(MIXED)] == [-0.82, -0.84, -0.84], '(a) fruity in the same mixture'
assert [round(x, 2) for x in mv('musty 90 alone')] == [-0.87, -0.86, -0.88]
assert [round(x, 2) for x in mv('musty 90 + fruity 90')] == [-0.39, -0.39, -0.39]
assert [round(x, 2) for x in mv(OFF)] == [-0.24, -0.24, -0.20] and [round(x, 2) for x in mv(OFF_ALONE)] == \
       [-0.22, -0.23, -0.20], '(c) APL silenced: the mixture costs musty nothing'
assert [round(x, 2) for x in mv(f'musty {MATCHED} alone (matched dose)')] == [-0.94] * 3, 'the matched dose'
assert [h[0] for h in train[ALONE][1]] == [20, 24, 18] and [h[0] for h in train[MIXED][1]] == [2, 2, 2]
assert [h[0] for h in train[OFF_ALONE][1]] == [35, 38, 29] and [h[0] for h in train[OFF][1]] == [33, 34, 28]
assert [round(v['vinegar'], 2) for v in train[OFF][0]] == [-0.39] * 3, 'APL off teaches vinegar, not in the air'
assert [round(v['vinegar'], 2) for v in train[MIXED][0]] == [-0.09] * 3, 'APL on, the same spill is much smaller'
assert [round(v['cva'], 2) for v in train[OFF][0]] == [-0.23] * 3, 'APL off teaches cva too, also not in the air'
assert [round(v['cva'], 2) for v in train[MIXED][0]] == [-0.06] * 3, 'APL on, the same spill is much smaller'
assert (round(spill.min(), 1), round(spill.max(), 1)) == (1.6, 1.9), \
    '(c): the ABSENT odour outlearns the "recovered" present one'
assert 0.07 < cost_on < 0.09 and 1.0 < cost_off < 1.2, '(c) matched within each APL condition'
for _m, _f in ((M_LOW, F_HI), (M_MID, F_HI)):
    _r = 100 * heard[_m, _f, True][1] / (heard[_m, 0.0, True][1] + heard[0.0, _f, True][1])
    assert 80 <= _r <= 92, ('the antennal lobe barely compresses the mixture', _m, _f, _r)
# THE MEASURE THAT PLACES THE WINNER: each odour's OWN projection-neuron channel survives the mixture nearly whole
assert channel((M_LOW, 0.0, True), (M_LOW, F_HI, True))[:2] == (32, 33), "musty 30's own ALPN channel"
assert channel((M_MID, 0.0, True), (M_MID, F_HI, True))[:2] == (37, 40), "musty 90's own ALPN channel"
assert channel((0.0, F_HI, True), (M_LOW, F_HI, True))[:2] == (50, 53), "fruity 90's own ALPN channel"
for _own, _mixk in (((M_LOW, 0.0, True), (M_LOW, F_HI, True)), ((M_MID, 0.0, True), (M_MID, F_HI, True)),
                    ((0.0, F_HI, True), (M_LOW, F_HI, True))):
    assert 0.85 <= channel(_own, _mixk)[2] <= 1.10, ('its own channel keeps its rate too', _own, channel(_own, _mixk))
# the selection control: the masking is not an artefact of the CHOSEN pair, but the learned value is
assert (vk, mn) == (2, 23), 'musty keeps as little beside an UNCHOSEN odour at the same cells x Hz'
assert [round(v['musty'], 3) for v in v_val] == [-0.062, -0.062, -0.061], "vinegar's cells are in musty's set"
print(f'\novershadow OK: musty 30 keeps {mk} of its {mn} Kenyon cells under fruity 90 and {dk} of {mn} under a '
      f'dose-matched musty {MATCHED} Hz.\nTHIS IS A PREDICTION OF THIS MODEL. Overshadowing is not established in '
      'adult Drosophila, and odor_values() scores a fixed\nprobe-at-80-Hz Kenyon-cell set, not a behavioural '
      'preference.')

# ---- (e) NOT REGISTERED: can the lab's line ever show? Measured in the shipped scenes BEFORE shipping it.
# Item 28's lesson: a scene line that can only fire in conditions that never occur is worse than no line, and the
# count of OPPORTUNITIES has to be printed next to the count of firings.
import random
import re

import valence
from lab import (World, SCENES, SPEEDS, TOUCH, ODOR_OF, OVERSHADOW_RATIO, OVERSHADOW_MIN_HZ,
                 overshadow_line)

WALK_S = dict(SPEEDS)['normal']                  # the lab's own walker: one step per 0.12 s
LOOP_SEEDS = range(1, 7)
CHUNKS = 1200                                    # 60 s of her life per seed
# candidate (ratio, floor Hz) gates. The one lab.py ships is (OVERSHADOW_RATIO, 0): the floor picks which
# BRANCH of overshadow_line is true, it does not gate the line, because gating on it would never fire.
CAND = ((0.5, 0.0), (OVERSHADOW_RATIO, 0.0), (OVERSHADOW_RATIO, OVERSHADOW_MIN_HZ), (0.25, OVERSHADOW_MIN_HZ))
val = valence.load()
hz = lambda r, t: float(r[b.groups[t]].max())


def pair(w):
    """The lab's OWN reader, so the counts below are the shipped line's: World.smell_pair, each smell as the
    louder antenna's receptor rate in Hz. ratio=1.0 takes the gate off, so `gated` can sweep it."""
    return w.smell_pair(ratio=1.0)


def gated(p, ratio, floor):
    """The gate's test, repeated here ONLY because this sweeps candidate (ratio, floor) pairs and World.smell_pair
    takes neither a floor nor a per-call sweep. The arm that decides what ships (THE FLOOR THE GAME SHIPS, below)
    calls World.smell_pair itself with no arguments, so the shipped gate is never read through a copy of itself."""
    return p is not None and p[3] <= ratio * p[1] and p[3] >= floor


def reach(w):
    """Every cell of the arena she could stand on, and what she would smell there. This is the GEOMETRIC
    opportunity: with one odour source kind in the scene it is empty whatever she does."""
    keep, at = w.fly, []
    for y in range(w.h):
        for x in range(w.w):
            w.fly = (x, y)
            at.append(pair(w))
    w.fly = keep
    return at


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
        teach = w.teaching()
        r = b.live_step(w.senses(), CHUNK_MS, *teach)
        lvl = lambda key: r[val[key]].mean() / float(val[key + '_ref'])
        hurt += 0.35 * (min(1.0, max(lvl('pain_bitter'), lvl('pain_threat'))) - hurt)
        w.react(hz(r, 'MN9'), hz(r, 'DNp01'), max(hz(r, t) for t in TOUCH), hurt, b.odor_values())
        rows.append((pair(w), teach))
    return rows


print(f'\n(e) NOT REGISTERED: how often could a line about this actually show? First the GEOMETRY of each shipped '
      f'scene -\n    every cell she could stand on, seed 1 (feast is laid out at random, so it is meaned over '
      f'{len(LOOP_SEEDS)} seeds).')
geo, runnable = {}, []
for name, _ in SCENES:
    cells, kinds = [], set()
    for s in LOOP_SEEDS:
        w = World()
        random.seed(s)
        w.scene(name)
        kinds |= {ODOR_OF[v[0]] for v in w.items.values() if v[0] in ODOR_OF}
        cells.append(reach(w))
        if name != 'feast':
            break
    n = len(cells[0])
    geo[name] = two = np.mean([sum(p is not None for p in c) for c in cells])
    if two:
        runnable.append(name)
    print(f'    {name:10s} {len(kinds)} odour kind(s) in it: {two:6.1f} of {n} cells give her two smells at once'
          + ('' if not two else '   ' + '  '.join(
              f'ratio<={r:.2f}' + (f',>={fl:.0f}Hz' if fl else '') + ': '
              f'{np.mean([sum(gated(p, r, fl) for p in c) for c in cells]):5.1f}' for r, fl in CAND)))

print(f'\n    then the SHIPPED LOOP on the scenes the geometry allows ({", ".join(runnable) or "none"}): '
      f'{len(LOOP_SEEDS)} seeds x {CHUNKS} chunks of 50 ms each,\n    walking on, react() in the loop, the brain '
      f'learning as it does in the game.')
loop = {}
for name in runnable:
    rows = [r for s in LOOP_SEEDS for r in play(name, s, CHUNKS)]
    loop[name] = rows
    tot = len(rows)
    print(f'    {name:10s} two smells at once in {sum(p is not None for p, _ in rows):5d} of {tot} chunks, '
          f'with the teaching signal on in {sum(p is not None and any(t) for p, t in rows):5d}')
    for r, fl in CAND:
        on = [(p, t) for p, t in rows if gated(p, r, fl)]
        print(f'        ratio <= {r:.2f}' + (f' and the quiet one >= {fl:.0f} Hz' if fl else '              ')
              + f': {len(on):5d} chunks ({100 * len(on) / tot:5.2f}%), teaching on in {sum(any(t) for _, t in on):5d}'
              + (f', quiet smell {min(p[3] for p, _ in on):4.1f}-{max(p[3] for p, _ in on):5.1f} Hz against a loud '
                 f'{min(p[1] for p, _ in on):5.1f}-{max(p[1] for p, _ in on):5.1f}' if on else ''))
b.forget()

# ---- at the rates the GAME actually produces: is there anything left to mask, and anything left to learn?
# The gate below is the one lab.py ships. The floor candidates above are printed because they LOOK sensible and
# are not: when the ratio is lopsided in the shipped scene the quiet smell never reaches OVERSHADOW_MIN_HZ, so a
# line GATED on the floor could never display at all.
# `shown` is the shipped line's own set - ratio gate AND a teaching signal - and every sentence below about
# "the quiet smell in the shipped scenes" is computed from it and not from the ratio filter alone.
lopsided = [p for p, _ in loop.get('feast', []) if gated(p, OVERSHADOW_RATIO, 0.0)]
shown = [p for p, t in loop.get('feast', []) if gated(p, OVERSHADOW_RATIO, 0.0) and any(t)]
mask_branch = [p for p in shown if p[3] >= OVERSHADOW_MIN_HZ]
quiet, loud = (float(round(np.median([p[k] for p in shown]))) for k in (3, 1))
print(f'\n    the median pair behind that gate is a quiet {quiet:.0f} Hz against a loud {loud:.0f} Hz. Measured at '
      f'those rates\n    (musty quiet, fruity loud - in the scene either can be the quiet one), same brain, same '
      f'seeds, {TRAIN_CHUNKS} x {CHUNK_MS} ms of punish=1.0:')
g_alone, g_mix = listen(quiet, 0.0)[0], listen(quiet, loud)[0]
g_val, g_hit = taught(quiet, loud)
a_val, a_hit = taught(quiet, 0.0)
print(f'    musty {quiet:.0f} Hz alone lights {int(g_alone.sum())} Kenyon cells and keeps '
      f'{int((g_alone & g_mix).sum())} of them under fruity {loud:.0f} Hz '
      f'(the mixture lights {int(g_mix.sum())} in all).\n    Trained: musty alone '
      + '/'.join(f'{v["musty"]:+.2f}' for v in a_val) + ', in the mixture '
      + '/'.join(f'{v["musty"]:+.2f}' for v in g_val) + ', while fruity takes '
      + '/'.join(f'{v["fruity"]:+.2f}' for v in g_val) + '. Of musty\'s fixed probe set, '
      + '/'.join(f'{h[0]}' for h in a_hit) + ' cells spike in training alone and '
      + '/'.join(f'{h[0]}' for h in g_hit) + ' in the mixture.')
# the order check: listen() and taught() re-seed per arm, so running them AFTER the shipped loop must change nothing
assert (listen(M_LOW, 0.0)[0] == alone[M_LOW]).all(), 'the arms above are order-independent'
b.forget()

THRESH = (5.0, 10.0, 15.0, 20.0, 25.0, 30.0)
thresh = {(n, h): int(listen(h if n == 'musty' else 0.0, 0.0 if n == 'musty' else h)[0].sum())
          for n in ('musty', 'fruity') for h in THRESH}
print(f'\n    EACH ODOUR\'S OWN Kenyon-cell threshold, because the line fires for either as the quiet one and '
      f'fruity has {N_F}\n    receptor cells against musty\'s {N_M}. Kenyon cells lit by that odour ALONE:')
for n in ('musty', 'fruity'):
    print(f'    {n:7s} ' + '  '.join(f'{h:.0f} Hz {thresh[n, h]:3d}' for h in THRESH))
# the REVERSE arm: in the shipped scene either smell can be the quiet one, so measure musty loud / fruity quiet
rev_val, rev_hit = taught(loud, quiet)
print(f'    THE REVERSE ARM at the same median rates (musty loud {loud:.0f} Hz, fruity quiet {quiet:.0f}): fruity '
      + '/'.join(f'{v["fruity"]:+.2f}' for v in rev_val) + ' while musty takes '
      + '/'.join(f'{v["musty"]:+.2f}' for v in rev_val) + f'; of fruity\'s fixed {N_KC["fruity"]}-cell probe set '
      + '/'.join(f'{h[1]}' for h in rev_hit) + f' cells spike in training. Fruity alone lights '
      f'{thresh["fruity", 10.0]} Kenyon cells at 10 Hz\n    against musty\'s {thresh["musty", 10.0]}, so at the '
      f'rates this scene produces the quiet smell is DOWN AT the threshold rather than flatly\n    under it - '
      f'which is what the line says, and why it does not say "none".')

# ---- THE FLOOR THE GAME SHIPS, justified by a MEMORY and not by a cell count, and measured at the placement a
# player can actually make. The old floor (20 Hz) was picked off the cell ladder alone - cells existed there, so
# it looked safe - but trained ALONE at 20 Hz musty does not clear clause (b)'s registered 0.08 bar, so the
# masking branch would have been claiming a loss that was not there. The placement is found through the SHIPPED
# gate (World.smell_pair), not a copy of it, so the two cannot drift apart.
w = World()
random.seed(1)
w.scene('roam')
w.hunger, w.thirst, w.asleep, w.pressure = 0.9, 0.5, False, 0.2
_fx, _fy = w.fly
w.place(_fx, _fy, 'sugar')                            # a source under her feet: the loudest the game can be
placements = []
for _d in range(1, 9):
    w.place(_fx + _d, _fy, 'bitter')
    placements.append((_d, w.smell_pair(ratio=1.0), w.smell_pair()))
    w.place(_fx + _d, _fy, 'erase')
print(f'\n    THE FLOOR THE GAME SHIPS. Every placement a player can make, sugar under her feet and poison d '
      f'cells off,\n    read through the shipped World.smell_pair (ratio <= {OVERSHADOW_RATIO}, floor '
      f'{OVERSHADOW_MIN_HZ:.0f} Hz picks the branch):')
for _d, _raw, _gp in placements:
    print(f'      {_d} cell(s): quiet {_raw[3]:5.1f} Hz, ratio {_raw[3] / _raw[1]:.3f}  -> '
          + ('no line (not lopsided)' if _gp is None else
             'MASKING branch' if _gp[3] >= OVERSHADOW_MIN_HZ else 'threshold branch'))
# the table above is axial only, so it cannot say a placement is UNIQUE. Sweep the whole lattice (pure geometry
# through the shipped gate, no brain run) and report the ring that actually reaches the branch.
ring = []
for _dx in range(-8, 9):
    for _dy in range(-8, 9):
        if (_dx, _dy) == (0, 0):
            continue
        w.place(_fx + _dx, _fy + _dy, 'bitter')
        _g = w.smell_pair()
        if _g is not None and _g[3] >= OVERSHADOW_MIN_HZ:
            ring.append(((_dx, _dy), _g[3], (_dx * _dx + _dy * _dy) ** 0.5))
        w.place(_fx + _dx, _fy + _dy, 'erase')
print(f'    AND IT IS A RING, NOT A POINT: of the {17 * 17 - 1} offsets within 8 cells, {len(ring)} reach the '
      f'masking branch -\n    ' + ', '.join(f'{o}' for o, _, _ in ring) + f', at {min(h for _, h, _ in ring):.1f}-'
      f'{max(h for _, h, _ in ring):.1f} Hz and Euclidean distance '
      f'{min(r for _, _, r in ring):.2f}-{max(r for _, _, r in ring):.2f}. So "3 cells" is the right instruction '
      f'to a player and "the only\n    placement" would be wrong; it is the only DISTANCE.')
assert all(2.9 < r < 3.2 for _, _, r in ring), 'the masking ring is 3 cells out, by any route'

floor_d, floor_hz = next((d, g[3]) for d, _, g in placements if g is not None and g[3] >= OVERSHADOW_MIN_HZ)
floor_loud = next(g[1] for d, _, g in placements if d == floor_d)
fl_alone, fl_mix = listen(floor_hz, 0.0)[0], listen(floor_hz, floor_loud)[0]
fl_a_val, _ = taught(floor_hz, 0.0)
fl_m_val, fl_m_hit = taught(floor_hz, floor_loud)
bar_val, _ = taught(20.0, 0.0)                        # the floor that was NOT shipped, measured as a memory
print(f'    so {floor_d} cells is the only distance that reaches the masking branch, at musty {floor_hz:.1f} Hz '
      f'against fruity {floor_loud:.1f}.\n    AT THAT FLOOR, measured as a MEMORY: musty alone trains to '
      + '/'.join(f'{v["musty"]:+.3f}' for v in fl_a_val) + ' and in the mixture '
      + '/'.join(f'{v["musty"]:+.3f}' for v in fl_m_val) + f', while fruity takes '
      + '/'.join(f'{v["fruity"]:+.2f}' for v in fl_m_val) + f'.\n    The cell ladder agrees: musty '
      f'{floor_hz:.1f} alone lights {int(fl_alone.sum())} Kenyon cells and keeps {int((fl_alone & fl_mix).sum())} '
      f'of them in the mixture.\n    AND THE FLOOR THAT WAS NOT SHIPPED: musty 20 Hz alone (8 Kenyon cells, so '
      f'the cell ladder would have allowed it) trains to\n    ' + '/'.join(f'{v["musty"]:+.3f}' for v in bar_val)
      + ' - under clause (b)\'s registered 0.08 bar in 3/3, so at 20 Hz there is no memory to take.')
# ---- the REVERSE DIRECTION ABOVE THE FLOOR. Every keeps() denominator above is a MUSTY-alone set and the one
# reverse arm is at the median shipped pair, which is the threshold case. The masking branch fires for EITHER
# odour as the quiet one, so it has no business quoting only musty's ladder. This is fruity's.
rf_alone, rf_mix = listen(0.0, OVERSHADOW_MIN_HZ)[0], listen(F_HI, OVERSHADOW_MIN_HZ)[0]
rf_a_val, _ = taught(0.0, OVERSHADOW_MIN_HZ)
rf_m_val, _ = taught(F_HI, OVERSHADOW_MIN_HZ)
rf_keep, rf_own = int((rf_alone & rf_mix).sum()), int(rf_alone.sum())
print(f'\n    THE REVERSE DIRECTION AT THE FLOOR ({OVERSHADOW_MIN_HZ:.0f} Hz quiet against a {F_HI:.0f} Hz '
      f'background), because the masking branch fires\n    for either odour and every denominator above is a '
      f'musty-alone set. FRUITY as the quiet one: it lights {rf_own} Kenyon cells\n    alone and keeps '
      f'{rf_keep} of them beside musty {F_HI:.0f} Hz; trained alone it reaches '
      + '/'.join(f'{v["fruity"]:+.3f}' for v in rf_a_val) + ' and in that mixture '
      + '/'.join(f'{v["fruity"]:+.3f}' for v in rf_m_val) + f'.\n    MUSTY as the quiet one, the same rates: '
      f'{keeps(M_LOW, F_HI)[0]} of its {keeps(M_LOW, F_HI)[1]}, '
      + '/'.join(f'{v:+.3f}' for v in mv(ALONE)) + ' alone and ' + '/'.join(f'{v:+.3f}' for v in mv(MIXED))
      + ' in the mixture. BOTH ladders now travel with the line.')

# the shipped line's own count, and which of its two branches the shipped scenes can actually show
q_lo, q_hi = min(p[3] for p in shown), max(p[3] for p in shown)
q_med = float(round(np.median([p[3] for p in shown])))
print(f'\n    THE SHIPPED LINE (lab.overshadow_line: two smells, ratio <= {OVERSHADOW_RATIO}, a teaching signal '
      f'on) shows in {len(shown)} of\n    {len(loop.get("feast", []))} chunks of feast '
      f'({100 * len(shown) / max(len(loop.get("feast", [])), 1):.1f}%) - of the {len(lopsided)} chunks whose '
      f'ratio is lopsided enough, these are the ones with the\n    dopamine on - and in 0 of the other seven '
      f'shipped scenes, which cannot put two smells on her at once at all.\n    Of those {len(shown)} showings, '
      f'{len(mask_branch)} take its MASKING branch (the quiet smell at or over '
      f'{OVERSHADOW_MIN_HZ:.0f} Hz, where it has\n    a memory to lose) and {len(shown) - len(mask_branch)} take '
      f'its THRESHOLD branch. A player has to place the two sources {floor_d} cells\n    apart by hand to see the '
      f'registered prediction, and the line says which of the two it is showing, every time.\n'
      f'    IN ALL {len(shown)} OF THEM THE QUIET SMELL IS {q_lo:.1f}-{q_hi:.1f} Hz (median {q_med:.0f}, against a '
      f'loud {min(p[1] for p in shown):.0f}-{max(p[1] for p in shown):.0f}) - computed over THOSE {len(shown)}, '
      f'not over the {len(lopsided)}.')
print('    the line at the median shipped pair reads:\n      '
      + re.sub(r'\[/?[^\]]*\]', '', overshadow_line('fruity', loud, 'musty', quiet))
      + f'\n    and at the {floor_d}-cell placement:\n      '
      + re.sub(r'\[/?[^\]]*\]', '', overshadow_line('fruity', floor_loud, 'musty', floor_hz)))

assert [round(geo[n], 1) for n, _ in SCENES] == [0.0, 0.0, 0.0, 0.0, 0.0, 148.2, 0.0, 0.0], \
    "only 'feast' - and that includes 'learn', which holds both odours and still reaches none"
assert geo['learn'] == 0.0, "'learn' holds both odours and NOT ONE cell smells both: the piles are 25 apart"
assert len(reach(World())) == 1248, 'the arena she could stand on, the denominator the README quotes'
assert len(loop) == 1 and len(loop['feast']) == 7200 and sum(p is not None for p, _ in loop['feast']) == 1059
assert len(lopsided) == 524, 'lopsided enough for the gate - the number the README and lab.py quote'
assert len(shown) == 453 and mask_branch == [], 'the shipped scenes only ever show the threshold branch'
assert (round(q_lo, 1), round(q_hi, 1), q_med) == (5.8, 22.9, 10.0) and q_hi < OVERSHADOW_MIN_HZ \
        and (round(min(p[1] for p in shown)), round(max(p[1] for p in shown))) == (56, 88), \
    'in every chunk the line shows, the quiet smell is under the floor'
assert (quiet, loud) == (10.0, 64.0) and int(g_alone.sum()) == 0 and int(g_mix.sum()) == 192, 'the median pair'
assert [round(v['musty'], 2) for v in g_val] == [0.0] * 3 == [round(v['musty'], 2) for v in a_val], \
    'at the median shipped pair the quiet smell learns nothing with the loud one OR without it'
assert [round(v['fruity'], 2) for v in g_val] == [-0.66, -0.64, -0.65], 'while the loud one is taught'
assert [thresh['musty', h] for h in THRESH] == [0, 0, 1, 8, 17, 23], 'musty alone, the quiet end of the ladder'
assert [thresh['fruity', h] for h in THRESH] == [0, 2, 7, 25, 59, 82], 'fruity alone - NOT the same threshold'
assert [round(v['fruity'], 2) for v in rev_val] == [0.0] * 3, 'the reverse arm: the quiet smell again learns 0'
assert [round(v['musty'], 2) for v in rev_val] == [-0.76, -0.73, -0.72], 'while the loud one is taught'
# THE FLOOR, pinned as a memory: at 20 Hz musty misses clause (b)'s bar in 3/3 and at the shipped floor it clears
assert (floor_d, round(floor_hz, 1), round(floor_loud, 1)) == (3, 33.1, 87.8), 'the only masking-branch placement'
assert (abs(np.array([v['musty'] for v in bar_val])) < 0.08).all(), 'musty 20 Hz alone: no memory to take'
assert (abs(np.array([v['musty'] for v in fl_a_val])) >= 0.08).all(), 'musty 33.1 Hz alone: a memory to take'
assert [round(v['musty'], 3) for v in fl_m_val] == [-0.027, -0.024, -0.018], 'and the mixture takes it'
assert (int(fl_alone.sum()), int((fl_alone & fl_mix).sum())) == (25, 3), 'the cell ladder agrees at the floor'
assert (rf_own, rf_keep) == (82, 10), 'the REVERSE direction at the floor: fruity has its own ladder'
assert (abs(np.array([v['fruity'] for v in rf_a_val])) >= 0.08).all(), 'fruity 30 Hz alone has a memory too'
assert [round(v['fruity'], 3) for v in rf_m_val] == [-0.053, -0.052, -0.055], 'and musty 90 takes it'
print(f'\novershadow (e) OK: the line shows in {len(shown)} of 7,200 chunks of feast and never in the other seven '
      f'scenes;\nin the shipped scenes the quiet smell NEVER clears {OVERSHADOW_MIN_HZ:.0f} Hz at a lopsided '
      f'ratio, so only its threshold branch is reachable\nwithout hand-placed food - poison {floor_d} cells from '
      'sugar under her feet, the one distance that reaches the other branch (a ring of 12 offsets).')
