"""Compass, revisited: does the central-complex wiring hold a heading bump once EPGs are kicked, and why is PEN_a silent?

FlyWire's annotations name EPG, PEN_a, PEN_b and Delta7 but carry no wedge or glomerulus. Wedges here come from the
wiring: each EPG's synapse counts onto Delta7/PEN_a/PEN_b, centred and cosine-compared, give a ring in the first two
non-trivial eigenvectors of the normalised graph Laplacian (the angle printed per wedge). The angle-sorted EPGs, the
ring opened at its widest gap, split into 8 equal contiguous arcs: a stand-in for the 8 EB wedge pairs, NOT annotated
columns. PEN_b cells (used only to check topography) take the wedge nearest the synapse-weighted circular mean of their EPG inputs.

Per seed: rest, 300 ms of nothing, 200 ms of 150 Hz Poisson onto one wedge's EPGs (wedge 3 x seed mod 8), then 1 s of
nothing, in 20 ms bins. The bump is "held" in a bin while the kicked wedge is the most active EPG wedge at >= 10 Hz;
persistence = ms after the kick ends until the first bin where it is not. Width = wedges at >= half the peak EPG rate
(last 100 ms of the kick / first 100 ms after it). Conditions: baseline; ExR6+GLNO silenced; a tonic bias of 5 mV
(threshold 7 mV: chosen beforehand, 2 mV below threshold, so no cell fires on bias alone) on all EPG, PEN_a, PEN_b,
Delta7; bias + silencing. The game's wiring (fix_smell, il3LN6) without the DN1a
bias sim.py adds, seeds 1-3.
Prediction (journal, 2026-12-14 item 5): an attractor holds the bump in place > 500 ms after the kick; falsified if it
is gone within 100 ms.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\compass.py      (a minute or two)
"""
import numpy as np
from brain import annotation
from fastbrain import FastBrain, _seed, W_SYN, V_TH, DT, REFRACTORY

SEEDS, BIN, KICK_HZ, BIAS_MV, NW = (1, 2, 3), 20, 150, 5.0, 8
PENA, PENB = 'PEN_a(PEN1)', 'PEN_b(PEN2)'
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's default brain
G = b.groups
src = np.repeat(np.arange(b.n), np.diff(b.ptr))
syn = b.w0 / W_SYN                                           # signed synapse counts (model sign)

def counts(pre, post):
    """Synapses from cells `pre` onto cells `post`, as a pre x post matrix (signed)."""
    m = np.isin(src, pre) & np.isin(b.post, post)
    out = np.zeros((len(pre), len(post)))
    np.add.at(out, (np.searchsorted(pre, src[m]), np.searchsorted(post, b.post[m])), syn[m])
    return out

# ---- wedges from the wiring
epg = G['EPG']
pb = np.sort(np.concatenate([G['Delta7'], G[PENA], G[PENB]]))
X = np.abs(counts(epg, pb))
X -= X.mean(1, keepdims=True)
X /= np.linalg.norm(X, axis=1, keepdims=True)
C = np.clip(X @ X.T, 0, None)
d = C.sum(1)
val, vec = np.linalg.eigh(np.eye(len(epg)) - C / np.sqrt(np.outer(d, d)))
ang = np.arctan2(vec[:, 2], vec[:, 1])
o = np.argsort(ang)
gaps = np.diff(np.r_[ang[o], ang[o[0]] + 2 * np.pi])
o = np.roll(o, -(gaps.argmax() + 1))                         # start just after the widest gap
wedge = np.empty(len(epg), int)
for k, seg in enumerate(np.array_split(o, NW)):
    wedge[seg] = k
cen = np.array([np.angle(np.exp(1j * ang[wedge == k]).mean()) for k in range(NW)])
print(f'Laplacian eigenvalues 1-3: {np.round(val[1:4], 3)}')
print('wedge  EPG cells  angle(deg): ' + '  '.join(f'{k}:{(wedge == k).sum()}@{np.degrees(cen[k]):.0f}' for k in range(NW)))

def wedge_of(t):
    w = np.clip(counts(epg, G[t]), 0, None)                  # EPG -> cell, excitatory synapses
    a = np.angle((np.exp(1j * ang)[:, None] * w).sum(0))
    return np.argmin(np.abs(np.angle(np.exp(1j * (a[:, None] - cen[None])))), 1)
WED = {'EPG': wedge, 'PEN_b': wedge_of(PENB)}

# ---- what reaches PEN_a (FlyWire counts, model sign)
print('\nsynapses onto all 20 PEN_a:  ' + '  '.join(f'{t} {counts(G[t], G[PENA]).sum():+.0f}'
      for t in ('EPG', 'ExR6', 'GLNO', 'LPsP', 'Delta7', PENB)))
print('synapses onto all EPG:  ' + '  '.join(f'{t} {counts(G[t], epg).sum():+.0f}' for t in (PENA, PENB, 'ExR6', 'GLNO')))
print('EPG synapses onto:  ' + '  '.join(f'{t} ({len(G[t])} cells) {counts(epg, G[t]).sum():+.0f}' for t in ('ExR6', 'GLNO')))
for t in ('ExR6', 'GLNO'):
    print(f'{t} known_nt (FlyWire): {sorted(set(annotation(b.ids[G[t]], "known_nt")))}')

