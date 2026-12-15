"""Does what it sees steer it? The optomotor response through the whole pipeline (results: Readme, "Turning with what it sees").

A wide-field vertical square-wave grating (30 degree period) on a cylinder round the head rotates in yaw, clockwise
or counter-clockwise seen from above, or stands still, for 3 s after 1 s of grey. The facets are made here exactly
as godot/eye_facets.gdshader makes them (same lattice, same 75 degree eye centres, same 7-sample blur), flyvis turns
them into T4/T5/Tm/T2/T3 activity, and those drive the FlyWire cells at the game's gains (sim.py EYE_GAIN, MOTION_GAIN).
flyvis is deterministic, so each condition's eye output is computed once; the brain's Poisson input differs by seed.

Clockwise seen from above, the world turns to the fly's right: front-to-back motion on the right eye, back-to-front
on the left. A real fly turns WITH it (to the right), so the right DNa02 should outfire the left; the right HS cells
(front-to-back, Hausen 1982) and the left H2 (back-to-front) should be excited.

Then the eye-swap check: a bright disc seen by one eye only must excite that side's optic lobe.

    set PYTHONPATH=. && .venv\Scripts\python experiments\optomotor.py 8 60      (seeds, deg/s; about 10 minutes)

With a third argument `walk`, it walks forward instead, at the game's three speeds and standing still: does the
symmetric front-to-back flow of its own walking make it veer (DNa02 L-R) or jump (DNp01)? FLOOR_C sets the floor's
contrast c: mid-grey +-c, Michelson 2c (default 0.4, a worst case; the game's oak floor is ~0.02-0.1
Michelson, so c = 0.1 bounds it). DNp15 L/R also give the head yaw sim.head_step would make (open loop).
Results: Readme, the optomotor bullet.

    set PYTHONPATH=. && set FLOOR_C=0.1 && .venv\Scripts\python experiments\optomotor.py 8 60 walk
"""
import os, sys, time
import numpy as np
import vision
from vision import Eyes, facet_dirs
from fastbrain import FastBrain, _seed
from brain import super_classes
from sim import EYE_GAIN, MOTION_GAIN

SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 6
SPEED = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
WALK = len(sys.argv) > 3 and sys.argv[3] == 'walk'      # walking forward instead of a turning drum (see `if WALK`)
PERIOD, LEAD, SECS = 30.0, 20, 3.0         # deg/s, deg, 50 ms frames of grey, s of motion
CENTRE = vision.CENTRE
# flyvis's +v points to the FRONT of the eye: T4a, which (with T5a) feeds HS among the tangential cells, prefers -v,
# and T4a and HS prefer front-to-back motion (Maisak et al. 2013, Hausen 1982). OLD_FRAME=1 replays the eyes as
# the game had them before (+v toward the back: every eye mirrored front to back).
FRONT = -1 if os.environ.get('OLD_FRAME') else 1


DIRS = [facet_dirs(True, FRONT), facet_dirs(False, FRONT)]
AZ = [np.degrees(np.arctan2(d[..., 0], -d[..., 2])) for d in DIRS]      # azimuth, + = clockwise from ahead


def grating(t, sign):
    """Both eyes' facets at time t; the pattern rotates clockwise (sign +1), counter-clockwise (-1) or not (0)."""
    return [(0.5 + 0.4 * np.sign(np.sin(2 * np.pi * (az - sign * SPEED * t) / PERIOD))).mean(1) for az in AZ]


def disc(eye):
    """A bright 30 degree disc ahead of one eye's centre, the other eye grey."""
    f = [np.full(len(AZ[0]), 0.5), np.full(len(AZ[0]), 0.5)]
    ctr = np.array([np.sin(np.radians(CENTRE)) * (-1 if eye == 0 else 1), 0, -np.cos(np.radians(CENTRE))])
    f[eye] = np.where(DIRS[eye] @ ctr > np.cos(np.radians(15)), 0.9, 0.5).mean(1)
    return f


