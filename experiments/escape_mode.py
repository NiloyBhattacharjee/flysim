"""Escape style: does a fast loom fire the giant fiber (DNp01) before the other escape DNs, and a slow loom after?

Real flies take off fast (short mode, giant fiber) from fast approaches and slowly (long mode, the non-GF DNs, e.g.
DNp02/DNp11 from LC4) from slow ones (von Reyn et al. 2014 Nat Neurosci; 2017 Neuron). Here a dark disc on grey
(0.05 on 0.6) approaches the right eye's centre (75 degrees right) like a real object, half-angle atan(l/v / time to
contact), for 1 s of 50 ms frames from 1 s of grey, reaching 90 degrees at contact and held 0.3 s. With 50 ms frames
the fast loom (l/v 10 ms) is 6 then 11 degrees, then contact in one frame: the truest l/v 10 ms these frames allow.
Facets, flyvis and gains as retreat.py (same scene code, l/v as a parameter); DN spikes are read in 5 ms bins and
times are ms from the contact frame's onset. Control: LC4 itself driven at 150 Hz (Poisson), eyes grey.

Result (3 seeds): UNTESTED, not falsified: the eyes don't reach LC4. Both looms leave LC4 at ~0 Hz (1-3% of 104 ever
spike) and DNp02/DNp11 silent. DNp01 (fed by LPLC2, ~25-29% active) is the only one of the three that fires (+65 ms
fast, -75 to -85 ms slow), so there is no order to compare. Driving LC4 at 150 Hz fires DNp02/DNp11 (~140/115 Hz per
cell) and the giant fiber as well (~110 Hz), so the wiring from LC4 on is there. Grey alone: 0 spikes in LC4, LPLC2
and all five DNs (one-off probe). Where it stops (one-off probe, not run here): LC4's inputs that vision drives are
T2 22,193, Tm4 14,215, Tm2 12,407 and Tm3 6,516 synapses (FlyWire v783 totals over all 104 LC4; TmY3's 19,480 are
not driven). During either loom T2 and Tm3 never spike (thresholds 1.75, 0.74 above rest), Tm2 0.1-1% ever, Tm4
~11% ever at 0.02 Hz mean; only T5c (2,171 synapses) fires (~2-3 Hz mean). LC4's summed input from the eyes is
~+25 mV/s. In flyvis T2/Tm3 answer brightening, and a dark loom looks like a full-field dimming at any l/v, so no threshold fixes this. Held out: LC4 should
rise with angular velocity (Ache et al. 2019), but gives 0.02 / 0.03 / 0.01 Hz at l/v 10 / 20 / 80 ms (FAIL); grey
alone leaves LC4, LPLC2, LC16 and the DNs at 0 (PASS). A looming-aware calibration (mixed texture/flash/loom set, top
1% per type) gave the same numbers and was reverted (README, "Its eyes").

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\escape_mode.py 3      (seeds)
"""
import sys
import numpy as np
import vision
from vision import Eyes
from fastbrain import FastBrain, _seed
from sim import EYE_GAIN, MOTION_GAIN

SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
N, HOLD, LEAD, BIN = 20, 6, 20, 50                # 50 ms frames; BIN = 5 ms of 0.1 ms steps
DIRS = [vision.facet_dirs(True), vision.facet_dirs(False)]
DNS = ('DNp01', 'DNp02', 'DNp11', 'DNp04', 'DNp06')


def frame(lv, k, az=75):
    """Both eyes' facets, a dark disc at azimuth az, frame k (< 0: grey) of an approach with this l/v (s)."""
    ctr = np.array([np.sin(np.radians(az)), 0, -np.cos(np.radians(az))])
    half = 0 if k < 0 else np.degrees(np.arctan2(lv, (N - 1 - min(k, N - 1)) * 0.05))
    return [np.where(d @ ctr > np.cos(np.radians(half)), 0.05, 0.6).mean(1) for d in DIRS]


b = FastBrain(seed=0, fix_smell=True, wiring='il3LN6')
eyes = Eyes(b)
w = np.where(eyes.motion, MOTION_GAIN, EYE_GAIN)


