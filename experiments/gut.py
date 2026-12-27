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
