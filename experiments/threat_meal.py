"""A shadow over the food: does the threat shut her mouth, and does it get there before she jumps?

Gibson, Gonzalez, Fernandez, Ramasamy, Tabachnik, Du, Felsen, Maire, Perona & Anderson 2015 (Current Biology 25:1401,
doi:10.1016/j.cub.2015.03.058): a repeated overhead shadow disperses feeding flies from the food, and they are slow to
come back - a defensive internal state that outlasts the shadow by tens of seconds.

THE SHADOW ITSELF IS A LABELLED RULE, not vision: lab.World.senses drives LPLC2 at STIM_HZ x (chunks + 1) / 8
(lab.py, World.loom). Everything after LPLC2 is wiring. The game reads MN9 as EAT (>= FEED_HZ 20) and DNp01's 100 ms
mean as RUN (>= ESCAPE_HZ 60), and a jump clears the shadow, so the ORDER of those two crossings decides what the
player ever sees.

(a)-(e) were registered in de2f861, before anything was driven; (f) and (g) were not, and say so. Measured on
FastBrain(fix_smell=True, wiring='il3LN6'). ONE live set for every arm but the eye panel: lab.SENSOR_TYPES, which is
exactly what lab.py drives, plus ORN_V for the CO2 arm. Seeds 1-3 for the dose arms, 1-12 for the loop and the
ordering. SEEDS ARE POISSON REPLICATES OF ONE BRAIN - one weight set, one sign assignment - not three flies.
Every figure below, and every figure the README and lab.py quote, is from one run of this file.

Result: the veto is real, it needs more LPLC2 than her eyes can raise, and the mechanism is not what (b) guessed.
The loom UNPLUGS MN9 rather than inhibiting it. On screen there is no "fear beats food" state worth naming: she
jumps first, every time.

(a) PASS. 1 s from rest. On the pilot's LB3c 150 Hz meal, LPLC2 at 0 / 40 / 60 / 100 / 150 Hz leaves MN9 at
    72/73/78, 64/66/67, 46/42/47, 17/6/12, 0/0/0 Hz, CB0553 following it down (67-71 ... 0). BUT THE GAME'S MEAL
    IS NOT THE PILOT'S: lab.World.senses feeds LB3c 106 Hz (hunger 0.7, thirst 0.3), and there MN9 reads
    59/62/60, 54/49/50, 41/27/32, 5/11/14, 0/2/0 at the ramp's own rungs 0 / 18.8 / 37.5 / 56.2 / 93.8 Hz. The
    mouth crosses FEED_HZ at about 85 Hz of LPLC2 on the pilot's meal and at about 48 Hz on the game's - ramp
    chunk 2 of 8 - not the "about 100 Hz" this file used to print. DNp01 is already over ESCAPE_HZ at rung 1.
(b) FAIL on the registered threshold, and the mechanism is better than the clause said. Ranked by measured drive
    (presynaptic rate x signed synapses): on the meal alone MN9 is pushed by CB0553 +56,875 against DNge051
    -34,491; under the loom the push is simply gone (the biggest left is CB0573 +227) and the pull has shrunk too
    (DNge051 -15,414). The decisive arm, which the clause never asked for: SILENCING CB0553 WITH NO LOOM ANYWHERE
    gives MN9 3/4/2 Hz, 96% of the loom's whole effect - so the loom works by unplugging the push, not by adding
    pull. Silencing CB0565 under the loom gives back 51% (MN9 48/37/28, one seed under the registered 30);
    CB0565 + DNg108 together 67%; DNg108 alone 0%. So CB0565 carries about HALF, not most. Its larger target is
    not CB0553 (-251 synapses, drive -17,037) but DNge059 (-320, -21,749), and restoring DNge059 + CB0824 to
    their meal rates with CB0565 silenced brings MN9 all the way back (94/90/79 against the meal's 72/73/78).
    Sufficiency holds: holding CB0565 at its loom rate with NO loom drops MN9 to 15/9/15. LPLC2 makes 0 synapses
    onto MN9, CB0553, CB0565 or DNg108, so none of this is a direct line.
(c) FALSIFIED once the doses are matched, and PASS only at the registered one. The arms drive very different cell
    counts (loom 210, touch 77, CO2 67, musty 209, fruity 290, bitter 42). At the registered 150 Hz: touch 55-61,
    CO2 65-71, musty 69-78, fruity 68-75, bitter 0. Matched on cells x Hz against the loom's 210 x 150: TOUCH AT
    409 Hz GIVES MN9 17/20/19, which is the registered falsifier. It saturates there (600 Hz: 21-26), and CB0565
    reads 0.0 Hz at every touch dose, so touch stops the mouth by some other route. The fair comparison is musty,
    which at 150 Hz is already dose-matched (209 cells against 210) and gives 69-78 against the loom's 0: the
    MECHANISM is loom-specific, the READOUT is not.
(d) PASS, and it is a negative finding about Gibson: 500 ms of meal + loom, then the meal alone. MN9 is 0 for
    exactly one 50 ms chunk and from the next ranges 20-140 Hz (mean 83), 3/3. Nothing in this wiring outlasts
    the stimulus, so Gibson's minutes-long defensive state would have to be a second rule.
(e) FALSIFIED as written, and the reason is the readout, not the biology. On the game's own meal DNp01's 100 ms
    mean crosses ESCAPE_HZ at chunk 1 in 3/3 while MN9 first falls under FEED_HZ at chunk 3 / 2 / 1 - a tie in
    seed 3, which the falsifier counts. The game reads DNp01 over 100 ms and MN9 over 50, so the shipped race is
    not a fair one: over 12 seeds DNp01 is first in 10/12 (game meal) and 12/12 (pilot meal) as shipped, and in
    12/12 AT BOTH once both are read over 100 ms. The wobble is a 1-spike-wide readout on a 2-cell group.
(f) NOT REGISTERED. The shipped loop: World.scene('threat') exactly as the game runs it - walking on, react() in
    the loop, the display read after react() - 12 seeds x 1200 chunks, each replayed with the same random numbers
    and LPLC2 silenced (a paired counterfactual, not a second sample). Shadow + food under her comes up in 65 of
    14,400 chunks. The old "Fear beats food" line's state (that, plus MN9 < FEED_HZ) came up in 8 of those 65 -
    IT WAS REACHABLE, and the earlier "0 of 56" was an artefact of a broken harness. But every one of the 8 was
    at 18.8 Hz of LPLC2 or less (two at 0, because react() makes the shadow after senses() has been read), where
    her mouth still runs at ~51 Hz; 3 of the 8 were just as quiet with the shadow removed; and MN9 is 2 cells read
    over 50 ms, so with no shadow and food under her it reads 0 in 7.2% of chunks anyway. The line fired on
    Poisson zeros. One press of "Scare it once" on a SATED fly fires it in 3/3 seeds - because at a 46 Hz sugar
    drive she is barely eating to begin with. She is still eating in 57 of the 65 showings.
(g) NOT REGISTERED. Her REAL EYES (vision.Eyes at sim.EYE_GAIN / MOTION_GAIN) on the same 106 Hz meal. The right
    yardstick is LPLC2 POPULATION RECRUITMENT, not DNp01: the rule drives all 210 cells directly, the eyes have to
    reach them through the wiring. vision.py's own looming disc lights up at most 34 of 210, holds DNp01 at
    0-40 Hz, never gets CB0565 off 0, and leaves MN9 under FEED_HZ in 1 of 78 chunks - the same 1 of 78 as no
    threat at all. The rule lights 112-147 cells at its LOWEST rung (10 of 78) and 209-210 at its top (78 of 78).
    Only a full-field black-to-white strobe at maximum contrast, far beyond anything the game renders, reaches the
    rule's recruitment (124 cells) and the mouth with it (20 of 78), at the CB0565 the rule shows for that
    recruitment (20 Hz either way). How much of the strobe's 20 of 78 is the loom route is NOT separated here: a
    full-field strobe floods the whole optic lobe, so matching the rule on LPLC2 count and on CB0565 is consistent
    with the loom route carrying it, not proof of it. It is an upper bound on the eyes either way, which is all the
    conclusion needs: with the real eyes there is no feeding veto from anything the game draws.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\threat_meal.py      (about 5 minutes)
"""
# Each clause: what it predicts, and what would falsify it. Measured on FastBrain(fix_smell=True, wiring='il3LN6'),
# seeds 1-3, 1 s from rest unless the clause says chunks, the meal being LB3c at 150 Hz throughout.
REGISTERED = [
    ('a', 'veto',
     'LB3c 150 Hz + LPLC2 150 Hz: MN9 = 0 Hz in 3/3 and CB0553 = 0 Hz in 3/3; at LPLC2 40 Hz MN9 stays >= 55 Hz',
     'MN9 > 10 Hz at LPLC2 150 Hz in any seed'),
    ('b', 'mechanism',
     'silencing CB0565 alone restores MN9 to >= 30 Hz under sugar + loom 150 Hz',
     'MN9 stays below 10 Hz - the veto is carried by something other than CB0565 and the mechanism claim is wrong'),
    ('c', 'specificity',
     'of touch (BM_*), CO2 (ORN_V), musty and fruity at 150 Hz on the same meal, none drops MN9 below 40 Hz, '
     'while bitter does',
     'any of those four drops MN9 below 20 Hz'),
    ('d', 'no persistence',
     'after the loom stops, MN9 is back above FEED_HZ (20) within 3 chunks of 50 ms, 3/3 - Gibson\'s decaying '
     'state is not in this wiring',
     'MN9 stays below FEED_HZ for more than 3 chunks in any seed'),
    ('e', 'ordering',
     "with the game's own ramp on a fly already eating, the chunk at which DNp01's 100 ms mean first crosses "
     'ESCAPE_HZ (60) is EARLIER than the chunk at which MN9 first falls below FEED_HZ (20), in 3/3 - she jumps '
     "before the meal stops, and lab.py's \"Fear beats food\" line can never fire",
     'MN9 falls below FEED_HZ first (or at the same chunk) in any seed'),
]

