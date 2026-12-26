"""Overshadowing: with two smells in the air she only learns the louder one.

THIS IS A PREDICTION OF THIS MODEL, NOT A REPLICATION. Overshadowing is not established in adult Drosophila; the
one larval mixture study points the other way. Nothing below should be read as "flies do this". It is what this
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

THE PILOT THIS IS REGISTERED AGAINST (the neuroscientist's, not re-run here): FastBrain(fix_smell=True,
wiring='il3LN6'), seeds 1-3, 1 s per condition, a Kenyon cell counted "on" if it fires in >= 2 of 3 seeds. Musty
30 Hz alone lights 23 Kenyon cells and a fruity 90 Hz background leaves 1 of them; musty 90 alone lights 109 and
the same background leaves 55. With both APL cells silenced those become 22 of 34 and 292 of 294. Trained with
punish=1.0, musty 90 alone reaches -0.87 and in the mixture -0.39 while fruity takes -0.69; musty 30 alone -0.13,
in the mixture -0.01 while fruity takes -0.82. Upstream the mixture barely compresses - the projection-neuron
population sum reaches 90-96% of the sum of the parts - so the winner is picked at the Kenyon-cell layer, not by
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
(b) PASS, and it is the tight one. Musty 30 Hz alone reaches -0.13/-0.14/-0.09 against a registered bar of 0.08
    - seed 3 clears it by 0.01. The mixture reaches 8% of that.
(c) PASS as registered, AND THE RECOVERY IS NOT CLEAN - read the second half of this clause. With both APL cells
    silenced the mixture gives musty -0.24/-0.24/-0.20, over half the APL-on trained-alone value in 3/3, and the
    matched comparison is better still: the fruity background costs musty 92% of what it learns alone with APL
    on and NOTHING with APL off (-0.24/-0.24/-0.20 against the APL-off alone -0.22/-0.23/-0.20; 33/34/28 of
    musty's probe cells spike in training against 35/38/29 alone). BUT silencing APL does not hand musty back
    its own code, it un-sparsens everything: the mixture goes from 264 Kenyon cells on to 1,086, 1,085-1,087 of
    them spike while the punishment is on, and VINEGAR AND CVA, which are not in the air in any arm, fall to
    -0.39 and -0.23 (against -0.09 and -0.06 with APL on). So (c) shows APL is NECESSARY for the masking; it
    does NOT show that what comes back is odour-specific.
(d) PASS. Against a fruity 90 Hz background musty keeps 4% of its own Kenyon cells at musty 30 (ratio 0.33), 50%
    at musty 90 (1.00) and 66% at musty 150 (1.67); against fruity 150, 4% at musty 30 (0.20) and 31% at musty
    90 (0.60). Mostly the ratio, not entirely: held at ratio 1.00 the fraction still slides 65% -> 50% -> 45%
    as the pair goes 30+30 -> 90+90 -> 150+150 Hz, 20 points over a 5x change in level, against the 46-61
    points the ratio moves it.

MATCHED-DOSE CONTROL (not registered; the pilot did not run it). The mixture puts 209 x 30 + 290 x 90 = 32,370
cells x Hz on the receptors; the same total delivered as MUSTY ALONE is 154.9 Hz. A LOUDER MUSTY COSTS MUSTY 30
NONE OF ITS OWN KENYON CELLS: 23 of 23 survive at 154.9 Hz, against 1 of 23 under the fruity background - and
musty 154.9 lights FEWER Kenyon cells in total (166) than the mixture does (264). So this is not "a second loud
input takes the budget": the budget is bigger in the mixture and musty still loses its cells. Had it gone the
other way, the finding would have been about the Kenyon-cell budget and not about two smells, and this file
would say so here instead.

UPSTREAM, the same reads: the mixture's ALPN population rate is 82% (musty 30 + fruity 90) and 90% (90 + 90) of
the sum of the parts, so the antennal lobe loses 18% and 10% of the sum - nothing like the 96% of musty's own
Kenyon cells that go. The winner is picked at the Kenyon-cell layer.

(e) NOT REGISTERED, and A NEGATIVE RESULT FOR THE GAME, measured before the line shipped. Of the eight shipped
    scenes, SEVEN can never put two smells on her antennae at once. 'learn' holds both a musty poison and a
    fruity sugar, and still cannot: the two piles are 25 cells apart against SMELL_RANGE 3.0, so not one of the
    1,248 cells she could stand on smells both. Only 'feast' can, and over 6 seeds x 1200 chunks of the shipped
    loop it does in 1,059 chunks of 7,200, lopsided (ratio <= 0.35) in 499, with the teaching signal on in 449 -
    which is when lab.overshadow_line shows, 6.2% of that scene and 0% of the other seven. BUT IN ALL 449 THE
    QUIET SMELL IS BETWEEN 5.8 AND 17.0 Hz (median 9, against a loud 27-90), and at 9 Hz musty lights 0 Kenyon
    cells ON ITS OWN: trained, it reads +0.00/+0.00/+0.00 in the mixture and +0.00/+0.00/+0.00 alone, while
    fruity takes -0.62/-0.64/-0.67. So at the distances the shipped scenes produce, the quiet smell is not
    overshadowed - it is under the Kenyon-cell threshold, with nothing to lose. The line therefore carries its
    reason and switches on OVERSHADOW_MIN_HZ (20 Hz, where musty first has cells of its own: 0 at 10, 8 at 20,
    23 at 30), and says in so many words when it is NOT showing the registered prediction. A player has to place
    the two sources 3-4 cells apart to see that branch, which is what the 'overshadow' mission asks for and what
    sim.py's self_check builds (fruity 88 Hz against musty 24). The two odours do NOT share one threshold, and
    the line would have lied if it said they did: fruity has 290 receptor cells to musty's 209 and lights
    0 / 2 / 7 / 25 Kenyon cells alone at 5 / 10 / 15 / 20 Hz against musty's 0 / 0 / 1 / 8. MEASURED BOTH WAYS
    ROUND at the median shipped pair (9 Hz against 64): the quiet smell trains to +0.00 whichever it is, while
    the loud one takes -0.62/-0.64/-0.67 (fruity loud) or -0.75/-0.75/-0.69 (musty loud).

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\overshadow.py      (about 6 minutes)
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
from lab import SENSOR_TYPES, ODOR_ORNS, FRUITY, MUSTY, CVA, CHUNK_MS, SMELL_HZ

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
alpn = np.concatenate([b.groups[t] for t in b.groups if 'PN' in t and not t.startswith('WEDPN')])
pre_of = np.repeat(np.arange(b.n), np.diff(b.ptr))
N_F, N_M = (sum(len(b.groups[t]) for t in ts) for ts in (FRUITY, MUSTY))
N_KC = {k: int(v.sum()) for k, v in b.odor_kc.items()}     # the FIXED probe-at-80-Hz set per odour
MATCHED = round(M_LOW + F_HI * N_F / N_M, 1)       # the same receptor drive (cells x Hz), delivered as MORE MUSTY


def syn(pre, post):
    """Signed synapse-equivalents from one index set onto another, and how many edges carry them."""
    a, c = np.zeros(b.n, bool), np.zeros(b.n, bool)
    a[pre], c[post] = True, True
    m = a[pre_of] & c[b.post]
    return int(round(b.w0[m].sum() / W_SYN)), int(m.sum())


def mix(m, f):
    return dict(**{t: m for t in MUSTY}, **{t: f for t in FRUITY})


def listen(m, f, silent=()):
    """1 s from rest per seed on the UNTRAINED brain - learning never touches Kenyon-cell spiking, it only moves
    KC->MBON weights. A Kenyon cell counts ON if it fires in >= 2 of the 3 seeds (the pilot's rule). Returns that
    mask and the projection-neuron population rate (the ALPN cells' summed rate, Hz), meaned over seeds."""
    if silent:
        b.silence(list(silent))
    r = np.zeros(len(b.targets))
    for t, hz in mix(m, f).items():
        r[b.slices[t]] = hz
    on, pn = [], []
    for s in SEEDS:
        _seed(s)
        b.rest()
        c = b.run(MS * 10, r)                                      # run(), not live_step(): a read cannot teach
        on.append(c[kc] > 0)
        pn.append(c[alpn].sum() / (MS / 1000))
    if silent:
        b.silence(list(silent), on=False)
    return np.sum(on, 0) >= 2, float(np.mean(pn))


def taught(m, f, silent=()):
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
            fired |= b.live_step(mix(m, f), CHUNK_MS, punish=1.0) > 0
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
LADDER = [(10.0, 0.0), (20.0, 0.0), (M_LOW, 0.0), (M_MID, 0.0), (M_HI, 0.0), (MATCHED, 0.0), (0.0, F_HI), (0.0, 150.0),
          (M_LOW, F_HI), (M_LOW, 150.0), (M_MID, F_HI), (M_MID, 150.0), (M_HI, F_HI), (M_LOW, 30.0), (M_HI, 150.0), (10.0, F_HI), (20.0, F_HI)]
APL_OFF = [(M_LOW, 0.0), (M_LOW, F_HI), (M_MID, 0.0), (M_MID, F_HI), (MATCHED, 0.0)]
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

same = [(m, f) for m, f in LADDER if m and f and abs(m / f - 1.0) < 1e-9]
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
print('\n    upstream, the same reads: the ALPN population rate (summed Hz over all its cells).')
for m, f in ((M_LOW, F_HI), (M_MID, F_HI)):
    parts = heard[m, 0.0, True][1] + heard[0.0, f, True][1]
    print(f'    {label(m, f)}: mixture {heard[m, f, True][1]:7.0f} against the sum of the parts {parts:7.0f} '
          f'({100 * heard[m, f, True][1] / parts:.0f}%), so the antennal lobe loses '
          f'{100 - 100 * heard[m, f, True][1] / parts:.0f}% of the\n'
          f'    sum - nothing like the {100 - 100 * keeps(m, f)[0] / max(keeps(m, f)[1], 1):.0f}% of musty\'s own '
          f'Kenyon cells that go. Olsen et al. 2010\'s divisive normalisation is not in this\n'
          f'    model; the winner is picked at the Kenyon-cell layer.')

# ---- (a) (b) (c): what a punishment actually teaches
ARMS = [('musty 30 alone', M_LOW, 0.0, ()), ('musty 30 + fruity 90', M_LOW, F_HI, ()),
        ('musty 90 alone', M_MID, 0.0, ()), ('musty 90 + fruity 90', M_MID, F_HI, ()),
        ('fruity 90 alone', 0.0, F_HI, ()),
        (f'musty {MATCHED:.0f} alone (matched dose)', MATCHED, 0.0, ()),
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
      + '/'.join(f'{v:+.2f}' for v in mv(f'musty {MATCHED:.0f} alone (matched dose)'))
      + ', the mixture ' + '/'.join(f'{v:+.2f}' for v in mv(MIXED)) + '.')

# ---- the graded verdict, computed from the numbers above
mixed_vs_alone = abs(mv(MIXED)).mean() / max(abs(mv(ALONE)).mean(), 1e-9)
half = sum(abs(x) >= 0.5 * abs(y) for x, y in zip(mv(OFF), mv(ALONE)))
got = {
    'a': ((abs(mv(MIXED)) <= 0.05).all() and (fv(MIXED) <= -0.6).all(), mixed_vs_alone >= 0.75,
          'musty 30 + fruity 90, punished: musty ' + '/'.join(f'{v:+.2f}' for v in mv(MIXED)) + ' while fruity '
          + '/'.join(f'{v:+.2f}' for v in fv(MIXED)) + f'. Musty keeps {mk} of its own {mn} Kenyon cells in that '
          f'mixture, and ' + '/'.join(f'{h[0]}' for h in train[MIXED][1]) + ' of its fixed '
          f'{N_KC["musty"]}-cell probe set ever spiked while the punishment was on (against '
          + '/'.join(f'{h[0]}' for h in train[ALONE][1]) + ' alone)'),
    'b': ((abs(mv(ALONE)) >= 0.08).all(), not (abs(mv(ALONE)) >= 0.08).all(),
          'musty 30 alone, punished: musty ' + '/'.join(f'{v:+.2f}' for v in mv(ALONE))
          + f' - the mixture reaches {100 * mixed_vs_alone:.0f}% of it'),
    'c': (half >= 2, half < 2,
          'APL silenced, musty 30 + fruity 90: musty ' + '/'.join(f'{v:+.2f}' for v in mv(OFF))
          + ' against the registered yardstick, the APL-ON trained-alone '
          + '/'.join(f'{v:+.2f}' for v in mv(ALONE)) + f' - at least half in {half}/3. MATCHED WITHIN EACH APL '
          f'CONDITION, which is the comparison that answers it: the fruity background costs musty '
          f'{100 * cost_on:.0f}% of what it learns alone with APL on, and {100 * cost_off:.0f}% of it with '
          f'APL off - no cost at all (alone ' + '/'.join(f'{v:+.2f}' for v in mv(OFF_ALONE)) + f'), and '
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
          + '/'.join(f'{v["cva"]:+.2f}' for v in train[MIXED][0]) + '). Silencing APL does not restore musty '
          'alone, it un-sparsens everything, so (c) shows APL is NECESSARY for the masking and does not show the '
          'recovery is odour-specific'),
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
for key, name, claim, falsifier in REGISTERED:
    ok, falsified, detail = got[key]
    print(f'{"FALSIFIED" if falsified else "PASS" if ok else "FAIL":10s}({key}) {name}: {detail}')
    if falsified:
        print(f'          falsifier met: {falsifier}')


# every figure this file publishes, pinned: these fail if the number moves, not if it merely drifts in spirit
assert (len(b.groups['APL']), len(kc)) == (2, 5177) and syn(kc, b.groups['APL'])[0] == 116878
assert (apl_syn, apl_edges) == (-98654, 5194) and (N_F, N_M, len(alpn)) == (290, 209, 594)
assert (N_KC['musty'], N_KC['fruity']) == (81, 208), 'the FIXED probe-at-80-Hz sets odor_values() scores against'
assert [int(alone[m].sum()) for m in (M_LOW, M_MID, M_HI, MATCHED)] == [23, 109, 156, 166], 'musty alone'
assert keeps(M_LOW, F_HI) == (1, 23) and keeps(M_MID, F_HI) == (55, 109) and keeps(M_HI, F_HI) == (103, 156)
assert keeps(M_LOW, 150.0) == (1, 23) and keeps(M_MID, 150.0) == (34, 109), 'the ladder against a louder fruity'
assert [round(pct(m, f)) for m, f in same] == [50, 65, 45] and 19 <= spread <= 21, 'ratio 1.00 at three levels'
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
assert [round(x, 2) for x in mv(f'musty {MATCHED:.0f} alone (matched dose)')] == [-0.94] * 3, 'the matched dose'
assert [h[0] for h in train[ALONE][1]] == [20, 24, 18] and [h[0] for h in train[MIXED][1]] == [2, 2, 2]
assert [h[0] for h in train[OFF_ALONE][1]] == [35, 38, 29] and [h[0] for h in train[OFF][1]] == [33, 34, 28]
assert [round(v['vinegar'], 2) for v in train[OFF][0]] == [-0.39] * 3, 'APL off teaches vinegar, not in the air'
assert [round(v['vinegar'], 2) for v in train[MIXED][0]] == [-0.09] * 3, 'APL on, the same spill is much smaller'
assert 0.07 < cost_on < 0.09 and 1.0 < cost_off < 1.2, '(c) matched within each APL condition'
for _m, _f in ((M_LOW, F_HI), (M_MID, F_HI)):
    _r = 100 * heard[_m, _f, True][1] / (heard[_m, 0.0, True][1] + heard[0.0, _f, True][1])
    assert 80 <= _r <= 92, ('the antennal lobe barely compresses the mixture', _m, _f, _r)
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
CAND = ((0.5, 0.0), (OVERSHADOW_RATIO, 0.0), (OVERSHADOW_RATIO, OVERSHADOW_MIN_HZ),
        (OVERSHADOW_RATIO, 30.0), (0.25, 30.0))
val = valence.load()
hz = lambda r, t: float(r[b.groups[t]].max())


def pair(w):
    """The lab's OWN reader, so the counts below are the shipped line's: World.smell_pair, each smell as the
    louder antenna's receptor rate in Hz. ratio=1.0 takes the gate off, so `gated` can sweep it."""
    return w.smell_pair(ratio=1.0)


def gated(p, ratio, floor):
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
# are not: when the ratio is lopsided in the shipped scene the quiet smell never reaches 20 Hz, so a line gated
# on "the quiet one is at least 20 Hz" could never display at all.
gate = [p for p, _ in loop.get('feast', []) if gated(p, OVERSHADOW_RATIO, 0.0)]
quiet, loud = (float(round(np.median([p[k] for p in gate]))) for k in (3, 1))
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

# the shipped line's own count, and which of its two branches the shipped scenes can actually show
shown = [p for p, t in loop.get('feast', []) if gated(p, OVERSHADOW_RATIO, 0.0) and any(t)]
mask_branch = [p for p in shown if p[3] >= OVERSHADOW_MIN_HZ]
print(f'\n    THE SHIPPED LINE (lab.overshadow_line: two smells, ratio <= {OVERSHADOW_RATIO}, a teaching signal '
      f'on) shows in {len(shown)} of\n    {len(loop.get("feast", []))} chunks of feast '
      f'({100 * len(shown) / max(len(loop.get("feast", [])), 1):.1f}%) and in 0 of the other seven shipped scenes, '
      f'which cannot put two\n    smells on her at once at all. Of those {len(shown)} showings, '
      f'{len(mask_branch)} take its MASKING branch (the quiet smell at or over\n    '
      f'{OVERSHADOW_MIN_HZ:.0f} Hz, where it has Kenyon cells to lose) and {len(shown) - len(mask_branch)} take '
      f'its THRESHOLD branch. A player has to place the two\n    sources 3-4 cells apart by hand to see the '
      f'registered prediction, and the line says which of the two it is showing, every time.')
print('    the line at the median shipped pair reads:\n      '
      + re.sub(r'\[/?[^\]]*\]', '', overshadow_line('fruity', loud, 'musty', quiet)))

assert [round(geo[n], 1) for n, _ in SCENES] == [0.0, 0.0, 0.0, 0.0, 0.0, 148.2, 0.0, 0.0], 'only feast, and learn'
assert geo['learn'] == 0.0, "'learn' holds both odours and NOT ONE cell smells both: the piles are 25 apart"
assert len(loop) == 1 and len(loop['feast']) == 7200 and sum(p is not None for p, _ in loop['feast']) == 1059
assert len(shown) == 449 and mask_branch == [], 'the shipped scenes only ever show the threshold branch'
assert (quiet, loud) == (9.0, 64.0) and int(g_alone.sum()) == 0 and int(g_mix.sum()) == 184, 'the median pair'
assert [round(v['musty'], 2) for v in g_val] == [0.0] * 3 == [round(v['musty'], 2) for v in a_val], \
    'at the median shipped pair the quiet smell learns nothing with the loud one OR without it'
assert [round(v['fruity'], 2) for v in g_val] == [-0.62, -0.64, -0.67], 'while the loud one is taught'
assert int(alone[20.0].sum()) == 8 and keeps(20.0, F_HI) == (0, 8) and int(alone[10.0].sum()) == 0, \
    'OVERSHADOW_MIN_HZ sits where musty first has Kenyon cells of its own'
assert [thresh['musty', h] for h in THRESH] == [0, 0, 1, 8, 17, 23], 'musty alone, the quiet end of the ladder'
assert [thresh['fruity', h] for h in THRESH] == [0, 2, 7, 25, 59, 82], 'fruity alone - NOT the same threshold'
assert [round(v['fruity'], 2) for v in rev_val] == [0.0] * 3, 'the reverse arm: the quiet smell again learns 0'
assert [round(v['musty'], 2) for v in rev_val] == [-0.75, -0.75, -0.69], 'while the loud one is taught'
print(f'\novershadow (e) OK: the line shows in {len(shown)} of 7,200 chunks of feast and never in the other seven '
      f'scenes;\nin the shipped scenes the quiet smell NEVER clears {OVERSHADOW_MIN_HZ:.0f} Hz at a lopsided '
      'ratio, so only its threshold branch is reachable without hand-placed food.')
