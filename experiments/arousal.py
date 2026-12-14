"""Arousal: does octopamine on T4's inputs boost motion vision? (results: Readme, "Arousal").

Real flies' HS cells answer motion more strongly in flight, most at high speed, and octopamine cells are necessary and
sufficient for it (Suver et al. 2012); octopamine acts on Mi1, Tm3 and Mi4 (Strother et al. 2018). set_arousal below
scales those three types' output synapses inside flyvis (see OA_GAIN for why a gain, not kinetics). It lives here, not
in vision.py, because it failed and the game never uses it.

The drum of experiments/optomotor.py (30 degree square-wave grating, 3 s after 1 s of grey) turns clockwise or
counter-clockwise at 30, 60 and 150 deg/s, arousal off and on. Readouts, mean over seeds:
  HS P-N: HS (HSE, HSN, HSS) in its preferred direction minus the same cells in the null direction (right HS: clockwise
  is preferred, front to back; left HS: counter-clockwise), averaged over both sides; DSI = (P - N) / (P + N);
  DNp15 P-N the same way; DNa02 left minus right, cw and ccw; T4/T5 = mean drive (Hz) of the T4/T5 cells.
Prediction (journal item 4): arousal raises HS P-N >= 30%, mainly at high speed, DSI within 10%; falsified if < 10%.

Then: does wind reach any octopamine (OA-*) cell? Wind from the front or left at speed 1 through lab.World's JO-C/E
rule, 2 s from rest, 3 seeds.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\arousal.py 3      (seeds; about 10 minutes)
"""
import sys, time, math
import numpy as np
import torch
import vision
from vision import Eyes
from fastbrain import FastBrain, DT, _seed
from sim import EYE_GAIN, MOTION_GAIN
from lab import World, WIND_TYPES

# Arenz et al. 2017 report faster temporal kernels; flyvis can't express that: Mi1/Tm3/Mi4 time constants are trained
# down to ~19.8 ms, the 20 ms step's floor (tau is clamped to dt), so they already settle in one step. Strother's own
# data (CDM) are larger responses, mostly at high frequency, and Mi4 more excitable. So arousal scales every output
# synapse of Mi1, Tm3 and Mi4 inside flyvis (their excitability), never T4/HS directly. OA_GAIN is a model choice,
# fixed at 1.5 before any test (no published number). Uniform over columns: flyvis shares weights across columns.
OA_TYPES, OA_GAIN = ('Mi1', 'Tm3', 'Mi4'), 1.5
SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
SPEEDS, PERIOD, LEAD, SECS = (30.0, 60.0, 150.0), 30.0, 20, 3.0
AZ = [np.degrees(np.arctan2(d[..., 0], -d[..., 2])) for d in (vision.facet_dirs(True), vision.facet_dirs(False))]

b = FastBrain(seed=0, fix_smell=True, wiring='il3LN6')
eyes = Eyes(b)
strength0 = eyes.net.edges_syn_strength.detach().clone()
oa_edges = [k for k, (src, _) in enumerate(eyes.net.edge_params.syn_strength.keys) if src in OA_TYPES]


def set_arousal(level):
    """Octopamine 0 (calm) .. 1: Mi1/Tm3/Mi4 output synapses x (1 + (OA_GAIN - 1) * level). Rest is recomputed, so
    arousal changes responses, not the resting baseline (Strother et al. 2018). Calibration stays the calm one."""
    s = strength0.clone()
    s[oa_edges] *= 1 + (OA_GAIN - 1) * level
    eyes.net.edges_syn_strength.data = s
    eyes.state0 = eyes.net.steady_state(1.0, vision.DT, 2)
    eyes.rest = eyes.net.simulate(torch.full((2, 5, 1, eyes.eye.hexals), 0.5), vision.DT,
                                  initial_state=eyes.state0)[:, -1].numpy()
    eyes.reset()

wind = [t for ts in WIND_TYPES.values() for t in ts]
b.live_start(eyes.types + wind)
slot = {int(t): k for k, t in enumerate(b.targets)}
slots = np.array([slot[int(c)] for c in eyes.cells])
w = np.where(eyes.motion, MOTION_GAIN, EYE_GAIN)


def eye_hz(speed, sign):
    eyes.reset()
    grey = [np.full(len(AZ[0]), 0.5)] * 2
    out = [eyes.step(*grey, 0.05) for _ in range(LEAD)]
    for k in range(round(SECS / 0.05)):
        f = [(0.5 + 0.4 * np.sign(np.sin(2 * np.pi * (az - sign * speed * k * 0.05) / PERIOD))).mean(1) for az in AZ]
        out.append(eyes.step(*f, 0.05))
    return out


