"""Which cell keeps her sense of smell sparse, and does the sparseness keep two smells apart?

The README credits the model's 3-6% Kenyon-cell (KC) sparseness to the antennal-lobe smell fix. The fix is only
half of it: the KCs excite one GABAergic neuron per side, APL, and APL inhibits them straight back (v783: KC -> APL
+116,878 synapses, APL -> KC -98,654, the largest reciprocal loop in the model after the optic lobe). Lin, Bygrave,
de Calignon, Lee & Miesenbock 2014 (Nat Neurosci 17:559, doi:10.1038/nn.3660, PMID 24561998) block that loop and
report that it "decreases the sparseness of Kenyon cell odor responses, increases inter-odor correlations, and
prevents flies from learning to discriminate similar, but not dissimilar, odors". Here: APL alive vs APL silenced,
the game's own stimulus rate (lab.STIM_HZ), 1 s from rest, fresh seeds 7-9, the game's brain (il3LN6 + DN1a's bias
as sim.py sets it). KC share = the share of all 5,177 KCs that fired at all, as experiments/dan_odour.py reads it.

Prediction (journal 2026-12-19 item 21, registered before the run): (a) silencing APL raises the fruity KC share by
>= 2.5x and takes it above 20% in 3/3, and APL itself fires >= 100 Hz on fruity with the loop intact in 3/3; (b) the
fruity/musty KC Jaccard at least triples; (c) after the same 20 punish chunks, |vinegar| rises >= 2x with APL
silenced while |musty| stays <= 0.15. Falsified if (a) is under 1.5x in any seed, or if (c) moves vinegar and musty
by the same factor (that would make it a global gain change, not a similarity effect).

NOT claimed: concentration invariance. The dose table below shows the KC share still rising ~3-4x over 50-400 Hz
with the loop intact; APL holds the whole range inside the published 5-10%, it does not flatten it.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\apl_sparse.py      (about 4 min)
"""
import numpy as np
from fastbrain import FastBrain, _seed, tonic_mv, W_SYN
from lab import DN1A_TONIC_HZ, STIM_HZ, CHUNK_MS, ODOR_ORNS, FRUITY, MUSTY, VINEGAR, CVA

SEEDS = (7, 8, 9)
DOSE = (20, 50, 100, 150, 250, 400)          # ORN Hz; the game drives a smell at STIM_HZ = 150
PUNISH_CHUNKS = 20                            # as the game's "punish" button does it, lab.CHUNK_MS each
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')
b.set_bias(b.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))
b.enable_learning(ODOR_ORNS, rate=0.15)       # the game's learning rate (sim.self_check)
b.live_start(FRUITY + MUSTY + VINEGAR + CVA)
KC_IX = np.concatenate([ix for t, ix in b.groups.items() if t.startswith('KC')])
APL_IX = b.groups['APL']
ODORS = {'fruity': FRUITY, 'musty': MUSTY, 'vinegar': VINEGAR}


def one(types, seed, hz=STIM_HZ, ms=1000):
    """One seeded second from rest. Returns (KC share %, APL Hz, which KCs fired)."""
    _seed(seed)
    b.rest()
    r = b.live_step({t: hz for t in types}, ms)
    return 100 * float((r[KC_IX] > 0).mean()), float(r[APL_IX].max()), r[KC_IX] > 0


def sweep(name, types, alive):
    out = [one(types, s) for s in SEEDS]
    print(f'{name:9s} APL {"alive   " if alive else "silenced"}  KC '
          + '/'.join(f'{o[0]:.2f}%' for o in out) + '  APL ' + '/'.join(f'{o[1]:.0f}' for o in out) + ' Hz', flush=True)
    return out


def jaccard(a, c):
    both = (a & c).sum()
    return float(both / max(1, (a | c).sum()))


def punish(odor, seed):
    """Punish one odour for PUNISH_CHUNKS chunks, as the game does, then read what every odour has come to mean."""
    b.forget()
    _seed(seed)
    b.rest()
    for _ in range(PUNISH_CHUNKS):
        b.live_step({t: STIM_HZ for t in ODORS[odor]}, CHUNK_MS, 0.0, 1.0)
    return b.odor_values()


