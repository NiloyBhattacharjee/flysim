"""Her memory reaches her SPIKES, and then PROPAGATES through the MBON network. (It is not confined.)

The headline above is the corrected one. This script was written to ask whether the memory shows up in spiking at
all, and it does; it was also written expecting the depression to stay in the punishment-fed MBONs, and that part
is WRONG. Clause (e) below, added after measuring, is the control that should have been registered with the rest:
silencing MBON14 alone on the UNTRAINED brain, with no learning anywhere, reproduces most of what training does to
every other MBON, because MBON14 drives them (MBON14 -> MBON06 +111, -> MBON07 +80, -> MBON02 +17 synapse-
equivalents, printed below). So what the numbers support is "the depression reaches the spikes and then spreads
through the MBON network", not "it is confined to a compartment".

The game already learns, but `odor_values()` reads the KC->MBON WEIGHTS: the memory exists nowhere in the fly's
live activity. Hige, Aso, Modi, Rubin & Turner 2015 (Neuron 88:985, doi:10.1016/j.neuron.2015.11.003) show the
depression IS visible in spiking: pairing an odour with its compartment's dopamine neuron cuts that compartment's
KC->MBON response by ~80%, odour-specifically but not perfectly ("reciprocally pairing either OCT or MCH with DAN
activation also slightly but significantly depressed responses to the other odor"). Their recorded cell,
MBON-gamma1pedc>alpha/beta, is FlyWire MBON11.

Protocol: the game's brain (il3LN6 + fix_smell + DN1a's tonic bias), the game's learning (enable_learning
rate=0.15), seeds 10-12. Read = 1 s of fruity at lab.STIM_HZ from rest; train = 20 chunks of 50 ms of
fruity with punish=1.0 (the game's chunk and teaching rule). A type's rate is the mean over its cells, as the
game's chart rows are. Population total = sum of those per-type means over all MBON types. Spike valence index =
sum(rate x mbon_sign) / sum(rate) over MBON types, with mbon_sign as fastbrain.enable_learning derives it
(-1 approach, +1 avoid, from each MBON's PAM-vs-PPL1 input share).

WHAT "SEEDS 10-12" IS AND IS NOT. It is three Poisson-noise replicates of ONE brain: `enable_learning` runs once
at module scope under FastBrain(seed=1) and builds odor_kc from probe(), `forget()` (fastbrain.py:448) resets
only w, and _seed(s) happens afterwards - so the wiring and the Kenyon-cell map of each odour are identical in all
three (the giveaway is the fruity/vinegar Jaccard printing the same on every seed). Training does use the live
`kc_spiked`, so which synapses get depressed does vary with noise. Read 3/3 as "robust to the brain's noise", NOT
as "robust across Kenyon-cell maps". A second KC map would be a real replicate; it is not cheap here (odor_kc is
built from 3 probes per odour at module scope, and the whole learned state hangs off it), so it is left undone.

THE VALENCE INDEX IS A COMPOSITION MEASURE, not a readout of how good or bad the odour has become: it is
rate-weighted, so it mostly reports that the loud sign=-1 group went silent. Two variants are printed to show
that: an equal-weight-per-type version (each type normalised by its own baseline, so MBON14's 70 Hz cannot
dominate) and a version with the sign=+1 types frozen at baseline. And some of its rise is built in by
construction - `enable_learning` sets sign=-1 exactly when pun_gain > rew_gain, while `learn()` cuts each synapse
in proportion to pun_gain, so punishment depresses the sign=-1 group by definition. The non-trivial content is
that it reaches spiking at all, and the size of it.

GOTCHA, found the hard way: FastBrain.probe() swaps self.w for self.w0, so it is BLIND to learning. A first pilot
that read through probe() measured exactly zero effect. Every read here goes through run() with the learned
weights live (see `read`, which also bypasses live_step so the read itself cannot teach or extinguish).

PREDICTION, registered before measuring (journal item 23):
  (a) MBON14 falls >= 80% and MBON11 to <= 2 Hz in 3/3, while MBON02 and MBON07 stay within +-15% of baseline;
  (b) the spike valence index rises >= +0.4 in 3/3;
  (c) DOSE CONTROL: at an untrained concentration matched to the trained population total (+-15%), the valence
      index stays within +-0.15 of the untrained value and MBON14 is still the top MBON in 3/3;
  (d) vinegar's MBON14 falls by 10-50% - a partial spill, not a total one - in 3/3.
Falsifier: (c) fails, i.e. a plain concentration change reproduces the valence shift; or MBON02/MBON07 move as
much as MBON14, which would make this a global gain change rather than a compartment.
That falsifier is scoped to MBON02 and MBON07 ALONE, which is too narrow: it cannot be met however hard the rest
of the MBON population moves, and MBON06 in fact collapses (12/11/8 -> 0/1/1 Hz). It is left as registered rather
than quietly rescoped; clause (e) is what actually settles the question it was reaching for.

(e) PROPAGATION CONTROL, added after measuring and NOT registered - this is the control that should have been
    registered with (a)-(d). On the UNTRAINED brain, with zero learning anywhere, silence MBON14 alone and read
    fruity again. If most of the trained change in the other MBONs comes back, then training's effect on them is
    MBON14's own missing downstream drive, not a depression of their own KC input.

NOT claimed: which MBONs get depressed. That selection is the model's own rule (mbon_sign / pun_gain from each
MBON's PAM-vs-PPL1 input share), not Hige's compartment map; FlyWire's MBON numbering is not matched to hemibrain
compartment names in this repo, except that MBON11 = MBON-gamma1pedc>alpha/beta.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\mbon_valence.py      (about 30 s)
"""
import numpy as np
from fastbrain import FastBrain, _seed, tonic_mv, W_SYN
from lab import DN1A_TONIC_HZ, STIM_HZ, CHUNK_MS, ODOR_ORNS, FRUITY, VINEGAR

