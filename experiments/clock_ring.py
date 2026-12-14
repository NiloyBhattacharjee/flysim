"""Clock -> ring path: do DN1pB clock neurons (glutamate) inhibit TuBu01, cutting its drive to ER4m ring neurons?

TuBu01 is silent at rest; its driver MeTu2a (sky/polarisation medulla, fed by R7 and DmDRA1, which the game's eyes do
not drive) is driven here directly. Conditions: MeTu2a 60 and 30 Hz, each with and without DN1pB at 150 Hz; DN1pA at
150 Hz (control); nothing (grey: all silent). Seeds 1-3, 1 s each from rest, the game's wiring without the DN1a bias sim.py adds. Population mean Hz.
Prediction (journal, 2026-12-14 item 14): at MeTu2a 60, DN1pB cuts mean TuBu01 (pooled over all a and b cells) by
>= 40% and ER4m by >= 30% in 3 of 3 seeds. Falsified if either cut is < 15%. Seeds 1-3 were the pilot's, so the
verdict is taken on fresh seeds 4-6. 150 Hz is far above real DN1p rates (a few Hz), so a DN1pB rate sweep
(5-150 Hz, MeTu2a 30 and 60) shows how much of the cut survives at lower rates.
Also traces the ExR1 rise with DN1pB at MeTu2a 30 (checks a path already found, not a search).

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\clock_ring.py      (a few minutes)
"""
import collections
import numpy as np
from brain import annotation
from fastbrain import FastBrain, _seed, W_SYN

SEEDS, FRESH, MS, OUT = (1, 2, 3), (4, 5, 6), 1000, ('TuBu01a', 'TuBu01b', 'TuBu01', 'ER4m', 'ExR1', 'ER5')
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's default brain
G = b.groups
src = np.repeat(np.arange(b.n), np.diff(b.ptr))
syn = b.w0 / W_SYN                                           # signed synapse counts (model sign)
ty = np.empty(b.n, object)
for t, ix in G.items():
    ty[ix] = t
CELLS = {t: np.concatenate([G['TuBu01a'], G['TuBu01b']]) if t == 'TuBu01' else G[t] for t in OUT}  # TuBu01: pooled
cnt = lambda pre, post: int(syn[np.isin(src, G[pre]) & np.isin(b.post, G[post])].sum())
print('synapses (signed): ' + '  '.join(f'{p}->{q} {cnt(p, q):+d}' for p, q in [
    ('DN1pB', 'TuBu01a'), ('DN1pB', 'TuBu01b'), ('DN1pB', 'TuBu07'), ('MeTu2a', 'TuBu01a'), ('MeTu2a', 'TuBu01b')]))
print('  ' + '  '.join(f'TuBu01a+b->{q} {cnt("TuBu01a", q) + cnt("TuBu01b", q):+d}' for q in ('ER4m', 'ExR1', 'ER5'))
      + f'  DN1pB->ExR1 {cnt("DN1pB", "ExR1"):+d}')
print(f'DN1pB known_nt: {sorted(set(annotation(b.ids[G["DN1pB"]], "known_nt")))}')
b.live_start(['MeTu2a', 'DN1pB', 'DN1pA'])

def run(rates, seeds=SEEDS):
    """Per seed: mean Hz of each OUT type, and the per-cell rate vector (for path tracing)."""
    rows, rs = [], []
    for s in seeds:
        _seed(s)
        b.rest()
        r = b.live_step(rates, MS)
        rows.append([r[CELLS[t]].mean() for t in OUT])
        rs.append(r)
    return np.array(rows), np.mean(rs, 0)

res = {}
for name, rates in {'grey': {}, 'MeTu2a 60': {'MeTu2a': 60}, 'MeTu2a 60 + DN1pB': {'MeTu2a': 60, 'DN1pB': 150},
                    'MeTu2a 60 + DN1pA': {'MeTu2a': 60, 'DN1pA': 150}, 'MeTu2a 30': {'MeTu2a': 30},
                    'MeTu2a 30 + DN1pB': {'MeTu2a': 30, 'DN1pB': 150}, 'DN1pB alone': {'DN1pB': 150}}.items():
    res[name] = a, r = run(rates)
    print(f'{name:18s} ' + '  '.join(f'{t} {"/".join(f"{v:.1f}" for v in a[:, i])}' for i, t in enumerate(OUT)))

