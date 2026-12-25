"""A goal she can hold: is PFL3 a real, SYMMETRIC steering command? (backlog item 26)

Westeinde, Kellogg, Dawson, Lu, Hamburg, Midler, Druckmann & Wilson 2024 (Nature 626(8000):819,
doi:10.1038/s41586-024-07039-2): PFL3 cells compare the fly's heading with an internal goal, and the LEFT minus RIGHT
PFL3 difference is the turn. Their two populations carry bumps offset about +-90 degrees from the goal, so the
difference runs with the SINE of the bearing error: zero on course, largest across the goal, and zero again facing
exactly away.

CAVEAT FIRST, because it is the honest half of this item and it is measured, not assumed: THE GOAL IS A RULE. In v783
nothing this model carries can set it. EPG (the heading compass, 47 cells) at 150 Hz leaves PFL3 at 0-2 Hz, because
EPG -> PFL3 is only +671 synapses against Delta7's -1833 and Delta7 is firing; silencing Delta7 wakes PFL3 but
bilaterally EQUALLY (27/32 Hz on the busiest cell a side, 16% apart), which is a gate, not a direction; EPG wedge
subsets picked by synapse bias give PFL3 <= 2 Hz either way; and the only inputs that do wake PFL3 (hDeltaA,
hDeltaI, PFNp) wake both sides alike and leave DNa02 at the game's old left bias. The published goal cells cannot
do it either: FC2B at 150 Hz leaves PFL3 at 0.4 Hz despite +785 synapses (piloted, re-checked below). So the connectome here gives the crossed OUTPUT and not the
goal that sets it. The bearing-error -> PFL3 map below is a RULE, labelled one in the docstring, in the code, in
lab.py and in the README.

THE RULE (`lab.goal_sides`, the only invented part, the same shape as lab.World.mote_sides; it was
written here and moved into the game once the clauses below held, so there is one copy of it): a goal bearing on the map,
her course from her heading, the error between them, and
    PFL3 on one side = GOAL_MIN + (GOAL_MAX - GOAL_MIN) * |sin(error)|, the other side 0, nothing within GOAL_DEAD.
The driven side is the one whose CROSSED output turns her toward the goal (PFL3 L -> DNa02 R, +258 synapses; PFL3 R ->
DNa02 L, +238; both ipsilateral edges 0). GOAL_DEAD is half the game's 45 degree heading step: inside it she is on the
nearest heading she has and there is nothing to correct. |sin| is the paper's shape, and it has a consequence worth
stating in advance: facing EXACTLY away from the goal the rule gives its floor (20 Hz) and the sign is arbitrary, so
she should NOT turn. That is the PFL3 system's own degeneracy, not a bug, and it is what backlog item 27 (PFL2) is
about; it is predicted here, not counted as a falsifier.

PREDICTION, registered before measuring (8 seeds, 1-8, 1 s from rest, the game's wiring; DNa02 is one cell a side, so
each side's rate is that cell's). Clause (a) is tested at every bearing error the game's 8-way heading can hold off
course, both signs: |error| = 45, 90 and 135 degrees.
  (a) DNa02 CONTRALATERAL to the driven PFL3 >= 60 Hz (the game's TURN_HZ) and IPSILATERAL < 5 Hz, in 8/8 seeds, at
      all six errors.
  (b) SYMMETRY: mirrored errors agree within 25% - |contra(+e) - contra(-e)| / max < 0.25 for e = 45, 90, 135. This
      is the whole point of the item. Every steering channel in this game so far is lopsided (LC10d 1.7x, LC10a 3.1x,
      smell left-only, vision +57 Hz left against -10 right); the pilot puts PFL3 at 0.88, which would make it the
      FIRST one that steers both ways evenly.
  (c) IT OVERRIDES: with a conflicting fruity smell (its ORNs at 150 Hz, the pilot's dose) and with a conflicting
      mote (LC10d one side at 75 Hz, the pilot's dose), a 75 Hz goal pulling the other way FLIPS the steer in 8/8 -
      flip meaning the sign of DNa02 (left - right) reverses. Reported alongside, unregistered and measured the same
      way: whether the flipped difference also clears TURN_HZ, i.e. whether the game would really turn her; and the
      same two conflicts at the GAME's own doses through lab.World.senses() (fruity at SMELL_HZ, the mote at
      STIM_HZ x its bearing level, which is 150/45 Hz and drives DNa02 far harder than the pilot's 75).
  (d) PRE-REGISTERED NEGATIVE, stated as such: the goal CANNOT come from the connectome here. EPG at 150 Hz leaves
      PFL3 under 5 Hz; Delta7 silenced wakes PFL3 bilaterally equal (|L - R| / max < 0.25); hDeltaA, hDeltaI and
      PFNp at 150 Hz wake PFL3 symmetrically and leave DNa02 lopsided the old way (left > right); FC2B at 150 Hz
      leaves PFL3 under 5 Hz. If any of these DID set a lateralised PFL3, that would be a POSITIVE finding - the
      connectome setting its own goal - and must be reported as one.
TWO REGISTRATION MISSES, both found while measuring and both disclosed here rather than quietly patched:
  1. "EPG at 150 Hz leaves PFL3 under 5 Hz" never said WHICH readout. PFL3 is 12 cells a side; the line holds on
     the population mean (the pilot's readout) and NOT on the busiest cell. Both are printed below.
  2. "Delta7 silenced wakes PFL3 bilaterally equal" registered a condition with NOTHING DRIVEN, and with no input
     at all this brain is silent, so as registered it could only ever read 0/0 - it was empty. It is run here as
     registered (and reads 0/0, printed), and again with the EPG drive it needs to mean anything. The second is
     the one quoted; the first is the control that nothing else was driving.
FALSIFIED if either direction is below 60 Hz, or the asymmetry is over 25%, or the smell or the mote is not flipped in
2 or more of the 8 seeds. Specificity is read out too (DNp01, DNp09, MDN, DNa01), and the one free parameter is the
rule's 20-75 Hz band, which is NOT tuned to make a clause pass: it is the band the prediction was registered with.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\goal_steer.py      (about 15 minutes)

RESULT (2026-12-25, seeds 1-8; the table this prints has every figure). (a), (b) and (c) PASS and the
pre-registered negative (d) HOLDS. The wiring re-checked here first: PFL3 left -> DNa02 right +258, PFL3 right ->
DNa02 left +238, both ipsilateral edges exactly 0, and PFL3 is 24 cells, 12 a side.
  (a) PASS. Contralateral DNa02 92 +-3 Hz at -135 and -45 degrees, 101 +-4 at -90, 81 +-4 at +135 and +45, 90 +-3
      at +90; the worst single seed is 74 Hz, against the 60 the clause asks for, and the IPSILATERAL DNa02 was
      0.0 Hz in 48 of 48 runs - not low, silent. DNp01, DNp09 and MDN are 0 throughout and DNa01 reaches 17-22 Hz,
      so this is a steering command and nothing else.
  (b) PASS, and it is the point of the item: mirrored errors agree to 12% (45 deg), 11% (90) and 12% (135). Every
      other steering channel in this game is lopsided - LC10d 1.7x, LC10a 3.1x, smell left-only, vision +57 Hz
      left against -10 right - so PFL3 is the first one here that steers both ways evenly.
  (c) PASS as registered, with one honest limit that must ship with it. Registered doses: a fruity smell at 150 Hz
      pulls DNa02 L-R to +52.2 and a 75 Hz goal the other way takes it to -70.5, the sign flipped in 8/8 seeds and
      past TURN_HZ in 8/8 (the smell alone never was: 0/8); the mote at LC10d 75 Hz pulls -57.6 and the goal takes
      it to +71.5, flipped 8/8. At the GAME's own doses, a fruity patch beside her left (+28.4) flips to -81.5 in
      8/8 - but the mote at the game's dose does NOT flip: out to her left it drives DNa02 L-R to +127.2, and the
      goal only pulls that back to +74.8, in 0/8 seeds. So the goal beats a smell outright and beats the mote only
      at the pilot's dose. The game's mote is twice the goal's strength and still wins; she keeps her goal
      everywhere else.
  (d) HOLDS, and it is now measured in the HONEST setup. Each condition runs with the game's own live types plus
      the ONE type it drives, so every other cell keeps the refractory period it has in the game. The first pass
      held all of UPSTREAM live at once, which zeroes the refractory period of Delta7, EPG, hDelta*, PFNp and
      FC2* and leaves them firing harder than in any brain a player runs - a pre-registered NEGATIVE measured in
      a setup biased toward the negative. Re-run honestly the negative comes out slightly STRONGER, not weaker:
      the largest upstream |DNa02 L-R| falls from 44 Hz to 41 at this script's own operating point (44 again,
      49 on the worst seed, on the HOT live set that bounds the running game's). Clauses (a), (b) and (c) did not move at all, to
      the decimal, because nothing drives those cells there and with no input this brain is silent (the "Delta7
      silenced, nothing driven" control reads 0.0/0.0).
      Nothing in the connectome sets a PFL3 that steers. EPG at 150 Hz leaves PFL3 at 1.9 Hz averaged over the 12
      cells a side - the registered "under 5 Hz" - though its BUSIEST cell reaches 12 Hz (18 at the loudest
      seed), so the registered line holds on the population mean and not on the busiest cell, and that is said
      here rather than quietly fixed by picking a readout. It does not carry a heading either way: EPG driven on
      the left alone gives PFL3 L/R 9/5 and on the right alone 0/5, which does not follow the driven side. Delta7
      is indeed the reason - silence it and EPG wakes PFL3 to 27/32 Hz, 16% apart, awake but with no direction.
      hDeltaA, hDeltaI and PFNp at 150 Hz wake PFL3 to 81/69, 56/60 and 81/74 Hz (15%, 7%, 8% apart, symmetric as
      registered) and leave DNa02 at L-R +35, +31 and +36 - the game's standing LEFT bias, not a goal. The
      published goal cells cannot do it: FC2B at 150 Hz gives PFL3 0.4 Hz despite +785 synapses, FC2A 9/15, FC2C
      0/2. Over the whole upstream panel the largest |DNa02 L-R| is 44 Hz on the mean of 8 seeds and 49 Hz in the
      worst SINGLE seed (Delta7 silenced + EPG on the HOT live set), both under TURN_HZ 60: none of it would move her
      legs. So the bearing-error -> PFL3 map stays a RULE.
  WHY THE GAME PATH READS HIGHER than this script (sim.py self_check: DNa02 172/136 at +-90 deg and 21% apart,
      against 101/90 and 11% here - re-transcribed 2026-12-25, when PFL2 joined the game's live set and moved
      them again from 128/106 and 17%): the same live_start effect. sim.py's target array holds dozens more types -
      every sensor, the eyes, SAG, PC1D, the sleep and clock drives - so a different and much larger set of cells
      runs refractory-free there, and the game reads a running brain rather than 1 s from rest. Same wiring, same
      rule, different operating point; both are quoted, and neither is the other's check.
  The predicted degeneracy showed up exactly as registered: facing EXACTLY away from the goal, the rule gives its
  20 Hz floor, DNa02 L-R reads +55.1 Hz and that is under TURN_HZ in 8/8 seeds, so she does not turn. Backlog item
  27 (PFL2) is the thing that would fix it.
"""
import math