SEEDS = (10, 11, 12)
PUNISH_CHUNKS = 20
READ_MS = 1000
DOSES = (30, 50, 70, 90, 110, 130, 150)          # the untrained concentration ladder, Hz on the receptors

b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')
b.set_bias(b.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))
b.enable_learning(ODOR_ORNS, rate=0.15)          # the game's learning rate (sim.py, server.py)
b.live_start([t for ts in ODOR_ORNS.values() for t in ts])
MBONS = sorted(t for t in b.groups if t.startswith('MBON'))
SIGN = {t: float(b.mbon_sign[b.groups[t]].mean()) for t in MBONS}
WATCH = ('MBON14', 'MBON11', 'MBON06', 'MBON02', 'MBON07')


def read(types, hz=STIM_HZ, ms=READ_MS):
    """Per-type mean Hz over `ms` from rest, with the LEARNED weights live. Not live_step: that would teach."""
    b.rest()
    r = np.zeros(len(b.targets))
    for t in types:
        r[b.slices[t]] = hz
    counts = b.run(round(ms / 0.1), r)
    rates = counts / (ms / 1000)
    return {t: float(rates[b.groups[t]].mean()) for t in MBONS}


def summary(m):
    """Population total (sum of per-type means) and the spike valence index."""
    tot = sum(m.values())
    return tot, (sum(m[t] * SIGN[t] for t in MBONS) / tot if tot else 0.0)


def eq_index(m, base):
    """The valence index with every type counting the same: each rate normalised by its own baseline, so MBON14's
    70 Hz cannot dominate the 8 Hz types. Shows how much of the headline index is just MBON14 going quiet."""
    a = {t: m[t] / base[t] for t in MBONS if base[t] > 1}
    s = sum(a.values())
    return sum(a[t] * SIGN[t] for t in a) / s if s else 0.0


