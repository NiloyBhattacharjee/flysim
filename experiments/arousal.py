"""Arousal: does octopamine on T4's inputs boost motion vision? (results: Readme, "Arousal").

Real flies' HS cells answer motion more strongly in flight, most at high speed, and octopamine cells are necessary and
sufficient for it (Suver et al. 2012); octopamine acts on Mi1, Tm3 and Mi4 (Strother et al. 2018).

One a-priori version (arousal() below): every output synapse of Mi1, Tm3 and Mi4 inside flyvis x OA_GAIN = 1.5, fixed
before any test (no published number), uniform over columns (flyvis shares weights across columns, so weighting by
OA-AL2b2 synapses per column isn't cheap). Never T4/HS directly. Why a gain, not kinetics: Arenz et al. 2017 report
faster temporal kernels under the agonist CDM, but flyvis trained Mi1/Tm3/Mi4's time constants down to ~19.8 ms, the
floor of its 20 ms step (tau is clamped to dt), so they can't get faster. Strother et al. 2018 reported larger responses
(mostly at high frequency) and a more excitable Mi4; they did not test kinetics. The gain compounds through the
Mi1/Tm3/Mi4 loops (Mi1->Tm3, Tm3->Mi1, Mi1->Mi4, Mi4->Mi1, ...), so the net change is more than 1.5x.
The T4/T5 spike thresholds stay at their calm calibration (vision.Eyes.calibrate): arousal changes what flyvis
computes, not how the brain reads it.

The drum of experiments/optomotor.py (30 degree square-wave grating, 3 s after 1 s of grey) turns clockwise or
counter-clockwise, arousal off and on: full contrast (0.1 / 0.9) at 30, 60, 150 deg/s, where HS preferred reaches its
~220 Hz ceiling at 150 deg/s under every variant (1-4% of T4/T5 samples at the clip), and a low-contrast drum (0.3 / 0.7)
at 30 and 60 deg/s, its amplitude picked with arousal off only (0.05 gave no T4/T5 spikes at all; at 0.2 HS is ~90-150 Hz
and no T4/T5 sample clips): the low-contrast rows are the test. Readouts, mean over seeds:
  HS P / N: HS (HSE, HSN, HSS) in its preferred direction (right HS: clockwise, front to back; left HS:
  counter-clockwise) and the same cells in the null direction, both sides averaged; P-N; DSI = (P - N) / (P + N);
  HS max = the highest single HS cell's mean rate; DNp15 P-N the same way; DNa02 left minus right, cw and ccw;
  T4/T5 = their mean drive (Hz), and the fraction of their samples at the clip (vision.MOTION_HZ) and at 0.
Prediction (journal item 4): arousal raises HS P-N >= 30%, DSI within 10%; falsified if < 10%.

Then: does wind reach any octopamine (OA-*) cell? Wind from the front or left at speed 1 through lab.World's JO-C/E
rule, 2 s from rest, 3 seeds. The wind drive is the lab's rule; only its spread to OA cells is wiring.

Result (3 seeds): NEGATIVE where testable (high speed untested: HS saturates). Low contrast, 30 deg/s: HS P-N +43%, DSI -5% (passes, but at the slow end, where the literature
expects least, and mostly threshold crossing: T4/T5 ~96% silent with arousal off); 60 deg/s: -4% (fails). Full
contrast: -7..+4%, DSI down 3-11%; the null direction rises (2.8->5.6, 3.9->13.8, 5.5->14.9 Hz) because Mi1+Tm3's
extra drive pushes null-direction T4/T5 over their fixed thresholds. Not wired into the game.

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

SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
OA_TYPES, OA_GAIN = ('Mi1', 'Tm3', 'Mi4'), 1.5
CONDS = [(0.4, 30.0), (0.4, 60.0), (0.4, 150.0), (0.2, 30.0), (0.2, 60.0)]       # (grating amplitude around 0.5, deg/s)
PERIOD, LEAD, SECS = 30.0, 20, 3.0
AZ = [np.degrees(np.arctan2(d[..., 0], -d[..., 2])) for d in (vision.facet_dirs(True), vision.facet_dirs(False))]

b = FastBrain(seed=0, fix_smell=True, wiring='il3LN6')
eyes = Eyes(b)
wind = [t for ts in WIND_TYPES.values() for t in ts]
b.live_start(eyes.types + wind)
slot = {int(t): k for k, t in enumerate(b.targets)}
slots = np.array([slot[int(c)] for c in eyes.cells])
w = np.where(eyes.motion, MOTION_GAIN, EYE_GAIN)
strength0 = eyes.net.edges_syn_strength.detach().clone()
oa_edges = [k for k, (src, _) in enumerate(eyes.net.edge_params.syn_strength.keys) if src in OA_TYPES]


def arousal(on):
    """Octopamine on or off: Mi1/Tm3/Mi4 output synapses x OA_GAIN. Rest is recomputed, so arousal changes responses,
    not the resting baseline (Strother et al. 2018: no baseline change bar a small one in Tm3)."""
    s = strength0.clone()
    s[oa_edges] *= OA_GAIN if on else 1.0
    eyes.net.edges_syn_strength.data = s
    eyes.state0 = eyes.net.steady_state(1.0, vision.DT, 2)
    eyes.rest = eyes.net.simulate(torch.full((2, 5, 1, eyes.eye.hexals), 0.5), vision.DT,
                                  initial_state=eyes.state0)[:, -1].numpy()
    eyes.reset()


def eye_hz(amp, speed, sign):
    eyes.reset()
    grey = [np.full(len(AZ[0]), 0.5)] * 2
    out = [eyes.step(*grey, 0.05) for _ in range(LEAD)]
    for k in range(round(SECS / 0.05)):
        f = [(0.5 + amp * np.sign(np.sin(2 * np.pi * (az - sign * speed * k * 0.05) / PERIOD))).mean(1) for az in AZ]
        out.append(eyes.step(*f, 0.05))
    return out


def brain(hz, seed):
    _seed(seed)
    b.rest()
    tot = np.zeros(b.n)
    for k, h in enumerate(hz):
        r = np.zeros(len(b.targets))
        r[slots] = h * w
        c = b.run(round(50 / DT), r)
        if k >= LEAD:
            tot += c
    return tot / ((len(hz) - LEAD) * 0.05)


side = lambda ts, s: np.concatenate([ix[b.side[ix] == s] for ix in (b.groups[t] for t in ts)])
HS = {s: side(['HSE', 'HSN', 'HSS'], s) for s in ('left', 'right')}
DNP15 = {s: side(['DNp15'], s) for s in ('left', 'right')}
DNA02 = {s: side(['DNa02'], s) for s in ('left', 'right')}
t0 = time.time()
rows = {}
for oa in (0, 1):
    arousal(oa)
    for amp, v in CONDS:
        hz = {d: eye_hz(amp, v, s) for d, s in (('cw', 1), ('ccw', -1))}
        t45 = np.concatenate([np.stack([h[eyes.motion] for h in hz[d][LEAD:]]) for d in hz])      # samples
        r = {d: np.array([brain(h, 100 + s) for s in range(SEEDS)]) for d, h in hz.items()}   # seeds x neurons
        m = lambda d, ix: r[d][:, ix].mean(1)
        P = (m('cw', HS['right']) + m('ccw', HS['left'])) / 2
        N = (m('ccw', HS['right']) + m('cw', HS['left'])) / 2
        dn = (m('cw', DNP15['right']) + m('ccw', DNP15['left'])) / 2 - (m('ccw', DNP15['right']) + m('cw', DNP15['left'])) / 2
        rows[oa, amp, v] = dict(P=P, N=N, pn=P - N, dsi=(P - N) / np.maximum(P + N, 1e-9), dnp15=dn,
                                hsmax=max(r['cw'][:, HS['right']].mean(0).max(), r['ccw'][:, HS['left']].mean(0).max()),
                                t45=t45.mean(), clip=(t45 >= vision.MOTION_HZ - 1e-6).mean(), zero=(t45 <= 0).mean(),
                                a02cw=m('cw', DNA02['left']) - m('cw', DNA02['right']),
                                a02ccw=m('ccw', DNA02['left']) - m('ccw', DNA02['right']))
        print(f'[arousal {oa}, contrast {amp}, {v:.0f} deg/s done, {time.time() - t0:.0f} s]', flush=True)
arousal(0)

f = lambda a: '/'.join(f'{x:.1f}' for x in a)
print(f'\n{SEEDS} seeds (per seed a/b/c), OA_GAIN {OA_GAIN} on {", ".join(OA_TYPES)} outputs; amp = grating 0.5 +- amp')
print(f'{"amp":>4s} {"deg/s":>5s} {"OA":>2s} {"T4/T5 Hz":>8s} {"clip":>5s} {"zero":>5s} {"HS P":>17s} {"HS N":>14s} '
      f'{"HS P-N":>17s} {"DSI":>17s} {"HSmax":>5s} {"DNp15 P-N":>17s} {"DNa02 L-R cw":>17s} {"ccw":>17s}')
for (oa, amp, v), x in rows.items():
    print(f'{amp:4.2f} {v:5.0f} {oa:2d} {x["t45"]:8.2f} {x["clip"]:5.3f} {x["zero"]:5.3f} {f(x["P"]):>17s} {f(x["N"]):>14s} '
          f'{f(x["pn"]):>17s} {"/".join(f"{d:.3f}" for d in x["dsi"]):>17s} {x["hsmax"]:5.0f} {f(x["dnp15"]):>17s} '
          f'{f(x["a02cw"]):>17s} {f(x["a02ccw"]):>17s}')
pct = lambda on, off: f'{100 * (on / off - 1):+.0f}%' if off > 0 else 'n/a'
print('\narousal on vs off (mean over seeds):')
for amp, v in CONDS:
    a, c = rows[0, amp, v], rows[1, amp, v]
    print(f'amp {amp:4.2f} {v:5.0f} deg/s: HS P {a["P"].mean():.1f} -> {c["P"].mean():.1f}, N {a["N"].mean():.1f} -> '
          f'{c["N"].mean():.1f}, P-N {a["pn"].mean():.1f} -> {c["pn"].mean():.1f} ({pct(c["pn"].mean(), a["pn"].mean())}), '
          f'DSI {a["dsi"].mean():.3f} -> {c["dsi"].mean():.3f} ({pct(c["dsi"].mean(), a["dsi"].mean())}), '
          f'T4/T5 drive {pct(c["t45"], a["t45"])}, clipped {a["clip"]:.3f} -> {c["clip"]:.3f}')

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
