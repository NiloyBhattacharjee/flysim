"""Can forgetting be driven by the dopamine the simulation is already computing, instead of a flat constant?

Felsenberg et al. 2018 (Cell 175(3):709, PMC6198041) show that extinguishing an aversive memory needs SPECIFIC
dopaminergic neurons, driven by meeting the predictive odour with no punishment following. The model's extinction was
a flat constant: every KC->MBON synapse of every compartment relaxed at the same 0.01 per chunk, although the
dopamine rates were being computed in the same chunk (experiments/dan_odour.py: fruity drives PPL106/PPL101, musty
drives PPL107 alone, a taste drives nothing). This asks whether weighting that relaxation by the dopamine actually
arriving at each MBON carries any information, and then whether the rule built on it behaves.

Measured here from the connectome and the rates (printed below, nothing hand-typed): how each MBON's dopaminergic
input splits over the DAN types by SYNAPSE count and, because the rule is rate-weighted, by ARRIVING RATE per odour;
how many KC synapses each of those DANs gets; what the flat constant this replaced actually measures; whether the
per-MBON weighting beats one global scalar; and whether any of it is specific to the odour being smelled.

Prediction (journal 2026-12-16 item 20 step 2), registered before the rule was written:
(a) fruity's memory sits in MBONs that get >= 5 Hz of mean dopamine (weighted by synapse count) while musty's get
    < 1 Hz, so after the same 20-chunk pairing with punishment, presenting the smell alone for 40 chunks returns
    fruity's learned value toward 0 at least 3x faster per chunk than musty's, in 3/3 of seeds 4-6.
(b) with every PAM and PPL1 cell silenced, fruity's per-chunk extinction falls by >= 50%: the forgetting is carried by
    the dopamine rates, not by a constant. CAVEAT (added 2026-12-19): like (c) this is an IDENTITY, not evidence -
    `da` is built over exactly the PAM/PPL1 presynaptics that silence() mutes, so the gain is 0 by construction and
    the residual is `recovery` alone. It catches a second dopamine path sneaking in; it cannot come out any other way.
(c) CONTROL, not a prediction: sugar and bitter at 150 Hz deliver 0.00 Hz of dopamine to all 96 MBONs, so the gain is
    0 x anything and no memory can be unlearned by the dopamine route while a taste is all that is present. It is an
    identity (extinction needs KC spikes anyway, and a taste makes none), kept to catch a wiring change, not to test.
Falsified if fruity and musty extinguish within 1.5x of each other, or if silencing all DANs cuts fruity's extinction
by less than 50%. Either outcome means the weighting carries nothing and the flat constant should come back.
NOTE (2026-12-16, corrected 2026-12-19): the flat baseline is measured here, not quoted from the `extinction`
parameter - but the first attempt measured it WRONG. Forcing DA_REF to 1e-9 does not give gain 1: min(1, 0/1e-9) is 0,
so it switched extinction off at every MBON that got no dopamine that chunk and read 2.4-3.1x, which was then written
into the README as "the flat rule already separates the odours". The real flat rule (da_ref=0 -> the gain-1 branch in
fastbrain.learn) reads about 1.00%/chunk for BOTH odours, i.e. ~1.0x: the odour split really is new, and the registered
1.5x falsifier was adequate after all. Both baselines are printed below so this cannot drift again.

(d) Registered 2026-12-16 BEFORE running it - cue specificity, which is Felsenberg's actual point. Load MUSTY's memory
    (20 chunks of musty + punishment), then present FRUITY alone for 40 chunks and read musty's value. The rule's
    dopamine term is odour-GLOBAL (the gain is the dopamine arriving at each MBON this chunk, whatever drove it), and
    fruity's KCs overlap musty's, so the prediction is that musty's memory DOES extinguish under fruity, at a rate
    nearer fruity's own than musty's - i.e. the model has NO cue specificity and the Felsenberg analogy is narrower
    than extinction-by-the-predictive-cue. Falsified (= the model does have cue specificity) if presenting the wrong
    odour extinguishes a memory at under 1.5x the rate its own odour does, in 3/3 of seeds 4-6. Either way it is
    documented, not deleted: the odour-driven weighting still does something the flat constant did not.
    RESULT: (d) is FALSIFIED - the prediction was wrong and the model does have cue specificity. Presenting the wrong
    odour returns the memory at 0.38-0.76x (musty under fruity) and 0.04-0.05x (fruity under musty) of the rate its own
    odour does, i.e. at the `recovery` floor. The dopamine term really is odour-global, but it is multiplied by a KC
    gate: only the synapses of Kenyon cells that just spiked are eligible, and the two odours' KC patterns barely
    overlap (their MBON sets overlap in 60 of 69/61 cells, their KCs do not). So the specificity in this model comes
    from the sparse KC code, not from the dopamine - which is a narrower claim than Felsenberg's, and is what gets
    written down.

NOT a compartment effect, measured, not argued: with fruity presented the dopamine per synapse at MUSTY's 61 MBONs is
HIGHER (7.45 Hz) than at fruity's own 69 (6.56); the two sets overlap in 60 cells; and replacing the per-MBON weighting
with ONE global scalar gives a comparable ratio (5.2x vs 4.3x per-MBON). The per-MBON weighting therefore buys
nothing in the odour split - the rule is odour-driven, not compartment-specific, and is called that everywhere.
The per-MBON weighting leaves the RATIO alone, not the amount: the gains it produces are fruity 0.343 / musty 0.080
against the scalar's 0.900 / 0.172, a 2.6x difference in how much extinction happens. What it buys is nothing in the
odour split, which is the claim being checked.
NOT a lateral-horn cell in disguise is also the wrong quantity to argue by synapse count: by ARRIVING RATE, which is
what the gain uses, fruity's dopamine is PPL106 56% / PPL101 26% / PPL107 11% / PPL102 5%, but musty's - the odour that
carries the whole result - is PPL107 96%. For musty the dopamine IS the lateral-horn cell.

Not claimed: the Hz -> plasticity mapping is a rule (fastbrain.learn, DA_REF), and the ratio is NOT DA_REF-independent
(the sweep below: flat ~1.0x, DA_REF 1 3.7-5.7x, 3 4.9-10.2x, 7 7.7-15.9x, 14 11.1-20.7x), so the shipped 7.0 -
rounded up from the 6.56 Hz this same experiment measures - sets the size of the effect it validates. Felsenberg's
extinction runs through REWARD DANs while this model's odour-driven pattern leans on punishment DANs, "dopamine" here
is only the spike rate of a cell labelled dopaminergic, and FlyWire's PPL1xx numbering is not matched to hemibrain
compartment names.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\dan_extinction.py      (about 15 min)
"""
import numpy as np
import fastbrain
from fastbrain import FastBrain, _seed, tonic_mv, W_SYN, DA_REF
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
kc_syn = lambda t: int(round(w[b.is_kc[PRE] & np.isin(b.post, b.groups[t])].sum() / W_SYN))
print('how much Kenyon cell each of the odour-driven rows gets (only a row with ~0 is KC-independent): ' + ', '.join(
    f'{t} {share(t):.2f}% of the dopamine, {kc_syn(t)} KC synapses' for t in ('PPL107', 'PPL102', 'PAM08')))
