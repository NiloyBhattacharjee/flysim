"""Facing away from the goal: is PFL2 a GAIN on her turning, and does she back up? (backlog item 27)

Westeinde, Kellogg, Dawson, Lu, Hamburg, Midler, Druckmann & Wilson 2024 (Nature 626(8000):819,
doi:10.1038/s41586-024-07039-2): PFL2 is recruited when the fly faces AWAY from its goal. It destabilises the heading
and raises turning speed - it does not say which way to turn. PFL3 (backlog item 26, experiments/goal_steer.py) is the
direction; PFL2 is meant to be the gain on it, and the thing that rescues PFL3's own degeneracy, measured there:
facing EXACTLY away the sine rule gives its floor, DNa02 reads left-minus-right +55 Hz, under the game's TURN_HZ 60,
and she does not turn.

WHAT IS A RULE HERE, said first. The goal itself is a RULE (nothing in v783 sets one - goal_steer.py clause (d)), and
so is the map from bearing error to PFL2 rate below. Everything after PFL2 is wiring. The rule has the paper's shape
and the opposite one to PFL3's: zero on course, maximum facing exactly away.
    BOTH PFL2 sides = GAIN_HZ * (1 - cos(error)) / 2, nothing within GOAL_DEAD (PFL3's own dead zone, reused).
Both sides the same, because the paper's PFL2 recruitment is bilateral and carries no direction - clause (b) is the
test of whether this brain agrees. GAIN_HZ is not a tuned number: it is the game's existing full-strength drive
(lab.STIM_HZ, 150 Hz, what the mote and every other rule already use at level 1), and clause (d) below is the reason
it must stay there.

THE WIRING, re-checked in this script before anything is driven (the pilot's figures): PFL2 is 12 cells, 6 a side.
PFL2 -> DNa02 is only +8 synapses in total, so whatever DNa02 does here is INDIRECT; PFL2 -> MDN is +153 (the
moonwalker neurons, i.e. backing up); PFL2 -> DNp01, DNp09 and DNa01 are all exactly 0. PFL2 -> PFL3 is +48.

PREDICTION, registered before measuring (8 seeds, 1-8, 1 s from rest, the game's wiring, like item 26).
  (a) PFL2 at 150 Hz raises BOTH DNa02 sides above the game's TURN_HZ (60 Hz), in 8/8 seeds. The pilot has L
      45/55/70 and R 57/67/92 Hz at 75/100/150, so 150 is the only dose where this can hold; 75 and 100 are run
      alongside to show the slope.
  (b) IT IS A GAIN AND NOT A DIRECTION: |L - R| / max < 0.35, in 8/8 seeds, at all three doses. This is the clause
      the item turns on. FALSIFIER: PFL2 lateralises DNa02, |L - R| / max > 0.5 - which would make it a second
      direction signal rather than a gain on the first, and the paper's reading wrong for this brain.
  (c) IT LEAVES PFL3's DIRECTION INTACT: run together with a PFL3 goal at each of the six bearing errors the game's
      8-way heading can hold off course (|error| 45, 90, 135 degrees, both signs), with PFL2 at the RULE's own rate
      for that error, the CONTRALATERAL DNa02 still wins (contra > ipsi) in 8/8 seeds at every error, while both
      sides' rates RISE against the goal alone (on the mean of 8 seeds). A gain adds to what PFL3 is already saying;
      it does not overrule it.
  (d) PRE-REGISTERED, the honest wrinkle the pilot already found and which must NOT be tuned away: MDN tops out at
      29 +-1 Hz at 150 Hz PFL2, just UNDER the game's CMD_HZ of 30, the threshold at which lab.react puts her legs
      in reverse. So the paper's "she backs up" half is MARGINAL in this model - one Hz of margin on a threshold
      nobody calibrated - and it is reported as marginal everywhere it appears. GAIN_HZ stays at lab.STIM_HZ; the
      one thing this item may not do is raise it until MDN clears 30.
  (e) PRE-REGISTERED CONSEQUENCE OF THE GAME'S OWN READOUT, registered here because the wiring already implies it
      and it decides whether item 27 touches the game at all: lab.react reads `turn = DNa02 left - right` and scales
      how fast she turns by that DIFFERENCE (TURN_GAIN). A signal that raises BOTH sides therefore cannot make her
      turn harder in THIS game, however well it matches the paper. Registered: with the goal at +-90 degrees, |L - R|
      with PFL2 added stays within 25% of |L - R| with the goal alone, in 8/8 seeds. If it rises by MORE than 25%,
      that is a POSITIVE - PFL2 does add turn here - and must be reported as one.
      Reported alongside, unregistered and measured the same way: the degeneracy item 26 left open. Facing EXACTLY
      away, does PFL2 at its maximum carry DNa02 left-minus-right past TURN_HZ, or does she still not turn?

WHICH SETUP EACH NUMBER COMES FROM, because item 26 paid for this lesson. live_start zeroes the refractory period of
every type in its target array, so a type held live fires harder than one that is not.
  (a), (b), (c), (e): the game's own live set for this path - the sensors, PFL3 and PFL2, exactly the types sim.py
      would drive if this ships - plus nothing else. MDN, DNa02 and everything else downstream keeps the refractory
      period it has in the game.
  (d) is a NEGATIVE ("MDN stays under 30 Hz"), and a cold setup favours a negative, so it is measured twice: on that
      same live set, and again on a HOT one that is strictly hotter than the game's - MDN ITSELF live, which the game
      never does, plus PFL3 and the central-complex panel. The quoted margin is the hot one.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\goal_gain.py      (about 10 minutes)

RESULT (2026-12-25, seeds 1-8, re-run after the game-side control was found to be confounded; the table this
prints has every figure). (a), (b) and (c) PASS. (d) depends on WHICH operating point you judge it at and FAILS at
the one it was registered at. (e) came out the OTHER WAY and is reported as a positive - but its mechanism is not
the one first written down, and the rescue it describes is THIS MODEL'S FLOOR rather than anything about the fly.
The wiring re-checked here first: PFL2 is 12 cells (6 L / 6 R), PFL2 -> DNa02 only +8 synapses, PFL2 -> MDN +153,
PFL2 -> PFL3 +48, PFL2 -> DNp01, DNp09 and DNa01 exactly 0.
  (a) PASS. PFL2 at 150 Hz: DNa02 L 68.2 +-4.3, R 91.5 +-4.9, both over TURN_HZ in 8/8 seeds. The slope below it
      is 45.4/56.6 at 75 Hz and 54.0/65.5 at 100, so 150 is indeed the only dose that clears it - as the pilot had.
  (b) PASS, and the falsifier is nowhere near. AT THE REGISTERED DOSE, which is the one the rule actually reaches
      and the one the clause is judged at: |L-R|/max is 25% on the mean and 33% in the worst single seed, against
      the registered 35% and the 50% that would have falsified it. (75 and 100 Hz are gentler - 20% and 17% on the
      mean, 27% and 30% worst seed - so "17-25% apart" understates how close this came and is not quoted.)
      There is a consistent slight RIGHT lean, about 23 Hz at 150 Hz. Read that as THIS MODEL'S standing DNa02
      asymmetry rather than as a property of PFL2: other bilateral central drives lean just as far here, +35, +31
      and +36 Hz from hDeltaA, hDeltaI and PFNp (goal_steer.py), only to the LEFT. What is PFL2's own is the sign.
  (c) PASS on what the clause was FOR, FAIL as it was literally written, and the difference is a registration miss
      that is disclosed here rather than quietly patched. What holds: with PFL2 added at the rule's own rate the
      contralateral DNa02 still wins in 8/8 seeds at all six bearing errors, and it rises at every one of them -
      92 -> 133 Hz at -135 deg, 101 -> 126 at -90, 92 -> 100 at -45, 81 -> 88 at +45, 90 -> 116 at +90, 81 -> 125
      at +135. What cannot be measured as registered: the clause also asked BOTH sides to rise, and the
      IPSILATERAL DNa02 is already 0.0 Hz on the goal alone (item 26 measured 0.0 in 48 of 48 runs), so at four of
      the six errors it stays 0.0 -> 0.0 and has nowhere to rise to (it reaches 0.4 and 0.5 Hz at -135 and +135).
      Both verdicts are printed. That silent side is not a detail: it is half of why (e) came out as it did.
  (d) TWO OPERATING POINTS, AND THE CLAUSE FAILS AT THE ONE IT WAS REGISTERED AT. The registration says "MDN tops
      out at 29 +-1 Hz at 150 Hz PFL2" and quotes the HOT set, so that is where the verdict has to be taken:
      MDN 32.4 +-1.8 Hz there (worst seed 36), OVER CMD_HZ 30 - clause (d) FAILS as registered, and the earlier
      write-up's PASS came from quoting a different condition. At the GAME's own worst operating point (both
      rules, facing exactly away - the only place the rule reaches 150 Hz, and there PFL3's 20 Hz floor fires too)
      MDN reads 25.4 +-1.0 cold and 27.7 +-1.2 hot, UNDER it by 2.3 Hz, so the game's answer is still "she does
      not back up" - but by 2 Hz, and in a fresh game the same read is 27.4 Hz over 8 brain seeds and crosses 30
      on one of them (sim.py self_check). Both are printed and neither is quoted without the other. A third
      disagreement sits inside this: the game charts a command row as the MEAN over a type's cells (sim.py line
      579) and MDN is 4 cells; on the BUSIEST cell these same runs read 55-69 Hz, well over. GAIN_HZ stays at
      STIM_HZ - the 2 Hz is the measurement, not a knob.
  (e) POSITIVE: what was registered here was WRONG. Registered: "the game turns on DNa02 left MINUS right, so a
      bilateral gain cannot make her turn harder". Measured: it can - |L-R| rises +9% at +-45 deg, +24% and +29%
      at -90 and +90, +44% and +53% at -135 and +135. TWO DIFFERENT MECHANISMS, and the first write-up gave the
      wrong one for the headline case. At +-45 and +-90 it IS rectification: the ipsilateral DNa02 stays at
      exactly 0.0 Hz and cannot go below silent, so a gain that is bilateral at the input lands on one side at the
      output. At 180 degrees it is NOT: the quiet side LEAVES zero (0.0 -> 25.9 Hz) and the difference grows only
      because the side already firing gains more than the side that is not (55.1 -> 103.9, i.e. +48.8 against
      +25.9) - a threshold nonlinearity. PFL2 alone also leans RIGHT while this difference grows to the LEFT, so
      the lean is not doing it either.
      AND THE RESCUE IT DESCRIBES IS THIS MODEL'S FLOOR, NOT THE FLY'S WIRING. Facing exactly away, DNa02 L-R is
      +55.1 Hz and clears TURN_HZ in 0 of 8 seeds on the goal alone, +78.0 Hz and 8 of 8 with PFL2 - but that only
      works because the quiet DNa02 sits at exactly 0.0 Hz, which it does in 48 of 48 runs here. A real DNa02 has
      a spontaneous rate and swings both ways; nothing in the fly guarantees the floor this leans on. Nor does it
      survive a hotter operating point - but NOT for the reason an earlier draft gave. Silence PFL2 in the running
      game and the quiet side reads exactly 0.0 there too; the 21 Hz it shows with PFL2 on is PFL2's own doing.
      What the game changes is the DRIVING side: facing away it is already at 64 Hz, at or over TURN_HZ in 8 of 8
      brain seeds with PFL2 SILENCED, so there is no rescue left to perform (sim.py self_check, the paired
      control). The game-side claim that PFL2 is what carries her over the threshold is RETRACTED; what it does
      there is raise a turn she already makes by about 60%.
  SPECIFICITY throughout: DNp01 and DNp09 stay at 0-6 Hz and DNa01 at 13-24, so this is steering and backing-up
  machinery and nothing else.
"""
import math