import random

import numpy as np

from fastbrain import FastBrain, W_SYN, _seed, tonic_mv
from lab import (World, SENSOR_TYPES, BITTER, TOUCH, FRUITY, MUSTY, STIM_HZ, FEED_HZ, ESCAPE_HZ, CHUNK_MS,
                 HUNGER_START, THIRST_START, SPEEDS, MOUTH_STOPS_HZ)

for _k, _n, _c, _f in REGISTERED:
    print(f'({_k}) {_n}: {_c}\n      FALSIFIED IF {_f}')
print()

SEEDS, LOOP_SEEDS, MS, CO2 = (1, 2, 3), range(1, 13), 1000, ['ORN_V']
PILOT = float(STIM_HZ)                     # the meal the clauses were registered on: LB3c held at 150 Hz
GAME = STIM_HZ * (0.35 + 0.65 * HUNGER_START) * (1 - 0.4 * THIRST_START)   # 106 Hz: what World.senses feeds LB3c
MEALS = (('pilot 150', PILOT), ('game  106', GAME))
WALK_S = dict(SPEEDS)['normal']            # the lab's walker, its own timer: one step per 0.12 s
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')             # the game's brain
# ONE live set for every arm but (g), which adds her eye cells and says so: the lab's own (LabScreen.run_brain
# drives SENSOR_TYPES and nothing else), plus ORN_V, which only (c)'s CO2 arm drives.
# live_start zeroes the refractory period of every type in it, but a type that
# never fires cannot notice: the meal alone gives the same MN9 and CB0553 to the decimal with ORN_V in or out of the
# set. Her tonic SAG input is NOT here, because it is not in the lab's set either - World.senses offers it and
# live_step drops it. The pilot run drove it, which is why its clause (e) read differently.
b.live_start(SENSOR_TYPES + CO2)
pre_of = np.repeat(np.arange(b.n), np.diff(b.ptr))
mx = lambda a, t: np.array([float(r[b.groups[t]].max()) for r in a])    # the game's readout: the busier cell
per = lambda v: ' '.join(f'{x:5.1f}' for x in v)
hz = lambda r, t: float(r[b.groups[t]].max())
N = lambda t: len(b.groups[t])


