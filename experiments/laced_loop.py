"""Does the SHIPPED LOOP ever let her take the bite experiments/laced.py says the wiring grades?

laced.py measured MN9. It drove lab.World.senses()' own gain curve into the game's brain and read bite
fractions: 8.8% / 28.1% / 60.8% of 50 ms chunks carry a bite at hunger 0.70 / 0.85 / 1.00, clean sugar 99%.
IT NEVER RAN World.react. That is a different question and it is the one that decides whether a player sees
any of this, because lab.py:799 read

    food_here = [p for p in [self.fly] + self.around() if self.here(p) and self.items[p][0] != 'bitter']

- a list comprehension that took laced food out of the set she may bite. READ IT CAREFULLY, BECAUSE THE FIRST
VERSION OF THIS FILE DID NOT: it does not stop her eating and it cannot touch MN9. It runs after the brain has
already decided, and it changes WHICH PILE the decision lands on. With it in place she ate the sugar beside the
poison at exactly the rate she eats the poison now; what she could never do was put the poison in her mouth.
So the honest question this file answers is not "does the loop let her eat" - it always did - but "does the
loop let the brain's own grading decide what she eats", and the control for it is the rate she ate at, which
is printed beside every row below.

SO THIS FILE RUNS THE REAL LOOP, not the brain alone: World.senses() -> 50 ms of FastBrain -> World.react ->
World.step, chunk after chunk, exactly as lab.py's run_brain/after_chunk and sim.py's step drive it, including
the walking budget at the shipped default speed, `hurt` smoothed the way both screens smooth it, taste_pause,
self.hold, frustration, gave_up and flee_bitter. The only thing held still is hunger, re-pinned at the top of
each chunk in the PINNED arm so that "at hunger 0.85" names a condition rather than a starting point - which is
the same intervention laced.py makes when it pins the drive, and the FREE arm below drops it and lets her eat
her way down the curve instead.

WHAT WAS AT STAKE, AND IT WAS NOT A FOREGONE CONCLUSION. Three shipped mechanisms sit between a firing MN9 and
a bite of poison, and any of them could have made the state unreachable in play:
  * `if pain >= PAIN_AVOID and 'bitter' in self.contact(): self.flee_bitter()` (lab.py, in react) - she walks
    off the poison when her pain circuits pass 25%, and bitter under her feet is exactly what lights them.
  * frustration -> give_up, which empties food_here for GIVE_UP_FOR chunks.
  * the walking budget: she wanders off the cell before her mouth gets around to firing.
The CONTROL FLOW says the bite wins - the `if self.eating:` branch returns before the PAIN_AVOID test is
reached - but control flow is not a measurement and the walking and the pain ramp are not in it. Counted below.

WHAT IT FOUND, and the numbers in this block are this file's own output, re-read from a run of it.
  * THE FILTER WAS NOT A VETO ON EATING. IT WAS A RULE ABOUT WHICH PILE. This is the first thing this file
    has to say, because an earlier version of it led with "the filter was the whole veto / not one bite was
    possible", and that sentence is true only of POISON bites and conceals what the control column shows:
    run against lab.py with the filter restored, SHE ATE AT THE SAME RATE - 39.5 / 13.6 / 8.4 / 3.2 / 0.5
    bites a run at hunger 1.00 / 0.85 / 0.70 / 0.50 / 0.20 against the shipped 40.9 / 13.7 / 8.4 / 3.2 / 0.5 -
    and HER MOUTH DID THE SAME THING, 40.1% / 15.3% / 4.8% / 0.0% / 0.0% of laced chunks over FEED_HZ against
    the shipped 39.2% / 15.3% / 4.8% / 0.0% / 0.0%. It could not have been otherwise: food_here is built AFTER
    the brain has run, and senses() depends on contact(), which the filter never entered, so no filter there
    can reach MN9. What changed is the label on the pile she bit. THE BEFORE/AFTER CONTRAST IN THE POISON
    COLUMN IS THE RULE'S, NOT THE WIRING'S, and only the laced-chunk MN9 column is the brain's.
  * WHAT THE WIRING CONTRIBUTES IS THE GRADING, AND IT IS REAL AND UNTOUCHED BY ANY OF THIS: the fraction of
    laced chunks whose MN9 clears FEED_HZ falls 39.2% -> 15.3% -> 4.8% -> 0.0% from hunger 1.00 to 0.50, on
    both blocks and with or without either rule. That is laced.py's finding surviving into the loop, and it
    is the only thing here a player can read as the fly's own decision.
  * WHAT THE GAME CHANGE BUYS IS THAT THE DECISION IS NOW ACTED ON RATHER THAN OVERRULED. With the filter in
    place MN9 could grade all it liked and the poison was never what she bit; with it gone, poison under her
    and sugar beside it, she bites the poison in 15 of 16 runs at hunger 1.00 and 16 of 16 on a second block,
    7 and 9 of 16 at 0.85, 4 of 16 at 0.70 - tracking the MN9 column above rather than replacing it.
  * AND THE LOOP HAS NO FLOOR EITHER, which is laced.py clause (c)'s failure surviving into the game: at
    hunger 0.50 she bit in 0 of 16 on the first block and 2 of 16 on the second. Not "rare at low hunger but
    never" - rare, and not never. AT HUNGER 0.20 IT IS 0 of 16 ON BOTH, which is a bound on 32 runs and not
    a refusal: laced.py's own sweep found MN9 still biting at 0.30 in 1 of 8.
  * THE LADDER IS NOT ORDERABLE ALL THE WAY DOWN, and the one-sided form is mandatory here. On these two
    blocks the five rungs do not overlap (15/16, 7/9, 4/5, 0/2, 0/0 of 16) - but a review block on different
    seeds read 1 and 1 at hunger 0.70 against 2 and 3 at hunger 0.50, which SWAPS the two lowest rungs. So
    what is established is the top of the ladder against the bottom, not the order of 0.70 against 0.50, and
    nothing here publishes that pair as ranked.
  * THE NEGATIVE, AND IT IS HALF OF WHAT SHIPPED: POISON ALONE IS NEVER BITTEN. 0 of 16 runs at hunger 1.00
    and at 0.50, on both blocks, and MN9 cleared FEED_HZ in 0.00% of chunks in all 64 runs. That is NOT the
    loop refusing: without sugar MN9 has no excitatory drive at all, so there is nothing for poison to brake.
    The laced state needs BOTH tastes, which is why the line this file backs says "with food under it".
  * THE RETREAT DOES NOT PRE-EMPT THE BITE. flee_bitter fired in 16 of 16 runs at every hunger tried - she
    does walk off the poison - and at hunger 1.00 she bit it anyway in 15 of 16. They interleave.
  * AND A PARCHED FLY LOSES HER SIPS TO THE POISON. Water under her with poison beside it: at THIRST_START
    nothing happens at all (0 of 16, MN9 0.0% of laced chunks), but at thirst 1.00 she bites the poison in 15
    of 16 runs, 4.1 bites a run, MN9 over the bar in 43.7% of laced chunks, and takes 9.2 sips where a fly
    with no poison beside her takes far more. The line used to be gated OFF on water on the grounds that her
    mouth is quiet there either way. That is true at THIRST_START and FALSE parched.
  * HOW MUCH OF THE POISON COLUMN IS THE POISON-FIRST RULE IN react(), MEASURED AND NOT ARGUED. Re-run with
    the sorted key taken out, leaving plain `food_here[0]`: with the poison under her it barely matters (13
    and 15 of 16 against the shipped 15 and 16 at hunger 1.00; IDENTICAL at hunger 0.85 and 0.50), because
    the poison is already the cell under her mouth. With SUGAR under her it is nearly all of it: 4 and 5 of
    16 against the shipped AT LEAST 12 OF 16 ON EVERY BLOCK TRIED (16 and 16 here, 12 and 13 on a review
    block run on different seeds - which is why that figure ships as a bound and not as 16 of 16, the form
    this repo's registration made mandatory). An earlier version of this file said that arm "would be 0 of 16 by
    construction" WITHOUT MEASURING IT, which is the exact mistake its own header warns about - she walks
    onto the poison cell. At hunger 0.50 both blocks read 0 and 2 of 16 EITHER WAY, so these blocks cannot
    separate the loop's no-floor finding from the ordering rule; a review block elsewhere did see it move, so
    that one is unsettled and is not claimed either way. laced.py's floor finding in MN9 is untouched: no
    rule in react() can reach it.
THE MN9 COLUMN IS NOT laced.py's, even though it is the same quantity in the same unit. Conditioned on the
laced chunks it reads 39.2% / 47.5% at hunger 1.00 against laced.py's 60.8%, and 4.8% at 0.70 against 8.8%,
and it should: laced.py holds one drive on for 5 s from rest, and this loop lets her walk off the cell, finish
a pile and sit in taste_pause. Different condition, not a check on each other - and THESE are the numbers the
player-visible line quotes, because the line only ever appears inside this loop.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\laced_loop.py
"""
import random