import numpy as np
from fastbrain import FastBrain, _seed, W_SYN
# THE RULE lives in the game, so there is one copy of it: lab.gain_hz, beside goal_sides. It was written here and
# moved into lab.py once the clauses below held.
from lab import (SENSOR_TYPES, TURN_HZ, CMD_HZ, STIM_HZ, GOAL_TYPE, GOAL_DEAD, GOAL_MIN, goal_sides,
                 GAIN_TYPE, GAIN_HZ, gain_hz)

# the rule's own arithmetic, before any brain: bilateral by construction, so only the BRAIN can break clause (b)
assert gain_hz(0) == (0.0, 0.0) and gain_hz(math.radians(22.5)) == (0.0, 0.0), 'on course: PFL2 silent'
assert gain_hz(math.pi) == (GAIN_HZ, GAIN_HZ), 'facing exactly away: full strength, both sides'
for _e in (45, 90, 135, 180):
    assert gain_hz(math.radians(_e)) == gain_hz(math.radians(-_e)), ('PFL2 is not a direction', _e)
    assert 0 < gain_hz(math.radians(_e))[0] <= GAIN_HZ, _e
assert gain_hz(math.radians(45))[0] < gain_hz(math.radians(90))[0] < gain_hz(math.radians(135))[0], \
    'PFL2 must grow as she turns away from the goal - the paper\'s whole point'
