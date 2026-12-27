"""Which cell keeps her sense of smell sparse, and does the sparseness keep two smells apart?

The README credits the model's Kenyon-cell (KC) sparseness to the antennal-lobe smell fix. The fix is only half of
it: the KCs excite one GABAergic neuron per side, APL, and APL inhibits them straight back (v783: KC -> APL
+116,878 synapses, APL -> KC -98,654; the ranking printed at the end says where that sits among every reciprocal
pair in the model). Lin, Bygrave, de Calignon, Lee & Miesenbock 2014 (Nat Neurosci 17:559, doi:10.1038/nn.3660,
PMID 24561998) block that loop and report that it "decreases the sparseness of Kenyon cell odor responses,
increases inter-odor correlations, and prevents flies from learning to discriminate similar, but not dissimilar,
odors". Here: APL alive vs APL silenced, the game's own stimulus rate (lab.STIM_HZ), 1 s from rest, fresh seeds
7-9, the game's brain (il3LN6 + DN1a's bias as sim.py sets it). KC share = the share of all 5,177 KCs that fired at
all, as experiments/dan_odour.py reads it.

Prediction (journal 2026-12-19 item 21, registered before the run): (a) silencing APL raises the fruity KC share by
>= 2.5x and takes it above 20% in 3/3, and APL itself fires >= 100 Hz on fruity with the loop intact in 3/3; (b) the
fruity/musty KC Jaccard at least triples; (c) after the same 20 punish chunks, |vinegar| rises >= 2x with APL
silenced while |musty| stays <= 0.15. Falsified if (a) is under 1.5x in any seed, or if (c) moves vinegar and musty
by the same factor (that would make it a global gain change, not a similarity effect).

Four things the registered prediction got wrong or left out, all measured below and none of them kind to it:

  * The second falsifier was VACUOUS as written. "The same factor" compares |musty| after / |musty| before, and
    |musty| before is ~0.004, so that ratio is 20-30x whatever happens and can never come within 0.5 of vinegar's
    ~3x. It is replaced here by a criterion that can fire: the ABSOLUTE move of musty against the absolute move of
    vinegar (falsified if musty moves at least half as far as vinegar).
  * Clause (c)'s dissimilar arm was near-guaranteed before the run. lab.py picked MUSTY as the ORN set with "no
    Kenyon-cell overlap" with FRUITY (its comment on line 38), and the templates printed below confirm it: 0 KCs
    shared. A memory keyed on fruity's KCs cannot reach musty's, whatever APL does.
  * The behavioural half does NOT survive a dose-matched control (printed below). The spill onto vinegar tracks how
    many KCs fired: raise fruity's concentration with APL fully intact until the same share of KCs fires as when
    APL is silenced, and the same spill appears. APL sets that number; it is not separately protecting the memory.
  * Silencing APL is not the same as breaking the loop. The cell's outputs are not only APL -> KC (the breakdown is
    printed below), so the whole-cell figure - which is what the game's "APL" lesion does - overstates the loop.
    The surgical APL -> KC-only cut is printed beside it as the honest loop-break number.

The learned values come from b.odor_values(), which scores each odour against the KC template enable_learning
measured ONCE at start-up with APL intact; the templates are deliberately NOT re-measured when APL is silenced
(holding the ruler fixed is the control), so the vinegar result below is a live-spiking effect, not a redrawn
template.

What survives all of that: (1) sparseness - APL lowers how much of the mushroom body one smell may occupy. 11x the
concentration (150 -> 1600 Hz) takes the fruity KC share with APL intact from 6.8% to 13.7% (over the punished
second), while silencing APL gives 24.6% at the ordinary 150 Hz and 36.3% at 1600 Hz (2.7x the intact share at the
same drive); the loop-only cut gives 20.4% at 150 Hz. The intact curve is still creeping at 1600 Hz and ORN drive
above ~300 Hz is not physiological, so this is a lower plateau at the tested maximum, not a ceiling proven against
any gain. (2) At a matched KC share the SIMILAR pair fruity/vinegar overlaps a little less with APL alive: with
both odours' shares matched (APL alive, both at 800 Hz, vs silenced, fruity 65 Hz + vinegar 106 Hz) it is 2.16x
chance against 2.39x, 10% lower - consistent in direction but under the post-hoc 20% bar, and confounded with
drive (800 vs 65/106 Hz), which share-matching cannot separate from APL. It does not reach the learned values: the
spill onto vinegar is -0.25 in both rows. So: sparseness yes, decorrelation of the similar pair at most a small,
sub-threshold residual, behavioural discrimination no. The verdict line is computed from these numbers, not
written in advance.

NOT claimed: concentration invariance. The dose table shows the KC share still rising ~4x over 50-400 Hz with the
loop intact.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\apl_sparse.py      (it prints its own run time at the end)
"""
import time