def run(rates, bias=(), silent=()):
    """Every neuron's mean rate (Hz) per seed, MS from rest, driven by {type: Hz}.
    bias: ((type, Hz), ...) held near that rate by a steady current (FastBrain.set_bias: regular, not Poisson, and
    it leaves the refractory period alone). silent: types that cannot fire and whose synapses carry nothing."""
    for t, want in bias:
        b.set_bias(b.groups[t], tonic_mv(want))
    if silent:
        b.silence(list(silent))
    out = []
    for s in SEEDS:
        _seed(s)
        b.rest()
        out.append(b.live_step(dict(rates), MS))
    if silent:
        b.silence(list(silent), on=False)
    for t, _ in bias:
        b.set_bias(b.groups[t], 0.0)
    return np.array(out)


def syn(pre, post):
    """Signed synapses from every cell of type `pre` onto type `post` (w0 is mV per spike, W_SYN per synapse)."""
    return int(round(sum(b.w0[b.ptr[i]:b.ptr[i + 1]][np.isin(b.post[b.ptr[i]:b.ptr[i + 1]], b.groups[post])].sum()
                         for i in b.groups[pre]) / W_SYN))


def inputs(rates, target):
    """Inputs to `target` ranked by MEASURED drive: each presynaptic cell's own measured rate x its signed synapses
    onto the target (spikes x synapses per second), summed per type. Never a two-hop synapse product."""
    d = {}
    for e in np.flatnonzero(np.isin(b.post, b.groups[target])):
        p = int(pre_of[e])
        d[str(b.label[p])] = d.get(str(b.label[p]), 0.0) + float(rates[p] * b.w0[e] / W_SYN)
    return sorted(d.items(), key=lambda kv: -kv[1])


def drive(rates, target):
    """The four biggest pushes and the four biggest pulls on `target`, by measured drive."""
    out = [kv for kv in inputs(rates, target) if abs(kv[1]) >= 1]
    fmt = lambda kv: f'{kv[0]} {kv[1]:+.0f}'
    return ', '.join(map(fmt, out[:4])) + ' | ' + ', '.join(map(fmt, out[::-1][:4]))


one = lambda rates, target, t: next(v for k, v in inputs(rates, target) if k == t)

# ---- (a) the dose ladder: how much loom it takes to shut her mouth, at both meal strengths
RUNGS = [STIM_HZ * k / 8 for k in (1, 2, 3, 5)]                    # the game's own ramp (World.loom), chunks 0,1,2,4
LOOMS = sorted([0.0, *RUNGS, 40.0, 60.0, 100.0, PILOT])
print(f'(a) a meal + a loom, 1 s from rest, seeds {SEEDS} (busier cell of each pair). The rungs marked * are the '
      f"game's own ramp,\n    LPLC2 = {STIM_HZ} x (chunks + 1) / 8; the game's own meal is LB3c {GAME:.0f} Hz "
      f'(hunger {HUNGER_START}, thirst {THIRST_START}), not the pilot\'s {STIM_HZ}.')
ladder = {}
for meal_name, meal in MEALS:
    for loom in LOOMS:
        ladder[meal, loom] = a = run({'LB3c': meal, 'LPLC2': loom})
        print(f'    LB3c {meal_name}  LPLC2 {loom:5.1f} Hz {"*" if loom in RUNGS else " "}  MN9 {per(mx(a, "MN9"))} | '
              f'CB0553 {per(mx(a, "CB0553"))} | DNp01 {per(mx(a, "DNp01"))} | LPLC2 {mx(a, "LPLC2").mean():5.1f}')


def crosses(meal):
    """The LPLC2 drive at which MN9 (mean over seeds) falls through FEED_HZ, straight line between the rungs."""
    xy = [(x, mx(ladder[meal, x], 'MN9').mean()) for x in LOOMS]
    for (x0, y0), (x1, y1) in zip(xy, xy[1:]):
        if y0 >= FEED_HZ > y1:
            return x0 + (x1 - x0) * (y0 - FEED_HZ) / (y0 - y1)
    return float('nan')


feed_at = {meal: crosses(meal) for _, meal in MEALS}
ramp_chunk = next((k for k in range(8) if STIM_HZ * (k + 1) / 8 >= feed_at[GAME]), None)
print(f'    the mouth falls under FEED_HZ ({FEED_HZ}) at about {feed_at[PILOT]:.0f} Hz of LPLC2 on the pilot\'s '
      f'{STIM_HZ} Hz meal and at about\n    {feed_at[GAME]:.0f} Hz on the game\'s own {GAME:.0f} Hz meal - the ramp '
      f'reaches that at chunk {ramp_chunk} of 8.')

# ---- (b) the mechanism: is CB0565 the cell that does it?
print(f'\n(b) mechanism, on the pilot\'s {STIM_HZ} Hz meal (the strength the clause was registered on).')
print('    MN9\'s inputs by SIGNED SYNAPSES (v783): '
      + ', '.join(f'{t} {syn(t, "MN9"):+d}' for t in ('DNge062', 'CB0553', 'CB0493', 'CB0565', 'LPLC2')))