import numpy as np
from fastbrain import FastBrain, _seed, W_SYN
# THE RULE lives in the game, so there is one copy of it: lab.goal_sides, beside the mote's own bearing rule.
from lab import World, SENSOR_TYPES, TURN_HZ, FRUITY, GOAL_TYPE, GOAL_MIN, GOAL_MAX, goal_sides

# the rule's own arithmetic, before any brain: symmetric by construction, so only the BRAIN can break clause (b)
for _e in (45, 90, 135):
    assert goal_sides(math.radians(_e))[0] == goal_sides(math.radians(-_e))[1], _e
    assert GOAL_MIN <= max(goal_sides(math.radians(_e))) <= GOAL_MAX, _e
assert goal_sides(0) == (0.0, 0.0) and goal_sides(math.radians(22)) == (0.0, 0.0), 'on course: PFL3 silent'
assert goal_sides(math.radians(-90)) == (0.0, GOAL_MAX), 'goal out to her left -> the RIGHT PFL3 (crossed)'
assert abs(max(goal_sides(math.pi)) - GOAL_MIN) < 1e-9, 'facing exactly away: the floor, and no side to prefer'

SEEDS, MS = range(1, 9), 1000
ERRS = (45, 90, 135)                                     # the game's 8-way heading, off course, both signs
READ = ('DNa02', GOAL_TYPE, 'Delta7', 'DNa01', 'DNp01', 'DNp09', 'MDN')
UPSTREAM = ('EPG', 'Delta7', 'hDeltaA', 'hDeltaI', 'PFNp', 'FC2A', 'FC2B', 'FC2C')
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')   # the game's default brain
# ONLY what the game drives on this path. live_start zeroes the refractory period of every type in its target
# array, so holding Delta7, EPG, hDelta*, PFNp and FC2* live here would leave them firing harder than in any brain
# a player runs - and clause (d) is a NEGATIVE about exactly those cells, so that setup would bias it toward
# passing. Clause (d) adds the one type it is driving and nothing else (live_up).
LIVE = [GOAL_TYPE, *SENSOR_TYPES]
b.live_start(LIVE)
assert GOAL_TYPE in b.live_types, 'live_start drops unknown types silently'
sel = lambda t, k: b.groups[t][b.side[b.groups[t]] == k]
mx = lambda r, t, k: r[sel(t, k)].max(initial=0)
col = lambda a, t, k: a[:, 2 * READ.index(t) + (k == 'right')]

