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

RESULT: to be filled in by the next commit, by the project rule. Nothing in this commit touches a brain.
"""
import math

import numpy as np
from fastbrain import FastBrain, _seed, W_SYN
from lab import SENSOR_TYPES, TURN_HZ, CMD_HZ, STIM_HZ, GOAL_TYPE, GOAL_DEAD, GOAL_MIN, goal_sides

# THE RULE. Written here; it moves into lab.py once the clauses below hold, so there is one copy of it.
GAIN_TYPE, GAIN_HZ = 'PFL2', STIM_HZ               # 150 Hz facing exactly away - see clause (d): never raised


def gain_hz(err):
    """PFL2 (left, right) Hz from the bearing error in radians - the SAME on both sides, because PFL2 carries no
    direction. Zero on course, GAIN_HZ facing exactly away, silent inside PFL3's own dead zone. A RULE."""
    err = (err + math.pi) % (2 * math.pi) - math.pi
    if abs(err) <= GOAL_DEAD:                      # on the nearest heading she has: nothing to destabilise
        return 0.0, 0.0
    hz = GAIN_HZ * (1 - math.cos(err)) / 2
    return hz, hz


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
assert out['MDN'] > 20 * out['DNa02'], ('PFL2 -> DNa02 is meant to be negligible beside PFL2 -> MDN', out)
assert out['DNp01'] == out['DNp09'] == 0, ('PFL2 should touch no other descending command', out)


def run(rates):
    """1 s from rest per seed. Returns seeds x (left, right busiest cell) for every type in READ."""
    rows = []
    for s in SEEDS:
        _seed(s)
        b.rest()
        r = b.live_step(rates, MS)
        rows.append([mx(r, t, k) for t in READ for k in ('left', 'right')])
    return np.array(rows)