for name, kcs in b.odor_kc.items():
    posts = np.unique(b.ls_post[kcs[b.ls_pre]])
    s = sum(per[t][posts].sum() for t in per)
    top = sorted(per, key=lambda t: -per[t][posts].sum())[:5]
    print(f'  {name:8s} {len(posts):3d} MBONs hold its memory; their dopamine: '
          + ', '.join(f'{t} {100 * per[t][posts].sum() / s:.1f}%' for t in top))

b.live_start(FRUITY + MUSTY + VINEGAR + ['LB3c'] + BITTER)
odor = lambda ts: {t: STIM_HZ for t in ts}


def da_by_type(stim):
    """Hz of dopamine arriving per synapse at every MBON, per DAN type: 1 s of `stim` from rest, mean of SEEDS."""
    acc = {t: np.zeros(b.n) for t in per}
    for s in SEEDS:
        _seed(s); b.rest()
        r = b.live_step(odor(stim), 1000)
        for t in per:
            sel = mb & np.isin(PRE, b.groups[t])
            acc[t] += np.bincount(b.post[sel], weights=(w * r[PRE])[sel], minlength=b.n) / len(SEEDS)
    return {t: v / np.maximum(tot, 1e-9) for t, v in acc.items()}


posts_of = {n: np.unique(b.ls_post[k[b.ls_pre]]) for n, k in b.odor_kc.items()}
by_type = {n: da_by_type(s) for n, s in (('fruity', ODOR_ORNS['fruity']), ('musty', ODOR_ORNS['musty']),
                                        ('sugar', ['LB3c']), ('bitter', BITTER))}