print('    Synapses (signed, v783): '
      + ', '.join(f'{p} -> {q} {syn(p, q):+d}' for p, q in
                  (('LPLC2', 'MN9'), ('LPLC2', 'CB0553'), ('LPLC2', 'CB0565'), ('LPLC2', 'DNg108'),
                   ('CB0565', 'CB0553'), ('CB0565', 'DNge059'), ('CB0553', 'MN9'))))
for name, a in (('meal alone  ', ladder[PILOT, 0.0]), ('meal + loom ', ladder[PILOT, PILOT])):
    print(f'    MN9 inputs, {name} by measured drive (push | pull): {drive(a.mean(0), "MN9")}')
    print(f'    CB0553 inputs, {name} same:                        {drive(a.mean(0), "CB0553")}')
fear = ladder[PILOT, PILOT].mean(0)
print(f'    CB0565\'s own two targets under the loom, by measured drive: DNge059 '
      f'{one(fear, "DNge059", "CB0565"):+.0f} ({syn("CB0565", "DNge059"):+d} synapses) against CB0553 '
      f'{one(fear, "CB0553", "CB0565"):+.0f} ({syn("CB0565", "CB0553"):+d})')
CHAIN = ('LPLC2', 'CB0565', 'DNge059', 'CB0824', 'CB0553', 'MN9')
held = {t: mx(ladder[PILOT, 0.0], t).mean() for t in CHAIN}            # each cell's own rate on the meal alone
arms, ARMS_B = {}, (
    ('meal alone', 0.0, {}),
    ('meal + loom 150', PILOT, {}),
    ('+ loom, CB0565 silent', PILOT, dict(silent=['CB0565'])),
    ('+ loom, DNg108 silent', PILOT, dict(silent=['DNg108'])),
    ('+ loom, CB0565 + DNg108 silent', PILOT, dict(silent=['CB0565', 'DNg108'])),
    ('+ loom, CB0553 held at its meal rate', PILOT, dict(bias=[('CB0553', held['CB0553'])])),
    ('+ loom, CB0565 silent, DNge059 + CB0824 held', PILOT,
     dict(silent=['CB0565'], bias=[('DNge059', held['DNge059']), ('CB0824', held['CB0824'])])),
    ('NO loom, CB0553 silent', 0.0, dict(silent=['CB0553'])),
    ('NO loom, CB0565 held at its loom rate', 0.0,
     dict(bias=[('CB0565', mx(ladder[PILOT, PILOT], 'CB0565').mean())])),
)
for name, loom, kw in ARMS_B:
    arms[name] = a = ladder[PILOT, loom] if not kw else run({'LB3c': PILOT, 'LPLC2': loom}, **kw)
    print(f'    {name:44s} MN9 {per(mx(a, "MN9"))} | '
          + '  '.join(f'{t} {mx(a, t).mean():5.1f}' for t in CHAIN[1:]))
base, veto = mx(arms['meal alone'], 'MN9').mean(), mx(arms['meal + loom 150'], 'MN9').mean()
share = lambda name: 100 * (1 - (mx(arms[name], 'MN9').mean() - veto) / max(base - veto, 1e-9))
print(f'    the loom costs MN9 {base:.0f} -> {veto:.1f} Hz. Silencing CB0553 with NO LOOM ANYWHERE costs '
      f'{base:.0f} -> {mx(arms["NO loom, CB0553 silent"], "MN9").mean():.1f} Hz,\n    '
      f'{share("NO loom, CB0553 silent"):.0f}% of the loom\'s whole effect: the loom unplugs the push rather than '
      f'adding pull. CB0565 silenced under the loom\n    gives back '
      f'{100 - share("+ loom, CB0565 silent"):.0f}% of it, CB0565 + DNg108 '
      f'{100 - share("+ loom, CB0565 + DNg108 silent"):.0f}%, DNg108 alone '
      f'{100 - share("+ loom, DNg108 silent"):.0f}%.')

# ---- (c) specificity: is it the loom, or does anything loud shut her mouth?
print(f'\n(c) specificity: the same {STIM_HZ} Hz meal + something else, at the registered {STIM_HZ} Hz and again '
      f'DOSE-MATCHED on cells x Hz\n    to the loom ({N("LPLC2")} LPLC2 cells x {STIM_HZ} Hz). Touch is pushed past '
      'its match too, to show whether it saturates.')
ARMS_C = (('loom (LPLC2)', ['LPLC2']), ('touch (BM_*)', TOUCH), ('CO2 (ORN_V)', CO2), ('musty', MUSTY),
          ('fruity', FRUITY), ('bitter', BITTER))
spec, dose = {}, {}
for name, types in ARMS_C:
    cells = sum(N(t) for t in types)
    matched = round(STIM_HZ * N('LPLC2') / cells, 1)
    dose[name] = (cells, matched)
    for tag, rate in (('registered', float(STIM_HZ)), ('matched', matched)) + \
                     ((('past it', 600.0),) if name.startswith('touch') else ()):
        a = spec[name, 'registered'] if (tag == 'matched' and abs(rate - STIM_HZ) < 1.0) else \
            run({'LB3c': PILOT, **{t: rate for t in types}})
        spec[name, tag] = a
        print(f'    + {name:14s} {cells:3d} cells x {rate:5.1f} Hz = {cells * rate:6.0f} ({tag:10s}) '
              f'MN9 {per(mx(a, "MN9"))} | CB0553 {per(mx(a, "CB0553"))} | CB0565 {mx(a, "CB0565").mean():5.1f}')

# ---- (d) does anything of the fear outlast the shadow?
print(f'\n(d) persistence: 500 ms of meal + loom {STIM_HZ} Hz, then the meal alone, MN9 per {CHUNK_MS} ms chunk')
after = []
for s in SEEDS:
    _seed(s)
    b.rest()
    rates = [{'LB3c': PILOT, 'LPLC2': PILOT}] * 10 + [{'LB3c': PILOT, 'LPLC2': 0.0}] * 20
    mn9 = [float(b.live_step(r, CHUNK_MS)[b.groups['MN9']].max()) for r in rates]
    after.append(mn9[10:])
    print(f'    seed {s}: during ' + ' '.join(f'{x:3.0f}' for x in mn9[:10])
          + ' | after ' + ' '.join(f'{x:3.0f}' for x in mn9[10:]))