print('cells: ' + ', '.join(f'{t} {len(b.groups[t])} ({len(sel(t, "left"))} L / {len(sel(t, "right"))} R)'
                            for t in (GOAL_TYPE, 'DNa02', *UPSTREAM)))
assert len(b.groups[GOAL_TYPE]) == 24 and len(sel(GOAL_TYPE, 'left')) == 12, 'PFL3 is not the 24 cells the pilot saw'
assert len(b.groups['DNa02']) == 2, 'DNa02 is one cell a side'
SRC = np.repeat(np.arange(b.n), np.diff(b.ptr))          # presynaptic cell of every synapse (clock_ring.py)
syn = lambda a, c: int(round((b.w0[np.isin(SRC, a) & np.isin(b.post, c)] / W_SYN).sum()))
cross = {(k, o): syn(sel(GOAL_TYPE, k), sel('DNa02', o)) for k in ('left', 'right') for o in ('left', 'right')}
print('wiring (signed synapses): ' + ', '.join(f'PFL3 {k} -> DNa02 {o} {v:+d}' for (k, o), v in cross.items())
      + f'; EPG -> PFL3 {syn(b.groups["EPG"], b.groups[GOAL_TYPE]):+d}, '
        f'Delta7 -> PFL3 {syn(b.groups["Delta7"], b.groups[GOAL_TYPE]):+d}, '
        f'FC2B -> PFL3 {syn(b.groups["FC2B"], b.groups[GOAL_TYPE]):+d}')