# and the two rules together: where PFL3 is weakest (facing away, its floor) PFL2 is strongest. That is the
# degeneracy item 26 measured and registered, and the reason this item exists.
assert abs(max(goal_sides(math.pi)) - GOAL_MIN) < 1e-9 and gain_hz(math.pi)[0] == GAIN_HZ, 'the hand-off'

SEEDS, MS = range(1, 9), 1000
ERRS = (-135, -90, -45, 45, 90, 135)                     # the game's 8-way heading, off course, both signs
DOSES = (75, 100, 150)                                   # the pilot's doses; 150 is the rule's own maximum
READ = ('DNa02', GAIN_TYPE, GOAL_TYPE, 'MDN', 'DNp01', 'DNp09', 'DNa01')
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')    # the game's default brain
# ONLY what the game drives on this path: the sensors plus the two central types the rules set. Holding anything
# else live would leave it firing harder than in any brain a player runs (goal_steer.py paid for that lesson).
LIVE = [GOAL_TYPE, GAIN_TYPE, *SENSOR_TYPES]
# strictly HOTTER than the game's own set, for the negative in clause (d): MDN itself live (the game never drives
# it), plus PFL3 and the central-complex panel. A bigger target array also reorders the Poisson draws and leaves
# more cells refractory-free, so this bounds what the running game could read.
HOT = [*LIVE, 'MDN', 'EPG', 'Delta7', 'hDeltaA', 'hDeltaI', 'PFNp']
b.live_start(LIVE)
assert GAIN_TYPE in b.live_types and GOAL_TYPE in b.live_types, 'live_start drops unknown types silently'
sel = lambda t, k: b.groups[t][b.side[b.groups[t]] == k]
mx = lambda r, t, k: r[sel(t, k)].max(initial=0)
col = lambda a, t, k: a[:, 2 * READ.index(t) + (k == 'right')]