vec = {n: sum(d.values()) for n, d in by_type.items()}
arriving = {n: float(vec[n][posts_of[n] if n in posts_of else have].mean()) for n in by_type}
print('\ndopamine arriving at the MBONs that hold each memory (mean Hz per synapse, seeds 4-6): '
      + ', '.join(f'{n} {v:.2f}' for n, v in arriving.items()))

# the rule is RATE-weighted, so the synapse-count split above is the wrong quantity to argue from. This is the split
# that the gain actually sees: who delivers the Hz arriving at the MBONs that hold each memory.
print('rate-weighted split of that dopamine (the quantity the gain uses), per odour:')
for n in ('fruity', 'musty'):
    s = sum(by_type[n][t_][posts_of[n]].sum() for t_ in per)
    top = sorted(per, key=lambda t_: -by_type[n][t_][posts_of[n]].sum())[:5]
    print(f'  {n:8s} ' + ', '.join(f'{t_} {100 * by_type[n][t_][posts_of[n]].sum() / max(s, 1e-9):.0f}%'
                                   for t_ in top))

# is any of this SPECIFIC to the odour being smelled, or is it just "some odour is on"? Three controls:
cross = {(o, m): float(vec[o][posts_of[m]].mean()) for o in ('fruity', 'musty') for m in ('fruity', 'musty')}
overlap = len(np.intersect1d(posts_of['fruity'], posts_of['musty']))
print(f'\ncompartment specificity, checked three ways:\n  with fruity presented, the dopamine per synapse at MUSTY\'s '
      f'{len(posts_of["musty"])} MBONs is {cross[("fruity", "musty")]:.2f} Hz vs {cross[("fruity", "fruity")]:.2f} at '
      f'fruity\'s own {len(posts_of["fruity"])}; with musty presented, {cross[("musty", "fruity")]:.2f} vs '
      f'{cross[("musty", "musty")]:.2f}')
print(f'  the two MBON sets overlap in {overlap} cells')
gain_per = {n: float(np.minimum(1.0, vec[n][posts_of[n]] / DA_REF).mean()) for n in ('fruity', 'musty')}
gain_sc = {n: float(min(1.0, vec[n][have].mean() / DA_REF)) for n in ('fruity', 'musty')}
print(f'  mean extinction gain per-MBON (what the rule does) fruity {gain_per["fruity"]:.3f} musty '
      f'{gain_per["musty"]:.3f} = {gain_per["fruity"] / max(gain_per["musty"], 1e-9):.1f}x; from ONE global scalar '
      f'(no per-MBON weighting at all) fruity {gain_sc["fruity"]:.3f} musty {gain_sc["musty"]:.3f} = '
      f'{gain_sc["fruity"] / max(gain_sc["musty"], 1e-9):.1f}x')


# How much of the extinction phase gets NO dopamine at all - the quantity that made `da_ref=1e-9` a different rule
# from flat (min(1, 0/1e-9) = 0, not 1). Same protocol as the extinction phase below, same code path's inputs.
print('\nshare of eligible KC->MBON synapse-chunks with 0 Hz of dopamine at their MBON (why a near-zero DA_REF is '
      'not the flat rule):')