assert cross[('left', 'left')] == 0 and cross[('right', 'right')] == 0, ('PFL3 is not purely crossed here', cross)


def run(rates):
    """1 s from rest per seed. Returns seeds x (left, right busiest cell) for every type in READ, then PFL3's
    POPULATION mean per side: DNa02 is one cell a side, but PFL3 is 12, and the two readouts disagree below."""
    out = []
    for s in SEEDS:
        _seed(s)
        b.rest()
        r = b.live_step(rates, MS)
        out.append([mx(r, t, k) for t in READ for k in ('left', 'right')]
                   + [r[sel(GOAL_TYPE, k)].mean() for k in ('left', 'right')])
    return np.array(out)


def show(name, rates):
    a = run(rates)
    l, r = col(a, 'DNa02', 'left'), col(a, 'DNa02', 'right')
    other = '  '.join(f'{t} {max(col(a, t, "left").max(), col(a, t, "right").max()):3.0f}'
                      for t in ('DNa01', 'DNp01', 'DNp09', 'MDN'))
    print(f'{name:40s} PFL3 {col(a, GOAL_TYPE, "left").mean():5.1f}/{col(a, GOAL_TYPE, "right").mean():5.1f}  '
          f'DNa02 L {l.mean():6.1f} +-{l.std(ddof=1):4.1f}  R {r.mean():6.1f} +-{r.std(ddof=1):4.1f}  '
          f'L-R {(l - r).mean():+7.1f}   max {other}', flush=True)
    return a


