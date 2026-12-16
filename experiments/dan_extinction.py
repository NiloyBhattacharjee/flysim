"""Can forgetting be driven by the dopamine the simulation is already computing, instead of a flat constant?

Felsenberg et al. 2018 (Cell 175(3):709, PMC6198041) show that extinguishing an aversive memory needs SPECIFIC
dopaminergic neurons, driven by meeting the predictive odour with no punishment following. The model's extinction was
a flat constant: every KC->MBON synapse of every compartment relaxed at the same 0.01 per chunk, although the
dopamine rates were being computed in the same chunk (experiments/dan_odour.py: fruity drives PPL106/PPL101, musty
drives PPL107 alone, a taste drives nothing). This asks whether weighting that relaxation by the dopamine actually
arriving at each MBON carries any information, and then whether the rule built on it behaves.

Measured here from the connectome (printed below, nothing hand-typed): how each MBON's dopaminergic input splits over
the DAN types, and how much of it is PPL107 - the strongest odour-driven DAN, and the one that is NOT Kenyon-cell-fed.

Prediction (journal 2026-12-16 item 20 step 2), registered before the rule was written:
(a) fruity's memory sits in MBONs that get >= 5 Hz of mean dopamine (weighted by synapse count) while musty's get
    < 1 Hz, so after the same 20-chunk pairing with punishment, presenting the smell alone for 40 chunks returns
    fruity's learned value toward 0 at least 3x faster per chunk than musty's, in 3/3 of seeds 4-6.
(b) with every PAM and PPL1 cell silenced, fruity's per-chunk extinction falls by >= 50%: the forgetting is carried by
    the dopamine rates, not by a constant.
(c) CONTROL, not a prediction: sugar and bitter at 150 Hz deliver 0.00 Hz of dopamine to all 96 MBONs, so the gain is
    0 x anything and no memory can be unlearned by the dopamine route while a taste is all that is present. It is an
    identity (extinction needs KC spikes anyway, and a taste makes none), kept to catch a wiring change, not to test.
Falsified if fruity and musty extinguish within 1.5x of each other, or if silencing all DANs cuts fruity's extinction
by less than 50%. Either outcome means the weighting carries nothing and the flat constant should come back.
NOTE (added 2026-12-16 after review): the 1.5x clause turned out to be too weak to discriminate - the flat constant it
replaced ALSO separates the two odours by about 2.6x, because fruity's KC pattern is larger. The flat baseline is now
measured here rather than quoted from the `extinction` parameter, and the honest delta is 2.6x -> 9-11x, not 1x -> 9x.

(d) Registered 2026-12-16 BEFORE running it - cue specificity, which is Felsenberg's actual point. Load MUSTY's memory
    (20 chunks of musty + punishment), then present FRUITY alone for 40 chunks and read musty's value. The rule's
    dopamine term is odour-GLOBAL (the gain is the dopamine arriving at each MBON this chunk, whatever drove it), and
    fruity's KCs overlap musty's, so the prediction is that musty's memory DOES extinguish under fruity, at a rate
    nearer fruity's own than musty's - i.e. the model has NO cue specificity and the Felsenberg analogy is narrower
    than extinction-by-the-predictive-cue. Falsified (= the model does have cue specificity) if presenting the wrong
    odour extinguishes a memory at under 1.5x the rate its own odour does, in 3/3 of seeds 4-6. Either way it is
    documented, not deleted: the odour-driven weighting still does something the flat constant did not.

Not claimed: the Hz -> plasticity mapping is a rule (fastbrain.learn, DA_REF), Felsenberg's extinction runs through
REWARD DANs while this model's odour-driven pattern leans on punishment DANs, "dopamine" here is only the spike rate
of a cell labelled dopaminergic, and FlyWire's PPL1xx numbering is not matched to hemibrain compartment names.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\dan_extinction.py      (about 4 min)
"""
import numpy as np
from fastbrain import FastBrain, _seed, tonic_mv
from lab import DN1A_TONIC_HZ, STIM_HZ, FRUITY, MUSTY, VINEGAR, BITTER, ODOR_ORNS

SEEDS = (4, 5, 6)
PAIR, EXT = 20, 40                                    # chunks of smell+punishment, then chunks of smell alone
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')
b.set_bias(b.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))
b.enable_learning(ODOR_ORNS, rate=0.15)
PRE = np.repeat(np.arange(b.n), np.diff(b.ptr))
DANS = sorted(t for t in b.groups if t.startswith(('PAM', 'PPL1')))
mb = b.is_mbon[b.post]
w = np.abs(b.w0)
per = {t: np.bincount(b.post[mb & np.isin(PRE, b.groups[t])], minlength=b.n,
                      weights=w[mb & np.isin(PRE, b.groups[t])]) for t in DANS}