for name in ('fruity', 'musty'):
    z = n_on = 0
    for s_ in SEEDS:
        _seed(s_); b.rest()
        for _ in range(EXT):
            r = b.live_step(odor(ODOR_ORNS[name]), 50)
            on_ = r[b.ls_pre] > 0                                   # the synapses learn() would call eligible
            da_ = np.bincount(b.da_post, weights=b.da_w * r[b.da_pre], minlength=b.n) / b.da_tot
            z += int((da_[b.ls_post[on_]] == 0).sum()); n_on += int(on_.sum())
    print(f'  {name:8s} {100 * z / max(n_on, 1):.1f}% of {n_on:,} eligible synapse-chunks', flush=True)


def extinguish(name, silence_dans=False, present=None, da_ref=None, label=None):
    """Pair `name` with punishment, then show `present` alone: per-chunk fraction of `name`'s memory given back.

    da_ref overrides fastbrain.DA_REF for the extinction phase only; da_ref=0 takes the flat branch there (gain
    exactly 1 at every MBON, including the ones that got no dopamine in that 50 ms chunk - a third of fruity's
    eligible synapse-chunks and four fifths of musty's, measured and printed below), which IS the rule this replaced, so the baseline is measured here rather than read off the `extinction` parameter. Do NOT use a
    tiny DA_REF for that: min(1, 0/1e-9) is 0, not 1, so a near-zero DA_REF switches extinction OFF wherever no
    dopamine arrived - printed below as the share of eligible synapse-chunks with no dopamine - and so measures a
    third rule that never shipped (it reads fruity 0.81%, musty 0.32%, 2.4-3.1x - the numbers an earlier draft of
    this file and the README wrongly called "flat")."""
    out, ref = [], fastbrain.DA_REF
    for s in SEEDS:
        _seed(s); b.forget(); b.rest()
        for _ in range(PAIR):
            b.live_step(odor(ODOR_ORNS[name]), 50, punish=1.0)
        v0 = abs(b.odor_values()[name])
        if silence_dans:
            b.silence(list(per))
        fastbrain.DA_REF = ref if da_ref is None else da_ref
        try:                                             # finally: an override must never leak into the next block
            for _ in range(EXT):
                b.live_step(odor(ODOR_ORNS[present or name]), 50)
        finally:
            fastbrain.DA_REF = ref
        if silence_dans:
            b.silence(list(per), False)
        v1 = abs(b.odor_values()[name])
        out.append((v0, v1, 0.0 if v0 <= 0 else 1 - (max(v1, 1e-6) / v0) ** (1 / EXT)))
    print(f'  {label or name:34s} ' + ', '.join(f'{v0:.3f} -> {v1:.3f} ({100 * p:.2f}%/chunk)'
                                                for v0, v1, p in out), flush=True)
    return np.array([p for _, _, p in out])


print(f'\n{PAIR} chunks of smell + punishment, then {EXT} chunks of the smell alone.')
print(f'first the FLAT baseline - the same code path with gain 1 everywhere, i.e. exactly the pre-change rule:')
f_flat = extinguish('fruity', da_ref=0.0, label='fruity, flat rule (gain 1)')
m_flat = extinguish('musty', da_ref=0.0, label='musty, flat rule (gain 1)')
flat_ratio = f_flat / np.maximum(m_flat, 1e-9)
print(f'  -> the flat rule separates the two odours {np.round(flat_ratio, 2)}x: the odour split is the new rule\'s, '
      f'and the registered 1.5x falsifier does discriminate.')
f_near0 = extinguish('fruity', da_ref=1e-9, label='fruity, DA_REF 1e-9 (NOT flat)')
m_near0 = extinguish('musty', da_ref=1e-9, label='musty, DA_REF 1e-9 (NOT flat)')
print(f'  -> for the record, {np.round(f_near0 / np.maximum(m_near0, 1e-9), 2)}x: a near-zero DA_REF is NOT the flat '
      f'rule (min(1, 0/1e-9) = 0 kills extinction wherever no dopamine arrived), and the 2.4-3.1x it reads is the bug '
      f'this line used to quote as the baseline.')