def trial(hz, seed, drive=None):
    """Spike counts (5 ms bins x neurons) over the stimulus frames, from rest. drive: (slice, Hz) on top."""
    slot = {int(t): k for k, t in enumerate(b.targets)}
    slots = np.array([slot[int(c)] for c in eyes.cells])
    _seed(seed)
    b.rest()
    bins = []
    for k, h in enumerate(hz):
        r = np.zeros(len(b.targets))
        if h is not None:
            r[slots] = h * w
        if drive is not None:
            r[drive[0]] = drive[1]
        bins += [b.run(BIN, r) for _ in range(500 // BIN)]
    return np.array(bins[LEAD * 500 // BIN:])


RATES = {}                                       # name -> seeds x neurons (Hz)


def report(name, hz, drive=None):
    first = {}
    for s in range(SEEDS):
        c = trial(hz, 100 + s, drive)
        rate = c.sum(0) / (len(c) * BIN / 1e4)
        RATES.setdefault(name, []).append(rate)
        out = []
        for t in DNS:
            fired = np.flatnonzero(c[:, b.groups[t]].sum(1))
            first[t, s] = (fired[0] - (N - 1) * 500 // BIN) * BIN / 10 if len(fired) else np.inf
            out.append(f'{t} {first[t, s]:+5.0f} ms/{c[:, b.groups[t]].sum():3d}')
        print(f'{name:16s} seed {s}: ' + ' '.join(f'{t} {rate[b.groups[t]].mean():5.1f} Hz {100 * (rate[b.groups[t]] > 0).mean():4.1f}%'
                                              for t in ('LC4', 'LPLC2')) + ' | ' + '  '.join(out))
    # +1 GF fires before both DNp02 and DNp11, -1 one of them fires first (GF later or silent), 0 neither fires:
    # untested, the order needs both sides to fire (silent = never)
    return [0 if min(first['DNp02', s], first['DNp11', s]) == np.inf else
            1 if first['DNp01', s] < min(first['DNp02', s], first['DNp11', s]) else -1 for s in range(SEEDS)]


b.live_start(eyes.types)
lead = {}
for name, lv in (('fast l/v 10 ms', 0.01), ('slow l/v 80 ms', 0.08)):
    eyes.reset()
    hz = [eyes.step(*frame(lv, k), 0.05) for k in range(-LEAD, N + HOLD)]
    lead[name] = report(name, hz)
eyes.reset()                                     # held out: l/v 20 ms (calibration used 40 ms only)
report('mid l/v 20 ms', [eyes.step(*frame(0.02, k), 0.05) for k in range(-LEAD, N + HOLD)])
eyes.reset()
grey = [eyes.step(*frame(0, -1), 0.05) for _ in range(LEAD + N + HOLD)]
report('grey', grey)

b.live_start(eyes.types + ['LC4'])               # control: LC4 becomes a driven input
report('LC4 at 150 Hz', grey, (b.slices['LC4'], 150.0))

print('\nprediction: DNp01 leads DNp02/DNp11 for the fast loom and lags (or is silent) for the slow loom')
fast, slow = lead['fast l/v 10 ms'].count(1), lead['slow l/v 80 ms'].count(-1)
untested = sum(v.count(0) for v in lead.values())
verdict = ('INCONCLUSIVE (LC4 not driven)' if untested > SEEDS else 'PASS' if fast >= 2 and slow >= 2 else 'FAIL')
print(f'{verdict}  GF leads in {fast}/{SEEDS} fast seeds, lags in {slow}/{SEEDS} slow seeds, '
      f'{untested}/{2 * SEEDS} runs with DNp02/DNp11 silent')
lc4 = [np.array(RATES[n])[:, b.groups['LC4']].mean() for n in
       ('fast l/v 10 ms', 'mid l/v 20 ms', 'slow l/v 80 ms')]
print(f'{"PASS" if lc4[0] > lc4[1] > lc4[2] else "FAIL"}  LC4 rises with angular velocity (Ache et al. 2019): '
      f'l/v 10 / 20 / 80 ms -> ' + ' / '.join(f'{float(x):.2f}' for x in lc4) + ' Hz')
quiet = ['LC4', 'LPLC2', 'LC16'] + list(DNS)
spk = {t: float(np.array(RATES['grey'])[:, b.groups[t]].mean()) for t in quiet}   # Hz
print(f'{"PASS" if not any(spk.values()) else "FAIL"}  grey alone: ' + ' '.join(f'{t} {v:.3g}' for t, v in spk.items()) + ' Hz')