import numpy as np
import pandas as pd
from fastbrain import FastBrain, _seed, tonic_mv, W_SYN
from lab import DN1A_TONIC_HZ, STIM_HZ, CHUNK_MS, ODOR_ORNS, FRUITY, MUSTY, VINEGAR, CVA

T0 = time.perf_counter()
SEEDS = (7, 8, 9)
DOSE = (20, 50, 100, 150, 250, 400)          # ORN Hz; the game drives a smell at STIM_HZ = 150
MATCHED = ((True, 150), (True, 400), (True, 800), (True, 1600), (False, 65), (False, 150), (False, 1600))   # the dose-matched control
PUNISH_CHUNKS = 20                            # as the game's "punish" button does it, lab.CHUNK_MS each
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')
b.set_bias(b.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))
b.enable_learning(ODOR_ORNS, rate=0.15)       # the game's learning rate (sim.self_check)
b.live_start(FRUITY + MUSTY + VINEGAR + CVA)
KC_IX = np.concatenate([ix for t, ix in b.groups.items() if t.startswith('KC')])
APL_IX = b.groups['APL']
ODORS = {'fruity': FRUITY, 'musty': MUSTY, 'vinegar': VINEGAR}


def apl(alive):
    """Silence APL, or release it. silence_idx counts holds, so a release must be a release, not a repeat."""
    b.silence(['APL'], not alive)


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
    return float((a & c).sum() / max(1, (a | c).sum()))


def punish(odor, seed, hz=STIM_HZ):
    """Punish one odour for PUNISH_CHUNKS chunks, as the game does. Returns what every odour has come to mean and
    the share of KCs that fired over that same second."""
    b.forget()
    _seed(seed)
    b.rest()
    fired = np.zeros(len(KC_IX), bool)
    for _ in range(PUNISH_CHUNKS):
        fired |= b.live_step({t: hz for t in ODORS[odor]}, CHUNK_MS, 0.0, 1.0)[KC_IX] > 0
    return b.odor_values(), 100 * float(fired.mean())


res, dose, values = {}, {}, {}
for alive in (True, False):
    apl(alive)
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
    values[alive] = [punish('fruity', s)[0] for s in SEEDS]
    print(f'   after {PUNISH_CHUNKS} punish chunks on fruity: '
          + ', '.join(k + ' ' + '/'.join(f'{v[k]:+.2f}' for v in values[alive]) for k in ('fruity', 'vinegar', 'musty'))
          + '  (seeds 7-9)', flush=True)
    apl(True)                                                      # release this block's hold, if it took one

