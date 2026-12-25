"""Object fixation: does a small object on one side drive the SAME side's steering neuron (DNa02), through AOTU025?

Ribeiro, Drews, Bahl, Machacek, Borst & Dickson 2018 (Cell 174:607, doi:10.1016/j.cell.2018.06.020): LC10 visual
projection neurons respond to small moving objects; silencing them abolishes a male's orienting toward the target, and
activating them on one side alone makes him orient to that side. Caveat up front: they tested MALES in courtship, and
v783 is a FEMALE brain. The only claim here is that the female connectome carries the route and that it steers in this
model.

One eye's LC10d (188 cells, L 93 / R 95) at a fixed rate for 1 s from rest, fresh seeds 7-9, the game's wiring without
the DN1a bias sim.py adds. DNa02 L/R = max over each side's single cell. LC10d -> DNa02 is 0 direct synapses; the
signed 2-hop route is ipsilateral and dominated by AOTU025 (w1*w2/100 = 1251 left, 1352 right), then AOTU015a (432 /
511), AOTUv3B_P02 (271), AOTU015b (270), LAL027 (263). LC10a (234 cells) is the other object type and is lopsided, so
the game does not drive it.

Prediction, registered before measuring (journal 2026-12-25 item 22):
(a) LC10d one side at 75 Hz -> ipsilateral DNa02 >= 50 Hz and contralateral <= 5 Hz, in 3/3, for BOTH sides;
(b) at 40 Hz ipsilateral >= 35 Hz, and the left/right asymmetry under 25%;
(c) LPLC2 (looming, 210 cells) on the same side gives the OPPOSITE sign in 3/3 (contralateral DNa02 > ipsilateral):
    object pulls, looming pushes, a double dissociation;
(d) silencing AOTU025 (2 cells) drops the LC10d-driven DNa02 by >= 70% in 3/3.
Falsified if (a) fails on the right side (that would be the known DNa02 left bias, not the wiring), or if (d) leaves it
above 50%.
Level-matched controls (the lesson of item 21): LPLC2 is driven at the rate that delivers the same input spikes per
second as LC10d's 75 Hz on that side (93/108 and 95/102 of it), so clause (c)'s sign flip cannot be a dose difference;
and AOTU063a (2 cells, 1969 synapses from LC10d, 0 onto DNa02) is silenced as well, so clause (d) cannot be "silencing
any two AOTU cells that LC10d talks to".

Result (2026-12-25): (a), (b), (c) PASS; (d) FALSIFIED. LC10d left 75 Hz -> DNa02 near/far 87/0, 92/0, 95/0; right 75
-> 58/0, 50/0, 55/0 (DNa01 near 12-29, far 0 throughout). At 40 Hz: left 48, 49, 48; right 41, 40, 36 (a 15% left/right
asymmetry). Both sides at 75 Hz at once: DNa02 L/R 66/15, 64/15, 61/15, a residual left bias of ~+48 Hz, the same
direction as smell's and vision's. LPLC2 spike-matched (65 Hz left, 70 right) -> near/far 0/25, 0/26, 0/30 and 0/38, 0/37, 0/28: the opposite
sign in 6/6, so the flip is not a dose difference (at a flat 75 Hz, 0/30-34 and 0/33-39). But AOTU025 itself fires only
0-3 Hz under LC10d drive, and silencing it changes nothing: 88/93/91 left and 58/48/58 right, a drop of 1% and -1%,
against 4% and 7% for the off-route dose-matched control AOTU063a. Silencing the top SIX relays together (AOTU025,
AOTU015a, AOTU015b, AOTUv3B_P02, LAL027, AOTU027) drops it only 49% left / 57% right. So the route is real, ipsilateral
and side-correct, but it is NOT an AOTU025 labelled line: the synapse-product ranking overstates single relays and the
drive is spread across many AOTU cells. Clause (d) is wrong, not merely unmet; (a)-(c) stand.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\fixation.py      (about two minutes)
"""
import numpy as np
from fastbrain import FastBrain, _seed, W_SYN

SEEDS = (7, 8, 9)
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's default brain
b.live_start(['LC10d', 'LPLC2'])
sel = lambda t, k: b.groups[t][b.side[b.groups[t]] == k]
mx = lambda r, t, k: r[sel(t, k)].max(initial=0)
TYPES = ('DNa02', 'AOTU025', 'DNa01')


def show(name, rates):
    """1 s from rest per seed. Returns (ipsi, contra) DNa02 per seed for the side the rates name."""
    near = 'left' if any('@left' in t for t in rates) else 'right'
    far = 'right' if near == 'left' else 'left'
    out = []
    for s in SEEDS:
        _seed(s); b.rest(); r = b.live_step(rates, 1000)
        out.append([mx(r, t, k) for t in TYPES for k in (near, far)])
    o = np.array(out)
    print(f'{name:34s} ' + '   '.join(f'{t} near/far ' + ', '.join(f'{a:.0f}/{c:.0f}' for a, c in o[:, 2 * i:2 * i + 2])
                                      for i, t in enumerate(TYPES)), flush=True)
    return o[:, 0], o[:, 1]