def live_up(*extra):
    """Clause (d) only: the game's own live set plus the one upstream type being driven, so every OTHER cell keeps
    the refractory period it has in the game. live_start rests the brain, and silence() snapshots rfc, so this is
    never called while anything is silenced."""
    b.live_start([*LIVE, *extra])
    assert all(t in b.live_types for t in extra), ('live_start drops unknown types silently', extra)


def goal_rates(deg):
    """The RULE: a goal `deg` degrees off her course (+ = out to her right on the y-down map) -> PFL3 rates."""
    l, r = goal_sides(math.radians(deg))
    return {GOAL_TYPE + '@left': l, GOAL_TYPE + '@right': r}


def world(mote=None, smell=None):
    """The game's own input (lab.World.senses()), facing east: `smell` places that odour one cell to her LEFT,
    `mote` is its map bearing in radians (-pi/2 is straight out to her left)."""
    w = World()
    w.heading, w.mote = 0, mote
    if smell:
        fx, fy = w.fly
        w.place(fx, fy - 1, smell)
    return w.senses()


# ---- (a) and (b): the rule's six bearing errors, and whether the two directions agree
print(f'\n{len(list(SEEDS))} seeds, {MS} ms from rest. The goal is a RULE (goal_sides); everything after PFL3 is wiring.')
goal = {e: show(f'goal {e:+4.0f} deg off course (PFL3 L/R '
                f'{goal_sides(math.radians(e))[0]:.0f}/{goal_sides(math.radians(e))[1]:.0f})', goal_rates(e))
        for e in (-135, -90, -45, 45, 90, 135)}
goal[180] = show('goal 180 deg: facing exactly away (floor)', goal_rates(180))     # predicted degeneracy, not a clause
contra = lambda e: col(goal[e], 'DNa02', 'right' if e > 0 else 'left')      # PFL3 is crossed: + error drives PFL3 L
ipsi = lambda e: col(goal[e], 'DNa02', 'left' if e > 0 else 'right')
a_ok = all((contra(e) >= 60).all() and (ipsi(e) < 5).all() for e in goal if abs(e) in ERRS)
asym = {e: abs(contra(e).mean() - contra(-e).mean()) / max(contra(e).mean(), contra(-e).mean()) for e in ERRS}
b_ok = all(v < 0.25 for v in asym.values())

# ---- (c) does the goal override what she smells and what she sees?
# Each pair is the conflict alone, then the same with a 75 Hz goal pulling the other way. Pilot doses first
# (what the prediction was registered on), then the game's own doses through World.senses().
print('\nconflicts: the pull alone, then the same with a 75 Hz goal the other way')
FRUITY_HZ = {t: 150 for t in FRUITY}                                      # the pilot's dose, not the game's SMELL_HZ
conflict = {
    'fruity 150 (pulls left)': (FRUITY_HZ, 90),                           # goal out to her RIGHT -> PFL3 left
    'mote LC10d right 75 (pulls right)': ({'LC10d@right': 75}, -90),      # goal out to her LEFT  -> PFL3 right
    'game: fruity patch beside her left': (world(smell='fruity'), 90),
    'game: mote out to her left (150/45)': (world(mote=-math.pi / 2), 90),
}
flips = {}
for name, (rates, deg) in conflict.items():
    base = show(name, rates)
    both = show(f'  + goal {deg:+.0f} deg ({"PFL3 left" if deg > 0 else "PFL3 right"} 75)', {**rates, **goal_rates(deg)})
    d0 = col(base, 'DNa02', 'left') - col(base, 'DNa02', 'right')
    d1 = col(both, 'DNa02', 'left') - col(both, 'DNa02', 'right')
    flips[name] = (d0, d1, d0 * d1 < 0)
    print(f'  ^ L-R {d0.mean():+.1f} -> {d1.mean():+.1f}: sign flipped in {(d0 * d1 < 0).sum()}/{len(d0)} seeds; '
          f'past TURN_HZ ({TURN_HZ}) after the goal in {(np.abs(d1) >= TURN_HZ).sum()}/{len(d1)} '
          f'(before: {(np.abs(d0) >= TURN_HZ).sum()}/{len(d0)})')
REGISTERED = ('fruity 150 (pulls left)', 'mote LC10d right 75 (pulls right)')
c_ok = all(flips[n][2].all() for n in REGISTERED)