mult = np.array([n[0] / max(a[0], 1e-9) for a, n in zip(res['fruity', True], res['fruity', False])])
jac = [np.mean([jaccard(f[2], m[2]) for f, m in zip(res['fruity', k], res['musty', k])]) for k in (True, False)]
vin = np.array([abs(n['vinegar']) / max(abs(a['vinegar']), 1e-9) for a, n in zip(values[True], values[False])])
d_vin = np.array([abs(n['vinegar']) - abs(a['vinegar']) for a, n in zip(values[True], values[False])])
d_mus = np.array([abs(n['musty']) - abs(a['musty']) for a, n in zip(values[True], values[False])])
a = (mult >= 2.5).all() and all(n[0] > 20 for n in res['fruity', False]) and all(x[1] >= 100 for x in res['fruity', True])
c = (vin >= 2.0).all() and all(abs(v['musty']) <= 0.15 for v in values[False])
bad = (mult < 1.5).any() or bool((d_mus >= 0.5 * d_vin).any())
print(f'\n(a) fruity KC share x{np.round(mult, 2)} with APL silenced (to '
      + '/'.join(f'{n[0]:.1f}%' for n in res['fruity', False]) + '), APL on fruity '
      + '/'.join(f'{x[1]:.0f}' for x in res['fruity', True]) + ' Hz -> ' + ('PASS' if a else 'FAIL'))
print(f'(b) fruity/musty KC Jaccard {jac[0]:.3f} -> {jac[1]:.3f} (x{jac[1] / max(jac[0], 1e-9):.1f}) -> '
      + ('PASS as registered (tested against the dose-matched control below)' if jac[1] >= 3 * jac[0] else 'FAIL'))
print(f'(c) after {PUNISH_CHUNKS} punish chunks on fruity, APL silenced: |vinegar| x{np.round(vin, 2)}, '
      f'|musty| ' + '/'.join(f'{abs(v["musty"]):.3f}' for v in values[False]) + ' -> '
      + ('PASS as registered (tested against the dose-matched control below)' if c else 'FAIL'))
print(f'    replacing the vacuous ratio falsifier: |vinegar| moves {np.round(d_vin, 3)}, |musty| {np.round(d_mus, 3)} '
      f'-> musty moves {np.round(d_mus / d_vin, 2)} of vinegar (falsified at >= 0.5)')

# ---- how much of clause (c) was decided before the run: the KC templates odor_values() scores against
t = {k: np.flatnonzero(v) for k, v in b.odor_kc.items()}
print('\nKC templates (measured once at start-up, APL intact, and held fixed throughout): '
      + ', '.join(f'{k} {len(v)} KCs' for k, v in t.items())
      + '; shared with fruity: ' + ', '.join(f'{k} {len(np.intersect1d(t["fruity"], v))}'
                                             for k, v in t.items() if k != 'fruity')
      + '. lab.MUSTY was chosen to share no template KCs, so clause (c)\'s dissimilar arm is settled by construction '
        '(the live firing sets still overlap a little, see the Jaccards below); the similar pair is fruity/vinegar.')

# ---- the control the registered prediction should have had: match the KC share instead of the lesion
print('\nDose-matched control (not registered; added after the reviewers asked for it). Same 20 punish chunks on '
      'fruity, but fruity driven harder with APL ALIVE until as many KCs fire as when APL is silenced. Overlaps are '
      'measured from rest with no memory (b.forget()), both odours at the same drive; chance = pq/(p+q-pq) for two '
      'independent KC sets of the measured sizes:')
matched = []
for alive, hz in MATCHED:
    apl(alive)
    b.forget()                                                     # overlaps first, on unlearned weights
    od = {k: [one(v, s, hz) for s in SEEDS] for k, v in ODORS.items()}
    row = dict(alive=alive, hz=hz, vshare=float(np.mean([o[0] for o in od['vinegar']])),
               fshare=float(np.mean([o[0] for o in od['fruity']])))
    for k in ('musty', 'vinegar'):
        p, q = np.mean([o[0] for o in od['fruity']]) / 100, np.mean([o[0] for o in od[k]]) / 100
        row[k] = float(np.mean([jaccard(f[2], o[2]) for f, o in zip(od['fruity'], od[k])]))
        row[k + '_x'] = row[k] / float(p * q / (p + q - p * q))
    out = [punish('fruity', s, hz) for s in SEEDS]
    apl(True)
    row.update(share=float(np.mean([o[1] for o in out])), vin=float(np.mean([o[0]['vinegar'] for o in out])),
               mus=float(np.mean([o[0]['musty'] for o in out])))
    matched.append(row)
    print(f'   APL {"alive   " if alive else "silenced"} fruity {hz:5d} Hz -> KC {row["share"]:5.2f}% firing, '
          f'vinegar {row["vin"]:+.2f}, musty {row["mus"]:+.3f}; vinegar alone at {hz} Hz fires {row["vshare"]:.2f}%; Jaccard fruity/vinegar {row["vinegar"]:.4f} '
          f'({row["vinegar_x"]:.2f}x chance), fruity/musty {row["musty"]:.4f} ({row["musty_x"]:.2f}x chance)',
          flush=True)