back = [next((k for k, x in enumerate(m) if x > FEED_HZ), 99) for m in after]   # chunks until it eats again
tail = np.array(after)[:, 1:]
print(f'    chunks of {CHUNK_MS} ms until MN9 is back over FEED_HZ: {back}; from then on it ranges '
      f'{tail.min():.0f}-{tail.max():.0f} Hz (mean {tail.mean():.0f}).')


# ---- (e) the ordering, on the game's own ramp
LEAD = 4                                   # chunks of the meal alone before the shadow, so chunk 0's 100 ms mean is real


def ramp(seed, chunks, meal):
    """The game's ramp (World.loom) on a fly already eating, with no World and no react(), so the ramp runs to the
    end and both crossings are visible: LEAD chunks of the meal, then LPLC2 = STIM_HZ x (chunks + 1) / 8.
    The meal is HELD at `meal` on purpose and the arm says so - the pilot's version ran a World with react() never
    called, which froze her hunger silently and so never let the meal weaken as she ate. (f) has the real loop."""
    _seed(seed)
    b.rest()
    out = []
    for k in range(LEAD + chunks):
        r = b.live_step({'LB3c': meal, 'LPLC2': 0.0 if k < LEAD else STIM_HZ * min(1.0, (k - LEAD + 1) / 8)}, CHUNK_MS)
        out.append((hz(r, 'MN9'), hz(r, 'DNp01')))
    return np.array(out)


def first(v, thresh, over, width):
    """The first chunk after the lead at which v's running mean over `width` chunks is over (or under) thresh, as
    the game reads it (World.react keeps one previous chunk); 99 = never."""
    m = np.convolve(v, np.ones(width) / width)[:len(v)][LEAD:]
    hit = m >= thresh if over else m < thresh
    return int(np.argmax(hit)) if hit.any() else 99


print(f"\n(e) ordering, the game's ramp on a fly already eating (chunk 0 = the shadow's first {CHUNK_MS} ms). The "
      f'game reads DNp01 over\n    {2 * CHUNK_MS} ms and MN9 over {CHUNK_MS}, so the shipped race is not a fair '
      f'one; the last column reads BOTH over {2 * CHUNK_MS} ms.')
order = {}
for meal_name, meal in MEALS:
    for s in LOOP_SEEDS:
        t = ramp(s, 16, meal)
        order[meal, s] = (first(t[:, 1], ESCAPE_HZ, True, 2), first(t[:, 0], FEED_HZ, False, 1),
                          first(t[:, 1], ESCAPE_HZ, True, 2), first(t[:, 0], FEED_HZ, False, 2))
        if s in SEEDS:
            print(f'    LB3c {meal_name}, seed {s}: MN9   ' + ' '.join(f'{x:3.0f}' for x in t[LEAD:LEAD + 10, 0])
                  + '\n                           DNp01 ' + ' '.join(f'{x:3.0f}' for x in t[LEAD:LEAD + 10, 1])
                  + f'   RUN at chunk {order[meal, s][0]}, EAT stops at {order[meal, s][1]} '
                  f'({CHUNK_MS} ms) / {order[meal, s][3]} ({2 * CHUNK_MS} ms)')
wins = {}
for meal_name, meal in MEALS:
    k = [order[meal, s] for s in LOOP_SEEDS]
    wins[meal] = (sum(r < e for r, e, _, _ in k), sum(r == e for r, e, _, _ in k), sum(r < e for _, _, r, e in k))
    print(f'    LB3c {meal_name}, {len(LOOP_SEEDS)} seeds: DNp01 first on the shipped {CHUNK_MS} ms EAT readout in '
          f'{wins[meal][0]}/{len(k)} (ties {wins[meal][1]}), and on a\n    matched {2 * CHUNK_MS} ms readout in '
          f'{wins[meal][2]}/{len(k)}. The wobble is the 1-spike-wide readout on a 2-cell group, not the wiring.')
cross = [order[GAME, s][:2] for s in SEEDS]                             # the registered clause: seeds 1-3, as written
held_cross = [order[PILOT, s][:2] for s in SEEDS]


# ---- (f) NOT REGISTERED: the shipped loop, with a paired shadow-removed counterfactual
def play(seed, chunks, make=World, hunger=None, keep=True, scare_at=None):
    """The lab's own loop (LabScreen.run_brain + after_chunk + its 0.12 s walker) on the shipped 'threat' scene.
    Returns the sense dict per chunk and a row per chunk, every field read AFTER react(), as explain() reads them.
    keep=False with scare_at=k: one press of the lab's 'Scare it once' button instead of the scene's keep_scaring."""
    w = make()
    w.scene('threat')
    w.keep_scaring = keep
    if hunger is not None:
        w.hunger = hunger
    random.seed(seed)                   # react(), jump() and the walker draw from the global RNG
    _seed(seed)
    b.rest()
    senses, rows, walked = [], [], 0.0
    for k in range(chunks):
        while walked <= k * CHUNK_MS / 1000:
            w.step()
            walked += WALK_S
        if k == scare_at:
            w.scare()
        s = w.senses()
        senses.append(s)
        r = b.live_step(s, CHUNK_MS)
        eat, run_hz = hz(r, 'MN9'), hz(r, 'DNp01')
        seen, at = hz(r, 'LPLC2'), w.fly               # `seen` is what the lab's hist['shadow'][-1] holds
        ev = w.react(eat, run_hz, hz(r, TOUCH[0]), 0.0)    # pain and values are inert: no bitter, no smell in here
        tastes = set(w.contact())
        rows.append(dict(drive=s.get('LPLC2', 0.0), seen=seen, eat=eat, run=run_hz, run100=w.run_100,
                         shadow=w.shadow is not None, meal=bool({'sugar', 'salt'} & tastes), jump='escape' in ev,
                         flew=w.flight is not None, moved=abs(w.fly[0] - at[0]) + abs(w.fly[1] - at[1])))
    return senses, rows