# ---- (d) the PRE-REGISTERED NEGATIVE: can anything in the connectome set the goal?
print('\n(d) the negative: what the connectome can and cannot do to PFL3')
print('each condition below is run with the game\'s own live types plus the ONE type it drives (live_up), so the '
      'rest of the\nupstream panel keeps the refractory period it has in the game - the negative is not measured '
      'in a setup that favours it.')
neg = {}
for t in UPSTREAM:
    if t != 'Delta7':
        live_up(t)
        neg[f'{t} 150'] = show(f'{t} 150 Hz', {t: 150})
# one EPG side at a time: if PFL3's lateralisation followed the driven side it would be carrying a heading. The
# whole-population drive above cannot carry one by construction (every wedge at once), so this is the control that
# matters for "can the connectome set a goal".
live_up('EPG')
neg.update({f'EPG {k} 150': show(f'EPG {k} 150 Hz', {f'EPG@{k}': 150}) for k in ('left', 'right')})
# Delta7 is the reason EPG cannot wake PFL3: +671 synapses from EPG against -1833 from Delta7. With the inhibitor
# gone, does EPG get through - and if it does, does it get through with a SIDE? (The bare silence is the control
# that nothing else is driving: with no input at all this brain is silent.)
b.silence(['Delta7'])                                    # EPG still live from above; no live_start inside a silence
neg['Delta7 off, EPG 150'] = show('Delta7 silenced + EPG 150 Hz', {'EPG': 150})
b.silence(['Delta7'], False)
b.live_start(LIVE)
b.silence(['Delta7'])
neg['Delta7 off, nothing'] = show('Delta7 silenced, nothing driven', {})
b.silence(['Delta7'], False)
# The worst condition again, but on a HOTTER live set: every upstream type live at once. The game's own live
# set is bigger still (dozens of types), and a bigger target array reorders the Poisson draws and leaves more
# cells refractory-free, so this is the upper bound on what the game would read - the legs claim has to survive it.
b.live_start([*LIVE, *UPSTREAM])
b.silence(['Delta7'])
neg['Delta7 off, EPG 150, hot live set'] = hot = show('Delta7 off + EPG 150, hot live set', {'EPG': 150})
b.silence(['Delta7'], False)
b.live_start(LIVE)
pfl = lambda a: (col(a, GOAL_TYPE, 'left'), col(a, GOAL_TYPE, 'right'))   # busiest PFL3 cell a side
pavg = lambda a: (a[:, -2], a[:, -1])                                     # the 12 cells a side, averaged
lop = lambda v: abs(v[0].mean() - v[1].mean()) / max(v[0].mean(), v[1].mean(), 1e-9)
steer = lambda a: col(a, 'DNa02', 'left') - col(a, 'DNa02', 'right')
# The registered line was "EPG at 150 Hz leaves PFL3 under 5 Hz", and it did not say WHICH readout. On the
# population mean (the pilot's) it holds; on the busiest cell it does not. Both are printed, neither is hidden.
quiet = {n: (max(v.mean() for v in pavg(neg[n])), max(v.max() for v in pfl(neg[n]))) for n in ('EPG 150', 'FC2B 150')}
# usable = woken to a rate in the band the RULE works in (GOAL_MIN up), i.e. a drive that could actually steer
woke = {n: a for n, a in neg.items() if max(v.mean() for v in pfl(a)) >= GOAL_MIN}
lateral = {n: lop(pfl(a)) for n, a in woke.items() if lop(pfl(a)) >= 0.25}
# the decisive one, and the only readout the player ever sees: does any of it reach the legs?
drives = {n: steer(a) for n, a in neg.items() if (np.abs(steer(a)) >= TURN_HZ).any()}
d_ok = all(m < 5 for m, _ in quiet.values()) and not lateral and not drives

print()
for label, ok in (('(a) contra DNa02 >= 60 Hz and ipsi < 5 Hz, 8/8, at all six errors', a_ok),
                  (f'(b) mirrored errors within 25%: ' + ', '.join(f'{e} deg {100 * v:.0f}%' for e, v in asym.items()), b_ok),
                  ('(c) a 75 Hz goal flips the registered smell and mote conflicts, 8/8', c_ok),
                  ('(d) the negative holds: nothing in the connectome sets a PFL3 that steers', d_ok)):
    print(('PASS  ' if ok else 'FAIL  ') + label)