alive_rows = [x for x in matched if x['alive']]
near, sil = min(((x, y) for x in alive_rows for y in matched if not y['alive']),
                key=lambda xy: abs(xy[0]['share'] - xy[1]['share']))
top = max(alive_rows, key=lambda x: x['hz'])                   # the strongest smell tested with APL alive
assert {(True, STIM_HZ), (False, STIM_HZ), (False, top['hz'])} <= set(MATCHED), 'MATCHED lost a row the text uses'
base = next(x for x in alive_rows if x['hz'] == STIM_HZ)
lesion = next(x for x in matched if not x['alive'] and x['hz'] == STIM_HZ)
top_sil = next(x for x in matched if not x['alive'] and x['hz'] == top['hz'])
spill_matched = abs(near['vin'] - sil['vin']) <= 0.2 * abs(sil['vin'])          # within 20% (post hoc) at matched share
protects = abs(near['vin']) < 0.8 * abs(sil['vin'])                             # APL alive spills >= 20% less
musty_decor = near['musty_x'] < 0.8 * sil['musty_x']

# The matched rows match FRUITY's share only; vinegar at the silenced row's drive fires fewer KCs, and a smaller set
# inflates the chance-normalised overlap. So drive vinegar at its own rate, APL silenced, until its share matches the
# alive row's too (bisection on the seed-mean share), and compare overlaps with BOTH shares matched.
apl(False)
b.forget()
lo, hi = 20.0, 400.0
for _ in range(12):
    vhz = (lo + hi) / 2
    lo, hi = (vhz, hi) if np.mean([one(VINEGAR, s, vhz)[0] for s in SEEDS]) < near['vshare'] else (lo, vhz)
fr, vi = [one(FRUITY, s, sil['hz']) for s in SEEDS], [one(VINEGAR, s, vhz) for s in SEEDS]
apl(True)
p, q = np.mean([o[0] for o in fr]) / 100, np.mean([o[0] for o in vi]) / 100
assert abs(100 * q - near['vshare']) < 0.5, f'vinegar search missed: {100 * q:.2f}% vs {near["vshare"]:.2f}% at {vhz:.0f} Hz'
sil_vx = float(np.mean([jaccard(f[2], v[2]) for f, v in zip(fr, vi)])) / float(p * q / (p + q - p * q))
gap = 1 - near['vinegar_x'] / sil_vx
decor = gap >= 0.2                                                # post-hoc 20% bar
print(f'   Both shares matched: APL silenced, fruity {sil["hz"]} Hz ({100 * p:.2f}% of KCs) + vinegar {vhz:.0f} Hz '
      f'({100 * q:.2f}%), against APL alive, both at {near["hz"]} Hz (fruity {near["fshare"]:.2f}%, vinegar '
      f'{near["vshare"]:.2f}%; all 1 s shares, the measure the overlaps use): fruity/vinegar '
      f'{near["vinegar_x"]:.2f}x chance alive vs {sil_vx:.2f}x silenced, {gap:.0%} lower with APL alive.', flush=True)