print(f'\nthe rule as shipped (DA_REF {DA_REF:g} Hz):')
f_rate = extinguish('fruity')
m_rate = extinguish('musty')
f_mute = extinguish('fruity', silence_dans=True, label='fruity (DANs silenced)')
ratio = f_rate / np.maximum(m_rate, 1e-9)
kept = f_mute / np.maximum(f_rate, 1e-9)

# (d) cue specificity: present the WRONG odour and see whether the memory still goes. Registered above, before running.
print('\n(d) cue specificity - load one memory, then present the OTHER odour alone:')
m_under_f = extinguish('musty', present='fruity', label='musty memory, fruity presented')
f_under_m = extinguish('fruity', present='musty', label='fruity memory, musty presented')
cue_m = m_under_f / np.maximum(m_rate, 1e-9)                    # x its own odour's rate: >= 1.5 means no specificity
cue_f = f_under_m / np.maximum(f_rate, 1e-9)

# R1: DA_REF is a rule and the clip is what buys the ratio. Sweep it on the same protocol so the README can say where
# the constant sits rather than assert the ratio is DA_REF-independent.
print(f'\nDA_REF sweep (the Hz->plasticity constant is a rule; fruity measures {arriving["fruity"]:.2f} Hz):')
sweep = {}
for ref in (1.0, 3.0, 14.0):
    fr = extinguish('fruity', da_ref=ref, label=f'fruity, DA_REF {ref:g}')
    mr = extinguish('musty', da_ref=ref, label=f'musty, DA_REF {ref:g}')
    sweep[ref] = fr / np.maximum(mr, 1e-9)
sweep[DA_REF] = ratio
print('  ratio fruity/musty: flat ' + np.array2string(np.round(flat_ratio, 1)) + ', '
      + ', '.join(f'DA_REF {r:g} ' + np.array2string(np.round(v, 1)) for r, v in sorted(sweep.items())))

a = arriving['fruity'] >= 5 and arriving['musty'] < 1 and (ratio >= 3).all()
c = arriving['sugar'] == 0 and arriving['bitter'] == 0
bad = (ratio < 1.5).any() or (kept > 0.5).any()
print(f'\n(a) fruity {arriving["fruity"]:.2f} Hz vs musty {arriving["musty"]:.2f} Hz at their MBONs; extinction '
      f'{np.round(ratio, 2)}x faster (the flat rule it replaced: {np.round(flat_ratio, 2)}x) -> '
      + ('PASS' if a else 'FAIL'))
print(f'(b) IDENTITY (the gain is 0 by construction), DANs silenced: fruity keeps {np.round(100 * kept, 1)}% of its '
      f'extinction rate, i.e. `recovery` alone -> '
      + ('PASS' if (kept <= 0.5).all() else 'FAIL'))
print(f'(c) CONTROL, sugar {arriving["sugar"]:.2f} Hz and bitter {arriving["bitter"]:.2f} Hz over all {len(have)} '
      f'MBONs -> ' + ('held' if c else 'BROKEN'))
print(f'(d) the wrong odour unlearns the memory at {np.round(cue_m, 2)}x (musty under fruity) and '
      f'{np.round(cue_f, 2)}x (fruity under musty) of the rate its own odour does -> '
      + ('NO cue specificity, as predicted: the dopamine term is odour-global, so any odour that drives dopamine '
         'unlearns a memory the fly is not smelling' if (cue_m >= 1.5).all() else
         'FALSIFIED, the prediction was wrong: the model IS cue-specific, but not through the dopamine (which is '
         'odour-global) - through the KC gate, since only the synapses of Kenyon cells that just spiked are eligible '
         'and the two odours\' KC patterns barely overlap. The wrong odour leaves the memory at the recovery floor.'))
print(('FALSIFIED: the dopamine weighting carries nothing; restore the flat constant' if bad else
       'not falsified: fruity extinguishes >= 1.5x faster than musty (clause (b), the DAN silencing, is an '
       'identity and is not evidence for this)') + '; '
      + ('PASS' if a and c and not bad else 'FAIL'))