def brain(hz, seed):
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


side = lambda ts, s: np.concatenate([ix[b.side[ix] == s] for ix in (b.groups[t] for t in ts)])
HS = {s: side(['HSE', 'HSN', 'HSS'], s) for s in ('left', 'right')}
DNP15 = {s: side(['DNp15'], s) for s in ('left', 'right')}
DNA02 = {s: side(['DNa02'], s) for s in ('left', 'right')}
t0 = time.time()
rows = {}
for oa in (0.0, 1.0):
    set_arousal(oa)
    for v in SPEEDS:
        hz = {d: eye_hz(v, s) for d, s in (('cw', 1), ('ccw', -1))}
        t45 = np.mean([np.mean([h[eyes.motion].mean() for h in hz[d][LEAD:]]) for d in hz])
        r = {d: np.array([brain(h, 100 + s) for s in range(SEEDS)]) for d, h in hz.items()}   # seeds x neurons
        m = lambda d, ix: r[d][:, ix].mean(1)
        P = (m('cw', HS['right']) + m('ccw', HS['left'])) / 2
        N = (m('ccw', HS['right']) + m('cw', HS['left'])) / 2
        dn = (m('cw', DNP15['right']) + m('ccw', DNP15['left'])) / 2 - (m('ccw', DNP15['right']) + m('cw', DNP15['left'])) / 2
        rows[oa, v] = dict(pn=P - N, dsi=(P - N) / np.maximum(P + N, 1e-9), dnp15=dn, t45=t45,
                           a02cw=m('cw', DNA02['left']) - m('cw', DNA02['right']),
                           a02ccw=m('ccw', DNA02['left']) - m('ccw', DNA02['right']))
        print(f'[arousal {oa:.0f}, {v:.0f} deg/s done, {time.time() - t0:.0f} s]', flush=True)
set_arousal(0.0)

f = lambda a: '/'.join(f'{x:.1f}' for x in a)
print(f'\n{SEEDS} seeds (per seed a/b/c), OA_GAIN {OA_GAIN} on {", ".join(OA_TYPES)} outputs')
print(f'{"deg/s":>5s} {"OA":>3s} {"T4/T5 Hz":>8s} {"HS P-N":>18s} {"DSI":>16s} {"DNp15 P-N":>18s} {"DNa02 L-R cw":>18s} {"ccw":>18s}')
for (oa, v), x in rows.items():
    print(f'{v:5.0f} {oa:3.0f} {x["t45"]:8.2f} {f(x["pn"]):>18s} {"/".join(f"{d:.3f}" for d in x["dsi"]):>16s} '
          f'{f(x["dnp15"]):>18s} {f(x["a02cw"]):>18s} {f(x["a02ccw"]):>18s}')
print('\narousal on vs off (mean over seeds):')
for v in SPEEDS:
    a, c = rows[0.0, v], rows[1.0, v]
    print(f'{v:5.0f} deg/s: HS P-N {a["pn"].mean():.1f} -> {c["pn"].mean():.1f} ({100 * (c["pn"].mean() / a["pn"].mean() - 1):+.0f}%), '
          f'DSI {a["dsi"].mean():.3f} -> {c["dsi"].mean():.3f} ({100 * (c["dsi"].mean() / a["dsi"].mean() - 1):+.1f}%), '
          f'T4/T5 drive {100 * (c["t45"] / a["t45"] - 1):+.0f}%')

print('\n== does wind reach octopamine cells? (mean Hz over 2 s, 3 seeds)')
oa_ix = np.flatnonzero([str(l).startswith('OA-') for l in b.label])
for name, frm in (('none', None), ('front', 0.0), ('left', -math.pi / 2)):
    world = World()
    world.heading, world.wind = 0, (None if frm is None else (frm, 1.0))
    r = np.zeros(len(b.targets))
    for t, hz in world.senses().items():
        if t in b.slices:
            r[b.slices[t]] = hz
    tot = np.zeros(b.n)
    for s in range(3):
        _seed(300 + s)
        b.rest()
        tot += b.run(round(2000 / DT), r) / 2.0 / 3
    fired = {}
    for i in oa_ix[tot[oa_ix] > 0]:
        fired.setdefault(str(b.label[i]), []).append(f'{tot[i]:.1f}{b.side[i][0].upper()}')
    print(f'wind {name:5s}: {len(oa_ix[tot[oa_ix] > 0])} of {len(oa_ix)} OA cells fire  {fired}')