reach = top['share'] >= lesion['share']
print(f'   At the closest matched KC share ({near["share"]:.1f}% with APL alive at {near["hz"]} Hz vs '
      f'{sil["share"]:.1f}% with APL silenced at {sil["hz"]} Hz) the spill is {near["vin"]:+.2f} vs {sil["vin"]:+.2f} '
      + ('(within 20%: concentration alone reproduces it)' if spill_matched else '(NOT within 20%)')
      + f'; with both shares matched fruity/vinegar is {near["vinegar_x"]:.2f}x vs {sil_vx:.2f}x chance '
      + ('(APL alive >= 20% less correlated: APL-specific decorrelation)' if decor else
         f'({gap:.0%} lower with APL alive, under the post-hoc 20% bar: no APL-specific decorrelation shown, and the '
         f'rows differ in drive, {near["hz"]} vs {sil["hz"]}/{vhz:.0f} Hz, which share-matching cannot separate '
         'from APL)') + '.')
print(f'   Concentration with APL alive, {base["hz"]} -> {top["hz"]} Hz, moves the fruity/musty Jaccard '
      f'{base["musty"]:.4f} -> {top["musty"]:.4f}, '
      f'{(top["musty"] - base["musty"]) / (lesion["musty"] - base["musty"]):.0%} of the way to the lesion\'s '
      f'{lesion["musty"]:.4f}, and the spill {base["vin"]:+.2f} -> {top["vin"]:+.2f}, '
      f'{(abs(top["vin"]) - abs(base["vin"])) / (abs(lesion["vin"]) - abs(base["vin"])):.0%} of the way to '
      f'{lesion["vin"]:+.2f}.')
print(f'   The alive dose {"keeps rising past" if reach else "stays below"} the lesion\'s share: {base["hz"]} Hz -> '
      f'{base["share"]:.1f}% and {top["hz"]} Hz -> {top["share"]:.1f}% ({top["hz"] / base["hz"]:.0f}x the drive for '
      f'{top["share"] - base["share"]:.1f} points), against {lesion["share"]:.1f}% silenced at the ordinary '
      f'{lesion["hz"]} Hz; at the tested maximum {top["hz"]} Hz the share is {top["share"]:.1f}% alive vs '
      f'{top_sil["share"]:.1f}% silenced ({top_sil["share"] / top["share"]:.1f}x). ORN drive above ~300 Hz is not '
      'physiological, so this is a tested maximum, not a proven asymptote: APL lowers the plateau, it does not '
      'fix it against any gain.')
b_pass = jac[1] >= 3 * jac[0]
print(('FALSIFIED: ' if bad else 'not falsified on its own terms; ')
      + f'(a) {"PASS" if a else "FAIL"}, (b) {"PASS" if b_pass else "FAIL"}'
      + (f'-SUPERSEDED (at a matched fruity share fruity/musty is {near["musty_x"]:.2f}x chance alive vs '
         f'{sil["musty_x"]:.2f}x silenced: APL alive is not less correlated)' if b_pass and not musty_decor else '')
      + f', (c) {"PASS" if c else "FAIL"}{"-SUPERSEDED (spill matched by concentration)" if c and spill_matched else ""}'
      + f'. This run {"reproduces" if a else "does NOT reproduce"} Lin et al.\'s SPARSENESS finding; '
      + ('shows an APL-specific DECORRELATION of the similar pair' if decor else
         f'shows {"a small residual" if gap > 0 else "no"} decorrelation of the similar pair ({gap:.0%} lower overlap '
         'with APL alive at matched shares, under the post-hoc 20% bar and confounded with drive)')
      + f'; and {"reproduces" if protects else "does NOT reproduce"} their DISCRIMINATION finding in the learned '
      + f'values (matched-share spill {near["vin"]:+.2f} alive vs {sil["vin"]:+.2f} silenced).')

