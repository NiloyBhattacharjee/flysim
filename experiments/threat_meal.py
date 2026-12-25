"""A shadow over the food: does the threat shut her mouth, and does it get there before she jumps?

Gibson, Gonzalez, Fernandez, Ramasamy, Tabachnik, Du, Felsen, Maire, Perona & Anderson 2015 (Current Biology 25:1401,
doi:10.1016/j.cub.2015.03.058): a repeated overhead shadow disperses feeding flies from the food, and they are slow to
come back - a defensive internal state that outlasts the shadow by tens of seconds.

THE SHADOW ITSELF IS A LABELLED RULE, not vision: lab.World.senses drives LPLC2 at STIM_HZ x (chunks + 1) / 8
(lab.py, World.loom). Everything after LPLC2 is wiring. The game reads MN9 as EAT (>= FEED_HZ 20) and DNp01's 100 ms
mean as RUN (>= ESCAPE_HZ 60), and a jump clears the shadow, so the ORDER of those two crossings decides what the
player ever sees.

Registered in de2f861, before anything was driven; measured here. FastBrain(fix_smell=True, wiring='il3LN6'), seeds
1-3, one live set for every arm (lab.SENSOR_TYPES + her SAG input + ORN_V for the CO2 arm, nothing else), so arms
differ only in the rates. Every figure below is from one run.

Result: the veto is real and it is CB0565 -| CB0553 -> MN9, it is specific to the loom, it has NO persistence, and
IT NEVER REACHES THE PLAYER.

(a) PASS. Meal LB3c 150 Hz, loom 0 / 40 / 60 / 100 / 150 Hz on LPLC2, 1 s from rest: MN9 72/73/78, 64/66/67,
    46/42/47, 17/6/12, 0/0/0 Hz, with CB0553 following it down (67/69/71 ... 0/0/0). DNp01 over the same ladder:
    0, 101-109, 118-126, 146-150, 165-175. So it takes ~100 Hz of LPLC2 to push the feeding command under FEED_HZ
    and 150 to stop it, while 40 Hz is already over twice ESCAPE_HZ on DNp01.
(b) FAIL, not falsified: the direction holds, the registered threshold does not. The loom does not inhibit MN9, it
    UNPLUGS it. Ranked by measured drive (presynaptic rate x signed synapses, spikes x synapses per second): on
    the meal alone MN9 is pushed by CB0553 +56,875 against DNge051 -34,491 and CB0465 -31,381; under the loom the
    push is gone (the biggest left is CB0573 +227) and the pull has shrunk too (DNge051 -15,414). CB0553 is the
    switch (69.0 -> 0.0 Hz), and its own biggest pull under the loom is CB0565 -17,037, a cell silent on the meal
    alone (0.0 -> 69.3 Hz); its drivers DNge059 (85.0 -> 0.0) and CB0824 (28.7 -> 0.0) go with it. LPLC2 makes 0
    synapses onto MN9, CB0553, CB0565 and DNg108, so none of this is a direct line. Silencing CB0565 alone brings
    MN9 back to 48/37/28 Hz (registered >= 30 in 3/3: one seed misses by 2), CB0553 to 45/40/39, DNge059 to 40.0
    and CB0824 to 17.7 - so CB0565 carries the veto, but only about half of it, and the meal's 72-78 Hz does not
    come back. With the loom off, silencing CB0565 changes nothing (72/73/78, identical to the unsilenced meal).
(c) PASS. The same meal plus 150 Hz of something else: touch (BM_*) MN9 61/59/55, CO2 (ORN_V) 65/71/70, musty
    69/78/72, fruity 75/68/72 - none near FEED_HZ - while bitter gives 0/0/0, as the loom does. It is not "loud
    input stops a meal".
(d) PASS, and this is a negative finding about Gibson: 500 ms of meal + loom, then the meal alone, in 50 ms
    chunks. MN9 is 0 for exactly one chunk after the loom stops and back at 60-120 Hz from the next, 3/3. Nothing
    in this wiring outlasts the stimulus, so Gibson's minutes-long defensive state would have to be a second rule.
(e) FALSIFIED as written, and the conclusion for the game is stronger than the clause was. With the game's own
    ramp (World.loom) on a fly already eating, DNp01's 100 ms mean crosses ESCAPE_HZ at chunk 1 in 3/3, but MN9
    first falls under FEED_HZ at chunk 1 / 2 / 3 - a tie in seed 1, which the falsifier counts. The pilot's chunk
    5-7 came from holding the meal at 150 Hz; the game's own meal is 106 Hz (hunger 0.7), and the control run here
    reproduces the pilot at 150 Hz (chunk 6 / 4 / 5). Over one 50 ms chunk MN9's readout is one spike wide (0, 20,
    40 Hz), so "which crossed first" is not a stable fact of this model at the game's own resolution.
    What IS stable: in the real loop (react() running, the 'Constant threat' scene's keep_scaring, 3 s = 56 chunks)
    she jumps at chunk 0 or 1, the jump clears the shadow and lands her 6-12 cells from the food, and the state
    lab.py's "Fear beats food" line needed - shadow on, sugar under her, MN9 below FEED_HZ - was never displayed:
    0/56 chunks in 3/3 seeds, and still 0/56 when the line is keyed on her looming cells firing instead of the
    world's shadow flag. The line was unreachable either way, so it is gone (lab.py says what wins instead).

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\threat_meal.py      (about 4 minutes)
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

from fastbrain import FastBrain, W_SYN, _seed
from lab import (World, SENSOR_TYPES, BITTER, TOUCH, FRUITY, MUSTY, STIM_HZ, FEED_HZ, ESCAPE_HZ, CHUNK_MS, SAG)

for _k, _n, _c, _f in REGISTERED:
    print(f'({_k}) {_n}: {_c}\n      FALSIFIED IF {_f}')
print()

SEEDS, MS, CO2 = (1, 2, 3), 1000, ['ORN_V']
MEAL = {'LB3c': STIM_HZ}                         # the meal, held at 150 Hz throughout (clauses a-d)
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')             # the game's brain
# ONE live set for every arm, so no arm is rebuilt against another: driving a type zeroes its refractory period and
# reorders every Poisson draw. The game's own sensor types (lab.SENSOR_TYPES, which already has LPLC2 and the
# tastes), her tonic SAG input, and ORN_V for the CO2 arm. Nothing else is driven; arms differ only in the rates.
b.live_start(SENSOR_TYPES + [SAG] + CO2)
pre_of = np.repeat(np.arange(b.n), np.diff(b.ptr))
mx = lambda a, t: np.array([float(r[b.groups[t]].max()) for r in a])    # the game's readout: the busier cell
per = lambda v: ' '.join(f'{x:5.1f}' for x in v)


def run(rates, ms=MS):
    """Every neuron's mean rate (Hz) per seed, 1 s from rest, driven by {type: Hz}."""
    out = []
    for s in SEEDS:
        _seed(s)
        b.rest()
        out.append(b.live_step(dict(rates), ms))
    return np.array(out)


