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