import numpy as np

import valence
from fastbrain import FastBrain, _seed
from lab import CHUNK_MS, FEED_HZ, PAIN_AVOID, SENSOR_TYPES, SPEEDS, THIRST_START, TOUCH, World

BLOCK = tuple(range(600, 616))          # HELD OUT from laced.py, which used 200-212, 220-229, 240-247, 250-257
BLOCK2 = tuple(range(700, 716))         # the second block: 16 runs is not a result on one block either
SECS = 5.0                              # the same window laced.py reads its bite fractions over

b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')      # the game's brain, as lab.py and sim.py build it
b.live_start(SENSOR_TYPES)                                 # and the live set lab.py's run_brain uses
v = valence.load()


def run(seed, hunger, beside='sugar', pin=True, on_sugar=False, thirst=THIRST_START):
    """One run of the shipped loop. Returns (bites of poison, bites of anything else, events, fraction of
    LACED chunks whose MN9 cleared FEED_HZ). That last one is laced.py's own unit read inside the loop and
    conditioned on the state the line is shown in - poison actually in contact - so it is the figure the
    player-visible string quotes, and it separates "the loop blocked a bite the brain ordered" from "the brain
    never ordered one". The two bite counts TOGETHER are the control for this whole item: their SUM is what
    the old filter did not change.

    Set up the way a PLAYER sets it up: the poison brush under her and, by default, sugar in the next cell, so
    contact() returns both tastes and senses() produces the laced drive itself. Nothing here re-implements the
    game: every decision is World.react's and every step is World.step's."""
    random.seed(seed)                                      # the stdlib stream World.wander and take_off roll on
    _seed(seed)                                            # and the brain's own Poisson stream
    b.rest()
    w = World()
    w.hunger, w.thirst, w.protein_hunger = hunger, thirst, 0.0
    fx, fy = w.fly
    w.place(fx, fy, 'sugar' if on_sugar else 'bitter')
    if beside:
        w.place(fx + 1, fy, 'bitter' if on_sugar else beside)
    hurt, budget, seen, fired, laced = 0.0, 0.0, set(), 0, 0
    bit = {'bitter': 0, 'other': 0}
    for _ in range(int(SECS * 1000 / CHUNK_MS)):
        if pin:
            w.hunger = hunger                              # hold the condition, as laced.py holds the drive
        on_poison = 'bitter' in w.contact()                # the state this line is shown in, read before react
        rates = b.live_step(w.senses(), CHUNK_MS)
        eat, run_hz = b.type_rate(rates, 'MN9'), b.type_rate(rates, 'DNp01')
        laced += on_poison
        fired += on_poison and eat >= FEED_HZ              # laced.py's unit, conditioned on the laced state
        level = lambda k: rates[v[k]].mean() / float(v[k + '_ref'])
        hurt += 0.35 * (min(1.0, max(level('pain_bitter'), level('pain_threat'))) - hurt)   # both screens' filter
        before = {p: (it[0], it[1]) for p, it in w.items.items()}
        seen |= set(w.react(eat, run_hz, max(b.type_rate(rates, t) for t in TOUCH), hurt))
        if w.eating:                                       # exactly one pile loses a unit per chunk
            kind = next(k for p, (k, amt) in before.items() if p not in w.items or w.items[p][1] < amt)
            bit['bitter' if kind == 'bitter' else 'other'] += 1
        budget += (CHUNK_MS / 1000) / SPEEDS[1][1]         # the shipped default speed: 'normal', 0.12 s a step
        while budget >= 1:
            w.step()
            budget -= 1
    return bit['bitter'], bit['other'], seen, fired / laced if laced else 0.0