def frozen_index(m, base):
    """The index with the sign=+1 types held at baseline: what it would read if only the punished group moved."""
    return summary({t: (base[t] if SIGN[t] > 0 else m[t]) for t in MBONS})[1]


def train():
    b.rest()
    for _ in range(PUNISH_CHUNKS):
        b.live_step({t: STIM_HZ for t in FRUITY}, CHUNK_MS, punish=1.0)


def top(m):
    return max(MBONS, key=lambda t: m[t])


before, after, ladder, vin_before, vin_after, sil = [], [], [], [], [], []
for s in SEEDS:
    _seed(s)
    b.forget()
    before.append(read(FRUITY))
    vin_before.append(read(VINEGAR))
    ladder.append({d: read(FRUITY, d) for d in DOSES})       # the dose ladder on the UNTRAINED brain
    b.silence(['MBON14'])                                    # clause (e): MBON14 gone, no learning anywhere
    sil.append(read(FRUITY))
    b.silence(['MBON14'], False)
    train()
    after.append(read(FRUITY))
    vin_after.append(read(VINEGAR))
    print(f'seed {s}: fruity MBON14 {before[-1]["MBON14"]:.0f} -> {after[-1]["MBON14"]:.0f} Hz, '
          f'total {summary(before[-1])[0]:.0f} -> {summary(after[-1])[0]:.0f}', flush=True)
b.forget()

print(f'\n{PUNISH_CHUNKS} x {CHUNK_MS} ms of fruity + punish, seeds {SEEDS}; per-type mean Hz over {READ_MS} ms, '
      f'fruity at {STIM_HZ} Hz')
print(f'{"MBON":9s}{"sign":>5s}  ' + '  '.join(f'{"seed " + str(s):>13s}' for s in SEEDS))
for t in MBONS:
    row = '  '.join(f'{x[t]:6.0f}->{y[t]:5.0f}' for x, y in zip(before, after))
    if max(max(x[t] for x in before), max(y[t] for y in after)) >= 1:
        print(f'{t:9s}{SIGN[t]:+5.0f}  {row}')
tb, ta = [summary(x) for x in before], [summary(x) for x in after]
print(f'{"TOTAL":9s}{"":5s}  ' + '  '.join(f'{x[0]:6.0f}->{y[0]:5.0f}' for x, y in zip(tb, ta)))
print(f'{"valence":9s}{"":5s}  ' + '  '.join(f'{x[1]:+6.2f}->{y[1]:+5.2f}' for x, y in zip(tb, ta)))
# the same index read two other ways: the headline one is rate-weighted, so MBON14 going quiet IS most of it
eqb = [eq_index(x, x) for x in before]
eqa = [eq_index(y, x) for x, y in zip(before, after)]
frz = [frozen_index(y, x) for x, y in zip(before, after)]
print(f'{"val/type":9s}{"":5s}  ' + '  '.join(f'{x:+6.2f}->{y:+5.2f}' for x, y in zip(eqb, eqa))
      + '   equal weight per type (each rate over its own baseline)')
print(f'{"val/frozen":9s}{"":4s}  ' + '  '.join(f'{x[1]:+6.2f}->{y:+5.2f}' for x, y in zip(tb, frz))
      + '   sign=+1 types held at baseline: they FALL too, which drags the headline index down')

print(f'\ndose control: the UNTRAINED brain at {DOSES} Hz on the fruity receptors (per seed)')
for k, s in enumerate(SEEDS):
    print(f'  seed {s}: ' + '  '.join(f'{d}Hz tot {summary(ladder[k][d])[0]:.0f} val {summary(ladder[k][d])[1]:+.2f}'
                                      for d in DOSES))