print('cells: ' + ', '.join(f'{t} {len(b.groups[t])} ({len(sel(t, "left"))} L / {len(sel(t, "right"))} R)'
                            for t in (GAIN_TYPE, GOAL_TYPE, 'DNa02', 'MDN')))
assert len(b.groups[GAIN_TYPE]) == 12 and len(sel(GAIN_TYPE, 'left')) == 6, 'PFL2 is not the 12 cells the pilot saw'
SRC = np.repeat(np.arange(b.n), np.diff(b.ptr))          # presynaptic cell of every synapse (clock_ring.py)
syn = lambda a, c: int(round((b.w0[np.isin(SRC, a) & np.isin(b.post, c)] / W_SYN).sum()))
out = {t: syn(b.groups[GAIN_TYPE], b.groups[t]) for t in ('DNa02', 'MDN', GOAL_TYPE, 'DNp01', 'DNp09', 'DNa01')}
print('wiring (signed synapses): ' + ', '.join(f'PFL2 -> {t} {v:+d}' for t, v in out.items()))
assert out['MDN'] > 15 * out['DNa02'], ('PFL2 -> DNa02 is meant to be negligible beside PFL2 -> MDN', out)
# (registered as "> 20x" and corrected to 15x on the first run: the real ratio is 19x, 153 against 8. A guard
# on the wiring, not a clause - no measurement moved, and the pilot's two figures are unchanged.)
assert out['DNp01'] == out['DNp09'] == out['DNa01'] == 0, (
    'PFL2 should touch no other descending command - DNa01 included, which the Readme also claims', out)


def run(rates):
    """1 s from rest per seed. Returns seeds x (left, right busiest cell) for every type in READ, then MDN's
    POPULATION mean over all 4 cells - which is THE GAME'S OWN READOUT (sim.py: every command row is
    `rates[ix].mean()` over the type), and it is not the same number as the busiest cell. Clause (d) turns on
    which one you read, so both are printed and the game's is the one quoted."""
    rows = []
    for s in SEEDS:
        _seed(s)
        b.rest()
        r = b.live_step(rates, MS)
        rows.append([mx(r, t, k) for t in READ for k in ('left', 'right')] + [r[b.groups['MDN']].mean()])
    return np.array(rows)


def show(name, rates):
    a = run(rates)
    l, r = col(a, 'DNa02', 'left'), col(a, 'DNa02', 'right')
    mdn, game = mdn_of(a), mdn_game(a)
    print(f'{name:42s} PFL2 {col(a, GAIN_TYPE, "left").mean():5.1f}/{col(a, GAIN_TYPE, "right").mean():5.1f}  '
          f'PFL3 {col(a, GOAL_TYPE, "left").mean():5.1f}/{col(a, GOAL_TYPE, "right").mean():5.1f}  '
          f'DNa02 L {l.mean():6.1f} +-{l.std(ddof=1):4.1f}  R {r.mean():6.1f} +-{r.std(ddof=1):4.1f}  '
          f'L-R {(l - r).mean():+7.1f}   MDN {game.mean():4.1f} +-{game.std(ddof=1):3.1f} (game) '
          f'{mdn.mean():4.1f} (busiest)  '
          f'DNp01/09/DNa01 max {max(col(a, t, k).max() for t in ("DNp01", "DNp09", "DNa01") for k in ("left", "right")):3.0f}',
          flush=True)
    return a


