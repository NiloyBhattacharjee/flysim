"""Does the SHIPPED LOOP ever let her take the bite experiments/laced.py says the wiring grades?

laced.py measured MN9. It drove lab.World.senses()' own gain curve into the game's brain and read bite
fractions: 8.8% / 28.1% / 60.8% of 50 ms chunks carry a bite at hunger 0.70 / 0.85 / 1.00, clean sugar 99%.
IT NEVER RAN World.react. That is a different question and it is the one that decides whether a player sees
any of this, because lab.py:799 read

    food_here = [p for p in [self.fly] + self.around() if self.here(p) and self.items[p][0] != 'bitter']

- a list comprehension that took laced food out of the set she may bite BEFORE her brain was consulted. With
that filter in place the veto a player saw was Python and not MN9, and no MN9 rate could change it.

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
  * THE FILTER WAS THE WHOLE VETO. Run against lab.py as it stood before the change - five hungers from 1.00
    down to 0.20 on the first block, 0.85 and 0.50 on the second, poison alone, and hunger left free - EVERY
    ARM READ 0 of 16 RUNS. Not one bite of poison was possible in the shipped game at any MN9 rate. (To
    reproduce: put `and self.items[p][0] != 'bitter'` back in the comprehension at lab.py's food_here.)
  * WITH THE FILTER GONE THE LOOP CARRIES WHAT MN9 GRADES, and a player sees it: poison under her and sugar
    beside it, she bites the poison in 15 of 16 runs at hunger 1.00 and 16 of 16 on a second block, 7 and 9
    of 16 at 0.85, 4 of 16 at 0.70. Graded, and in the same direction laced.py found in MN9 alone.
  * AND THE LOOP HAS NO FLOOR EITHER, which is laced.py clause (c)'s failure surviving into the game: at
    hunger 0.50 she bit in 0 of 16 on the first block and 2 of 16 on the second. Not "rare at low hunger but
    never" - rare, and not never.
  * THE NEGATIVE, AND IT IS HALF OF WHAT SHIPPED: POISON ALONE IS NEVER BITTEN. 0 of 16 runs at hunger 1.00
    and at 0.50, on both blocks, and MN9 cleared FEED_HZ in 0.00% of chunks in all 64 runs. That is NOT the
    loop refusing: without sugar MN9 has no excitatory drive at all, so there is nothing for poison to brake.
    The laced state needs BOTH tastes, which is why the line this file backs says "with food under it".
  * THE RETREAT DOES NOT PRE-EMPT THE BITE. flee_bitter fired in 16 of 16 runs at every hunger tried - she
    does walk off the poison - and at hunger 1.00 she bit it anyway in 15 of 16. They interleave.
  * THE POISON-FIRST RULE IN react() IS LOAD-BEARING AND THIS FILE SAYS SO RATHER THAN HIDING IT. With the
    piles swapped (sugar under her, poison beside - laced.py's own placement) the bite still lands on the
    poison, 16 of 16 runs at hunger 1.00 on both blocks; with `food_here[0]` left in plain order it would be
    the sugar and that arm would read 0 of 16 by construction, not by biology.
THE MN9 COLUMN IS NOT laced.py's. It reads lower here (42% / 19% of chunks at hunger 1.00 against laced.py's
60.8%) and it should: laced.py holds one drive on for 5 s, and this loop lets her walk off the cell, finish a
pile, and sit in taste_pause. Same quantity, different condition, and neither is the other's check.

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


def run(seed, hunger, sugar=True, pin=True, secs=SECS, on_sugar=False):
    """One run of the shipped loop. Returns (bites of poison, bites of anything else, events, MN9 chunks over
    FEED_HZ). That last one is laced.py's own unit read inside the loop, and it is what separates "the loop
    blocked a bite the brain ordered" from "the brain never ordered one".

    Set up the way a PLAYER sets it up: the poison brush under her and, by default, sugar in the next cell, so
    contact() returns both tastes and senses() produces the laced drive itself. Nothing here re-implements the
    game: every decision is World.react's and every step is World.step's."""
    random.seed(seed)                                      # the stdlib stream World.wander and take_off roll on
    _seed(seed)                                            # and the brain's own Poisson stream
    b.rest()
    w = World()
    w.hunger, w.thirst, w.protein_hunger = hunger, THIRST_START, 0.0
    fx, fy = w.fly
    w.place(fx, fy, 'sugar' if on_sugar else 'bitter')
    if sugar:
        w.place(fx + 1, fy, 'bitter' if on_sugar else 'sugar')
    hurt, budget, seen, fired = 0.0, 0.0, set(), 0
    bit = {'bitter': 0, 'other': 0}
    for _ in range(int(secs * 1000 / CHUNK_MS)):
        if pin:
            w.hunger = hunger                              # hold the condition, as laced.py holds the drive
        rates = b.live_step(w.senses(), CHUNK_MS)
        eat, run_hz = b.type_rate(rates, 'MN9'), b.type_rate(rates, 'DNp01')
        fired += eat >= FEED_HZ                            # laced.py's unit, read inside the loop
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
    return bit['bitter'], bit['other'], seen, fired / int(secs * 1000 / CHUNK_MS)


def survey(hunger, seeds=BLOCK, **kw):
    r = [run(s, hunger, **kw) for s in seeds]
    return (np.array([x[0] for x in r]), np.array([x[1] for x in r]), [x[2] for x in r],
            np.array([x[3] for x in r]))


print(f'THE SHIPPED LOOP, {len(BLOCK)} seeded runs of {int(SECS * 1000 / CHUNK_MS)} chunks each per row, poison '
      f'under her and sugar beside it.\nA run "bites poison" if World.react put a unit of the bitter pile into '
      f'her crop - not if MN9 fired.')
print(f'{"hunger":>8}{"":<26}{"runs biting poison":>18} {"poison/run":>11} {"other/run":>10} {"MN9 over bar":>13}  events')
rows = {}
for h in (1.00, 0.85, 0.70, 0.50, 0.20):
    for blk in (BLOCK, BLOCK2) if h in (1.00, 0.85, 0.50) else (BLOCK,):
        rows[h, blk] = pois, other, evs, mn9 = survey(h, blk)
        tag = '' if blk is BLOCK else f'  second block {blk[0]}-{blk[-1]}'
        print(f'{h:>8.2f}{tag:<26}{int((pois > 0).sum()):>8} of {len(pois):<7} {pois.mean():>11.1f} '
              f'{other.mean():>10.1f} {mn9.mean():>12.1%}  {", ".join(sorted({e for s in evs for e in s})) or "-"}')

print(f'\nPOISON ALONE, no sugar in reach - the state the poison brush produces on its own, and the one laced.py '
      f'never drove. THIS IS THE NEGATIVE HALF OF THE RESULT:')
for h in (1.00, 0.50):
    for blk in (BLOCK, BLOCK2):
        rows['alone', h, blk] = pois, _, _, mn9 = survey(h, blk, sugar=False)
        print(f'   hunger {h:.2f}, seeds {blk[0]}-{blk[-1]}: bites poison in {int((pois > 0).sum())} of '
              f'{len(pois)} runs, and MN9 cleared {FEED_HZ:.0f} Hz in {mn9.mean():.2%} of chunks')
print(f'   -> THE LOOP IS NOT WHAT STOPS HER THERE AND THE LINE MUST NOT SAY IT IS: her mouth never fires, '
      f'because\n      without sugar MN9 has no excitatory drive to brake. Poison on its own is not a decision '
      f'she makes.')

print(f'\nTHE PILES SWAPPED - sugar under her, poison beside it, which is laced.py\'s own placement. This also '
      f'measures how\nmuch of the headline the POISON-FIRST RULE in react() is doing: here the poison is NOT '
      f'the cell under her mouth,\nso without that rule `food_here[0]` would be the sugar and these counts '
      f'would be 0 by construction.')
for h in (1.00, 0.85):
    for blk in (BLOCK, BLOCK2):
        rows['swap', h, blk] = pois, other, _, mn9 = survey(h, blk, on_sugar=True)
        print(f'   hunger {h:.2f}, seeds {blk[0]}-{blk[-1]}: bites poison in {int((pois > 0).sum())} of '
              f'{len(pois)} runs, {pois.mean():.1f} poison and {other.mean():.1f} other bites a run, MN9 over '
              f'the bar in {mn9.mean():.1%} of chunks')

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