def replay(seed, senses):
    """The same sensory sequence again from the same seed, with the LPLC2 cells held silent: they take their Poisson
    kicks and pass nothing on. The rates are untouched, so the kernel draws the SAME random numbers in the same
    order - this is the shadow removed from THIS run, not a second sample. Returns MN9 per chunk."""
    b.silence(['LPLC2'])
    _seed(seed)
    b.rest()
    out = [hz(b.live_step(s, CHUNK_MS), 'MN9') for s in senses]
    b.silence(['LPLC2'], on=False)
    return out


CHUNKS = 1200                                                # 60 s of her life per seed
print(f"\n(f) NOT REGISTERED, measured after the clauses: the shipped loop. scene('threat') as the game runs it - "
      f'walking on, react()\n    in the loop, the display read after react() - {len(LOOP_SEEDS)} seeds x {CHUNKS} '
      f'chunks, each with a PAIRED counterfactual (the same\n    chunks, the same random numbers, LPLC2 silenced).')
showings, fired, jumped, blind_eat = [], [], [], []
for s in LOOP_SEEDS:
    senses, rows = play(s, CHUNKS)
    off = replay(s, senses)
    for k, r in enumerate(rows):
        if r['shadow'] and r['meal']:
            showings.append((s, k, r, off[k]))
        if r['jump']:
            jumped.append(r)
        if r['meal'] and not r['shadow']:
            blind_eat.append(off[k])
    if s in SEEDS:
        print(f'    seed {s}: first jump at chunk {next((k for k, r in enumerate(rows) if r["jump"]), None)}, '
              f'{sum(r["jump"] for r in rows)} jumps; shadow + food under her in '
              f'{sum(r["shadow"] and r["meal"] for r in rows)} chunks, MN9 < FEED_HZ in '
              f'{sum(r["shadow"] and r["meal"] and r["eat"] < FEED_HZ for r in rows)} of them')
fired = [x for x in showings if x[2]['eat'] < FEED_HZ]
print(f'    shadow + food under her ("a showing") in {len(showings)} of {len(LOOP_SEEDS) * CHUNKS} chunks; she '
      f'jumped {len(jumped)} times, moving\n    {min(r["moved"] for r in jumped)}-{max(r["moved"] for r in jumped)} '
      f'cells (she flies in {sum(r["flew"] for r in jumped)} of them: this world has no surfaces).')
print(f'    THE OLD LINE ("Fear beats food", showing + MN9 < FEED_HZ) was displayable in {len(fired)} of '
      f'{len(showings)} showings ({100 * len(fired) / max(len(showings), 1):.1f}%).')
for s, k, r, off in fired:
    print(f'        seed {s:2d} chunk {k:4d}: LPLC2 driven at {r["drive"]:5.1f} Hz, MN9 {r["eat"]:3.0f} Hz; the SAME '
          f'chunk with LPLC2 silenced: MN9 {off:3.0f} Hz')
if fired:
    top = max(r['drive'] for _, _, r, _ in fired)
    rung = min(LOOMS, key=lambda x: abs(x - top))
    print(f'    {sum(o < FEED_HZ for _, _, _, o in fired)} of the {len(fired)} were under FEED_HZ with the shadow '
          f'removed too, and {sum(r["drive"] == 0 for _, _, r, _ in fired)} had no loom drive at all in the chunk '
          f'the line\n    would have shown in (react() made the shadow after senses() was read). The highest drive '
          f'any of them saw was {top:.1f} Hz,\n    where (a) puts MN9 at {mx(ladder[GAME, rung], "MN9").mean():.0f} '
          f'Hz on her own meal. MN9 is {N("MN9")} cells read over {CHUNK_MS} ms, so one spike is '
          f'{1000 // CHUNK_MS} Hz and a\n    chunk with no spike reads 0: with the shadow gone and food under her, '
          f'MN9 was 0 in {100 * np.mean([x == 0 for x in blind_eat]):.1f}% of {len(blind_eat)} chunks. The line '
          'fires on\n    Poisson zeros, not on a veto.')
eating = sum(r['eat'] >= FEED_HZ for _, _, r, _ in showings)
print(f'    THE SHIPPED LINE: over the same {len(showings)} showings her MEASURED looming cells read 0 Hz in '
      f'{sum(r["seen"] == 0 for _, _, r, _ in showings)} of them (react()\n    makes the new shadow after senses() '
      f'was read), >= 100 Hz in {sum(r["seen"] >= 100 for _, _, r, _ in showings)}, and she is eating '
      f'(MN9 >= FEED_HZ) in {eating} of {len(showings)} ({100 * eating / max(len(showings), 1):.0f}%).')
sated = []
for s in SEEDS:
    _, rows = play(s, 24, hunger=0.0, keep=False, scare_at=6)
    sated.append([(r['shadow'] and r['meal'] and r['eat'] < FEED_HZ) for r in rows])
    print(f'    one press of "Scare it once" on a sated fly (hunger 0, LB3c '
          f'{STIM_HZ * 0.35 * (1 - 0.4 * THIRST_START):.0f} Hz), seed {s}: MN9 '
          + ' '.join(f'{r["eat"]:3.0f}' for r in rows[:12]) + f'  the old line fires in {sum(sated[-1])} chunks')
print(f'    the old line fires on a sated fly in {sum(any(x) for x in sated)}/{len(SEEDS)} seeds - because she is '
      'not eating at all, not because the shadow stopped her.')