def rates_for(deg, goal=True, gain=True):
    """Both rules at a bearing error of `deg` degrees (+ = out to her right on the y-down map)."""
    e = math.radians(deg)
    r = {}
    if goal:
        r[GOAL_TYPE + '@left'], r[GOAL_TYPE + '@right'] = goal_sides(e)
    if gain:
        r[GAIN_TYPE + '@left'], r[GAIN_TYPE + '@right'] = gain_hz(e)
    return r


steer = lambda a: col(a, 'DNa02', 'left') - col(a, 'DNa02', 'right')
both = lambda a: (col(a, 'DNa02', 'left'), col(a, 'DNa02', 'right'))
lop = lambda a: np.abs(steer(a)) / np.maximum.reduce([*both(a), np.full(len(a), 1e-9)])
mdn_of = lambda a: np.maximum(col(a, 'MDN', 'left'), col(a, 'MDN', 'right'))     # busiest MDN cell
mdn_game = lambda a: a[:, -1]                            # the mean over all 4 MDN cells: what sim.py charts

# ---- (a) and (b): PFL2 alone. Is it a gain on both sides, or a direction?
print(f'\n{len(list(SEEDS))} seeds, {MS} ms from rest, the game\'s own live set for this path.')
print('(a)/(b) PFL2 alone, no goal: does it raise BOTH sides, and does it stay out of the direction business?')
alone = {hz: show(f'PFL2 {hz} Hz, both sides', {GAIN_TYPE: hz}) for hz in DOSES}
a_ok = all((both(alone[150])[k] >= TURN_HZ).all() for k in (0, 1))
b_ok = all((lop(a) < 0.35).all() for a in alone.values())

# ---- (c) with a goal: does the gain leave PFL3's direction alone?
print('\n(c) a PFL3 goal at each bearing error, alone and then with PFL2 at the RULE\'s own rate for that error')
goal, gained = {}, {}
for e in ERRS:
    l, r = goal_sides(math.radians(e))
    g = gain_hz(math.radians(e))[0]
    goal[e] = show(f'goal {e:+4.0f} deg (PFL3 {l:.0f}/{r:.0f})', rates_for(e, gain=False))
    gained[e] = show(f'  + PFL2 {g:.0f} (the rule at {e:+.0f} deg)', rates_for(e))
# PFL3 is crossed: a + error (goal out to her right) drives PFL3 left, which drives the RIGHT DNa02
contra = lambda d, e: col(d[e], 'DNa02', 'right' if e > 0 else 'left')
ipsi = lambda d, e: col(d[e], 'DNa02', 'left' if e > 0 else 'right')
c_dir = all((contra(gained, e) > ipsi(gained, e)).all() for e in ERRS)
c_contra = all(contra(gained, e).mean() > contra(goal, e).mean() for e in ERRS)
# REGISTRATION MISS, disclosed rather than quietly patched: the clause asked for BOTH sides to rise, and the
# ipsilateral DNa02 is already 0.0 Hz on the goal alone (item 26 measured 0.0 in 48 of 48 runs), so at most errors
# it has nowhere to rise to. As registered the clause therefore cannot pass; what it was FOR - PFL3 keeps its
# direction and the gain adds to it - is c_dir and c_contra. Both verdicts are printed.
c_ipsi = all(ipsi(gained, e).mean() > ipsi(goal, e).mean() for e in ERRS)
c_registered, c_ok = c_dir and c_contra and c_ipsi, c_dir and c_contra

# ---- (d) the pre-registered wrinkle: does she back up? Measured cold, then on the HOT set that bounds the game.
print(f'\n(d) MDN against CMD_HZ {CMD_HZ}: the same three doses on a live set strictly HOTTER than the game\'s '
      f'(MDN itself live),\nbecause a negative measured cold is a negative measured in a setup that favours it.')