b = FastBrain(seed=0, fix_smell=True, wiring='il3LN6')
eyes = Eyes(b)
b.live_start(eyes.types)
slot = {int(t): k for k, t in enumerate(b.targets)}
slots = np.array([slot[int(c)] for c in eyes.cells])
w = np.where(eyes.motion, MOTION_GAIN, EYE_GAIN)
sc = super_classes(b.ids)


def eye_hz(frames, lead=None):
    """flyvis -> per-cell drive (Hz), one array per 50 ms frame (after LEAD frames of `lead`, default grey)."""
    eyes.reset()
    lead = lead or [np.full(len(AZ[0]), 0.5)] * 2
    out = [eyes.step(*lead, 0.05) for _ in range(LEAD)]
    return out + [eyes.step(*f, 0.05) for f in frames]


def brain(hz, seed, pick=None):
    """Mean rate (Hz) of every neuron over the stimulus frames, from rest; with pick (neuron indices), also those
    neurons' rate in each 50 ms stimulus frame (frames x pick), what the game's thresholds see."""
    _seed(seed)
    b.rest()
    tot, per = np.zeros(b.n), []
    for k, h in enumerate(hz):
        r = np.zeros(len(b.targets))
        if h is not None:
            r[slots] = h * w
        c = b.run(500, r)
        if k >= LEAD:
            tot += c
            if pick is not None:
                per.append(c[pick] / 0.05)
    mean = tot / ((len(hz) - LEAD) * 0.05)
    return mean if pick is None else (mean, np.array(per))


SIDE = lambda t, s: (lambda ix: ix[b.side[ix] == s])(b.groups.get(t, np.array([], int)))
READ = (vision.SUB + ['HSE', 'HSN', 'HSS', 'H2', 'H1', 'LPT04_HST'] + [f'VS{i}' for i in range(1, 9)]
        + ['DNp15', 'DNa02', 'DNa01', 'DNa03', 'DNa04', 'DNb01', 'DNb06', 'DNp03', 'DNp20', 'DNp22', 'DNp26', 'DNg02_a'])
READ = [t for t in READ if t in b.groups]
t0 = time.time()