res, dose, values = {}, {}, {}
for alive in (True, False):
    b.silence(['APL'], not alive)
    b.forget()                                                     # no memory from the other block: w == w0, so the
                                                                   # measurement runs below leave the wiring alone
    for name, types in ODORS.items():
        res[name, alive] = sweep(name, types, alive)
    print(f'   fruity/musty KC Jaccard, APL {"alive" if alive else "silenced"}: '
          + '/'.join(f'{jaccard(f[2], m[2]):.3f}' for f, m in zip(res['fruity', alive], res['musty', alive])), flush=True)
    dose[alive] = [[one(FRUITY, s, hz)[0] for s in SEEDS[:2]] for hz in DOSE]
    print('   fruity dose (ORN Hz -> KC%, seeds 7-8): '
          + ', '.join(f'{hz} ' + '/'.join(f'{x:.2f}' for x in row) for hz, row in zip(DOSE, dose[alive]))
          + ', so 50 -> 400 Hz x' + '/'.join(f'{hi / lo:.1f}' for lo, hi in zip(dose[alive][1], dose[alive][-1]))
          + ' (NOT concentration invariance)', flush=True)
    values[alive] = [punish('fruity', s) for s in SEEDS]
    print(f'   after {PUNISH_CHUNKS} punish chunks on fruity: '
          + ', '.join(k + ' ' + '/'.join(f'{v[k]:+.2f}' for v in values[alive]) for k in ('fruity', 'vinegar', 'musty'))
          + '  (seeds 7-9)', flush=True)
    b.silence(['APL'], not alive)                                  # release this block's hold

PRE = np.repeat(np.arange(b.n), np.diff(b.ptr))
syn = lambda a, c: int(round(b.w0[(b.post >= 0) & np.isin(PRE, a) & np.isin(b.post, c)].sum() / W_SYN))
print(f'\nwiring: KC -> APL {syn(KC_IX, APL_IX):+,d} synapses, APL -> KC {syn(APL_IX, KC_IX):+,d}, '
      f'{len(APL_IX)} APL cells, {len(KC_IX)} Kenyon cells')

mult = np.array([n[0] / max(a[0], 1e-9) for a, n in zip(res['fruity', True], res['fruity', False])])
jac = [np.mean([jaccard(f[2], m[2]) for f, m in zip(res['fruity', k], res['musty', k])]) for k in (True, False)]
rise = lambda k: np.array([abs(n[k]) / max(abs(a[k]), 1e-9) for a, n in zip(values[True], values[False])])
vin, mus = rise('vinegar'), rise('musty')
a = (mult >= 2.5).all() and all(n[0] > 20 for n in res['fruity', False]) and all(x[1] >= 100 for x in res['fruity', True])
c = (vin >= 2.0).all() and all(abs(v['musty']) <= 0.15 for v in values[False])
bad = (mult < 1.5).any() or bool(np.all(np.abs(vin - mus) < 0.5))
print(f'\n(a) fruity KC share x{np.round(mult, 2)} with APL silenced (to '
      + '/'.join(f'{n[0]:.1f}%' for n in res['fruity', False]) + '), APL on fruity '
      + '/'.join(f'{x[1]:.0f}' for x in res['fruity', True]) + ' Hz -> ' + ('PASS' if a else 'FAIL'))
print(f'(b) fruity/musty KC Jaccard {jac[0]:.3f} -> {jac[1]:.3f} (x{jac[1] / max(jac[0], 1e-9):.1f}) -> '
      + ('PASS' if jac[1] >= 3 * jac[0] else 'FAIL'))
print(f'(c) after {PUNISH_CHUNKS} punish chunks on fruity, APL silenced: |vinegar| x{np.round(vin, 2)}, '
      f'|musty| ' + '/'.join(f'{abs(v["musty"]):.3f}' for v in values[False]) + ' -> ' + ('PASS' if c else 'FAIL'))
print(('FALSIFIED: ' if bad else 'not falsified (the KC share more than doubled, and vinegar and musty did not move '
       'by the same factor); ') + ('PASS' if a and jac[1] >= 3 * jac[0] and c and not bad else 'FAIL'))
