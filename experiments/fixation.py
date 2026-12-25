"""Object fixation: does a small object on one side drive the SAME side's steering neuron (DNa02), through AOTU025?

Ribeiro, Drews, Bahl, Machacek, Borst & Dickson 2018 (Cell 174:607, doi:10.1016/j.cell.2018.06.020): LC10 visual
projection neurons respond to small moving objects; silencing them abolishes a male's orienting toward the target, and
activating them on one side alone makes him orient to that side. Caveat up front: they tested MALES in courtship, and
v783 is a FEMALE brain. The only claim here is that the female connectome carries the route and that it steers in this
model.

One eye's LC10d (188 cells, L 93 / R 95) at a fixed rate for 1 s from rest, fresh seeds 7-9, the game's wiring without
the DN1a bias sim.py adds. DNa02 L/R = max over each side's single cell. LC10d -> DNa02 is 0 direct synapses; the
signed 2-hop route is ipsilateral and dominated by AOTU025 (w1*w2/100 = 1251 left, 1352 right), then AOTU015a (432 /
511), AOTUv3B_P02 (271), AOTU015b (270), LAL027 (263) - this is the ranking the prediction below was built on, and it
is SUPERSEDED by the measured-drive ranking further down, which is the point of the whole item. LC10a (234 cells) is the other object type; it is lopsided (see
the off-target panel), so the game does not drive it.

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
-> 58/0, 50/0, 55/0 (DNa01 near 12-29, far 0 throughout). At 40 Hz: left 48, 49, 48 (mean 48.3); right 41, 40, 36 (mean
39.0): a 19% left/right asymmetry, printed below. Both sides at 75 Hz at once: DNa02 L/R 66/15, 64/15, 61/15, a
residual left bias of ~+48 Hz, the same direction as smell's and vision's. LPLC2 spike-matched (65 Hz left, 70 right)
-> near/far 0/25, 0/26, 0/30 and 0/38, 0/37, 0/28: the opposite sign in 6/6, so the flip is not a dose difference (at a
flat 75 Hz, 0/30-34 and 0/33-39). Clause (a) passes on the right by one spike: on 15 HELD-OUT seeds (10-24) the right
ipsilateral DNa02 is 49-66 Hz, median 57, and 14/15 are at or above the 50 Hz the clause asks for.

Off-target panel (each type one side at 75 Hz, ipsi/contra DNa02): LC10d 91/54 ipsi and 0 contra; LC10a 96/31 and 0;
LC9 3/42 and 8; LC18 14/35 and 38; LC11 13/15 and 16; LC17 0/7 and 53; LPLC1 0/7 and 30; LC12 and LPLC2 0 ipsi, 18 and
34 contra; JO-FV and Tm5b 0/0. So the ipsilateral push is NOT specific to LC10d: LC10a reproduces it, and LC9 does it
from the right eye only. LC10a's side bias is 3.1x (96 left vs 31 right) against LC10d's 1.7x (91 vs 54), and that
magnitude - not a contralateral collapse, which neither type has - is why the game drives LC10d. This corrects
experiments/loom_side.py and an earlier line in lab.py and the README, which said LC10a drives the LEFT DNa02 from
either eye: loom_side.py only ever drove LC10a on the left. Driven on the right, LC10a is ipsilateral too (25, 34, 35
Hz right, 0 left).

Clause (d) is not just unmet, it is wrong - and the reason is the item's real finding: the AOTU025 line is alive, it
just does not belong to LC10d. Under LC10d, AOTU025 fires 0-3 Hz and silencing it changes nothing (88/93/91 left and
58/48/58 right, a drop of 1% and -1%, against 4% and 7% for the off-route dose-matched control AOTU063a; the top six
relays by synapse product together only drop it 49% / 57%). Under LC10a, the sibling object type, AOTU025 fires
125.3 Hz (left) and 88.3 (right), and silencing it drops DNa02 from 96.0 to 48.3 Hz (50%) and from 31.3 to 3.3 (89%) -
clause (d)'s predicted effect, on the other type. The difference is a synapse RATIO, not a broken model: relay against
inhibitor, LC10d -> AOTU025 : LC10d -> AOTU041 is 749:4689 (0.16) and 878:5966 (0.15), while LC10a -> AOTU025 :
LC10a -> AOTU041 is 1368:2200 (0.62) and 1373:2834 (0.48). LC10d recruits the inhibitor three to four times harder
relative to the relay, so AOTU041 (4 cells, firing 203/215 Hz, -190/-297 onto AOTU025) vetoes LC10d's AOTU025 line and
not LC10a's. Silence AOTU041 and AOTU025 wakes to 93/82 Hz under LC10d while DNa02 rises to 112/79; the same at 40 Hz
(AOTU041 162/174 Hz, AOTU025 0 -> 59/53, DNa02 48 -> 95 and 39 -> 55), so the veto is not a saturation artifact at one
dose. The registered prediction attached AOTU025 to LC10d purely on a 2-hop synapse product; that is what was wrong.

Ranking DNa02's inputs by MEASURED drive (its own firing rate x its synapses onto DNa02, as a percent of the total
positive drive) finds the route the synapse product missed. Left: PS013 +18%, AOTU015a +14%, DNae005 +13%, LAL018
+12%, "PS230,PLP242" +10%, AOTU015b +6%, AOTU027 +3%, LAL027 +3%, against PS059 -14%, LAL046 -6%, CB0172 -4%. Right:
PS013 +23%, AOTU015a +15%, DNae005 +11%, "PS230,PLP242" +9%, AOTU012 +6%, LAL018 +5%, AOTU026 +5%, LAL081 +5%, against
PS059 -31% and PS049 -29% (most of why the right side is weaker). Silencing them cumulatively in that order, from 91 Hz
left: 19% -> 41% -> 53% -> 62% -> 69% -> 82% -> 85% -> 92% (11 cells); from 54 Hz right: 37% -> 73% -> 89% -> 90% ->
94% -> 98% -> 98% -> 98% (8 cells reach 98%, the last two groups add nothing). AOTU015a is the only strong 2-hop relay
(887 / 1060 synapses straight from LC10d); PS013, DNae005, "PS230,PLP242" and LAL081 take ZERO direct LC10d synapses
and LAL018 a negligible +3 on the right - they are three hops out, which is exactly why a 2-hop product ranking could
not see them. The route is findable; it is just not two hops and not one cell.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\fixation.py      (about 30 seconds)
"""
import numpy as np
from fastbrain import FastBrain, _seed, W_SYN