if WALK:
    # Walking forward through a textured world: a checkered floor (CHECK mm squares) EYE_H mm below the eyes and a wall
    # of 30 degree stripes WALL mm round where it starts. Each facet sample is ray-traced as the fly moves ahead (-z),
    # so the flow is translation's own: front-to-back on both eyes, zero straight ahead, fastest to the side and below.
    # Floor contrast fades once a square is smaller than a facet (the game's mipmaps do the same).
    # mm. Eye height: main.gd puts the eye cameras 0.38 units above the body origin, the body is scaled 1.35, and one
    # unit is a 2 mm cell: 0.38 x 1.35 x 2 = 1.03 mm. The wall stays far ahead (300 mm > 32 mm/s x 3 s): it walks, never looms.
    EYE_H, CHECK, WALL = 1.0, 2.0, 300.0
    FLOOR_C = float(os.environ.get('FLOOR_C', 0.4))         # floor is 0.5 +- FLOOR_C (Michelson 2 x FLOOR_C)

    def walk(t, v):
        out = []
        for d in DIRS:
            pz = -v * t
            dx, dy, dz = d[..., 0], d[..., 1], d[..., 2]
            a, bb, cc = dx ** 2 + dz ** 2, 2 * pz * dz, pz ** 2 - WALL ** 2
            s_w = (-bb + np.sqrt(bb ** 2 - 4 * a * cc)) / (2 * a)
            s_f = np.where(dy < -1e-6, EYE_H / np.maximum(-dy, 1e-6), np.inf)
            s = np.minimum(s_w, s_f)
            x, z = s * dx, pz + s * dz
            fade = np.clip(CHECK / (s * np.radians(vision.FACET)), 0, 1)
            floor = 0.5 + FLOOR_C * fade * np.sign(np.sin(np.pi * x / CHECK) * np.sin(np.pi * z / CHECK))
            wall = 0.5 + 0.4 * np.sign(np.sin(2 * np.pi * np.degrees(np.arctan2(x, -z)) / PERIOD))
            out.append(np.where(s_f < s_w, floor, wall).mean(1))
            assert np.isfinite(out[-1]).all(), ('facets saw NaN: the fly left the wall', t, v)
        return out

    # the game's walking speeds: one 2 mm cell per step at 0.3 / 0.12 / 0.05 s (lab.py SPEEDS), the body gliding at
    # up to 16 cells/s (main.gd drive_rig), so 6.7, 16.7 and 32 mm/s; 0 is the same scene standing still
    SPEEDS_MM = [0.0, 6.7, 16.7, 32.0]
    nf = round(SECS / 0.05)
    pick = {f'{t} {s[0]}': SIDE(t, s) for t in ('T4a', 'T4b', 'HSE', 'HSN', 'HSS', 'H2', 'DNp15', 'DNa02') for s in ('left', 'right')}
    pick.update({t: b.groups[t] for t in ('DNp01', 'DNp09', 'MDN')})
    cols = np.concatenate(list(pick.values()))
    at = np.cumsum([0] + [len(v) for v in pick.values()])
    res = {}
    for v in SPEEDS_MM:
        hz = eye_hz([walk(k * 0.05, v) for k in range(nf)], lead=walk(0, 0))
        per = np.array([brain(hz, 100 + s, cols)[1] for s in range(SEEDS)])       # seeds x frames x cells
        # per readout: seeds x frames; sides are means over cells, DNp01/DNp09/MDN the busiest cell (brain.type_rate)
        res[v] = {k: (per[..., at[i]:at[i + 1]].max(-1) if ' ' not in k else per[..., at[i]:at[i + 1]].mean(-1))
                  for i, k in enumerate(pick)}
    print(f'{SEEDS} seeds, {SECS:.0f} s walking forward: floor {CHECK:.0f} mm checks {EYE_H:.0f} mm below, '
          f'{PERIOD:.0f} deg stripes on a wall {WALL:.0f} mm round  [{time.time() - t0:.0f} s]')
    print(f'{"Hz, mean over 3 s and seeds":30s}' + ''.join(f'{v:>9.1f}' for v in SPEEDS_MM) + '   mm/s')
    for k in pick:
        print(f'{k:30s}' + ''.join(f'{res[v][k].mean():9.1f}' for v in SPEEDS_MM))
    from lab import TURN_HZ, TURN_GAIN, CMD_HZ, ESCAPE_HZ
    from sim import head_step

    def turns(lr):
        """45 degree turns lab.World.react would make from one seed's DNa02 L-R frames (+ left)."""
        acc, n = 0.0, 0
        for x in lr:
            if abs(x) < TURN_HZ:
                acc = 0.0
                continue
            acc += x * TURN_GAIN
            if abs(acc) >= 1:
                n += 1 if acc > 0 else -1
                acc -= 1 if acc > 0 else -1
        return n
    print(f'MOTION_GAIN {MOTION_GAIN}, EYE_GAIN {EYE_GAIN}, floor contrast {FLOOR_C}')
    gf2 = lambda x: (x + np.pad(x, ((0, 0), (1, 0)))[:, :-1]) / 2   # this frame and the one before (lab.ESCAPE_MS)
    for v in SPEEDS_MM:
        lr = res[v]['DNa02 l'] - res[v]['DNa02 r']                                  # seeds x frames, what lab.py turns on
        print(f'{v:5.1f} mm/s: DNa02 L-R {lr.mean():+6.1f} +- {lr.mean(1).std(ddof=1):4.1f} (sd over seeds), '
              f'frames |L-R| >= {TURN_HZ} {np.mean(np.abs(lr) >= TURN_HZ):5.1%}, 45 deg turns per 3 s '
              f'{np.mean([turns(x) for x in lr]):+.2f} (+ left); DNp01 max {res[v]["DNp01"].max():4.0f} Hz, '
              f'frames >= {ESCAPE_HZ} (old 50 ms jumps) {np.mean(res[v]["DNp01"] >= ESCAPE_HZ):5.1%} '
              f'(2-frame mean >= {ESCAPE_HZ} / >= 40: {np.mean(gf2(res[v]["DNp01"]) >= ESCAPE_HZ):5.1%} / {np.mean(gf2(res[v]["DNp01"]) >= 40):5.1%}); frames >= {CMD_HZ}: '
              f'DNp09 {np.mean(res[v]["DNp09"] >= CMD_HZ):5.1%}, MDN {np.mean(res[v]["MDN"] >= CMD_HZ):5.1%}')
        yaw = []                                 # sim.head_step from DNp15 L/R, open loop (here the eyes don't turn with it)
        for l, r in zip(res[v]['DNp15 l'], res[v]['DNp15 r']):
            y = [0.0]
            for a, c in zip(l, r):
                y.append(head_step(y[-1], a, c))
            yaw.append(y[1:])
        yaw = np.array(yaw)
        print(f'           head yaw (+ right) mean {yaw.mean():+.1f} deg, at 3 s {yaw[:, -1].mean():+.1f} +- {yaw[:, -1].std(ddof=1):.1f}, '
              f'largest {yaw[np.unravel_index(np.abs(yaw).argmax(), yaw.shape)]:+.1f}')
    sys.exit()