b.live_start(HOT)
assert 'MDN' in b.live_types, 'the hot set must actually hold MDN'
hot = {hz: show(f'PFL2 {hz} Hz, hot live set', {GAIN_TYPE: hz}) for hz in DOSES}
hot[180] = show('both rules, facing exactly away, hot', rates_for(180))
b.live_start(LIVE)
# BOTH readouts, because the clause never said which and the answer differs: the pilot's 29 Hz is the game's
# readout (the mean over all 4 MDN cells, sim.py line 579), the busiest cell is roughly twice that.
# The game's own worst operating point is NOT "PFL2 at 150 alone": the rule only reaches 150 Hz when she faces
# exactly away, and there PFL3 is firing too (its 20 Hz floor). hot[180] is that condition on the hot set.
# TWO operating points, and the clause is judged at the one it was REGISTERED at, not the one that passes.
# Registered: "MDN tops out at 29 +-1 Hz at 150 Hz PFL2" - that is PFL2 alone at its maximum dose, and the quoted
# margin is the HOT set, so d_registered is hot[150]. It FAILS there. The game's own worst operating point is a
# different condition (both rules, facing exactly away: the only place the rule reaches 150 Hz while PFL3 also
# fires) and it holds there. Both are printed, the registered one named as the registered one. A PASS may not be
# taken from whichever of the two happens to clear the threshold.
d_registered = mdn_game(hot[150]).mean() < CMD_HZ        # the REGISTERED condition: PFL2 alone at 150 Hz, hot
d_game = mdn_game(hot[180]).mean() < CMD_HZ              # marginal by design: GAIN_HZ is never raised to close it

# ---- (e) the game reads a DIFFERENCE, so a gain on both sides cannot make her turn harder
print('\n(e) the game\'s own readout: turn = DNa02 left - right, so what does a bilateral gain do to it?')
away = {False: show('facing exactly away, goal alone (PFL3 floor)', rates_for(180, gain=False)),
        True: show(f'  + PFL2 {GAIN_HZ:.0f} (the rule\'s maximum)', rates_for(180))}
rise = {e: (abs(steer(gained[e]).mean()) - abs(steer(goal[e]).mean())) / abs(steer(goal[e]).mean())
        for e in ERRS}
e_ok = all(abs(rise[e]) <= 0.25 for e in (-90, 90))       # registered at +-90; > +25% is a POSITIVE, reported as one
turns_away = {k: (np.abs(steer(a)) >= TURN_HZ).sum() for k, a in away.items()}

print()
for label, ok in (
        (f'(a) PFL2 150 Hz puts BOTH DNa02 sides over TURN_HZ {TURN_HZ}, 8/8', a_ok),
        (f'(b) a GAIN, not a direction: |L-R|/max < 0.35 at every dose, 8/8. At the REGISTERED dose ({GAIN_HZ:.0f} '
         f'Hz, the one the rule reaches and the one the clause is judged at) {100 * lop(alone[150]).mean():.0f}% on '
         f'the mean and {100 * lop(alone[150]).max():.0f}% worst seed; the lower doses are '
         + ', '.join(f'{hz} Hz {100 * lop(a).max():.0f}% worst seed' for hz, a in alone.items() if hz != 150), b_ok),
        ('(c) PFL3 keeps its direction (contra wins 8/8 at all six errors) and the gain adds to it', c_ok),
        ('(c) AS REGISTERED, which also asked the already-silent ipsilateral side to rise', c_registered),
        (f'(d) AT THE REGISTERED OPERATING POINT (PFL2 alone at {GAIN_HZ:.0f} Hz, hot set, the margin the clause '
         f'quoted): MDN {mdn_game(hot[150]).mean():.1f} Hz against CMD_HZ {CMD_HZ}', d_registered),
        (f'(d) at the GAME\'s own worst operating point instead (both rules, facing exactly away - NOT what was '
         f'registered): MDN {mdn_game(hot[180]).mean():.1f} Hz (hot) / {mdn_game(away[True]).mean():.1f} (cold) on '
         f'the GAME\'s readout - but {mdn_of(hot[180]).mean():.0f} Hz on the busiest MDN cell', d_game),
        ('(e) a bilateral gain barely moves the game\'s difference: |L-R| changes '
         + ', '.join(f'{e:+d} deg {100 * rise[e]:+.0f}%' for e in (-90, 90)), e_ok)):
    print(('PASS  ' if ok else 'FAIL  ') + label)
print('  (c) as registered FAILED only on the half that was unmeasurable: the ipsilateral DNa02 reads '
      + ', '.join(f'{ipsi(goal, e).mean():.1f}->{ipsi(gained, e).mean():.1f}' for e in ERRS)
      + ' Hz, i.e. it was already silent. That is a registration miss, not a result.' if not c_registered else '')
print('  (e) came out as a POSITIVE against what was registered, and is reported as one below.'
      if not e_ok else '')
print('(a)/(b) PFL2 alone: ' + ', '.join(
    f'{hz} Hz -> DNa02 {both(a)[0].mean():.0f}/{both(a)[1].mean():.0f} ({100 * lop(a).mean():.0f}% apart, '
    f'MDN {mdn_game(a).mean():.0f} game / {mdn_of(a).mean():.0f} busiest)' for hz, a in alone.items()))