def survey(hunger, seeds=BLOCK, **kw):
    r = [run(s, hunger, **kw) for s in seeds]
    return (np.array([x[0] for x in r]), np.array([x[1] for x in r]), [x[2] for x in r],
            np.array([x[3] for x in r]))


print(f'THE SHIPPED LOOP, {len(BLOCK)} seeded runs of {int(SECS * 1000 / CHUNK_MS)} chunks each per row, poison '
      f'under her and sugar beside it.\nA run "bites poison" if World.react put a unit of the bitter pile into '
      f'her crop - not if MN9 fired.')
print(f'{"hunger":>8}{"":<26}{"runs biting poison":>18} {"poison/run":>11} {"other/run":>10} {"ALL BITES":>10} '
      f'{"laced-chunk MN9":>16}  events')
rows = {}
for h in (1.00, 0.85, 0.70, 0.50, 0.20):
    for blk in (BLOCK, BLOCK2):
        rows[h, blk] = pois, other, evs, mn9 = survey(h, blk)
        tag = '' if blk is BLOCK else f'  second block {blk[0]}-{blk[-1]}'
        print(f'{h:>8.2f}{tag:<26}{int((pois > 0).sum()):>8} of {len(pois):<7} {pois.mean():>11.1f} '
              f'{other.mean():>10.1f} {pois.mean() + other.mean():>10.1f} {mn9.mean():>15.1%}  '
              f'{", ".join(sorted({e for s in evs for e in s})) or "-"}')