# ExR1 at MeTu2a 30: which presynaptic types change their drive onto ExR1 when DN1pB is added?
def inputs(t, r):
    """Drive onto each cell of type t by presynaptic type: synapses x presynaptic Hz (seed mean)."""
    into = np.isin(b.post, G[t])
    d = collections.defaultdict(float)
    for s, w in zip(src[into], syn[into]):
        d[ty[s]] += w * r[s] / len(G[t])
    return d

r0, r1 = res['MeTu2a 30'][1], res['MeTu2a 30 + DN1pB'][1]
for t in ('ExR1', 'TuBu06a', 'TuBu06b', 'TuTuB_b'):
    d0, d1 = inputs(t, r0), inputs(t, r1)
    ch = sorted(set(d0) | set(d1), key=lambda k: -abs(d1[k] - d0[k]))[:4]
    print(f'{t} {r0[G[t]].mean():.1f} -> {r1[G[t]].mean():.1f} Hz; input change (synapses x Hz per cell), '
          'MeTu2a 30 -> + DN1pB: ' + '  '.join(f'{k} ({r0[G[k]].mean():.1f}->{r1[G[k]].mean():.1f} Hz, '
          f'{cnt(k, t):+d} syn) {d0[k]:+.0f}->{d1[k]:+.0f}' for k in ch))

cut = lambda off, on: 1 - on / np.maximum(off, 1e-9)
T, E = OUT.index('TuBu01'), OUT.index('ER4m')
pct = lambda c: '/'.join(f'{100 * v:.0f}' for v in c)

# DN1pB rate sweep: how much of the cut survives at less unphysiological rates (real DN1p fire a few Hz)
print('DN1pB rate sweep, % cut per seed 1/2/3 (TuBu01 pooled, ER4m):')
for m in (30, 60):
    base = res[f'MeTu2a {m}'][0]
    for d in (5, 10, 20, 30, 60, 150):
        a = res[f'MeTu2a {m} + DN1pB'][0] if d == 150 else run({'MeTu2a': m, 'DN1pB': d})[0]
        print(f'  MeTu2a {m} DN1pB {d:3d} Hz: TuBu01 {pct(cut(base[:, T], a[:, T])):>9s}  '
              f'ER4m {pct(cut(base[:, E], a[:, E])):>9s}  ExR1 {a[:, OUT.index("ExR1")].mean():.1f}  '
              f'ER5 {a[:, OUT.index("ER5")].mean():.1f} Hz')

grey = res['grey'][0].max() == 0
print(('PASS  ' if grey else 'FAIL  ') + 'grey: all silent')
for tag, seeds in (('pilot seeds 1-3 (reused, not independent)', SEEDS), ('fresh seeds 4-6 (the verdict)', FRESH)):
    off = res['MeTu2a 60'][0] if seeds == SEEDS else run({'MeTu2a': 60}, seeds)[0]
    on = res['MeTu2a 60 + DN1pB'][0] if seeds == SEEDS else run({'MeTu2a': 60, 'DN1pB': 150}, seeds)[0]
    c_tub, c_er = cut(off[:, T], on[:, T]), cut(off[:, E], on[:, E])
    print(f'{tag}: DN1pB 150 at MeTu2a 60 cuts TuBu01 {off[:, T].mean():.1f} -> {on[:, T].mean():.1f} Hz '
          f'({pct(c_tub)}%), ER4m {off[:, E].mean():.1f} -> {on[:, E].mean():.1f} Hz ({pct(c_er)}%): ' +
          ('FALSIFIED: a cut < 15%' if min(c_tub.min(), c_er.min()) < 0.15 else
           'PASS' if (c_tub >= 0.4).all() and (c_er >= 0.3).all() else 'FAIL (between 15% and the predicted cut)'))