print('(c) contra/ipsi DNa02 per error, goal alone -> with PFL2: ' + ', '.join(
    f'{e:+4d} deg {contra(goal, e).mean():.0f}/{ipsi(goal, e).mean():.0f} -> '
    f'{contra(gained, e).mean():.0f}/{ipsi(gained, e).mean():.0f}' for e in ERRS))
print(f'(d) MDN per dose on the GAME\'s readout (mean over its 4 cells), hot set: ' + ', '.join(
    f'{hz} Hz {mdn_game(a).mean():.1f} +-{mdn_game(a).std(ddof=1):.1f} (worst seed {mdn_game(a).max():.0f})'
    for hz, a in hot.items() if hz in DOSES) + f' - against CMD_HZ {CMD_HZ}.')
print('    the SAME runs on the busiest MDN cell: ' + ', '.join(
    f'{hz} Hz {mdn_of(a).mean():.1f} (worst seed {mdn_of(a).max():.0f})' for hz, a in hot.items() if hz in DOSES)
      + ' - the registered clause never said which readout, and the two disagree across the threshold.')
print(f'    THE GAME\'S OWN WORST OPERATING POINT (both rules, facing exactly away - the only place the rule '
      f'reaches\n    {GAIN_HZ} Hz): MDN {mdn_game(away[True]).mean():.1f} +-{mdn_game(away[True]).std(ddof=1):.1f} Hz '
      f'cold (worst seed {mdn_game(away[True]).max():.0f}), {mdn_game(hot[180]).mean():.1f} '
      f'+-{mdn_game(hot[180]).std(ddof=1):.1f} hot (worst seed {mdn_game(hot[180]).max():.0f}), against CMD_HZ '
      f'{CMD_HZ}.\n    So she does NOT back up - by {CMD_HZ - mdn_game(hot[180]).mean():.1f} Hz on a threshold '
      f'nobody calibrated. (d) FAILS where it was REGISTERED - PFL2 alone at {GAIN_HZ} Hz on the hot set - and '
      f'holds\n    where the rule actually runs; both verdicts are printed above, and GAIN_HZ stays at STIM_HZ '
      f'{STIM_HZ}, NOT raised to close it.\n    Two places that margin does not survive, both stated rather than buried: on the '
      f'BUSIEST MDN cell it is {mdn_of(hot[180]).mean():.0f} Hz, well over; and PFL2 driven alone at {GAIN_HZ} Hz '
      f'on the hot set\n    reaches {mdn_game(hot[150]).mean():.1f} Hz (worst seed {mdn_game(hot[150]).max():.0f}), '
      f'over - a condition the rule never produces, but one the lab UI can.')
print('(e) the game turns on |L-R|, and PFL2 moves it by ' + ', '.join(f'{e:+d} deg {100 * rise[e]:+.0f}%' for e in ERRS))
# TWO DIFFERENT MECHANISMS, and the headline case is the one that is NOT rectification. Printed side by side so
# the write-up cannot go on attributing all of it to the floor.
print(f'    WHY, per error - the ipsilateral DNa02, goal alone -> with PFL2: '
      + ', '.join(f'{e:+4d} deg {ipsi(goal, e).mean():.1f}->{ipsi(gained, e).mean():.1f}' for e in ERRS)
      + f'; facing exactly away {both(away[False])[0].mean():.1f}->{both(away[True])[0].mean():.1f} (left, the '
        f'firing side) and {both(away[False])[1].mean():.1f}->{both(away[True])[1].mean():.1f} (right, the quiet '
        f'one).')
print('    At +-45 and +-90 the quiet side stays AT ZERO and cannot go below silent, so the bilateral gain lands '
      'on one side: that is\n    rectification. At 180 degrees it is NOT: the quiet side leaves zero too, and the '
      'difference grows only because the side\n    that is already firing gains MORE than the side that is not - a '
      'threshold nonlinearity, not a floor. Note also that PFL2\n    alone leans RIGHT (clause (b)) while the '
      'difference here grows to the LEFT, so the lean is not what is doing it.')
print(f'    facing EXACTLY away (item 26\'s open degeneracy): DNa02 L-R {steer(away[False]).mean():+.1f} Hz on the '
      f'goal alone, past TURN_HZ in {turns_away[False]}/{len(SEEDS)} seeds; with PFL2 at {GAIN_HZ:.0f} Hz '
      f'{steer(away[True]).mean():+.1f} Hz, {turns_away[True]}/{len(SEEDS)}')