SEEDS = (7, 8, 9)
HELD_OUT = range(10, 25)                                     # clause (a)'s margin on the right, on seeds not used above
OFF_TARGET = ['LC10d', 'LC10a', 'LC12', 'LC17', 'LC18', 'LC9', 'LC11', 'LPLC1', 'LPLC2', 'JO-FV', 'Tm5b']
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's default brain
b.live_start(OFF_TARGET)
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
# the LEFT side's top six 2-hop relays by synapse product, silenced on both sides (the right's own sixth is AOTU026,
# not AOTU027; the first five agree). Superseded below by the measured-drive ranking, which finds the real carriers.
ROUTE = ['AOTU025', 'AOTU015a', 'AOTU015b', 'AOTUv3B_P02', 'LAL027', 'AOTU027']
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
asym = abs(b_near['left'].mean() - b_near['right'].mean()) / max(b_near['left'].mean(), b_near['right'].mean())
print(f'(b) at 40 Hz: ipsi mean {b_near["left"].mean():.1f} Hz left, {b_near["right"].mean():.1f} right, '
      f'asymmetry {100 * asym:.0f}% (the clause asks for under 25%)')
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

# ---- off-target specificity (the item-21 lesson): which other visual types push DNa02 the same way?
# This is also where LC10a is measured on BOTH sides: experiments/loom_side.py only ever drove it on the left.
print('\noff-target specificity, each type one side at 75 Hz (ipsi/contra DNa02 per seed)')
off = {}
for t in OFF_TARGET:
    row = [show(f'  {t} {k} 75', {f'{t}@{k}': 75}) for k in ('left', 'right')]
    off[t] = row
    print(f'  ^ {t}: ipsi mean {np.mean([row[0][0], row[1][0]]):.0f} Hz '
          f'(L {row[0][0].mean():.0f}, R {row[1][0].mean():.0f}), contra mean {np.mean([row[0][1], row[1][1]]):.0f} Hz')
