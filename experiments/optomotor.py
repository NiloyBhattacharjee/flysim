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
"""
import os, sys, time
import numpy as np
import vision
from vision import Eyes, EXTENT
from fastbrain import FastBrain, _seed
from brain import super_classes
from sim import EYE_GAIN, MOTION_GAIN

SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 6
SPEED = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
PERIOD, LEAD, SECS = 30.0, 20, 3.0         # deg/s, deg, 50 ms frames of grey, s of motion
FACET, CENTRE = 5.8, 75.0
# flyvis's +v points to the FRONT of the eye: T4a, which (with T5a) feeds HS among the tangential cells, prefers -v,
# and T4a and HS prefer front-to-back motion (Maisak et al. 2013, Hausen 1982). OLD_FRAME=1 replays the eyes as
# the game had them before (+v toward the back: every eye mirrored front to back).
FRONT = -1 if os.environ.get('OLD_FRAME') else 1


def facet_dirs(left):
    """Unit view direction per facet (hexals x 7 blur samples x 3; Godot axes: +x right, +y up, -z ahead)."""
    n, uv = EXTENT, []
    for u in range(-n, n + 1):
        for v in range(max(-n, -n - u), min(n, n - u) + 1):
            uv.append((u, v))
    uv = np.array(uv, float)
    c = FACET * np.stack([-FRONT * 0.8660254 * uv[:, 1], -(uv[:, 0] + 0.5 * uv[:, 1])], 1)
    a = np.arange(7) * np.pi / 3
    off = 0.4 * FACET * np.stack([np.cos(a), np.sin(a)], 1)
    off[0] = 0
    deg = c[:, None] + off[None]
    r = np.radians(np.linalg.norm(deg, axis=-1))
    w = deg / np.maximum(np.linalg.norm(deg, axis=-1, keepdims=True), 1e-9) * np.sin(r)[..., None]
    d = np.stack([w[..., 0], w[..., 1], -np.cos(r)], -1)
    A = np.radians(CENTRE)
    d = np.stack([d[..., 0] * np.cos(A) - d[..., 2] * np.sin(A), d[..., 1], d[..., 0] * np.sin(A) + d[..., 2] * np.cos(A)], -1)
    if left:
        d[..., 0] *= -1
    return d


DIRS = [facet_dirs(True), facet_dirs(False)]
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


def eye_hz(frames):
    """flyvis -> per-cell drive (Hz), one array per 50 ms frame (after LEAD frames of grey)."""
    eyes.reset()
    grey = [np.full(len(AZ[0]), 0.5)] * 2
    out = [eyes.step(*grey, 0.05) for _ in range(LEAD)]
    return out + [eyes.step(*f, 0.05) for f in frames]


def brain(hz, seed):
    """Mean rate (Hz) of every neuron over the stimulus frames, from rest."""
    _seed(seed)
    b.rest()
    tot = np.zeros(b.n)
    for k, h in enumerate(hz):
        r = np.zeros(len(b.targets))
        if h is not None:
            r[slots] = h * w
        c = b.run(500, r)
        if k >= LEAD:
            tot += c
    return tot / ((len(hz) - LEAD) * 0.05)


SIDE = lambda t, s: (lambda ix: ix[b.side[ix] == s])(b.groups.get(t, np.array([], int)))
READ = (vision.SUB + ['HSE', 'HSN', 'HSS', 'H2', 'H1', 'LPT04_HST'] + [f'VS{i}' for i in range(1, 9)]
        + ['DNp15', 'DNa02', 'DNa01', 'DNa03', 'DNa04', 'DNb01', 'DNb06', 'DNp03', 'DNp20', 'DNp22', 'DNp26', 'DNg02_a'])
READ = [t for t in READ if t in b.groups]
t0 = time.time()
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