# ---- the runs
b._drive(['EPG'])                                            # Poisson input slots on the EPGs
b.rfc[G['EPG']] = REFRACTORY                                 # _drive zeroes a driven cell's refractory period: put it back
INTO = np.isin(b.post, G[PENA])
WATCH = ['ExR6', 'GLNO', 'LPsP', PENA, PENB, 'Delta7', 'EPG']
TONIC = np.concatenate([G[t] for t in ('EPG', PENA, PENB, 'Delta7')])

def trial(seed, k):
    _seed(seed)
    b.rest()
    b.run(round(300 / DT))
    rates = (wedge == k) * float(KICK_HZ)
    bins = [b.run(round(BIN / DT), rates) for _ in range(200 // BIN)] + [b.run(round(BIN / DT)) for _ in range(1000 // BIN)]
    hz = np.array(bins) / (BIN / 1000)                       # bins x neurons
    per = lambda ix, wd: np.stack([hz[:, ix[wd == w]].mean(1) if (wd == w).any() else np.zeros(len(hz))
                                   for w in range(NW)], 1)  # bins x wedges
    return hz, {'EPG': per(epg, wedge), 'PEN_b': per(G[PENB], WED['PEN_b'])}

def measure(seed):
    k = (3 * seed) % NW
    hz, w = trial(seed, k)
    e, nk = w['EPG'], 200 // BIN
    held = (e.argmax(1) == k) & (e.max(1) >= 10)
    after = held[nk:]
    pers = int(BIN * (np.argmin(after) if not after.all() else len(after)))
    on = e[nk:].mean(1) >= 10                                # the ring as a whole still firing, bump or not
    ring = int(BIN * (np.argmin(on) if not on.all() else len(on)))
    width = lambda rows: int((rows.mean(0) >= 0.5 * rows.mean(0).max()).sum()) if rows.mean(0).max() >= 10 else 0
    kick = slice(0, nk)
    m = lambda t, sl: hz[sl][:, G[t]].mean()
    r = hz[kick].mean(0)                                     # per-cell mean rate in the kick
    x = syn[INTO] * r[src[INTO]]                             # every synapse onto PEN_a x its presynaptic rate
    ex, inh = x[x > 0].sum() / len(G[PENA]), -x[x < 0].sum() / len(G[PENA])
    return dict(k=k, pers=pers, ring=ring, ex=ex, inh=inh, wk=width(e[nk - 5:nk]), wp=width(e[nk:nk + 5]), pena_kick=m(PENA, kick),
                pena_max=hz[kick][:, G[PENA]].mean(0).max(), pena_post=m(PENA, slice(nk, None)),
                **{t: m(t, kick) for t in WATCH}, ek=e[:nk, k].mean(), e100=e[nk:nk + 5, k].mean(),
                pb=w['PEN_b'][:nk].mean(0))

def condition(name, silence, bias):
    if silence:
        b.silence(['ExR6', 'GLNO'])
    b.set_bias(TONIC, BIAS_MV if bias else 0.0)
    rows = [measure(s) for s in SEEDS]
    b.set_bias(TONIC, 0.0)
    if silence:
        b.silence(['ExR6', 'GLNO'], on=False)
    print(f'\n{name}')
    for s, r in zip(SEEDS, rows):
        print(f'  seed {s} wedge {r["k"]}: kicked-wedge EPG {r["ek"]:5.1f} Hz in kick, {r["e100"]:5.1f} Hz 0-100 ms after;'
              f' bump held {r["pers"]:4d} ms after the kick, ring (mean EPG >= 10 Hz) {r["ring"]:4d} ms; width {r["wk"]} wedges in kick / {r["wp"]} after;'
              f' PEN_a mean {r["pena_kick"]:.1f} Hz (best cell {r["pena_max"]:.1f}) in kick, {r["pena_post"]:.1f} after')
        print(f'    onto each PEN_a in the kick (synapses x presynaptic Hz): excitation {r["ex"]:.0f}/s,'
              f' inhibition {r["inh"]:.0f}/s, inh/exc {r["inh"] / max(r["ex"], 1):.2f}')
        print('    in kick, mean Hz: ' + '  '.join(f'{t} {r[t]:.1f}' for t in WATCH)
              + f'   PEN_b per wedge (kicked {r["k"]}) ' + ' '.join(f'{x:.0f}' for x in r['pb']))
    p = [r['pers'] for r in rows]
    print(f'  => persistence {p} ms: ' + ('ATTRACTOR (> 500 ms, all seeds)' if min(p) > 500 else
          'FALSIFIED (gone within 100 ms, all seeds)' if max(p) <= 100 else 'in between'))
    return rows

assert BIAS_MV < V_TH
for args in [('(a) baseline', False, False), ('(b) ExR6 + GLNO silenced', True, False),
             (f'(c) tonic bias {BIAS_MV:.0f} mV on EPG/PEN/Delta7', False, True), ('(d) bias + silencing', True, True)]:
    condition(*args)