ipsi_push = [t for t, row in off.items() if all((n > f).all() for n, f in row) and np.mean([row[0][0], row[1][0]]) >= 20]
bias = lambda t: off[t][0][0].mean() / max(off[t][1][0].mean(), 1e-9)
print(f'ipsilateral push (ipsi > contra in 6/6 and ipsi >= 20 Hz): {", ".join(ipsi_push) or "none"}')
print(f'LC10a L/R {off["LC10a"][0][0].mean():.0f}/{off["LC10a"][1][0].mean():.0f} Hz ({bias("LC10a"):.1f}x), '
      f'LC10d {off["LC10d"][0][0].mean():.0f}/{off["LC10d"][1][0].mean():.0f} ({bias("LC10d"):.1f}x): the game drives '
      'LC10d for the smaller side bias, NOT because LC10a collapses contralaterally - neither type does')

# ---- clause (a)'s margin on the right: held-out seeds
held = np.array([[_seed(s), b.rest(), mx(b.live_step({'LC10d@right': 75}, 1000), 'DNa02', 'right')][-1]
                 for s in HELD_OUT])
print(f'\nclause (a) margin, LC10d right 75 on {len(held)} held-out seeds {HELD_OUT.start}-{HELD_OUT.stop - 1}: '
      f'{held.min():.0f}-{held.max():.0f} Hz, {(held >= 50).sum()}/{len(held)} at or above 50 Hz '
      f'(median {np.median(held):.0f})')

# ---- what actually carries it: rank DNa02's inputs by MEASURED drive, not by the synapse product
pre_of = np.repeat(np.arange(b.n), np.diff(b.ptr))
syn_between = lambda a, c: sum(w for i in a for p, w in zip(*syn(i)) if p in set(c))


def rank(k, hz=75, top=8):
    """Every group feeding that side's DNa02, ranked by measured drive = its own firing rate x the synapses it puts
    onto DNa02 (sign kept), as a percent of the total POSITIVE drive. Returns [(name, percent, indices)]."""
    rates = np.mean([[_seed(s), b.rest(), b.live_step({f'LC10d@{k}': hz}, 1000)][-1] for s in SEEDS], 0)
    edge = np.flatnonzero(np.isin(b.post, sel('DNa02', k)))
    drive = {}
    for e in edge:
        p = pre_of[e]
        key = f'{b.label[p]} {b.side[p]}'
        v, ix = drive.get(key, (0.0, []))
        drive[key] = (v + rates[p] * b.w0[e] / W_SYN, ix + [p])
    tot = sum(v for v, _ in drive.values() if v > 0)
    out = sorted(((n, 100 * v / tot, np.unique(ix)) for n, (v, ix) in drive.items()), key=lambda x: -x[1])
    print(f'\nDNa02 {k}, inputs by measured drive under LC10d {k} {hz} Hz (% of the total positive drive):')
    print('  push: ' + ', '.join(f'{n} +{p:.0f}% ({syn_between(sel("LC10d", k), ix):+.0f} syn straight from LC10d)'
                                 for n, p, ix in out[:top] if p > 2))
    print('  pull: ' + ', '.join(f'{n} {p:.0f}%' for n, p, _ in out[::-1][:top] if p < -2))
    return [(n, p, ix) for n, p, ix in out[:top] if p > 2]