matched = []                                      # the dose whose total is closest to the trained total
for k, s in enumerate(SEEDS):
    d = min(DOSES, key=lambda d: abs(summary(ladder[k][d])[0] - ta[k][0]))
    mt, mv = summary(ladder[k][d])
    matched.append((d, mt, mv, top(ladder[k][d]), abs(mt - ta[k][0]) <= 0.15 * max(ta[k][0], 1e-9)))
    print(f'  seed {s}: trained total {ta[k][0]:.0f} (valence {ta[k][1]:+.2f}); nearest untrained dose {d} Hz, '
          f'total {mt:.0f} ({"within" if matched[-1][4] else "OUTSIDE"} +-15%), valence {mv:+.2f}, '
          f'top MBON {matched[-1][3]}')

print('\nvinegar after training on fruity (the partial spill):')
for k, s in enumerate(SEEDS):
    v0, v1 = vin_before[k]['MBON14'], vin_after[k]['MBON14']
    print(f'  seed {s}: vinegar MBON14 {v0:.0f} -> {v1:.0f} Hz ({100 * (1 - v1 / max(v0, 1e-9)):.0f}% fall), '
          f'shared KCs with fruity (Jaccard, the same on every seed: one KC map) '
          f'{(b.odor_kc["fruity"] & b.odor_kc["vinegar"]).sum() / max(1, (b.odor_kc["fruity"] | b.odor_kc["vinegar"]).sum()):.3f}')

PRE = np.repeat(np.arange(b.n), np.diff(b.ptr))   # the wiring these claims rest on, re-derived here
syn = lambda a, c: int(round(b.w0[np.isin(PRE, b.groups[a]) & np.isin(b.post, b.groups[c])].sum() / W_SYN))
OTHER = [t for t in MBONS if t != 'MBON14' and max(x[t] for x in before) >= 1]
print(f'\n(e) PROPAGATION CONTROL (added after measuring, not registered): MBON14 silenced on the UNTRAINED brain, '
      f'no learning anywhere.\n    MBON14 drives the others: ' + ', '.join(
          f'-> {t} {syn("MBON14", t):+d}' for t in OTHER) + ' synapse-equivalents')
print(f'    {"MBON":9s}' + '  '.join(f'{"seed " + str(s):>22s}' for s in SEEDS) + '   (baseline -> trained | silenced)')
for t in OTHER:
    print(f'    {t:9s}' + '  '.join(f'{x[t]:6.0f}->{y[t]:5.0f} |{z[t]:5.0f}' for x, y, z in zip(before, after, sil)))
prop = []
# MBON14 is EXCLUDED from every total here: it is the cell being silenced, its 70 -> ~0 is about half the trained
# drop, and it is identical in the two conditions by construction, so counting it would inflate the agreement.
# PURE is the subset the teaching rule barely touches (pun_gain < 0.05: MBON02 0.00, MBON07 0.00, MBON06 0.03,
# MBON10): there a change can only be propagation, while MBON11/31/33 in OTHER mix direct depression in. A plain
# == 0 test would keep MBON02 alone, and a cosine over one type is +-1 whatever the data says.
PURE = [t for t in OTHER if b.pun_gain[b.groups[t]].mean() < 0.05 and max(x[t] for x in before) >= 1]
for k, s in enumerate(SEEDS):
    dt = np.array([after[k][t] - before[k][t] for t in OTHER])
    ds = np.array([sil[k][t] - before[k][t] for t in OTHER])
    cos = float(dt @ ds / max(np.linalg.norm(dt) * np.linalg.norm(ds), 1e-9))
    share = float(np.abs(ds).sum() / max(np.abs(dt).sum(), 1e-9))
    pt = np.array([after[k][t] - before[k][t] for t in PURE])
    ps = np.array([sil[k][t] - before[k][t] for t in PURE])
    pcos = float(pt @ ps / max(np.linalg.norm(pt) * np.linalg.norm(ps), 1e-9))
    ts_, tt, tsl = (sum(m[k][t] for t in OTHER) for m in (before, after, sil))
    drop = (ts_ - tsl) / max(ts_ - tt, 1e-9)
    prop.append((cos, share, drop, summary(sil[k])[1], sil[k]['MBON11'], pcos))
    print(f'    seed {s}: over the {len(OTHER)} other MBONs (MBON14 itself left out of every total), '
          f'cosine(trained delta, silenced delta) {cos:+.3f} and sum|silenced|/sum|trained| {share:.2f} '
          f'(on the {len(PURE)} types with pun_gain < 0.05, which the rule barely touches, cosine {pcos:+.3f}); '
          f'their total {ts_:.0f} -> trained {tt:.0f} | silenced {tsl:.0f}, {100 * drop:.0f}% of the trained drop '
          f'- the same number as the sum ratio, since every type moves the same way; valence '
          f'index silenced {summary(sil[k])[1]:+.2f} vs trained {ta[k][1]:+.2f}; MBON11 '
          f'{before[k]["MBON11"]:.0f} -> {sil[k]["MBON11"]:.1f} with MBON14 gone alone (indirectly: MBON14 makes '
          f'only {syn("MBON14", "MBON11"):+d} synapses onto it, so this runs through the cells it does drive)')