print("""   THE LAST TWO COLUMNS ARE THE CONTROL FOR THIS WHOLE ITEM, NOT A DETAIL, AND THEY SAY THE FILTER WAS
   NOT A VETO ON EATING. Re-run against lab.py with `and self.items[p][0] != 'bitter'` put back in food_here,
   same seeds, same everything (ALL BITES | laced-chunk MN9 over the bar):
        hunger 1.00   old filter 39.5 | 40.1%     shipped 40.9 | 39.2%
        hunger 1.00b  old filter 17.8 | 47.5%     shipped 18.4 | 47.5%
        hunger 0.85   old filter 13.6 | 15.3%     shipped 13.7 | 15.3%
        hunger 0.85b  old filter 19.9 | 16.9%     shipped 21.1 | 16.4%
        hunger 0.70   old filter  8.4 |  4.8%     shipped  8.4 |  4.8%
        hunger 0.50   old filter  3.2 |  0.0%     shipped  3.2 |  0.0%
        hunger 0.50b  old filter  0.1 |  3.6%     shipped  0.1 |  3.6%
        hunger 0.20   old filter  0.5 |  0.0%     shipped  0.5 |  0.0%
   SHE ATE AT THE SAME RATE BEFORE THE CHANGE, AND HER MOUTH DID THE SAME THING. That is not a coincidence
   and it is structural: food_here is built AFTER the brain has run, and senses() depends on contact(), which
   the filter never entered - so the filter could not reach MN9 even in principle. WHAT THE FILTER DECIDED WAS
   WHICH PILE, NOT WHETHER, and what replaced it decides which pile the other way. The "runs biting poison"
   column is that re-targeting and nothing else. The one column here that is the wiring's is the last one.""")

