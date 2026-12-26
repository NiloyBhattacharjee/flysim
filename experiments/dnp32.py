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

REGISTERED BELOW, BEFORE ANY MEASUREMENT OF MY OWN. Clauses (a)-(c) are fixed in this commit; nothing is measured
in it. The bars are the ones registered here and do not move afterwards, whatever the numbers turn out to be; if
a clause fails, the failure is the deliverable. Three arms are NOT registered predictions but controls this file
owes anyway, and they are marked as unregistered where they print: the side-of-origin arm (left antenna against
right), the ranked-drive arm that says which inputs actually carry DNp32 under musty, and the DN-level
convergence count that keeps Dolan's neuropil figure honest. A player-facing readout ships only if it is first
MEASURED REACHABLE in the shipped scenes; if it cannot show, the negative ships instead.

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