per = {t: v for t, v in per.items() if v.any()}
tot = sum(per.values())
have = np.flatnonzero(b.is_mbon & (tot > 0))
print(f'MBON cells {int(b.is_mbon.sum())}, with any PAM/PPL1 input {len(have)}')
share = lambda t: 100 * per[t][have].sum() / tot[have].sum()
print('dopamine onto MBONs by DAN type (top 8): ' + ', '.join(
    f'{t} {share(t):.1f}% ({int((per[t][have] > 0).sum())} MBONs)'
    for t in sorted(per, key=lambda t: -per[t][have].sum())[:8]))
print('the Kenyon-cell-independent rows: ' + ', '.join(
    f'{t} {share(t):.2f}% ({int((per[t][have] > 0).sum())} MBONs)' for t in ('PPL107', 'PPL102', 'PAM08')))
for name, kcs in b.odor_kc.items():
    posts = np.unique(b.ls_post[kcs[b.ls_pre]])
    s = sum(per[t][posts].sum() for t in per)
    top = sorted(per, key=lambda t: -per[t][posts].sum())[:5]
    print(f'  {name:8s} {len(posts):3d} MBONs hold its memory; their dopamine: '
          + ', '.join(f'{t} {100 * per[t][posts].sum() / s:.1f}%' for t in top))

b.live_start(FRUITY + MUSTY + VINEGAR + ['LB3c'] + BITTER)
odor = lambda ts: {t: STIM_HZ for t in ts}


def da_hz(stim, posts):
    """Mean Hz of dopamine arriving per synapse at `posts`, 1 s of `stim` from rest, mean of SEEDS."""
    out = []
    for s in SEEDS:
        _seed(s); b.rest()
        r = b.live_step(odor(stim), 1000)
        sel = mb & np.isin(PRE, np.concatenate([b.groups[t] for t in per]))
        da = np.bincount(b.post[sel], weights=(w * r[PRE])[sel], minlength=b.n)
        out.append((da[posts] / np.maximum(tot[posts], 1e-9)).mean())
    return float(np.mean(out))


posts_of = {n: np.unique(b.ls_post[k[b.ls_pre]]) for n, k in b.odor_kc.items()}
arriving = {n: da_hz(ODOR_ORNS[n], posts_of[n]) for n in ('fruity', 'musty')}
arriving['sugar'] = da_hz(['LB3c'], have)
arriving['bitter'] = da_hz(BITTER, have)
print('\ndopamine arriving at the MBONs that hold each memory (mean Hz per synapse, seeds 4-6): '
      + ', '.join(f'{n} {v:.2f}' for n, v in arriving.items()))


def extinguish(name, silence_dans=False):
    """Pair the smell with punishment, then show it alone: per-chunk fraction of the memory given back, per seed."""
    out = []
    for s in SEEDS:
        _seed(s); b.forget(); b.rest()
        for _ in range(PAIR):
            b.live_step(odor(ODOR_ORNS[name]), 50, punish=1.0)
        v0 = abs(b.odor_values()[name])
        if silence_dans:
            b.silence(list(per))
        for _ in range(EXT):
            b.live_step(odor(ODOR_ORNS[name]), 50)
        if silence_dans:
            b.silence(list(per), False)
        v1 = abs(b.odor_values()[name])
        out.append((v0, v1, 0.0 if v0 <= 0 else 1 - (max(v1, 1e-6) / v0) ** (1 / EXT)))
    print(f'  {name + (" (DANs silenced)" if silence_dans else ""):24s} '
          + ', '.join(f'{v0:.3f} -> {v1:.3f} ({100 * p:.2f}%/chunk)' for v0, v1, p in out), flush=True)
    return np.array([p for _, _, p in out])


print(f'\n{PAIR} chunks of smell + punishment, then {EXT} chunks of the smell alone:')
f_rate = extinguish('fruity')
m_rate = extinguish('musty')
f_mute = extinguish('fruity', silence_dans=True)
ratio = f_rate / np.maximum(m_rate, 1e-9)
kept = f_mute / np.maximum(f_rate, 1e-9)
a = arriving['fruity'] >= 5 and arriving['musty'] < 1 and (ratio >= 3).all()
c = arriving['sugar'] == 0 and arriving['bitter'] == 0
bad = (ratio < 1.5).any() or (kept > 0.5).any()
print(f'\n(a) fruity {arriving["fruity"]:.2f} Hz vs musty {arriving["musty"]:.2f} Hz at their MBONs; extinction '
      f'{np.round(ratio, 2)}x faster -> ' + ('PASS' if a else 'FAIL'))
print(f'(b) DANs silenced: fruity keeps {np.round(100 * kept, 1)}% of its extinction rate -> '
      + ('PASS' if (kept <= 0.5).all() else 'FAIL'))
print(f'(c) sugar {arriving["sugar"]:.2f} Hz and bitter {arriving["bitter"]:.2f} Hz over all {len(have)} MBONs -> '
      + ('PASS' if c else 'FAIL'))
print(('FALSIFIED: the dopamine weighting carries nothing; restore the flat constant' if bad else
       'not falsified (fruity extinguishes >= 1.5x faster than musty, and silencing the DANs halves it)') + '; '
      + ('PASS' if a and c and not bad else 'FAIL'))