import room                                       # the 3D game's bedroom: the same scene, but it has surfaces
flew = [r for s in SEEDS for r in play(s, 60, make=room.world)[1] if r['jump']]
print(f'    the 3D game uses room.world(), which HAS surfaces, so jump() takes its take_off() branch: of {len(flew)} '
      f'jumps there she flew in {sum(r["flew"] for r in flew)}.\n    The terminal lab uses a bare World(), where she '
      'lands 6-12 cells away. Only there is she still beside the food after a jump.')

# ---- (g) NOT REGISTERED: the same question with her real eyes instead of the labelled rule
from vision import Eyes                                           # noqa: E402  (heavy, and only this panel needs it)
from sim import EYE_GAIN, MOTION_GAIN                             # noqa: E402

print(f"\n(g) NOT REGISTERED: her REAL EYES on the same {GAME:.0f} Hz meal, at the game's own gains (sim.EYE_GAIN, "
      'MOTION_GAIN).\n    The shadow is a rule that drives LPLC2 directly; the eyes have to recruit LPLC2 through '
      'the wiring. The honest\n    yardstick is how much of the LPLC2 population each one lights up, not DNp01.')
eyes = Eyes(b)
b.live_start(SENSOR_TYPES + eyes.types)            # the eye panel's own live set: the game wires these up too
slot = {int(t): k for k, t in enumerate(b.targets)}
eslots = np.array([slot[int(c)] for c in eyes.cells])
egain = np.where(eyes.motion, MOTION_GAIN, EYE_GAIN)
H, NL, PRE, HOLD = 64, 20, 20, 6
yy, xx = np.mgrid[0:H, 0:H]
disc = (yy - (H - 1) / 2) ** 2 + (xx - (H - 1) / 2) ** 2
rad = [min(32.0, np.degrees(np.arctan2(0.1, (NL - k) * 0.05)) / 2.7) for k in range(1, NL + 1)]   # vision.py's disc


def eye_frames(kind):
    """PRE chunks of grey, then the stimulus: vision.py's own looming disc, or a full-field black-to-white strobe
    at maximum contrast, a chunk apart - far louder than anything the game ever renders."""
    for k in range(-PRE, NL + HOLD):
        f = np.full((H, H), 0.6, np.float32)
        if k >= 0 and kind == 'loom':
            f[disc < rad[min(k, NL - 1)] ** 2] = 0.05
        elif k >= 0 and kind == 'strobe':
            f[:] = 1.0 if k % 2 else 0.0
        yield f


def chunks(label, rates, seen=None):
    """NL + HOLD chunks of `rates` per seed, optionally with a per-chunk eye drive. Per chunk: how many LPLC2 cells
    fired at all, then DNp01, CB0565 (the veto cell) and MN9."""
    rows = []
    for s in SEEDS:
        _seed(s)
        b.rest()
        for k in range(PRE if seen else 0, len(seen) if seen else NL + HOLD):
            h = seen[k] if seen else None
            r = b.live_step(rates, CHUNK_MS, extra=None if h is None else (eslots, h * egain))
            rows.append((int((r[lplc2] > 0).sum()), hz(r, 'DNp01'), hz(r, 'CB0565'), hz(r, 'MN9')))
    eye[label] = a = np.array(rows)
    print(f'    {label:38s} LPLC2 cells firing {a[:, 0].min():3.0f}-{a[:, 0].max():3.0f} of {N("LPLC2")}, '
          f'DNp01 {a[:, 1].min():3.0f}-{a[:, 1].max():3.0f} Hz, CB0565 {a[:, 2].max():3.0f} Hz at most, MN9 '
          f'{a[:, 3].min():3.0f}-{a[:, 3].max():3.0f} Hz, under FEED_HZ in {int((a[:, 3] < FEED_HZ).sum())} of '
          f'{len(a)}')
    return a


lplc2, eye = b.groups['LPLC2'], {}
for kind in ('loom', 'strobe'):
    eyes.reset()
    drives = [eyes.step(*eyes.box(np.stack([f] * 2)), CHUNK_MS / 1000) for f in eye_frames(kind)]
    top = max(0.0 if h is None else float((h * egain).max()) for h in drives)
    eye[kind] = chunks(f'eyes: {kind} (up to {top:.0f} Hz on her eye cells)', {'LB3c': GAME}, drives)
for tag, rung in (('the ramp\'s lowest rung', RUNGS[0]), ('where the mouth goes', round(feed_at[GAME], 1)),
                  ('the top of the ramp', PILOT)):
    eye[rung] = chunks(f'the RULE at {rung:5.1f} Hz ({tag})', {'LB3c': GAME, 'LPLC2': rung})
eye['floor'] = chunks('nothing at all (the Poisson floor)', {'LB3c': GAME})
print(f'    the eye-seen loom lights up {eye["loom"][:, 0].max():.0f} of {N("LPLC2")} LPLC2 cells at its busiest, '
      f'against the rule\'s {eye[RUNGS[0]][:, 0].min():.0f}-{eye[RUNGS[0]][:, 0].max():.0f} at its LOWEST rung, and '
      f'leaves the meal exactly where\n    no threat at all leaves it ({int((eye["loom"][:, 3] < FEED_HZ).sum())} '
      f'chunk under FEED_HZ against the floor\'s {int((eye["floor"][:, 3] < FEED_HZ).sum())}). Only the strobe, '
      f'which the game never renders, reaches the\n    rule\'s recruitment, and the mouth with it - at the same '
      f'CB0565 the rule shows for that recruitment ({eye["strobe"][:, 2].max():.0f} Hz against the rule\'s '
      f'{eye[RUNGS[0]][:, 2].max():.0f} at\n    its lowest rung and {eye[PILOT][:, 2].max():.0f} at its top), while '
      f'the eye loom never gets CB0565 off {eye["loom"][:, 2].max():.0f} Hz.')