nf = round(SECS / 0.05)
hz = {name: eye_hz([grating(k * 0.05, s) for k in range(nf)]) for name, s in (('cw', 1), ('ccw', -1), ('still', 0))}
res = {name: np.array([brain(h, 100 + s) for s in range(SEEDS)]) for name, h in hz.items()}   # seeds x neurons
print(f'{SEEDS} seeds, {SECS:.0f} s of a {PERIOD:.0f} deg grating at {SPEED:.0f} deg/s  [{time.time() - t0:.0f} s]')
print(f'{"type":10s} {"cw L":>7s} {"cw R":>7s} {"ccw L":>7s} {"ccw R":>7s} {"still L":>7s} {"still R":>7s}   '
      f'   L-R, mean +- sd over seeds: cw | ccw')
for t in READ:
    l, r = SIDE(t, 'left'), SIDE(t, 'right')
    m = {k: (v[:, l].mean(1), v[:, r].mean(1)) for k, v in res.items()}
    d = {k: m[k][0] - m[k][1] for k in ('cw', 'ccw')}
    print(f'{t:10s} ' + ' '.join(f'{m[k][j].mean():7.1f}' for k in ('cw', 'ccw', 'still') for j in (0, 1))
          + ' | '.join(f'   {d[k].mean():+7.1f} +- {d[k].std(ddof=1):4.1f}' for k in d))
dn = np.flatnonzero(sc == 'descending')
for k, v in res.items():
    print(f'all DNs ({k}): L {v[:, dn[b.side[dn] == "left"]].mean():.2f} Hz, R {v[:, dn[b.side[dn] == "right"]].mean():.2f} Hz')

print('\n== eye swap: a bright disc seen by one eye only, minus both eyes grey (Hz, mean over cells, seeds)')
optic = sc == 'optic'
driven = np.zeros(b.n, bool)
driven[eyes.cells] = True
grey = [np.full(len(AZ[0]), 0.5)] * 2
base = np.array([brain(eye_hz([grey] * 20), 200 + s) for s in range(SEEDS)]).mean(0)
for eye, name in ((0, 'left eye'), (1, 'right eye')):
    r = np.array([brain(eye_hz([disc(eye)] * 20), 200 + s) for s in range(SEEDS)]).mean(0) - base
    def side(mask, s): return r[mask & (b.side == s)].mean()
    print(f'{name}: driven optic cells L {side(driven, "left"):+.3f} R {side(driven, "right"):+.3f}; '
          f'other optic cells L {side(optic & ~driven, "left"):+.4f} R {side(optic & ~driven, "right"):+.4f}')