print('\nwiring: ' + '; '.join(
    f'{t} {len(b.groups[t])} cells, KC syn {int(round(np.abs(b.w0[np.isin(PRE, np.flatnonzero(b.is_kc)) & np.isin(b.post, b.groups[t])]).sum() / W_SYN))}, '
    f'PPL1 syn {int(round(np.abs(b.w0[np.isin(PRE, np.concatenate([b.groups[p] for p in b.groups if p.startswith("PPL1")])) & np.isin(b.post, b.groups[t])]).sum() / W_SYN))}, '
    f'pun_gain {b.pun_gain[b.groups[t]].mean():.2f}, sign {SIGN[t]:+.0f}' for t in WATCH))

# verdicts, COMPUTED from the numbers above
a = all(y['MBON14'] <= 0.2 * x['MBON14'] and y['MBON11'] <= 2
        and all(abs(y[t] - x[t]) <= 0.15 * max(x[t], 1e-9) for t in ('MBON02', 'MBON07'))
        for x, y in zip(before, after))
bb = all(y[1] - x[1] >= 0.4 for x, y in zip(tb, ta))
c = all(ok and abs(mv - x[1]) <= 0.15 and tp == 'MBON14' for (d, mt, mv, tp, ok), x in zip(matched, tb))
dd = all(0.10 <= 1 - y['MBON14'] / max(x['MBON14'], 1e-9) <= 0.50 for x, y in zip(vin_before, vin_after))
glob = all(abs(y[t] - x[t]) >= 0.8 * abs(y['MBON14'] - x['MBON14'])
           for x, y in zip(before, after) for t in ('MBON02', 'MBON07'))
bad = not c or glob
print(f'\n(a) MBON14 ' + '/'.join(f'{x["MBON14"]:.0f}->{y["MBON14"]:.0f}' for x, y in zip(before, after))
      + ' Hz, MBON11 ' + '/'.join(f'{x["MBON11"]:.0f}->{y["MBON11"]:.0f}' for x, y in zip(before, after))
      + ', MBON02 ' + '/'.join(f'{x["MBON02"]:.0f}->{y["MBON02"]:.0f}' for x, y in zip(before, after))
      + ', MBON07 ' + '/'.join(f'{x["MBON07"]:.0f}->{y["MBON07"]:.0f}' for x, y in zip(before, after))
      + ' (MBON02 ' + '/'.join(f'{100 * (y["MBON02"] / max(x["MBON02"], 1e-9) - 1):+.0f}%' for x, y in zip(before, after))
      + ', MBON07 ' + '/'.join(f'{100 * (y["MBON07"] / max(x["MBON07"], 1e-9) - 1):+.0f}%' for x, y in zip(before, after))
      + ') -> ' + ('PASS' if a else 'FAIL'))
