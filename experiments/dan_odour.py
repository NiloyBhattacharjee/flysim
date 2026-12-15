"""Do the dopamine neurons answer a smell? And does taste reach any of them?

The game's learning uses a labelled teaching rule (a "reward"/"punish" button), and the README used to imply the
model's dopamine cells are quiet. They are not: an odour alone drives specific DANs, and a different set per odour.
Cervantes-Sandoval et al. 2017 (eLife 6:e23789) report reciprocal Kenyon-cell <-> DAN synapses forming a positive
feedback loop required for learning; in v783 about 85% of DAN input is Kenyon cells, except PPL107, which is driven
from the lateral horn (LHPV10d1, SMP178). So silencing every KC type should cut the KC-routed DANs and leave PPL107.
Taste is the other half: in v783 no taste pathway reaches a DAN at all, which is why the teaching signal has to stay
a rule. Here: the game's own stimulus rate (lab.STIM_HZ), 1 s from rest, fresh seeds 4-6, the game's brain
(il3LN6 + DN1a's bias as sim.py sets it). Per-seed max Hz over each type's cells.

Prediction (journal 2026-12-15 item 20): (a) fruity -> PPL106 >= 40 Hz and PPL101 >= 10 Hz in 3/3, and silencing all
KC types drops both below 2 Hz in 3/3 while PPL107 keeps >= 80% of its rate; (b) musty leaves every PAM and every PPL1
but PPL107 under 4 Hz in 3/3; (c) sugar and bitter at STIM_HZ leave all dopamine cells at 0 Hz in 3/3.
Falsified if KC silencing does not cut PPL106 by >= 80%, or musty drives any PAM above 10 Hz.

Compartments are NOT claimed: FlyWire's PPL1xx numbering is not matched to hemibrain compartment names here.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\dan_odour.py      (about 1 min)
"""
import numpy as np
from fastbrain import FastBrain, _seed, tonic_mv, W_SYN
from lab import DN1A_TONIC_HZ, STIM_HZ, FRUITY, MUSTY, VINEGAR, BITTER

SEEDS = (4, 5, 6)
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')
b.set_bias(b.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))
b.live_start(FRUITY + MUSTY + VINEGAR + ['LB3c'] + BITTER)
PPL1 = sorted(t for t in b.groups if t.startswith('PPL1'))
PAM = sorted(t for t in b.groups if t.startswith('PAM'))
KC = sorted(t for t in b.groups if t.startswith('KC'))
PAM_IX, KC_IX = (np.concatenate([b.groups[t] for t in ts]) for ts in (PAM, KC))
SHOW = PPL1 + ['PAM']


def hz(rates):
    """Per seed: max Hz per PPL1 type, max over all 307 PAM cells, and the share of Kenyon cells that fired."""
    out = []
    for s in SEEDS:
        _seed(s); b.rest()
        r = b.live_step(rates, 1000)
        d = {t: r[b.groups[t]].max() for t in PPL1}
        d['PAM'] = r[PAM_IX].max()
        d['PAM hottest'] = max(PAM, key=lambda t: r[b.groups[t]].max())
        d['KC%'] = 100 * (r[KC_IX] > 0).mean()
        out.append(d)
    return out


def show(name, res):
    print(f'{name:26s} ' + '  '.join(f'{t} ' + '/'.join(f'{o[t]:.0f}' for o in res) for t in SHOW)
          + '  KC ' + '/'.join(f'{o["KC%"]:.1f}%' for o in res) + '  hottest PAM ' + res[0]['PAM hottest'], flush=True)
    return res


odor = lambda ts: {t: STIM_HZ for t in ts}
fruity = show('fruity 150', hz(odor(FRUITY)))
vinegar = show('vinegar 150', hz(odor(VINEGAR)))
musty = show('musty 150', hz(odor(MUSTY)))
sugar = show('sugar (LB3c) 150', hz({'LB3c': STIM_HZ}))
bitter = show('bitter 150', hz(odor(BITTER)))
b.silence(KC)                                                    # the reciprocal KC -> DAN loop cut
fruity_nokc = show('fruity, no Kenyon cells', hz(odor(FRUITY)))
b.silence(KC, False)

syn = lambda a, c: int(round(sum(b.w[(b.post >= 0) & np.isin(b.post, b.groups[c]) & np.isin(
    np.repeat(np.arange(b.n), np.diff(b.ptr)), b.groups[a])] / W_SYN)))
print('\nsynapses: ' + ', '.join(f'{a} -> {c} {syn(a, c):+d}' for a, c in (
    ('KCab', 'PPL106'), ('KCg-m', 'PPL106'), ('KCab', 'PPL101'), ('KCab', 'PPL107'), ('KCg-m', 'PPL107'),
    ('LHPV10d1', 'PPL107'), ('SMP178', 'PPL107'), ('LB3c', 'PPL106'), ('LB3c', 'PPL101'))))
print('taste -> PAM (307 cells): LB3c ' + f'{syn("LB3c", "PAM01"):+d}'.replace('+0', '0') + ' direct to PAM01, all PAM '
      + f'{sum(syn("LB3c", t) for t in PAM):+d}' + ', bitter ' + f'{sum(syn(t2, t) for t2 in BITTER for t in PAM):+d}')


def over(v, m):                     # both silent: unchanged (1.0); only the baseline silent: no honest multiple
    return 1.0 if v == m == 0 else np.inf if m == 0 else v / m


kept = np.array([over(n['PPL107'], f['PPL107']) for n, f in zip(fruity_nokc, fruity)])
cut = np.array([over(n['PPL106'], f['PPL106']) for n, f in zip(fruity_nokc, fruity)])
a = all(f['PPL106'] >= 40 and f['PPL101'] >= 10 for f in fruity) and \
    all(n['PPL106'] < 2 and n['PPL101'] < 2 for n in fruity_nokc) and (kept >= 0.8).all()
quiet = [t for t in PPL1 if t != 'PPL107'] + ['PAM']
musty_worst = {t: max(m[t] for m in musty) for t in quiet}
bt = all(v < 4 for v in musty_worst.values())
c = all(all(x[t] == 0 for t in SHOW) for x in sugar + bitter)
bad = (cut > 0.2).any() or max(m['PAM'] for m in musty) > 10
print(f'\n(a) fruity PPL106 ' + '/'.join(f'{f["PPL106"]:.0f}' for f in fruity) + ' Hz, PPL101 '
      + '/'.join(f'{f["PPL101"]:.0f}' for f in fruity) + '; no KC: PPL106 '
      + '/'.join(f'{n["PPL106"]:.0f}' for n in fruity_nokc) + ', PPL101 '
      + '/'.join(f'{n["PPL101"]:.0f}' for n in fruity_nokc) + f', PPL107 kept {np.round(kept, 2)} -> '
      + ('PASS' if a else 'FAIL'))
print(f'(b) musty, loudest of seeds 4-6 per type: '
      + ', '.join(f'{t} {v:.0f}' for t, v in musty_worst.items()) + ' Hz -> ' + ('PASS' if bt else 'FAIL'))
print('(c) sugar and bitter at 150 Hz: every PPL1 type and all 307 PAM cells at 0 Hz in 3/3 -> '
      + ('PASS' if c else 'FAIL'))
print(('FALSIFIED: ' if bad else 'not falsified (KC silencing cut PPL106 by >= 80%, musty drove no PAM over 10 Hz); ')
      + ('PASS' if a and bt and c and not bad else 'FAIL'))