def syn(pre, post):
    """Signed synapses from every cell of type `pre` onto type `post` (w0 is mV per spike, W_SYN per synapse)."""
    return int(round(sum(b.w0[b.ptr[i]:b.ptr[i + 1]][np.isin(b.post[b.ptr[i]:b.ptr[i + 1]], b.groups[post])].sum()
                         for i in b.groups[pre]) / W_SYN))


def drive(rates, target, top=4):
    """Inputs to `target` ranked by MEASURED drive: each presynaptic cell's own measured rate x its signed synapses
    onto the target (spikes x synapses per second), summed per type. Never a two-hop synapse product."""
    d = {}
    for e in np.flatnonzero(np.isin(b.post, b.groups[target])):
        p = int(pre_of[e])
        d[str(b.label[p])] = d.get(str(b.label[p]), 0.0) + float(rates[p] * b.w0[e] / W_SYN)
    out = [kv for kv in sorted(d.items(), key=lambda kv: -kv[1]) if abs(kv[1]) >= 1]
    fmt = lambda kv: f'{kv[0]} {kv[1]:+.0f}'
    return ', '.join(map(fmt, out[:top])) + ' | ' + ', '.join(map(fmt, out[::-1][:top]))


# ---- (a) the dose ladder: how much loom it takes to shut her mouth
print(f'(a) meal LB3c {STIM_HZ} Hz + a loom, 1 s from rest, seeds {SEEDS} (busier cell of each pair)')
ladder = {}
for loom in (0, 40, 60, 100, 150):
    ladder[loom] = a = run({**MEAL, 'LPLC2': loom})
    print(f'    LPLC2 {loom:3d} Hz   MN9 {per(mx(a, "MN9"))} | CB0553 {per(mx(a, "CB0553"))} | '
          f'DNp01 {per(mx(a, "DNp01"))} | LPLC2 {mx(a, "LPLC2").mean():5.1f}')

# ---- (b) the mechanism: is CB0565 the cell that does it?
print('\n(b) mechanism. Synapses (signed, v783): '
      + ', '.join(f'{p} -> {q} {syn(p, q):+d}' for p, q in
                  (('LPLC2', 'MN9'), ('LPLC2', 'CB0553'), ('LPLC2', 'CB0565'), ('LPLC2', 'DNg108'),
                   ('CB0565', 'CB0553'), ('CB0553', 'MN9'))))