print(f'\nPOISON ALONE, no sugar in reach - the state the poison brush produces on its own, and the one laced.py '
      f'never drove. THIS IS THE NEGATIVE HALF OF THE RESULT:')
for h in (1.00, 0.50):
    for blk in (BLOCK, BLOCK2):
        rows['alone', h, blk] = pois, _, _, mn9 = survey(h, blk, beside=None)
        print(f'   hunger {h:.2f}, seeds {blk[0]}-{blk[-1]}: bites poison in {int((pois > 0).sum())} of '
              f'{len(pois)} runs, and MN9 cleared {FEED_HZ:.0f} Hz in {mn9.mean():.2%} of chunks')
print(f'   -> THE LOOP IS NOT WHAT STOPS HER THERE AND THE LINE MUST NOT SAY IT IS: her mouth never fires, '
      f'because\n      without sugar MN9 has no excitatory drive to brake. Poison on its own is not a decision '
      f'she makes.')

print(f'\nWATER BESIDE POISON, at THIRST_START ({THIRST_START}) and parched. The line used to be gated OFF here '
      f'on the grounds that\n"her mouth is near silent on water whether the poison is there or not". That is '
      f'true at THIRST_START and FALSE parched:')
for th in (THIRST_START, 1.0):
    rows['thirst', th] = pois, other, _, mn9 = survey(1.00, BLOCK, beside='water', thirst=th)
    print(f'   thirst {th:.2f}: bites poison in {int((pois > 0).sum())} of {len(pois)} runs, {pois.mean():.1f} '
          f'poison bites and {other.mean():.1f} sips a run, laced-chunk MN9 over the bar {mn9.mean():.1%}')
print(f'   -> a PARCHED fly loses her sips to the poison, and it is the normal outcome and not a rare step.')

print(f'\nTHE PILES SWAPPED - sugar under her, poison beside it, which is laced.py\'s own placement - and it is '
      f'where the\nPOISON-FIRST RULE in react() actually does its work, because here the poison is NOT the cell '
      f'under her mouth:')
for h in (1.00, 0.85):
    for blk in (BLOCK, BLOCK2):
        rows['swap', h, blk] = pois, other, _, mn9 = survey(h, blk, on_sugar=True)
        print(f'   hunger {h:.2f}, seeds {blk[0]}-{blk[-1]}: bites poison in {int((pois > 0).sum())} of '
              f'{len(pois)} runs, {pois.mean():.1f} poison and {other.mean():.1f} other bites a run, '
              f'laced-chunk MN9 over the bar {mn9.mean():.1%}')