def show(name, rates):
    a = run(rates)
    l, r = col(a, 'DNa02', 'left'), col(a, 'DNa02', 'right')
    mdn = np.maximum(col(a, 'MDN', 'left'), col(a, 'MDN', 'right'))
    print(f'{name:42s} PFL2 {col(a, GAIN_TYPE, "left").mean():5.1f}/{col(a, GAIN_TYPE, "right").mean():5.1f}  '
          f'PFL3 {col(a, GOAL_TYPE, "left").mean():5.1f}/{col(a, GOAL_TYPE, "right").mean():5.1f}  '
          f'DNa02 L {l.mean():6.1f} +-{l.std(ddof=1):4.1f}  R {r.mean():6.1f} +-{r.std(ddof=1):4.1f}  '
          f'L-R {(l - r).mean():+7.1f}   MDN {mdn.mean():4.1f} +-{mdn.std(ddof=1):3.1f}   '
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
mdn_of = lambda a: np.maximum(col(a, 'MDN', 'left'), col(a, 'MDN', 'right'))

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
c_up = all(contra(gained, e).mean() > contra(goal, e).mean()
           and ipsi(gained, e).mean() > ipsi(goal, e).mean() for e in ERRS)
c_ok = c_dir and c_up

# ---- (d) the pre-registered wrinkle: does she back up? Measured cold, then on the HOT set that bounds the game.
print(f'\n(d) MDN against CMD_HZ {CMD_HZ}: the same three doses on a live set strictly HOTTER than the game\'s '
      f'(MDN itself live),\nbecause a negative measured cold is a negative measured in a setup that favours it.')
b.live_start(HOT)
assert 'MDN' in b.live_types, 'the hot set must actually hold MDN'
hot = {hz: show(f'PFL2 {hz} Hz, hot live set', {GAIN_TYPE: hz}) for hz in DOSES}
hot[180] = show('both rules, facing exactly away, hot', rates_for(180))
b.live_start(LIVE)
mdn_cold, mdn_hot = mdn_of(alone[150]).max(), max(mdn_of(a).max() for a in hot.values())
d_ok = mdn_hot < CMD_HZ                                  # registered as UNDER the threshold: marginal, never tuned

# ---- (e) the game reads a DIFFERENCE, so a gain on both sides cannot make her turn harder
print('\n(e) the game\'s own readout: turn = DNa02 left - right, so what does a bilateral gain do to it?')
away = {False: show('facing exactly away, goal alone (PFL3 floor)', rates_for(180, gain=False)),
        True: show(f'  + PFL2 {GAIN_HZ:.0f} (the rule\'s maximum)', rates_for(180))}
rise = {e: (abs(steer(gained[e]).mean()) - abs(steer(goal[e]).mean())) / abs(steer(goal[e]).mean())
        for e in ERRS}
e_ok = all(abs(rise[e]) <= 0.25 for e in (-90, 90))       # registered at +-90; > +25% would be a POSITIVE
turns_away = {k: (np.abs(steer(a)) >= TURN_HZ).sum() for k, a in away.items()}

print()
for label, ok in (
        (f'(a) PFL2 150 Hz puts BOTH DNa02 sides over TURN_HZ {TURN_HZ}, 8/8', a_ok),
        ('(b) a GAIN, not a direction: |L-R|/max < 0.35 at every dose, 8/8 - '
         + ', '.join(f'{hz} Hz {100 * lop(a).max():.0f}% worst seed' for hz, a in alone.items()), b_ok),
        ('(c) PFL3 keeps its direction (contra wins 8/8 at all six errors) and both sides rise', c_ok),
        (f'(d) MDN stays UNDER CMD_HZ {CMD_HZ} - registered, marginal, not tuned: {mdn_hot:.0f} Hz worst seed on '
         f'the hot set ({mdn_cold:.0f} cold)', d_ok),
        ('(e) a bilateral gain barely moves the game\'s difference: |L-R| changes '
         + ', '.join(f'{e:+d} deg {100 * rise[e]:+.0f}%' for e in (-90, 90)), e_ok)):
    print(('PASS  ' if ok else 'FAIL  ') + label)
print('(a)/(b) PFL2 alone: ' + ', '.join(
    f'{hz} Hz -> DNa02 {both(a)[0].mean():.0f}/{both(a)[1].mean():.0f} ({100 * lop(a).mean():.0f}% apart, '
    f'MDN {mdn_of(a).mean():.0f})' for hz, a in alone.items()))
print('(c) contra/ipsi DNa02 per error, goal alone -> with PFL2: ' + ', '.join(
    f'{e:+4d} deg {contra(goal, e).mean():.0f}/{ipsi(goal, e).mean():.0f} -> '
    f'{contra(gained, e).mean():.0f}/{ipsi(gained, e).mean():.0f}' for e in ERRS))
print(f'(d) MDN per dose (hot set): ' + ', '.join(
    f'{hz} Hz {mdn_of(a).mean():.1f} +-{mdn_of(a).std(ddof=1):.1f} (worst seed {mdn_of(a).max():.0f})'
    for hz, a in hot.items() if hz in DOSES)
      + f' - against CMD_HZ {CMD_HZ}. "She backs up" is MARGINAL: do not raise GAIN_HZ to close it.')
print('(e) the game turns on |L-R|, and PFL2 moves it by ' + ', '.join(f'{e:+d} deg {100 * rise[e]:+.0f}%' for e in ERRS))
print(f'    facing EXACTLY away (item 26\'s open degeneracy): DNa02 L-R {steer(away[False]).mean():+.1f} Hz on the '
      f'goal alone, past TURN_HZ in {turns_away[False]}/{len(SEEDS)} seeds; with PFL2 at {GAIN_HZ:.0f} Hz '
      f'{steer(away[True]).mean():+.1f} Hz, {turns_away[True]}/{len(SEEDS)}')
print('PASS' if a_ok and b_ok and c_ok and d_ok and e_ok else 'FAIL (see which line)')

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
assert mdn_hot < CMD_HZ, ('(d) is a POSITIVE after all, and must be reported as one: MDN reaches CMD_HZ, so PFL2 '
                          'really does put her legs in reverse in this game', mdn_hot)
assert all(abs(rise[e]) <= 0.25 for e in (-90, 90)), (
    '(e) is a POSITIVE and must be reported as one: a bilateral PFL2 gain DOES move the game\'s left-minus-right '
    'difference by more than 25%, so it adds turn here after all', rise)
