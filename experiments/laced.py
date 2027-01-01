"""Hungry enough to eat the poison: does this connectome arbitrate sugar against bitter, graded by hunger?

Inagaki, Panse & Anderson 2014, "Independent, reciprocal neuromodulatory control of sweet and bitter taste
sensitivity during starvation in Drosophila" (Neuron 84:806-820, doi:10.1016/j.neuron.2014.09.032, PMID
25451195), report that starvation recruits two separate neuromodulatory pathways at different hunger levels:
from the abstract, "these pathways are recruited at increasing hunger levels, such that low-risk changes
(higher sugar sensitivity) precede high-risk changes (lower sensitivity to potentially toxic resources)". A
hungry enough fly eats food it knows is laced. (The citation comes from the brief that commissioned this
file. This machine is offline and nothing in this repository can check a DOI or a PMID, so it is quoted
provenance and not verified provenance.)

THE REPO ALREADY HAS THE INAGAKI RULE AND HAS NEVER MEASURED WHAT IT FEEDS. lab.World.senses() scales sugar
by `0.35 + 0.65 * hunger` and bitter by `1.0 - 0.5 * hunger` and cites Inagaki for it. That is the INPUT
half, and it is a LABELLED RULE this project invents: nothing here measures how hard a real GRN fires at a
real hunger. What has never been measured is the half DOWNSTREAM of it - whether MN9, the feeding motor
neuron, actually arbitrates the two, and whether the arbitration is graded in hunger or a step.

AND THE GAME CURRENTLY FORBIDS THE QUESTION. lab.py:799 is
    food_here = [p for p in [self.fly] + self.around() if self.here(p) and self.items[p][0] != 'bitter']
- a Python filter that removes laced food from the set she may bite, before her brain is consulted at all.
The veto a player sees is that list comprehension and not MN9. This file asks whether MN9 would carry the
decision if the filter were gone. IT SHIPS NO GAME CHANGE AND PROPOSES NONE: the build waits on this verdict,
because this project has twice been burned shipping before judging.

CAVEATS THAT COME BEFORE THE NUMBERS, and that ship before them anywhere a player reads
  * **SIGN IS A PREDICTION ON BOTH SIDES OF THIS COMPARISON, AND THAT IS THE LOUDEST CAVEAT HERE.** The pilot
    reports that NO bitter GRN in the panel has a known_nt - 26 of the 42 are PREDICTED serotonergic at mean
    confidence 0.50 and 16 cholinergic - and that LB3c has none either (24 ACh, 5 Glu, 3 5-HT, confidence
    0.46). Every clause below therefore rests on unmeasured signs at BOTH the sugar and the bitter end. That
    is why clause (d) exists and why it ships beside the headline rather than as a footnote: a sign arm is not
    a robustness check here, it is half the result. (To verify; see "the pilot", below.)
  * THE HUNGER GAIN CURVE AND THE 150 Hz FULL-STRENGTH DRIVE ARE LABELLED RULES (lab.World.senses, lab.STIM_HZ),
    like lab.SMELL_HZ and SAG's 40 Hz. WHAT IS WIRING IS EVERYTHING AFTER THE GRNs: whatever the two taste
    populations do to MN9 once they are firing. Every sentence in this file has to say which half it is in.
  * SEEDS ARE POISSON REPLICATES OF ONE BRAIN: one weight set, one sign assignment, N noise draws. 3/3 means
    "robust to this brain's noise", NEVER "robust across flies". Anything near a bar gets a second block, and a
    figure that moves between blocks ships as a ONE-SIDED BOUND ("has not passed X"), never as a point value
    and never as a two-sided range. This is not general caution: item B cost two rounds this week to three
    published maxima that were each one block wide, so the form is mandatory here from the first commit.
  * THE VENTRAL NERVE CORD IS NOT IN v783. MN9 itself IS in this dataset, so "the mouth bites" is a reading of
    a motor neuron and not of a leg - that much is legitimate. What happens after MN9 is not modelled at all,
    and no clause below claims a swallow, a rejection or any proboscis movement.
  * POPULATION SIZE IS NOT THE CONFOUND HERE, BY CONSTRUCTION. The pilot reports sugar LB3c at 32 cells
    against 42 bitter cells (LB1a 16 + LB1b 7 + LB1c 11 + LB1d 8). Item 32 spent a whole clause discovering
    that a 555-vs-35 comparison was mostly population size; 32 vs 42 cannot hide that. (To verify.)

THE METHOD FINDING THIS WHOLE FILE TURNS ON, AND THE REASON NO CLAUSE BELOW IS REGISTERED IN Hz.
A BITE IS ONE SPIKE. lab.py's threat_line docstring establishes it: MN9 is 2 cells read over a CHUNK_MS
window, so one spike reads FEED_HZ exactly and an empty chunk reads 0, which makes `eat >= FEED_HZ` over a
50 ms chunk mean EXACTLY "at least one MN9 spike in this chunk". The game's own unit of eating is therefore
the chunk, not the Hz.
Read the wrong way the headline arm looks like pure noise. The pilot reports the hunger-1.0 row as 11-25 Hz
over 13 seeds as a 1 s mean, with 6 of 13 over FEED_HZ: it straddles its own bar and a reader would correctly
call that a coin flip. Read in the game's own units - the fraction of 50 ms chunks in 5 s that carry a bite -
the pilot reports the same runs as 57-69%, tight and monotonic in hunger. SAME SIMULATION, SAME SEEDS,
DIFFERENT UNIT. A 1 s mean of a quantity whose own threshold is one spike destroys the signal by averaging
across the threshold; the chunk fraction is what the game actually does with MN9 and it is the honest unit.
SO: EVERY REGISTERED BAR BELOW IS A BITE FRACTION OVER 5 s, AND NO CLAUSE MAY BE REGISTERED IN Hz. Hz figures
may be PRINTED as context and are never a verdict.

THE PILOT THIS IS REGISTERED AGAINST (the neuroscientist's; NOT re-run in this commit, and not quotable as a
result until the measurement below has produced its own). Cells, from con783.npz: LB3c 32; LB1a 16, LB1b 7,
LB1c 11, LB1d 8 = 42 bitter. LB3c -> MN9 0 synapses; bitter -> MN9 0; bitter -> CB0553, MN9's go-cell, 0 - so
the veto, if it exists, is at least two hops and is not an inhibitory synapse onto the mouth. Rate-weighted
drive onto the busier MN9 cell, clean sugar -> sugar with bitter added: CB0553 +27009 -> +9535, CB0493
+13842 -> +970, DNge062 +12362 -> +561, DNge080 +6999 -> +556, while INHIBITION ALSO FALLS, DNge051
-14271 -> -8819 and CB0465 -12768 -> -685. If that reproduces, bitter brakes the mouth BY SWITCHING OFF MN9's
EXCITATORY DRIVERS AND NOT BY INHIBITING MN9, which is a mechanism claim worth its own section and is not
registered as a clause because it was not predicted in advance.
MN9 Hz surface (median of seeds 7-9), sugar rows x bitter columns 0/25/50/75/100/150 Hz: 46 -> 7/5/0/0/0/0;
106 -> 57/49/25/5/2/0; 132 -> 66/60/45/19/5/0; 150 -> 79/65/54/34/9/3; 400 -> 103/100/90/83/71/50.
On the game's own hunger axis, bite fractions over 5 s on 13 seeds: hunger 0.70 -> 6.7%/8.2%, range 4-14%;
0.85 -> 27.0%/29.9%, range 21-35%; 1.00 -> 62.7%/62.2%, range 57-69%; clean sugar 100%.
Controls at 75 Hz beside the same 132 Hz sugar (bite fraction, seeds 7-9): BM_Vib (37 cells) 100/100/100,
aPhM1 (25) 100/99/99, ORN_DM1 (68) 100/100/100, JO-FV (166) 99/99/98, LB2a-c (15) 100/100/100, and BM_Vib
spike-matched at 85 Hz 98/100/99 - against bitter's own 59/60/69.
EVERY ONE OF THOSE IS RE-MEASURED BELOW ON HELD-OUT SEEDS, the census and the synapse counts included, and
where my numbers differ from the pilot's the difference is PRINTED rather than quietly adopted.

HOW EVERY ARM IS RUN. FastBrain(seed=1, fix_smell=True, wiring='il3LN6') - the game's brain, which
brainproc.py builds the same way. Held-out seeds, each a Poisson replicate; the pilot used 7-9, so the judged
block here is a different one and every verdict that lands near its bar is re-run on a second block. A bite
fraction is read from the game's own loop unit: CHUNK_MS steps, a bite counted when the busier MN9 cell
clears FEED_HZ in that chunk, over 5 s. The taste drive is lab.World.senses()'s own gain curve at a stated
hunger with thirst at lab.THIRST_START, so the INPUT is the shipped rule exactly and not a reconstruction of
it.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\laced.py
"""
# REGISTERED BELOW, BEFORE ANY MEASUREMENT OF MY OWN IS IN THIS FILE. Clauses (a)-(d) are fixed in this commit
# and nothing is measured in it. THE BARS DO NOT MOVE AFTERWARDS, whatever the numbers turn out to be: a
# failed bar is a result, not a bug. Several arms the measurement owes are NOT registered predictions and will
# say so where they print - the re-measured census and synapse table, the mechanism behind the brake, the Hz
# surface, and the scene survey clause (c) leans on.
REGISTERED = [
    ('a', 'the arbitration is graded in hunger, not a step, and it is on the game\'s own gain curve',
     "driving lab.World.senses()'s own sugar and bitter gains at hunger 0.70, 0.85 and 1.00 (thirst at "
     'THIRST_START), the bite fraction over 5 s rises monotonically across the three, with NO OVERLAP '
     'between the 0.70 range and the 1.00 range over 13 seeds, and the hunger-1.00 mean is >= 40%',
     'the 0.70 and 1.00 ranges overlap in any seed pair, or the hunger-1.00 mean is under 25% - then this '
     'connectome does not carry a graded hunger-dependent arbitration and the claim is the rule alone'),
    ('b', 'it is bitter that does it, not bulk sensory drive',
     'BM_Vib, aPhM1, ORN_DM1, JO-FV and LB2a-c, each at 75 Hz beside the same 132 Hz sugar, leave the bite '
     'fraction at >= 90% in 3/3 and on a second block, where the 42 bitter GRNs at 75 Hz leave it far under',
     'any of the five halves the bite fraction - then the brake is bulk drive onto a busy mouth and "bitter" '
     'is the wrong name for it'),
    ('c', 'reachability: could a player ever see this, and does it stay off when she is fed',
     'over 100 chunks (5 s) of the loop condition, she takes >= 1 bite of laced food in >= 6 of 8 runs at '
     'hunger >= 0.85, and 0 bites in 8 of 8 runs at hunger <= 0.5',
     'she never bites at hunger >= 0.85, or she bites at all at hunger <= 0.5 - either way the graded claim '
     'is not a thing a player could be shown honestly'),
    ('d', 'the sign arm ships BESIDE the headline, not as a prediction',
     'with all 42 bitter GRNs made inhibitory - the arm the first caveat owes, since none of them has a '
     'known_nt - the brake CHANGES, and whatever it does is published next to the headline number at the '
     'same prominence, in the same units',
     'nothing: this clause registers a DUTY TO PUBLISH and not a direction. It is falsified only by the '
     'result being left out, or reported somewhere less prominent than the number it qualifies'),
]
# THE REACHABILITY CAVEAT, REGISTERED WITH (c) BECAUSE (c) IS MEANINGLESS WITHOUT IT. The pilot reports that
# NO standable cell in any of the 8 shipped scenes puts sugar and poison on her tongue at once - feast's
# nearest sugar-to-poison gap is 2 in Chebyshev distance where contact() reaches 1, and learn's is 25 - so
# THE SCENE THIS CLAUSE DESCRIBES DOES NOT EXIST YET. (To verify below; it is a survey of the shipped scenes,
# not a simulation.) (c) is therefore a CONDITIONAL reachability claim: it asks whether the loop would carry
# the decision if a scene put both tastes under her, and the loop condition is SIMULATED by placing both
# tastes on her tongue directly rather than by walking her into a scene that can do it. That is stated in the
# clause's own printed verdict, not only here. Building such a scene is a later item that this verdict
# decides; this file ships no game change.
#
# THREE TRAPS, each of which has already cost this project a round, written down before the code exists.
#   1. THE SIGN ARM MUST RUN FIRST. FastBrain.cut_edge and FastBrain.silence replace self.w with a COPY of
#      self.w0; once either has run, edits to w0 are silently ignored and a sign arm measures nothing while
#      looking perfectly reassuring. experiments/gut.py carries the guard and so must this file:
#      `assert b.w is b.w0, 'the sign arm has to run before anything silences a cell'`.
#   2. THREE SEEDS ARE NOT A RESULT. See the caveats: second block for anything near a bar, one-sided bounds
#      for anything the conclusion rests on.
#   3. SIGN IS A PREDICTION, LOUDLY AND IN THE HEADER. Not in a footnote, because both ends of the
#      comparison rest on it.

for _k, _n, _c, _f in REGISTERED:
    print(f'({_k}) {_n}:\n      {_c}\n      FALSIFIED IF {_f}')
print('\nNO CLAUSE ABOVE IS IN Hz. A bite is one MN9 spike in a 50 ms chunk (lab.py, threat_line), so the '
      'game\'s unit of\neating is the chunk and every bar is a bite fraction over 5 s; read as a 1 s mean '
      'the headline arm straddles its own\nthreshold and looks like noise. The hunger gain curve and the '
      '150 Hz drive are LABELLED RULES (lab.World.senses,\nlab.STIM_HZ); what is wiring is everything after '
      'the GRNs. NO bitter GRN and no LB3c cell has a measured\ntransmitter, so BOTH ends of this comparison '
      'rest on predicted signs - clause (d) is half the result, not a\nrobustness check. lab.py:799 filters '
      'laced food out before the brain is consulted, and this file ships no change\nto that: the game side '
      'is a later item this verdict decides. Registered; not yet measured.')
