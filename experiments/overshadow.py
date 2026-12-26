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

REGISTERED BELOW, BEFORE ANY MEASUREMENT OF MY OWN. Clauses (a)-(d) are fixed in this commit; nothing is measured
in it. Each has a falsifier that can actually happen. A fifth arm, the matched-dose control, is NOT a registered
prediction but a control the pilot did not run and this file must: the masking has to be shown specific to a
MIXTURE and not to "a second loud input arrives and takes the Kenyon-cell budget". The same total receptor drive
(cells x Hz) is therefore delivered as MORE MUSTY instead of as fruity, and if a louder musty costs musty's own
Kenyon cells just as much, then this finding is about the budget and not about two smells - and this file says so
in those words.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\overshadow.py
"""
# Each clause: what it predicts, and what would falsify it. To be measured on FastBrain(fix_smell=True,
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

for _k, _n, _c, _f in REGISTERED:
    print(f'({_k}) {_n}: {_c}\n      FALSIFIED IF {_f}')
print('\nPREDICTION OF THIS MODEL, unverified in adult Drosophila. Registered; not yet measured.')