# ---- the graded verdict
mn9 = lambda a: mx(a, 'MN9')
cut, loud = arms['+ loom, CB0565 silent'], {n: spec[n, 'registered'] for n, _ in ARMS_C if n != 'loom (LPLC2)'}
matched = {n: spec[n, 'matched'] for n, _ in ARMS_C if n != 'loom (LPLC2)'}
got = {
    'a': ((mn9(ladder[PILOT, PILOT]) == 0).all() and (mx(ladder[PILOT, PILOT], 'CB0553') == 0).all()
          and (mn9(ladder[PILOT, 40.0]) >= 55).all(), (mn9(ladder[PILOT, PILOT]) > 10).any(),
          f'MN9 at loom 150 {per(mn9(ladder[PILOT, PILOT]))}, CB0553 {per(mx(ladder[PILOT, PILOT], "CB0553"))}, '
          f'MN9 at loom 40 {per(mn9(ladder[PILOT, 40.0]))}; the mouth crosses FEED_HZ at {feed_at[PILOT]:.0f} Hz of '
          f'LPLC2 on this meal and at {feed_at[GAME]:.0f} Hz on the game\'s own'),
    'b': ((mn9(cut) >= 30).all(), (mn9(cut) < 10).all(),
          f'CB0565 silenced, meal + loom 150: MN9 {per(mn9(cut))} - {100 - share("+ loom, CB0565 silent"):.0f}% of '
          f'the loom\'s effect, about half. The decisive arm the clause never asked for: CB0553 silenced with NO '
          f'loom gives MN9 {per(mn9(arms["NO loom, CB0553 silent"]))}, {share("NO loom, CB0553 silent"):.0f}% of it'),
    'c': (all((mn9(a) >= 40).all() for a in loud.values()) and (mn9(loud['bitter']) < 40).all(),
          any((mn9(a) < 20).any() for n, a in matched.items() if n != 'bitter'),
          'at the registered 150 Hz: ' + ' '.join(f'{n.split()[0]} {mn9(a).min():.0f}-{mn9(a).max():.0f}'
                                                  for n, a in loud.items())
          + '. DOSE-MATCHED on cells x Hz: '
          + ' '.join(f'{n.split()[0]} {mn9(a).min():.0f}-{mn9(a).max():.0f} at {dose[n][1]:.0f} Hz'
                     for n, a in matched.items())),
    'd': (all(k <= 3 for k in back), any(k > 3 for k in back),
          f'chunks of 50 ms until MN9 is back above {FEED_HZ}: {back}, then {tail.min():.0f}-{tail.max():.0f} Hz'),
    'e': (all(r < e for r, e in cross), any(r >= e for r, e in cross),
          f'(RUN chunk, EAT-stops chunk) per seed on the game\'s own meal: {cross}; on the pilot\'s held 150 Hz '
          f'meal: {held_cross}. Over {len(LOOP_SEEDS)} seeds DNp01 is first in {wins[GAME][0]}/'
          f'{len(LOOP_SEEDS)} and {wins[PILOT][0]}/{len(LOOP_SEEDS)} on the shipped readouts, and in '
          f'{wins[GAME][2]}/{len(LOOP_SEEDS)} and {wins[PILOT][2]}/{len(LOOP_SEEDS)} once both are read over '
          f'{2 * CHUNK_MS} ms'),
}
print()
for key, name, claim, falsifier in REGISTERED:
    ok, falsified, detail = got[key]
    print(f'{"FALSIFIED" if falsified else "PASS" if ok else "FAIL":10s}({key}) {name}: {detail}')
    if falsified:
        print(f'          falsifier met: {falsifier}')

# every figure this file publishes, pinned: these fail if the number moves, not if it merely drifts in spirit
assert (mn9(ladder[PILOT, PILOT]) == 0).all() and 80 <= feed_at[PILOT] <= 90 and 44 <= feed_at[GAME] <= 52
assert abs(MOUTH_STOPS_HZ - feed_at[GAME]) <= 5, 'lab.MOUTH_STOPS_HZ is the number the lab prints: pin it here'
assert mn9(arms['NO loom, CB0553 silent']).max() <= 5 and share('NO loom, CB0553 silent') >= 90, 'the decisive arm'
assert 40 <= 100 - share('+ loom, CB0565 silent') <= 60, 'CB0565 carries about half'
assert one(fear, 'DNge059', 'CB0565') < one(fear, 'CB0553', 'CB0565'), "CB0565's bigger target is DNge059"
assert syn('DNge062', 'MN9') > syn('CB0553', 'MN9') > syn('CB0493', 'MN9'), 'MN9 by synapses, not by drive'
assert mn9(spec['touch (BM_*)', 'matched']).min() < FEED_HZ <= mn9(spec['musty', 'matched']).min(), 'dose-matched'
assert len(fired) == 8 and len(showings) == 65 and sum(r['seen'] == 0 for _, _, r, _ in showings) == 32
assert sum(o < FEED_HZ for _, _, _, o in fired) == 3 and eating == 57, 'the paired counterfactual'
assert sum(any(x) for x in sated) == len(SEEDS), 'one scare on a sated fly'
assert eye['loom'][:, 0].max() == 34 < 112 == eye[RUNGS[0]][:, 0].min(), 'LPLC2 recruitment: eyes vs rule'
assert (eye['loom'][:, 3] < FEED_HZ).sum() == 1 == (eye['floor'][:, 3] < FEED_HZ).sum(), 'the eye loom is the floor'
assert (eye['strobe'][:, 3] < FEED_HZ).sum() == 20 and eye['strobe'][:, 0].max() == 124, 'the strobe does reach it'
print(f'\nthreat_meal OK: {len(showings)} showings, {len(fired)} old-line firings, all at a '
      f'{max(r["drive"] for _, _, r, _ in fired):.0f} Hz drive or less')