# ---- what the lesion actually removes, and the surgical loop-break beside it
PRE = np.repeat(np.arange(b.n), np.diff(b.ptr))
OUT = np.concatenate([np.arange(b.ptr[i], b.ptr[i + 1]) for i in APL_IX])
to_kc = np.isin(b.post[OUT], KC_IX)
other = pd.Series(np.abs(b.w0[OUT[~to_kc]]) / W_SYN, index=b.label[b.post[OUT[~to_kc]]]).groupby(level=0).sum()
tot = np.abs(b.w0[OUT]).sum() / W_SYN
syn = lambda a, c: int(round(b.w0[(b.post >= 0) & np.isin(PRE, a) & np.isin(b.post, c)].sum() / W_SYN))
print(f'\nwiring: KC -> APL {syn(KC_IX, APL_IX):+,d} synapses, APL -> KC {syn(APL_IX, KC_IX):+,d}, '
      f'{len(APL_IX)} APL cells, {len(KC_IX)} Kenyon cells. Of APL\'s {tot:,.0f} output synapses '
      f'{100 * np.abs(b.w0[OUT[to_kc]]).sum() / np.abs(b.w0[OUT]).sum():.0f}% are onto KCs, and the other '
      f'{100 - 100 * np.abs(b.w0[OUT[to_kc]]).sum() / np.abs(b.w0[OUT]).sum():.0f}% are: '
      + ', '.join(f'{k} {v:,.0f}' for k, v in other.sort_values(ascending=False).head(6).items()))


def cut_apl_to_kc(on=True):
    """Cut ONLY the APL -> KC synapses: the loop itself, leaving APL's other outputs (DPM, MBONs, ...) alone."""
    if b.w is b.w0:
        b.w = b.w0.copy()
    for i in APL_IX:
        sl = slice(b.ptr[i], b.ptr[i + 1])
        b.w[sl] = np.where(np.isin(b.post[sl], KC_IX), 0.0 if on else b.w0[sl], b.w[sl])


b.forget()
cut_apl_to_kc(True)
cut = [one(FRUITY, s) for s in SEEDS]
surgical = [x[0] for x in cut]
cut_apl_to_kc(False)
print('\nAPL itself on fruity with its outputs onto the KCs cut: ' + '/'.join(f'{x[1]:.0f}' for x in cut)
      + ' Hz, against ' + '/'.join(f'{x[1]:.0f}' for x in res['fruity', True])
      + ' Hz intact - faster, as a cell relieved of the feedback it drives should be, and proof the surgical cut is '
        'not a second way of silencing it.')
print(f'loop break, fruity KC share: APL alive ' + '/'.join(f'{x[0]:.2f}%' for x in res['fruity', True])
      + ' -> APL -> KC synapses cut, APL otherwise intact ' + '/'.join(f'{x:.2f}%' for x in surgical)
      + f' (x{np.mean(surgical) / np.mean([x[0] for x in res["fruity", True]]):.1f}) -> whole APL cell silenced, '
        'which is what the game\'s lesion does, ' + '/'.join(f'{x[0]:.2f}%' for x in res['fruity', False])
      + f' (x{np.mean([x[0] for x in res["fruity", False]]) / np.mean([x[0] for x in res["fruity", True]]):.1f}). '
        'The surgical cut is the honest loop figure; the difference is APL\'s other targets.')

# ---- is KC <-> APL really the biggest reciprocal pair? (Kenyon cells pooled as one, since the 11 KC types are
# one population here; every other type is its own.)
fam = np.where(np.char.startswith(b.label.astype(str), 'KC'), 'KC', b.label.astype(str))
code, types = pd.factorize(fam)
m = b.post >= 0
s = pd.Series(np.abs(b.w0[m]) / W_SYN).groupby(code[PRE[m]].astype(np.int64) * len(types) + code[b.post[m]]).sum()
pair, both = {}, {}
for k, v in s.items():
    i, j = divmod(int(k), len(types))
    if i != j:
        key = (min(i, j), max(i, j))
        pair[key] = pair.get(key, 0.0) + v
        both[key] = both.get(key, 0) + 1                        # reciprocal only if BOTH directions were seen
top = sorted(((k, v) for k, v in pair.items() if both[k] == 2), key=lambda kv: -kv[1])[:5]
print('\nbiggest reciprocal pairs in the model (both directions present; synapses both ways, |weight|): '
      + ', '.join(f'{types[i]}|{types[j]} {v:,.0f}' for (i, j), v in top))
print(f'({time.perf_counter() - T0:.0f} s)')
