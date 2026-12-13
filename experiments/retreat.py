"""Does something looming in front make it back away? LC16 -> MDN through the whole eye pipeline (results: Readme,
"Backing away from what it sees").

Real flies back away from a frontal loom through LC16 and the moonwalker neurons (Wu et al. 2016 eLife; Sen et al.
2017 Curr Biol). Here a dark disc on grey (0.05 on 0.6, as vision.py's self-check) approaches like a real object
(half-angle atan(l/v / time to contact), l/v = 100 ms, 6 to 90 degrees in 1 s, then held 0.3 s) straight ahead, the
same frames recede straight ahead (the disc faded in over the grey second), or it approaches from the right side
(90 degrees). Facets as Godot makes them (vision.facet_dirs), flyvis, then the FlyWire cells at the game's gains.
Rates are means over the 1.3 s of stimulus. A positive control drives LC16 itself at 150 Hz, as the pilot did.

Result (3 seeds): NEGATIVE. MDN 0 Hz for every stimulus; LC16 at 150 Hz gives MDN ~34 Hz, so the wiring from LC16 on
is there and the gap is in the eye. It stops at Tm20, LC16's biggest input (+12,655 synapses): flyvis's Tm20
depolarises at most ~0.12 above rest to a dark loom (front or eye centre; 0.09 bright: one-off probes, not run here), under half the 0.257 that
calibration (vision.Eyes.calibrate, top 0.15% of a drifting texture) asks before it spikes, so no Tm20 fires, LC16
gets ~0 input and none of the 151 fire. Its next inputs (Tm37, Tm21, Tm5f, Tm36) are not in flyvis at all, and its
summed input during the loom is ~0 (-3 mV/s net, +1 excitatory, from a one-off probe), so it is not being inhibited either. Calibration is left as it is.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\retreat.py 3      (seeds; about 5 minutes)
"""
import sys
import numpy as np
import scipy.sparse as sp
import vision
from vision import Eyes
from fastbrain import FastBrain, _seed
from sim import EYE_GAIN, MOTION_GAIN, CMD_HZ

SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
N, HOLD, LEAD = 20, 6, 20                      # 50 ms frames: approach, hold, grey before
DIRS = [vision.facet_dirs(True), vision.facet_dirs(False)]
HALF = [np.degrees(np.arctan2(0.1, (N - k) * 0.05)) for k in range(1, N + 1)]


def frame(az, k, kind):
    """Both eyes' facets with a dark disc at azimuth az (+ = right of ahead), frame k of a loom or a recede."""
    ctr = np.array([np.sin(np.radians(az)), 0, -np.cos(np.radians(az))])
    if k < 0:
        half, dark = (HALF[-1], 0.6 - 0.55 * (k + LEAD + 1) / LEAD) if kind == 'recede' else (0, 0.6)
    else:
        k = min(k, N - 1)
        half, dark = HALF[k if kind == 'loom' else N - 1 - k], 0.05
    return [np.where(d @ ctr > np.cos(np.radians(half)), dark, 0.6).mean(1) for d in DIRS]


b = FastBrain(seed=0, fix_smell=True, wiring='il3LN6')
eyes = Eyes(b)
b.live_start(eyes.types)
slot = {int(t): k for k, t in enumerate(b.targets)}
slots = np.array([slot[int(c)] for c in eyes.cells])
w = np.where(eyes.motion, MOTION_GAIN, EYE_GAIN)
W = sp.csr_matrix((b.w0, b.post, b.ptr), shape=(b.n, b.n))       # presynaptic x postsynaptic, mV per spike
G = {t: b.groups[t] for t in ('Tm20', 'LC16', 'LPLC2', 'MDN', 'DNp01', 'DNa02')}
WL = W[:, G['LC16']]
T20 = b.label[eyes.cells].astype(str) == 'Tm20'
_run, peak = eyes._run, [0.0]


def run(facets, n):
    """eyes._run, also keeping Tm20's peak flyvis depolarisation (above rest), to set against its spiking threshold."""
    a = _run(facets, n)
    peak[0] = max(peak[0], (a - eyes.rest)[eyes.eyes[T20], eyes.units[T20]].max())
    return a


eyes._run = run


def eye_hz(az, kind):
    eyes.reset()
    peak[0] = 0.0
    return [eyes.step(*frame(az, k, kind), 0.05) for k in range(-LEAD, N + HOLD)]


def brain(hz, seed, extra=None):
    """Mean rate (Hz) of every neuron over the stimulus frames, from rest. extra: (slots, Hz) added each frame."""
    _seed(seed)
    b.rest()
    tot = np.zeros(b.n)
    for k, h in enumerate(hz):
        r = np.zeros(len(b.targets))
        if h is not None:
            r[slots] = h * w
        if extra is not None:
            r[extra[0]] = extra[1]
        c = b.run(500, r)
        tot += c * (k >= LEAD)
    return tot / ((N + HOLD) * 0.05)


def row(name, R):
    lc = R[:, G['LC16']]
    inp, ex = R @ WL, R @ WL.maximum(0)                          # each LC16's summed (excitatory) input, mV/s
    print(f'{name:14s} flyvis Tm20 peak {peak[0]:+.3f} (spikes above {eyes.lo[T20][0]:.3f}) | LC16 {lc.mean():5.1f} Hz, {100 * (lc > 0).mean():4.1f}% active, input {inp.mean():+7.0f} mV/s '
          f'(excitatory {ex.mean():6.0f}) | ' + ' '.join(f'{t} {R[:, G[t]].mean():5.1f}' for t in ('Tm20', 'LPLC2', 'DNp01', 'DNa02'))
          + ' | MDN per seed ' + ' '.join(f'{m:5.1f}' for m in R[:, G['MDN']].mean(1)))
    return R[:, G['MDN']].mean(1)


mdn = {}
for name, az, kind in (('front loom', 0, 'loom'), ('front recede', 0, 'recede'), ('side loom', 90, 'loom')):
    hz = eye_hz(az, kind)
    mdn[name] = row(name, np.array([brain(hz, 100 + s) for s in range(SEEDS)]))

# positive control: the pilot's LC16 at 150 Hz, eyes grey (LC16 becomes a driven input, so start again)
b.live_start(eyes.types + ['LC16'])
lc_slots = np.flatnonzero(np.isin(b.targets, G['LC16']))
slots = np.array([{int(t): k for k, t in enumerate(b.targets)}[int(c)] for c in eyes.cells])
eyes.reset()
peak[0] = 0.0
grey = [eyes.step(*[np.full(len(DIRS[0]), 0.6)] * 2, 0.05) for _ in range(LEAD + N + HOLD)]
mdn['LC16 at 150 Hz'] = row('LC16 at 150 Hz', np.array([brain(grey, 100 + s, (lc_slots, 150.0)) for s in range(SEEDS)]))

print(f'\nprediction: front loom MDN >= {CMD_HZ} Hz in >= 2 of {SEEDS} seeds; recede and side < 10 Hz')
checks = [('front loom drives MDN', (mdn['front loom'] >= CMD_HZ).sum() >= 2),
          ('front recede leaves MDN < 10', (mdn['front recede'] < 10).all()),
          ('side loom leaves MDN < 10', (mdn['side loom'] < 10).all()),
          ('control: LC16 at 150 Hz drives MDN', (mdn['LC16 at 150 Hz'] >= CMD_HZ).sum() >= 2)]
for c, ok in checks:
    print(f'{"PASS" if ok else "FAIL"}  {c}')