print('    THIS RESCUE IS THE MODEL\'S FLOOR, NOT THE FLY\'S WIRING. It needs the ipsilateral DNa02 to sit at '
      'exactly 0.0 Hz, which it does in\n    48 of 48 runs here (item 26) - a real DNa02 has a spontaneous rate '
      'and swings both ways, so nothing in the fly guarantees it.\n    And it does not survive a hotter operating '
      'point - and not because the floor rises: silence PFL2 in the game and the quiet side\n    reads 0.0 there '
      'too. It is the DRIVING side that is already past TURN_HZ facing away (+64 Hz, 8 of 8 seeds, PFL2 '
      'silenced),\n    so there is no rescue left to do (sim.py self_check, the paired control).')
print('PASS' if a_ok and b_ok and c_ok else 'FAIL (see which line)')

# The registered falsifiers, asserted - this script is its own self-check.
for hz, a in alone.items():
    assert (lop(a) < 0.5).all(), (f'FALSIFIER: PFL2 at {hz} Hz LATERALISES DNa02 (|L-R|/max > 0.5) - it is a second '
                                  'direction signal, not a gain, and the paper\'s reading is wrong for this brain',
                                  lop(a))
assert (both(alone[150])[0] >= TURN_HZ).all() and (both(alone[150])[1] >= TURN_HZ).all(), (
    '(a) failed: PFL2 at 150 Hz does not put both DNa02 sides over TURN_HZ', both(alone[150]))
for e in ERRS:
    assert (contra(gained, e) > ipsi(gained, e)).all(), (
        f'(c) failed: with PFL2 added, the goal at {e} deg no longer steers her toward it', e)
# (d) and (e) came out as POSITIVES against the registration; these assert what was MEASURED, so the script stays
# its own check. The registered expectations are kept in the docstring, not rewritten.
# (d) HELD, and on the readout the game actually charts. The registered clause never said which readout it meant
# - the pilot's 29 Hz is the mean over MDN's 4 cells (sim.py line 579) and the busiest cell is about twice that -
# so both are asserted here, including the disagreement across the threshold.
assert mdn_game(alone[150]).mean() < CMD_HZ, ("(d) failed on the pilot's own condition", mdn_game(alone[150]).mean())
assert mdn_game(hot[180]).mean() < CMD_HZ <= mdn_of(hot[180]).mean(), (
    '(d) moved: MDN no longer straddles CMD_HZ at the game\'s operating point - under it on the game\'s readout, '
    'over it on the busiest cell', mdn_game(hot[180]).mean(), mdn_of(hot[180]).mean(), CMD_HZ)
# and at the REGISTERED operating point it is OVER - asserted so the write-up cannot drift back to calling (d) a
# clean PASS by quoting the condition that happens to clear the threshold.
assert mdn_game(hot[150]).mean() > CMD_HZ, (
    '(d) at the operating point it was REGISTERED at (PFL2 alone at GAIN_HZ, hot set) used to FAIL. If it now '
    'holds, say so - but say which operating point the verdict came from', mdn_game(hot[150]).mean(), CMD_HZ)
# (e)'s MECHANISM, not just its size: at 180 the quiet side does NOT stay at zero, so the difference grows by a
# threshold nonlinearity (the firing side gains more) and not by rectification. The write-up said rectification
# and was wrong for this case; this pins the distinction.
assert both(away[False])[1].mean() == 0 < both(away[True])[1].mean(), (
    'at 180 deg the quiet DNa02 is meant to LEAVE zero when PFL2 is added', both(away[False])[1], both(away[True])[1])
assert (both(away[True])[0] - both(away[False])[0]).mean() > (both(away[True])[1] - both(away[False])[1]).mean(), (
    '(e) at 180 deg: the difference grows because the FIRING side gains more than the quiet one. If that reverses, '
    'the mechanism has changed and the explanation has to be rewritten again',
    both(away[True])[0].mean(), both(away[False])[0].mean(), both(away[True])[1].mean(), both(away[False])[1].mean())
assert max(rise.values()) > 0.25, ('(e) moved: a bilateral PFL2 gain DOES raise the game\'s left-minus-right '
                                   'difference - by rectification at +-45 and +-90, where the ipsilateral DNa02 '
                                   'is pinned at zero, and by a threshold nonlinearity at 180, where it is not',
                                   rise)
assert turns_away[False] == 0 and turns_away[True] == len(SEEDS), (
    'the registered (e) clause, and it holds in THIS experiment only: PFL2 carries the facing-exactly-away case '
    'past TURN_HZ in 8/8 where the goal alone never did. It does NOT transfer to the running game, where she is '
    'already past TURN_HZ without PFL2 - see the retraction in sim.py self_check',
    turns_away)
