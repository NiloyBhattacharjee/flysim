"""Ocelli: does a darkened ocellus reach its own DNp28 through the wiring, from the game's facet stream?

Input is the game's: scenes are rendered per facet with vision.facet_dirs (Godot's facet directions, 7-sample blur),
sent as 8-bit bytes, and turned into ocellar receptor rates by sim.Ocelli, the rule sim.py runs on Godot's packets
(dorsal facets stand in for each ocellus; dimming against a ~1 s running mean drives it, up to STIM_HZ). Everything
after the receptors is wiring. Each run: 1 s of grey (0.5), then the condition; DNp28 L/R = mean over its first
second (steady dark: over its 5th second). Seeds 1-3, the game's brain.
Prediction (journal, 2026-12-14 item 10, adapted): a shadow over one side's dorsal field gives that side's DNp28
>= 30 Hz and the other < 5 Hz, both sides, means within 25% of each other; steady dark and grey give DNp28 < 5 Hz.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\ocelli.py      (about a minute)
"""
import time
import numpy as np
from fastbrain import FastBrain, _seed, W_SYN
from vision import facet_dirs
from sim import Ocelli, OCELLI

SEEDS, STEP = (1, 2, 3), 0.05
DIRS = [facet_dirs(left) for left in (True, False)]          # hexals x 7 x (x right, y up, z back)
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's default brain
b.live_start(list(OCELLI.values()))
OUT = ['DNa02', 'DNp01', 'MDN', 'DNp09', 'DNp15', 'MN9']     # what the game reads out and moves on

def scene(dark=None, level=0.1):
    """Each eye's facet bytes / 255: grey, with `dark(d)` (unit directions) set to `level`."""
    out = []
    for d in DIRS:
        f = np.where(dark(d), level, 0.5) if dark else np.full(d.shape[:2], 0.5)
        out.append(np.round(255 * f.mean(1)).astype(np.uint8) / 255.0)
    return out

def side(r, t, s):
    ix = b.groups[t]
    return r[ix[b.side[ix] == s]].mean()

def run(view, seconds=1.0, measure=1.0):
    """Per seed: DNp28 L, R over the last `measure` s, ocellar input L/R/median (Hz), and max of OUT."""
    res = []
    grey = scene()
    for s in SEEDS:
        _seed(s)
        b.rest()
        oc = Ocelli()
        for _ in range(20):
            b.live_step(oc.step(grey, STEP), 50)
        r, hz = [], []
        for k in range(round(seconds / STEP)):
            rates = oc.step(view, STEP)
            x = b.live_step(rates, 50)
            if k >= round((seconds - measure) / STEP):
                r.append(x)
                hz.append(list(rates.values()))
        r = np.mean(r, 0)
        res.append([side(r, 'DNp28', 'left'), side(r, 'DNp28', 'right'), *np.mean(hz, 0)]
                   + [b.type_rate(r, t) for t in OUT])
    return np.array(res)

conds = {'shadow L dorsal': (scene(lambda d: (d[..., 1] > 0.3) & (d[..., 0] < 0)), 1),
         'shadow R dorsal': (scene(lambda d: (d[..., 1] > 0.3) & (d[..., 0] > 0)), 1),
         'whole field dim': (scene(lambda d: d[..., 1] > -2), 1),
         'steady dark (5th s)': (scene(lambda d: d[..., 1] > -2), 5),
         'grey': (scene(), 1)}
res = {}
for name, (view, sec) in conds.items():
    res[name] = a = run(view, sec)
    print(f'{name:20s} ocellar in L/R/M {a[:, 2].mean():3.0f}/{a[:, 3].mean():3.0f}/{a[:, 4].mean():3.0f} Hz   DNp28 L/R per seed '
          + ' '.join(f'{l:5.1f}/{r:5.1f}' for l, r in a[:, :2])
          + '   max ' + ' '.join(f'{t} {a[:, 5 + i].max():.0f}' for i, t in enumerate(OUT)))

# wiring: where DNp28 sends its synapses (FlyWire counts), and whether any of it lands on a neuron the game reads
cells = b.groups['DNp28']
post = np.concatenate([b.post[b.ptr[i]:b.ptr[i + 1]] for i in cells])
syn = np.concatenate([b.w0[b.ptr[i]:b.ptr[i + 1]] for i in cells]) / W_SYN
tot = {}
for p, w in zip(post, syn):
    tot[str(b.label[p])] = tot.get(str(b.label[p]), 0) + w
print('DNp28 output synapses in the brain:', round(sum(abs(v) for v in tot.values())), 'top',
      ', '.join(f'{t} {v:+.0f}' for t, v in sorted(tot.items(), key=lambda kv: -abs(kv[1]))[:5]),
      '| onto', ', '.join(f'{t} {tot.get(t, 0):.0f}' for t in OUT))

oc, view = Ocelli(), conds['shadow L dorsal'][0]
t0 = time.perf_counter()
for _ in range(1000):
    oc.step(view, STEP)
print(f'cost: sim.Ocelli.step {1e3 * (time.perf_counter() - t0):.0f} us per 50 ms step')

L, R = res['shadow L dorsal'][:, :2].mean(0), res['shadow R dorsal'][:, :2].mean(0)
checks = [('shadow L: DNp28 L >= 30, R < 5 Hz (mean)', L[0] >= 30 and L[1] < 5),
          ('shadow R: DNp28 R >= 30, L < 5 Hz (mean)', R[1] >= 30 and R[0] < 5),
          ('sides within 25%', abs(L[0] - R[1]) <= 0.25 * max(L[0], R[1])),
          ('steady dark: DNp28 < 5 Hz both', res['steady dark (5th s)'][:, :2].mean(0).max() < 5),
          ('grey: DNp28 0 Hz', res['grey'][:, :2].max() == 0)]
for label, ok in checks:
    print(('PASS  ' if ok else 'FAIL  ') + label)
print('PASS' if all(ok for _, ok in checks) else 'FAIL (see which line)')