print(f'(a) contra DNa02 per error: ' + ', '.join(f'{e:+4d} deg {contra(e).mean():.0f} +-{contra(e).std(ddof=1):.0f} '
                                                  f'(min {contra(e).min():.0f}, ipsi max {ipsi(e).max():.0f})'
                                                  for e in (-135, -90, -45, 45, 90, 135)))
print(f'    facing exactly away (180 deg, the predicted degeneracy): DNa02 L-R '
      f'{(col(goal[180], "DNa02", "left") - col(goal[180], "DNa02", "right")).mean():+.1f} Hz, '
      f'past TURN_HZ in {(np.abs(col(goal[180], "DNa02", "left") - col(goal[180], "DNa02", "right")) >= TURN_HZ).sum()}'
      f'/{len(SEEDS)} seeds')
print('(d) "PFL3 under 5 Hz": ' + ', '.join(f'{n} {m:.1f} Hz on the 12 cells a side, {c:.0f} Hz on the busiest '
                                                f'cell at the loudest seed' for n, (m, c) in quiet.items())
      + ' - the registered line holds on the population mean (the pilot\'s readout) and NOT on the busiest cell')
print('    woken to the rule\'s own band (busiest cell >= ' + f'{GOAL_MIN:.0f} Hz): '
      + ', '.join(f'{n} (L/R {pfl(a)[0].mean():.0f}/{pfl(a)[1].mean():.0f}, {100 * lop(pfl(a)):.0f}% apart, '
                  f'DNa02 L-R {steer(a).mean():+.0f})' for n, a in woke.items()))
print(f'    the same worst condition on a HOTTER live set (every upstream type live, an upper bound on the '
      f'game\'s\n    bigger one): DNa02 L-R {steer(hot).mean():+.1f} Hz mean, {np.abs(steer(hot)).max():.0f} Hz '
      f'worst seed, against TURN_HZ {TURN_HZ:.0f}')
print('    one EPG side at a time: ' + ', '.join(
    f'EPG {k} -> PFL3 L/R {pfl(neg[f"EPG {k} 150"])[0].mean():.0f}/{pfl(neg[f"EPG {k} 150"])[1].mean():.0f}'
    for k in ('left', 'right')) + ' - if PFL3 carried a heading this would follow the driven side')
# d_ok is per SEED (one seed over TURN_HZ falsifies it), so the per-seed worst case is printed beside the mean:
# a mean of 44 Hz would still hide a seed at 65.
worst = max(neg, key=lambda n: np.abs(steer(neg[n])).max())
print('    nothing upstream reaches the legs: max |DNa02 L-R| over every condition above '
      f'{max(abs(steer(a).mean()) for a in neg.values()):.0f} Hz on the mean of 8 seeds and '
      f'{np.abs(steer(neg[worst])).max():.0f} Hz in the worst SINGLE seed ({worst}), against TURN_HZ {TURN_HZ}'
      + ('' if not drives else ' - EXCEPT ' + ', '.join(drives)))
if lateral:
    print('    lopsided but far under the rule\'s own rates: ' + ', '.join(
        f'{n} {100 * v:.0f}% apart' for n, v in lateral.items()))
print('PASS' if a_ok and b_ok and c_ok and d_ok else 'FAIL (see which line)')

# The registered falsifiers, asserted - this script is its own self-check.
for e in (-135, -90, -45, 45, 90, 135):
    assert (contra(e) >= 60).all(), (f'FALSIFIER: goal {e} deg leaves the contralateral DNa02 under TURN_HZ',
                                     contra(e))
assert max(asym.values()) <= 0.25, ('FALSIFIER: the two directions are more than 25% apart', asym)
for n in REGISTERED:
    assert flips[n][2].sum() > len(SEEDS) - 2, (f'FALSIFIER: {n} was not flipped in 2 or more of 8 seeds', flips[n])
assert not drives, ('(d) falsified, and that is a POSITIVE finding: something upstream of PFL3 steers DNa02 past '
                   'TURN_HZ by itself - the connectome setting its own goal', {n: v.mean() for n, v in drives.items()})