def progressive(k, order, hz=75):
    """Silence the ranked groups one after another (that side only) and watch the LC10d-driven DNa02 fall."""
    run = lambda: np.mean([[_seed(s), b.rest(), mx(b.live_step({f'LC10d@{k}': hz}, 1000), 'DNa02', k)][-1]
                           for s in SEEDS])
    base, got, line = run(), np.array([], np.int64), []
    for n, _, ix in order:
        got = np.concatenate([got, ix])
        b.silence_idx(got, True)
        line.append(f'+{n} ({len(got)} cells) {100 * (1 - run() / base):.0f}%')
        b.silence_idx(got, False)
    print(f'  silenced in that order, DNa02 {k} drop from {base:.0f} Hz: ' + ' -> '.join(line), flush=True)


for k in ('left', 'right'):
    progressive(k, rank(k))

# ---- why AOTU025, the top 2-hop relay by synapse product, is dead under LC10d - and alive under LC10a.
# Every figure here is the mean of the 3 SEEDS, not one seed: a single seed puts the AOTU041-off DNa02 near 123/51
# rather than the 3-seed 112/79. Keep the mean.
for k in ('left', 'right'):
    lc, a41, a25 = sel('LC10d', k), sel('AOTU041', k), sel('AOTU025', k)
    print(f'\nrelay vs inhibitor, {k}: LC10d -> AOTU025 {syn_between(lc, a25):+.0f} vs LC10d -> AOTU041 '
          f'{syn_between(lc, a41):+.0f} (ratio {abs(syn_between(lc, a25) / syn_between(lc, a41)):.2f}); '
          f'LC10a -> AOTU025 {syn_between(sel("LC10a", k), a25):+.0f} vs LC10a -> AOTU041 '
          f'{syn_between(sel("LC10a", k), a41):+.0f} '
          f'(ratio {abs(syn_between(sel("LC10a", k), a25) / syn_between(sel("LC10a", k), a41)):.2f})')
    for src in ('LC10d', 'LC10a'):                           # clause (d)'s test, on both object types
        hz_on, hz_off = [], []
        for off_25 in (False, True):
            b.silence_idx(a25, off_25)
            out = [[_seed(s), b.rest(), b.live_step({f'{src}@{k}': 75}, 1000)][-1] for s in SEEDS]
            b.silence_idx(a25, False)
            (hz_off if off_25 else hz_on).append(out)
        on = np.mean([mx(r, 'DNa02', k) for r in hz_on[0]])
        off25 = np.mean([mx(r, 'DNa02', k) for r in hz_off[0]])
        print(f'  {src} {k} 75 Hz: AOTU025 {np.mean([r[a25].max(initial=0) for r in hz_on[0]]):5.1f} Hz, DNa02 {k} '
              f'{on:5.1f} Hz -> {off25:5.1f} with AOTU025 SILENCED ({100 * (1 - off25 / max(on, 1e-9)):.0f}% drop; '
              f'clause (d) asked for 70%)', flush=True)
    print(f'\nAOTU041 {k}: LC10d -> AOTU041 {syn_between(lc, a41):+.0f} synapses, AOTU041 -> AOTU025 '
          f'{syn_between(a41, a25):+.0f}')
    for hz in (40, 75):                                      # two doses: not a saturation artifact at one rate
        for off_41 in (False, True):
            b.silence_idx(a41, off_41)
            out = [[_seed(s), b.rest(), b.live_step({f'LC10d@{k}': hz}, 1000)][-1] for s in SEEDS]
            b.silence_idx(a41, False)
            print(f'  LC10d {hz} Hz, AOTU041 {"OFF" if off_41 else "on ":3s}: AOTU041 '
                  f'{np.mean([r[a41].max(initial=0) for r in out]):5.0f} Hz, AOTU025 '
                  f'{np.mean([r[a25].max(initial=0) for r in out]):5.0f} Hz, DNa02 {k} '
                  f'{np.mean([mx(r, "DNa02", k) for r in out]):5.0f} Hz', flush=True)