for name, a in (('meal alone  ', ladder[0]), ('meal + loom ', ladder[150])):
    print(f'    MN9 inputs, {name} by measured drive (push | pull): {drive(a.mean(0), "MN9")}')
    print(f'    CB0553 inputs, {name} same:                        {drive(a.mean(0), "CB0553")}')
b.silence(['CB0565'])
cut = {0: run({**MEAL, 'LPLC2': 0}), 150: run({**MEAL, 'LPLC2': 150})}
b.silence(['CB0565'], on=False)
for loom, a in cut.items():
    print(f'    CB0565 silenced, meal + LPLC2 {loom:3d} Hz:   MN9 {per(mx(a, "MN9"))} | CB0553 {per(mx(a, "CB0553"))}')
chain = lambda a: '  '.join(f'{t} {mx(a, t).mean():5.1f}' for t in
                            ('LPLC2', 'CB0565', 'DNge059', 'CB0824', 'CB0553', 'MN9'))      # Hz, mean over seeds
for name, a in (('meal alone            ', ladder[0]), ('meal + loom 150       ', ladder[150]),
                ('+ loom, CB0565 silent ', cut[150])):
    print(f'    the chain, {name} {chain(a)}')

# ---- (c) specificity: is it the loom, or does anything loud at 150 Hz shut her mouth?
print(f'\n(c) specificity: the same meal + something else at {STIM_HZ} Hz')
spec = {}
for name, types in (('touch (BM_*)', TOUCH), ('CO2 (ORN_V)', CO2), ('musty', MUSTY), ('fruity', FRUITY),
                    ('bitter', BITTER)):
    spec[name] = a = run({**MEAL, **{t: float(STIM_HZ) for t in types}})
    print(f'    + {name:14s} MN9 {per(mx(a, "MN9"))} | CB0553 {per(mx(a, "CB0553"))}')
print(f'    + {"loom (LPLC2)":14s} MN9 {per(mx(ladder[150], "MN9"))} | CB0553 {per(mx(ladder[150], "CB0553"))}')

# ---- (d) does anything of the fear outlast the shadow?
print('\n(d) persistence: 500 ms of meal + loom 150 Hz, then the meal alone, MN9 per 50 ms chunk')
after = []
for s in SEEDS:
    _seed(s)
    b.rest()
    rates = [{**MEAL, 'LPLC2': float(STIM_HZ)}] * 10 + [{**MEAL, 'LPLC2': 0.0}] * 20
    mn9 = [float(b.live_step(r, CHUNK_MS)[b.groups['MN9']].max()) for r in rates]
    after.append(mn9[10:])
    print(f'    seed {s}: during ' + ' '.join(f'{x:3.0f}' for x in mn9[:10])
          + ' | after ' + ' '.join(f'{x:3.0f}' for x in mn9[10:]))
back = [next((k for k, x in enumerate(m) if x > FEED_HZ), 99) for m in after]   # chunks until it eats again

# ---- (e) the ordering, in the game's own loop
def ramp(seed, jump, chunks, lead=4, meal_hz=None):
    """The game's loop on a fly already eating: `lead` chunks of sugar at her feet, then a shadow, with the game's
    own ramp (lab.World.loom: LPLC2 = STIM_HZ x (chunks + 1) / 8) and nothing else added. Returns one row per chunk
    from the shadow's first: (LPLC2 drive Hz, MN9 Hz, DNp01's 100 ms mean, the shipped line's precondition, the
    same with 'her looming cells are firing' in place of the world's shadow flag).
    jump=False: react() is never called, so the ramp runs to the end and both crossings are visible (she also never
    takes a bite, so her sugar gain stays where she started). jump=True: the game's rules run - she jumps, the jump
    clears the shadow, and keep_scaring brings it back, as the 'Constant threat' scene does.
    meal_hz: hold LB3c there instead of the game's hunger-scaled rate (the pilot held it at 150)."""
    w = World()
    w.give('sugar')
    w.walking = False
    w.keep_scaring = jump
    random.seed(seed)                                  # react/jump draw from the global RNG (next_scare, where she lands)
    _seed(seed)
    b.rest()
    prev, rows = 0.0, []
    for k in range(lead + chunks):
        if k == lead:
            w.scare()
        sense = w.senses()
        if meal_hz is not None:
            sense['LB3c'] = float(meal_hz)
        r = b.live_step(sense, CHUNK_MS)
        eat, run_hz = float(r[b.groups['MN9']].max()), float(r[b.groups['DNp01']].max())
        gf, prev = (run_hz + prev) / 2, run_hz
        if jump:
            w.react(eat, run_hz)                       # react keeps the same 100 ms mean in w.run_100
        elif w.shadow is not None:
            w.shadow += 1
        tastes = set(w.contact())                      # read after react, as the screen's explain() does
        meal = bool({'sugar', 'salt'} & tastes)
        rows.append((sense.get('LPLC2', 0.0), eat, gf, w.shadow is not None and meal and eat < FEED_HZ,
                     float(r[b.groups['LPLC2']].max()) > 0 and meal and eat < FEED_HZ))
    return rows[lead:]


