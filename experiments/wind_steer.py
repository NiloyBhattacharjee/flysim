"""Can the brain itself steer by wind? Trial-averaged left/right readouts (results: Readme, "Wind steering").

Wind at full speed from the front, left, right or behind, or none, turned into JO-C / JO-E drive per antenna by the
lab's rule (lab.World.wind_levels, a model). 400 ms of every 500 ms trial from rest, N trials per condition, each
with fresh Poisson input. Prints each readout's left and right mean rate, and for left vs right wind how much more its
left side fires than its right with wind from the left than from the right (+ = turn toward the wind, upwind), and the same for a ceiling: one antenna's JO-C/E all at 150 Hz.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\wind_steer.py 20      (about 5 minutes)
"""
import sys, time, math
import numpy as np
from fastbrain import FastBrain, DT
from brain import super_classes
from lab import World, WIND_TYPES, STIM_HZ, TURN_HZ

N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
MS, SKIP = 500, 100
b = FastBrain(seed=11, fix_smell=True, wiring='il3LN6')       # the game's default brain
types = [t for ts in WIND_TYPES.values() for t in ts]
b.live_start(types)
sc = super_classes(b.ids)
grp = lambda pred: np.flatnonzero([pred(str(l)) for l in b.label])
jo = np.concatenate([b.groups[t] for t in types])

# second-order neurons: the types JO-C/E excite most (FlyWire has no APN2/APN3/WPN names; wedge = WED*, AMMC*)
pre = np.repeat(np.arange(b.n), np.diff(b.ptr))
out = np.isin(pre, jo) & ~np.isin(b.post, jo)
w = np.zeros(b.n)
np.add.at(w, b.post[out], b.w0[out])
by_type = {}
for i in np.flatnonzero(w):
    by_type[str(b.label[i])] = by_type.get(str(b.label[i]), 0.0) + w[i]
top = sorted(by_type, key=by_type.get, reverse=True)[:8]

read = {'JO-C': np.concatenate([b.groups[t] for t in WIND_TYPES['C']]),
        'JO-E': np.concatenate([b.groups[t] for t in WIND_TYPES['E']])}
read.update({f'{t} (JO target)': b.groups[t] for t in top})
read['all WED (wedge)'] = grp(lambda l: l.startswith('WED'))
read['all AMMC'] = grp(lambda l: l.startswith('AMMC'))
read['all DNs'] = np.flatnonzero(sc == 'descending')
for t in ['DNa02', 'DNa01', 'DNa03', 'DNa04', 'DNb05', 'DNb01', 'DNg13', 'DNp01', 'DNp09']:
    read[t] = b.groups[t]

def drive(frm):
    """Per-neuron Poisson rates for wind blowing from frm (radians, map frame; the fly faces +x), None = still air;
    'L!' / 'R!' = a ceiling: every JO-C and JO-E neuron of one antenna at 150 Hz, the other silent."""
    r = np.zeros(len(b.targets))
    if isinstance(frm, str):
        for t in types:
            r[b.slices[t + ('@left' if frm == 'L!' else '@right')]] = STIM_HZ
        return r
    world = World()
    world.heading, world.wind = 0, (None if frm is None else (frm, 1.0))
    for t, hz in world.senses().items():
        if t in b.slices:
            r[b.slices[t]] = hz
    return r

def trial(r):
    b.rest()
    b.run(round(SKIP / DT), r)
    c = b.run(round((MS - SKIP) / DT), r) / ((MS - SKIP) / 1000)
    return {k: (c[ix[b.side[ix] == 'left']].mean(), c[ix[b.side[ix] == 'right']].mean()) for k, ix in read.items()}

CONDS = {'none': None, 'front': 0.0, 'left': -math.pi / 2, 'right': math.pi / 2, 'behind': math.pi, 'L ceiling': 'L!', 'R ceiling': 'R!'}
t0 = time.time()
res = {}
for name, frm in CONDS.items():
    r = drive(frm)
    rows = [trial(r) for _ in range(N)]
    res[name] = {k: np.array([row[k] for row in rows]) for k in read}       # k -> (N, 2): left, right
    print(f'[{name} done, {time.time() - t0:.0f}s]', flush=True)

print(f'\nWind at speed 1 (JO drive up to {STIM_HZ * math.cos(math.pi / 4):.0f} Hz per antenna), N={N} trials, '
      f'mean L / R Hz over 400 ms.  JO-C/E top targets by synapses: {", ".join(top)}')
print(f'{"readout":24s}' + ''.join(f'{c:>14s}' for c in CONDS) + '   (L-R)left-(L-R)right wind | ceiling')
diff = lambda k, a, c: ((res[a][k][:, 0] - res[a][k][:, 1]), (res[c][k][:, 0] - res[c][k][:, 1]))
def z(dl, dr):
    d, se = dl.mean() - dr.mean(), math.sqrt(dl.var(ddof=1) / N + dr.var(ddof=1) / N)
    return f'{d:+7.1f} +- {se:4.1f} (z {d / se if se else 0:+5.1f})'
for k in read:
    cells = ''.join(f'{res[c][k][:, 0].mean():6.1f}/{res[c][k][:, 1].mean():<6.1f} ' for c in CONDS)
    print(f'{k:24s} {cells}  {z(*diff(k, "left", "right"))} | {z(*diff(k, "L ceiling", "R ceiling"))}')
dl, dr = diff('DNa02', 'left', 'right')
print(f'\nDNa02 L-R per trial: wind left {dl.mean():+.1f} (sd {dl.std(ddof=1):.1f}), wind right {dr.mean():+.1f} '
      f'(sd {dr.std(ddof=1):.1f}); trials over the {TURN_HZ} Hz turn threshold toward the wind: '
      f'{(dl >= TURN_HZ).sum()}/{N} left, {(dr <= -TURN_HZ).sum()}/{N} right')