n_lc = {k: len(sel('LC10d', k)) for k in ('left', 'right')}
n_lp = {k: len(sel('LPLC2', k)) for k in ('left', 'right')}
print(f'cells: LC10d L/R {n_lc["left"]}/{n_lc["right"]}, LPLC2 L/R {n_lp["left"]}/{n_lp["right"]}, '
      f'DNa02 {len(b.groups["DNa02"])}, AOTU025 {len(b.groups["AOTU025"])}')
a_near, a_far = {}, {}
for k in ('left', 'right'):
    a_near[k], a_far[k] = show(f'LC10d {k} 75', {f'LC10d@{k}': 75})
both = show('LC10d both 75 (prints L/R)', {'LC10d@left': 75, 'LC10d@right': 75})   # the residual side bias
b_near = {k: show(f'LC10d {k} 40', {f'LC10d@{k}': 40})[0] for k in ('left', 'right')}
c_near, c_far = {}, {}
for k in ('left', 'right'):
    matched = round(75 * n_lc[k] / n_lp[k])                  # same input spikes per second as LC10d's 75 Hz
    show(f'LPLC2 {k} 75', {f'LPLC2@{k}': 75})
    c_near[k], c_far[k] = show(f'LPLC2 {k} {matched} (spike-matched)', {f'LPLC2@{k}': matched})
ROUTE = ['AOTU025', 'AOTU015a', 'AOTU015b', 'AOTUv3B_P02', 'LAL027', 'AOTU027']   # the top 2-hop relays together
d_near = {}
for off in (['AOTU025'], ['AOTU063a'], ROUTE):               # AOTU063a: the dose-matched control, not on the route
    b.silence(off)
    name = off[0] if len(off) == 1 else f'top {len(off)} relays'
    d_near[off[0] if len(off) == 1 else 'route'] = {
        k: show(f'{name} off: LC10d {k} 75', {f'LC10d@{k}': 75})[0] for k in ('left', 'right')}
    b.silence(off, False)

clauses = [
    ('(a) 75 Hz: ipsi DNa02 >= 50, contra <= 5, 3/3 both sides',
     all((a_near[k] >= 50).all() and (a_far[k] <= 5).all() for k in a_near)),
    ('(b) 40 Hz: ipsi >= 35 both sides, L/R asymmetry < 25%',
     all((b_near[k] >= 35).all() for k in b_near)
     and abs(b_near['left'].mean() - b_near['right'].mean()) < 0.25 * max(b_near['left'].mean(), b_near['right'].mean())),
    ('(c) LPLC2 spike-matched: far > near in 3/3, both sides',
     all((c_far[k] > c_near[k]).all() for k in c_near)),
    ('(d) AOTU025 off: LC10d-driven DNa02 down >= 70%, 3/3 both sides',
     all((d_near['AOTU025'][k] <= 0.3 * a_near[k]).all() for k in a_near)),
]
falsified = [('(a) fails on the right (the DNa02 left bias, not the wiring)',
              not ((a_near['right'] >= 50).all() and (a_far['right'] <= 5).all())),
             ('(d) leaves DNa02 above 50% of the intact response',
              not all((d_near['AOTU025'][k] <= 0.5 * a_near[k]).all() for k in a_near))]
print()
for label, ok in clauses:
    print(('PASS  ' if ok else 'FAIL  ') + label)
for label, bad in falsified:
    if bad:
        print('FALSIFIED  ' + label)
drop = {k: 1 - d_near['AOTU025'][k].mean() / max(a_near[k].mean(), 1e-9) for k in a_near}
ctrl = {k: 1 - d_near['AOTU063a'][k].mean() / max(a_near[k].mean(), 1e-9) for k in a_near}
route = {k: 1 - d_near['route'][k].mean() / max(a_near[k].mean(), 1e-9) for k in a_near}
print(f'AOTU025 off: drop {100 * drop["left"]:.0f}% left, {100 * drop["right"]:.0f}% right; '
      f'AOTU063a off (control): {100 * ctrl["left"]:.0f}% left, {100 * ctrl["right"]:.0f}% right; '
      f'top {len(ROUTE)} relays off: {100 * route["left"]:.0f}% left, {100 * route["right"]:.0f}% right')
print('PASS' if all(ok for _, ok in clauses) else
      'FAIL (falsified)' if any(bad for _, bad in falsified) else 'FAIL (below prediction, not falsified)')

# the 2-hop route, re-derived here: LC10d one side -> X -> that side's DNa02, signed, w1*w2/100
syn = lambda i: (b.post[b.ptr[i]:b.ptr[i + 1]], b.w0[b.ptr[i]:b.ptr[i + 1]] / W_SYN)
for k in ('left', 'right'):
    dn, direct, w1, score = set(sel('DNa02', k)), 0.0, {}, {}
    for i in sel('LC10d', k):
        for p, w in zip(*syn(i)):
            direct += w * (p in set(b.groups['DNa02']))
            w1[p] = w1.get(p, 0.0) + w
    for p, w in w1.items():
        for q, v in zip(*syn(p)):
            if q in dn:
                key = f'{b.label[p]} {b.side[p]}'
                score[key] = score.get(key, 0.0) + w * v / 100
    print(f'LC10d {k} -> DNa02 {k}: {direct:.0f} direct synapses; top 2-hop ' +
          ', '.join(f'{t} {v:+.0f}' for t, v in sorted(score.items(), key=lambda kv: -abs(kv[1]))[:6]))