def crossings(label, **kw):
    """Per seed, the chunk RUN crosses ESCAPE_HZ and the chunk EAT falls below FEED_HZ, with the ramp run to the end."""
    out = []
    for s in SEEDS:
        rows = ramp(s, False, 16, **kw)
        run_at = next((k for k, r in enumerate(rows) if r[2] >= ESCAPE_HZ), 99)
        eat_at = next((k for k, r in enumerate(rows) if r[1] < FEED_HZ), 99)
        out.append((run_at, eat_at))
        print(f'    {label}, seed {s}: LPLC2 drive ' + ' '.join(f'{r[0]:3.0f}' for r in rows[:10])
              + '\n              MN9         ' + ' '.join(f'{r[1]:3.0f}' for r in rows[:10])
              + '\n              DNp01 100ms ' + ' '.join(f'{r[2]:3.0f}' for r in rows[:10])
              + f'\n              RUN (>= {ESCAPE_HZ}) at chunk {run_at}, EAT stops (< {FEED_HZ}) at chunk {eat_at}')
    return out


print(f"\n(e) ordering, the game's ramp on a fly already eating (chunk 0 = the shadow's first 50 ms)")
cross = crossings("the game's own meal (LB3c 106 Hz at hunger 0.7)")
held = crossings('the pilot\'s held meal (LB3c 150 Hz)', meal_hz=STIM_HZ)
seen = []
for s in SEEDS:
    rows = ramp(s, True, 56)
    shipped, measured = sum(r[3] for r in rows), sum(r[4] for r in rows)
    seen.append((shipped, measured))
    print(f'    seed {s}, the real loop (3 s, the shadow keeps coming back): she jumps at chunk '
          f'{next((k for k, r in enumerate(rows) if r[2] >= ESCAPE_HZ), 99)}; the shipped "Fear beats food" line '
          f'could show in {shipped}/{len(rows)} chunks, the same line keyed on her looming cells in {measured}')

# ---- the graded verdict
mn9 = lambda a: mx(a, 'MN9')
got = {
    'a': ((mn9(ladder[150]) == 0).all() and (mx(ladder[150], 'CB0553') == 0).all() and (mn9(ladder[40]) >= 55).all(),
          (mn9(ladder[150]) > 10).any(),
          f'MN9 at loom 150 {per(mn9(ladder[150]))}, CB0553 {per(mx(ladder[150], "CB0553"))}, '
          f'MN9 at loom 40 {per(mn9(ladder[40]))}'),
    'b': ((mn9(cut[150]) >= 30).all(), (mn9(cut[150]) < 10).all(),
          f'CB0565 silenced, meal + loom 150: MN9 {per(mn9(cut[150]))} (loom off, silenced: {per(mn9(cut[0]))})'),
    'c': (all((mn9(a) >= 40).all() for n, a in spec.items() if n != 'bitter') and (mn9(spec['bitter']) < 40).all(),
          any((mn9(a) < 20).any() for n, a in spec.items() if n != 'bitter'),
          ' '.join(f'{n} {mn9(a).min():.0f}-{mn9(a).max():.0f}' for n, a in spec.items())),
    'd': (all(k <= 3 for k in back), any(k > 3 for k in back),
          f'chunks of 50 ms until MN9 is back above {FEED_HZ}: {back}'),
    'e': (all(r < e for r, e in cross), any(r >= e for r, e in cross),
          f'(RUN chunk, EAT-stops chunk) per seed, the game\'s own meal: {cross}; the pilot\'s held 150 Hz meal: '
          f'{held}. The shipped line could be shown in {[x[0] for x in seen]} of 56 chunks of the real loop, '
          f'and keyed on her looming cells instead of the shadow flag, {[x[1] for x in seen]}'),
}
print()
for key, name, claim, falsifier in REGISTERED:
    ok, falsified, detail = got[key]
    print(f'{"FALSIFIED" if falsified else "PASS" if ok else "FAIL":10s}({key}) {name}: {detail}')
    if falsified:
        print(f'          falsifier met: {falsifier}')