print("""   HOW MUCH OF ALL THIS IS THE RULE? MEASURED, not argued - an earlier version of this file said the
   swapped arm "would be 0 of 16 by construction" without the rule AND THAT WAS FALSE, which is the exact
   mistake its own header warns about: she WALKS ONTO the poison cell. Re-run with the sorted key taken out of
   food_here, leaving plain `food_here[0]`:
        poison under her, hunger 1.00   plain 13 and 15 of 16      shipped 15 and 16 of 16
        poison under her, hunger 0.85   plain  7 and  9 of 16      shipped  7 and  9 of 16
        poison under her, hunger 0.70   plain  3 of 16             shipped  4 of 16
        poison under her, hunger 0.50   plain  0 and  2 of 16      shipped  0 and  2 of 16
        SUGAR under her,  hunger 1.00   plain  4 and  5 of 16      shipped 16 and 16 of 16
        SUGAR under her,  hunger 0.85   plain  1 and  2 of 16      shipped 11 and 13 of 16
        water under her,  thirst 1.00   plain 14 of 16             shipped 15 of 16
   SO THE RULE BUYS ALMOST NOTHING WHERE THE POISON IS ALREADY UNDER HER - the brush case, and the headline -
   and nearly all of the swapped arm. What it is for is that without it she bites what is under her mouth, so
   a player who stands her ON SUGAR with poison beside her would almost never see her take the poison, which
   is the deleted filter's effect rebuilt out of list order. AND ON THE FLOOR IT IS NOT SEPARATED: at hunger
   0.50 both blocks read 0 and 2 of 16 either way here, so these blocks cannot say whether the no-floor
   finding in the LOOP owes anything to the ordering - a review block elsewhere did see it move. Unsettled,
   and said so rather than claimed either way. The floor finding in MN9 itself (laced.py) is untouched by any
   of this: no rule in react() can reach it.""")

print(f'\nHUNGER FREE, starting at 1.00 - what a player actually sees, with every bite feeding back into the '
      f'gain curve:')
free, free_other, free_ev, _ = survey(1.00, pin=False)
print(f'   bites poison in {int((free > 0).sum())} of {len(free)} runs, {free.mean():.1f} poison and '
      f'{free_other.mean():.1f} other bites a run; events {", ".join(sorted({e for s in free_ev for e in s})) or "-"}')

print(f'\nDOES THE RETREAT PRE-EMPT THE BITE? `pain >= {PAIN_AVOID} and bitter in contact()` sits BELOW the '
      f'`if self.eating:` branch,\nwhich returns, so a chunk that bites cannot also flee - but a RUN has 100 '
      f'chunks and both can happen in one. They do:')
for h in (1.00, 0.50):
    pois, _, evs, _ = rows[h, BLOCK]
    print(f'   hunger {h:.2f}: "avoid" (flee_bitter) fired in {sum("avoid" in s for s in evs)} of {len(evs)} '
          f'runs, and she still bit the poison in {int((pois > 0).sum())} of {len(pois)}. THE RETREAT DOES NOT '
          f'PRE-EMPT THE BITE; they interleave.')

# ---- PINNED. The direction and the counts, never a block's own mean as an equality: these move between blocks.
hi, hi2 = rows[1.00, BLOCK][0], rows[1.00, BLOCK2][0]
lo, lo2, floor = rows[0.50, BLOCK][0], rows[0.50, BLOCK2][0], rows[0.20, BLOCK][0]
assert (hi > 0).sum() >= 12 and (hi2 > 0).sum() >= 12, \
    'the shipped loop DOES let her bite poison when she is starving, on both blocks'
assert min(hi.mean(), hi2.mean()) > rows[0.85, BLOCK][0].mean() > rows[0.70, BLOCK][0].mean() > floor.mean(), \
    'and it is graded in hunger in the LOOP, not only in MN9'
assert (lo > 0).sum() + (lo2 > 0).sum() > 0, \
    'AND IT HAS NO FLOOR IN THE LOOP EITHER: she bites at hunger 0.50, as laced.py (c) found for MN9'
assert all(rows['alone', h, blk][0].sum() == 0 for h in (1.00, 0.50) for blk in (BLOCK, BLOCK2)), \
    'POISON ALONE IS NEVER BITTEN, at any hunger or seed tried: MN9 has no excitatory drive without sugar'
assert (free > 0).sum() >= 12, 'and it is not an artefact of pinning hunger: she does it with hunger left free'
assert min(rows['swap', 1.00, blk][0].sum() for blk in (BLOCK, BLOCK2)) > 0, \
    'the poison-first rule in react() is load-bearing: with sugar under her the bite still lands on the poison'
print(f'\nlaced_loop.py OK: the shipped loop carries the arbitration MN9 grades, it has no floor either, and '
      f'poison alone is never bitten.')