print('(b) spike valence index ' + '/'.join(f'{x[1]:+.2f}->{y[1]:+.2f}' for x, y in zip(tb, ta))
      + ' -> ' + ('PASS' if bb else 'FAIL'))
print('(c) matched untrained dose ' + '/'.join(f'{d}Hz val {mv:+.2f} top {tp}' for d, mt, mv, tp, ok in matched)
      + ' vs untrained ' + '/'.join(f'{x[1]:+.2f}' for x in tb) + ' -> ' + ('PASS' if c else 'FAIL')
      + '\n    scope: this rules out a plain concentration change, and NOTHING else. It does not rule out MBON14\'s '
      'own downstream drive: see (e), where silencing MBON14 untrained gives index '
      + '/'.join(f'{p[3]:+.2f}' for p in prop) + ' against the trained ' + '/'.join(f'{x[1]:+.2f}' for x in ta) + '.')
print('(d) vinegar MBON14 ' + '/'.join(f'{100 * (1 - y["MBON14"] / max(x["MBON14"], 1e-9)):.0f}%'
                                       for x, y in zip(vin_before, vin_after))
      + ' depressed -> ' + ('PASS' if dd else 'FAIL'))
# 0.8 is a round "same direction" bar, not one tuned to the data (the measured cosines are 0.86-0.98)
e_prop = all(cos >= 0.8 and drop >= 0.5 for cos, share, drop, v, m11, pcos in prop)
print('(e) MBON14 silenced, untrained: cosine ' + '/'.join(f'{p[0]:+.3f}' for p in prop) + ', sum ratio '
      + '/'.join(f'{p[1]:.2f}' for p in prop) + ', ' + '/'.join(f'{100 * p[2]:.0f}%' for p in prop)
      + ' of the trained drop in those types (MBON14 excluded throughout; the same figure as the sum ratio, as '
        'every type moves the same way), pun_gain<0.05 cosine '
      + '/'.join(f'{p[5]:+.3f}' for p in prop) + ', MBON11 ' + '/'.join(f'{p[4]:.1f}' for p in prop) + ' Hz -> '
      + ('CONFIRMED but NON-UNIFORM: training\'s effect on the other MBONs is largely MBON14\'s missing drive, so '
         'the depression PROPAGATES and is not confined - though how much varies by seed and by type (sum ratio '
         + '/'.join(f'{p[1]:.2f}' for p in prop) + f', and on seed {SEEDS[-1]} MBON07 reads '
         + f'{sil[-1]["MBON07"]:.0f} Hz silenced against {after[-1]["MBON07"]:.0f} trained, i.e. MBON14\'s drive '
           'explains none of its drop there)' if e_prop else 'NOT reproduced by MBON14\'s drive alone'))
print(('FALSIFIED: ' + ('a concentration change reproduced the valence shift' if not c else
                        'MBON02/MBON07 moved as much as MBON14: a global gain change, not a compartment')
       if bad else 'not falsified as registered, but the registered falsifier was too narrow: concentration cannot '
                   'imitate it and MBON02 held ('
                   + ' to '.join(f'{p:.0f}%' for p in sorted(100 * (y['MBON02'] / x['MBON02'] - 1)
                                                             for x, y in zip(before, after))[::len(SEEDS) - 1])
                   + '), yet MBON07 fell '
                   + ' to '.join(f'{p:.0f}%' for p in sorted(100 * (y['MBON07'] / x['MBON07'] - 1)
                                                             for x, y in zip(before, after))[::len(SEEDS) - 1])
                   + f', MBON06 to {max(y["MBON06"] for y in after):.0f} Hz at worst, and (e) shows that this '
                     'spreading is MBON14 driving them, not a compartment holding. ')
      + 'headline: the memory reaches the spikes (a), and then propagates (e). '
      + ('PASS' if a and bb and c and dd and not bad else 'FAIL') + ' against the clauses as registered.')
