"""Item 25: can the complexity number (mind.py's PCI) be bought with REGULARITY alone?

mind.py scores perturbational complexity after Casali et al. 2013 (Sci Transl Med 5:198ra105): zap 300 fixed
central neurons in copies of the live brain, average (zapped - unzapped) over TRIALS noise seeds per group and
5 ms bin, keep a bin when |mean| > T_CRIT * standard error, and compress that binary matrix. The reliability
test is a bare one-sample t-test against the TRIAL-TO-TRIAL variance of this simulation. A simulated brain with
no Poisson input has NO trial-to-trial variance: the 12 trials are bit-identical, the standard error is 0, and
every bin that differs by a single spike passes the test for free. So a brain full of regular pacemakers should
score high without doing anything interesting - the number would measure clockwork, not differentiation.

PREDICTION, registered before measuring (committed 2a05de5; seeds 4, 5, 6; each clause 3/3 unless stated):
  (a) a TONIC baseline - a steady bias current on >= 1,000 central cells, firing them regularly at 5 Hz, with no
      sensory input at all - raises complexity to >= 2x the silent brain's.
  (b) the MATCHED IRREGULAR baseline - the SAME cells, driven by Poisson input tuned to the same mean firing
      rate - leaves complexity within +/-25% of the silent brain's.
  (c) broadcast >= 40% in BOTH baselines, which would show broadcast is a liveness test (anything firing across
      the central brain lights it) and not a workspace test.
  (d) after the fix, the tonic and irregular baselines score within 25% of each other, while isoflurane still
      scores <= 60% of awake. Judged here with one test the registered clause missed and should have had: does
      the clockwork brain stop outranking the AWAKE one? A rule only passes (d) if all three hold.
FALSIFIER: (b) fails - the irregular baseline ALSO raises complexity >= 2x. Then the baseline is a real
differentiation effect, the measure is fine, and the item becomes "give the brain an idle", not "fix the measure".

FIVE candidate fixes are measured here, all on the same runs, so the comparison is like for like (mind.RULE):
  shipped    Casali's test as the game ships it (the baseline to beat, not a fix)
  floor      floor the standard error at the Poisson shot noise the spike counts imply
  mineffect  also demand |mean| >= 2 spikes, so a one-spike difference cannot be "reliable"
  signflip   a permutation null over sign patterns in place of the t-test
  idle       the test unchanged, but every central neuron gets a faint Poisson background DURING the
             measurement (mind.IDLE_HZ), so the trials differ from one another at all. This is the falsifier's
             own branch - "give the brain an idle" - applied to measurement time rather than to the game.
The decisive question for a fix, and the one the within-25% clause misses: does the CLOCKWORK brain still
outrank the AWAKE one?

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\baseline.py        (3 cell draws x 3 seeds, ~10 min)

RESULT, 3 cell draws x 3 seeds (every figure quoted in mind.py and the README comes from a run of this
script; means below, and nine replicates of which three are independent for the silent and tonic rows -
nothing Poisson drives those, so only the cell draw can change them):
  (a) PASS 9/9. Tonic 0.425 against silent 0.149 - and against the AWAKE brain's 0.268 - at arousal 0.24 Hz.
      Five draws give 0.333 to 0.574 (2.2x to 3.8x), so the registered 2x bar was conservative, and the
      pilot's 0.636 is explained as draw choice rather than an implementation error.
  (b) FAIL 7/9, and the falsifier did NOT fire (it needed the Poisson control at >= 2x; it peaked at 1.53x).
      Splitting the rise against that control puts 93% of it on REGULARITY and 7% on the extra activity
      (97/90/88% by draw, 85% under the idle rule), so the failed clause is a +/-25% tolerance on a 0.018
      absolute base, not a direction test.
  (c) PASS 9/9. Broadcast 75% tonic and 79% Poisson against 42% awake: a liveness test, not a workspace test.
  (d) FAIL for all five rules. `idle` ties `mineffect` on tonic/awake and keeps more of the isoflurane signal - tonic 0.425 -> 0.312 against awake 0.268 -> 0.250,
      tonic/awake 1.59 -> 1.25, awake still 2.0x isoflurane - and it is what ships, but the clockwork brain
      still outranks the awake one.
The idle ships because real brains are never silent (Schaffer et al. 2023, Nat Commun 14:5572), so a model
resting at exactly rest is wrong about the biology whatever PCI does with it; the better ratios are
corroboration, not the reason. The sweep is the item's real conclusion: as IDLE_HZ goes 0 -> 1.5 Hz,
tonic/awake falls 1.38 -> 0.96 but awake/isoflurane falls 2.06 -> 1.38 with it, by as much. There is no sweet
spot, only a dial between killing the artefact and keeping the effect the measure exists to show, and a
tonic-below-awake reading was available at 1.5 Hz (still a (d) FAIL: isoflurane 72% of awake) and not taken. IDLE_HZ = 0.069 was calibrated against
an independent target: the background that leaves a silent brain at arousal ~0.07 Hz.
The three cleverer statistics are informative failures. `signflip` cannot help BY CONSTRUCTION: with
bit-identical trials the difference is reproducible under every sign pattern, so no resampling null sees
anything (0.425 -> 0.425). `mineffect` and `floor` scale artefact and signal down together (tonic/awake 1.24
and 1.26, both above 1), and `floor` lets isoflurane climb to 64% of awake. What the artefact really rests on
is in the SE=0 columns: before the idle, 100% of the tonic brain's surviving bins have a zero standard error,
and so do 67% of the AWAKE brain's and 97% of isoflurane's, at a median effect of exactly 1.00 spike. With the
idle it is 60/60/97%, so the test stays near vacuous and what the idle mostly changes is the NUMBER of
surviving bins. The shipped ordering therefore rests on bin count, which runs the safe way for the headline -
isoflurane's bins are the most SE=0-contaminated, so the true drop is if anything larger - and awake >
isoflurane survives every rule tested. See mind.py's header and Readme.md, "The science, and its limits".
"""
import random
import sys
import time

import numpy as np

import mind
from fastbrain import FastBrain, _seed, tonic_mv
from mind import Mind

SEEDS = [int(x) for x in sys.argv[1:]] or [4, 5, 6]
DRAWS = [1, 2, 25]                # three independent draws of the tonic cells: the artefact must not need one
NCELL, TONIC_HZ = 1000, 5.0       # 1,000 central cells (2.3% of the 44,076) pacing at 5 Hz
WARM = 40                         # 50 ms chunks run before each measurement (2 s)
RULES = ('shipped', 'floor', 'mineffect', 'signflip', 'idle')
COST = []                         # seconds per measurement, without and with the idle background
SWEEP_HZ = (0.0, 0.02, mind.IDLE_HZ, 0.2, 0.5, 1.5)   # the shipped IDLE_HZ is the only free parameter here:
SWEEP = {}                        # sweep it, so what it does and does not buy is on the record


def draw(m, k):
    return np.array(sorted(random.Random(k).sample(m.central.tolist(), NCELL)))


def setup(b, cells=None, bias_hz=0.0, drive_hz=0.0):
    """Put the brain in one baseline condition: silent, tonically biased, or Poisson-driven on the same cells."""
    b.rest()
    b.bias[:] = 0.0
    b.biased = np.array([], np.int64)
    if bias_hz:
        b.set_bias(cells, tonic_mv(bias_hz))
    b.targets = cells.astype(np.int64) if drive_hz else np.array([], np.int64)
    b.last_r = np.full(len(b.targets), float(drive_hz))


def warm(b, m, cells, chunks=WARM):
    """Run `chunks` x 50 ms and return (arousal Hz, broadcast, mean rate of `cells`) over the last 20 chunks."""
    rates = []
    for _ in range(chunks):
        rates.append(b.run(500, b.last_r) / 0.05)
    r = np.mean(rates[-20:], axis=0)
    return float(r[m.central].mean()), float((m.counts(np.flatnonzero(r)) > 0).mean()), float(r[cells].mean())


def score(m, b, seed):
    """Every rule's complexity from the same two runs, plus how vacuous the reliability test was."""
    t0 = time.time()
    d, u = m.trials(b.fork(), seed, want_u=True)
    t1 = time.time()
    di, _ = m.trials(b.fork(), seed, mind.IDLE_HZ)
    COST.append((t1 - t0, time.time() - t1))
    out = {r: mind.complexity(m.mask(d, u, r)) for r in RULES if r != 'idle'}
    out['idle'] = mind.complexity(m.mask(di, None, 'shipped'))
    for key, x in (('se0', d), ('se0_idle', di)):      # how much of the number rests on a zero standard error
        ok = m.mask(x, u, 'shipped')
        se = x.std(0, ddof=1)
        out[key] = float((se[ok] == 0).mean()) if ok.any() else 0.0
    ok = m.mask(d, u, 'shipped')
    out['med'] = float(np.median(np.abs(d.mean(0))[ok])) if ok.any() else 0.0
    return out


def sweep_at(m, b, seed, cond):
    for hz in SWEEP_HZ:
        d, _ = m.trials(b.fork(), seed, hz)
        SWEEP[cond, hz] = mind.complexity(m.mask(d, None, 'shipped'))


def row(rows, cond, k, seed, a, bc, hz, sc):
    rows.append(dict(cond=cond, draw=k, seed=seed, arousal=a, broadcast=bc, hz=hz, **sc))


def baselines(rows):
    for seed in SEEDS:
        b = FastBrain(seed=seed, fix_smell=True, wiring='il3LN6')
        b.live_start([])
        m = Mind(b)
        cells0 = draw(m, DRAWS[0])
        setup(b)
        a, bc, _ = warm(b, m, cells0)
        row(rows, 'silent', 0, seed, a, bc, 0.0, score(m, b, seed))
        if seed == SEEDS[0]:
            sweep_at(m, b, seed, 'silent')
        for k in DRAWS:
            t0, cells = time.time(), draw(m, k)
            setup(b, cells, bias_hz=TONIC_HZ)
            a, bc, tonic_hz = warm(b, m, cells)
            row(rows, 'tonic', k, seed, a, bc, tonic_hz, score(m, b, seed))
            if seed == SEEDS[0] and k == DRAWS[-1]:
                sweep_at(m, b, seed, 'tonic')
            _seed(seed * 100 + k)                     # the sweep above consumes RNG: reseed so it cannot move what follows
            lo, hi = 1.0, 3000.0                      # match the Poisson drive to the tonic cells' own firing rate
            for _ in range(7):
                mid = (lo * hi) ** 0.5
                setup(b, cells, drive_hz=mid)
                lo, hi = (mid, hi) if warm(b, m, cells, WARM)[2] < tonic_hz else (lo, mid)
            setup(b, cells, drive_hz=mid)
            a, bc, hz = warm(b, m, cells)
            assert abs(hz - tonic_hz) <= 0.1 * tonic_hz, (hz, tonic_hz)      # the control is only a control if matched
            row(rows, 'poisson', k, seed, a, bc, hz, score(m, b, seed))
            print(f'  seed {seed}, draw {k}: tonic {tonic_hz:.2f} Hz, matched Poisson {mid:.0f} Hz in -> '
                  f'{hz:.2f} Hz out ({time.time() - t0:.0f} s)', flush=True)
        del b, m


def game(rows):
    """The game's own brain: its idle (DN1a's 4 tonic cells, no stimulus), awake, and under isoflurane."""
    import sim as simmod
    b = FastBrain(seed=3, fix_smell=True, wiring='il3LN6')
    s = simmod.Sim(b)
    s.command({'cmd': 'scene', 'name': 'roam'})
    s.world.walking = False
    for i, label in enumerate(('game idle', 'awake', 'isoflurane')):
        _seed(1000 + i)                           # likewise: the awake sweep must not move the isoflurane warm-up
        if label == 'awake':
            for k in ('sugar_n', 'fruity_n'):
                s.command({'cmd': 'stim', 'name': k, 'mode': 'on'})
        if label == 'isoflurane':
            s.command({'cmd': 'drug', 'name': 'isoflurane'})
        for _ in range(WARM):
            s.step()
        for seed in SEEDS:
            row(rows, label, 0, seed, s.mind.val['arousal'], s.mind.val['broadcast'], float('nan'),
                score(s.mind, s.b, seed))
        if label != 'game idle':
            sweep_at(s.mind, s.b, SEEDS[0], label)


def spread():
    """Does the artefact need a lucky draw? Five draws, and the pilot's own condition (10% of central at 5 Hz)."""
    b = FastBrain(seed=SEEDS[0], fix_smell=True, wiring='il3LN6')
    b.live_start([])
    m = Mind(b)
    for k in (1, 2, 3, 25, 101):
        cells = draw(m, k)
        setup(b, cells, bias_hz=TONIC_HZ)
        a, bc, hz = warm(b, m, cells)
        d, u = m.trials(b.fork(), SEEDS[0], want_u=True)
        print(f'  draw {k:3d}: tonic PCI {mind.complexity(m.mask(d, u, "shipped")):.3f}, broadcast {100 * bc:.1f}%, '
              f'arousal {a:.2f} Hz', flush=True)
    cells = np.array(sorted(random.Random(25).sample(m.central.tolist(), round(0.1 * len(m.central)))))
    setup(b, cells, bias_hz=TONIC_HZ)
    a, bc, hz = warm(b, m, cells)
    d, u = m.trials(b.fork(), SEEDS[0], want_u=True)
    print(f'  the pilot\'s condition, {len(cells)} cells (10% of central) at 5 Hz: PCI '
          f'{mind.complexity(m.mask(d, u, "shipped")):.3f}, broadcast {100 * bc:.1f}%, arousal {a:.2f} Hz')


def main():
    rows = []
    t0 = time.time()
    baselines(rows)
    game(rows)
    conds = ('silent', 'tonic', 'poisson', 'game idle', 'awake', 'isoflurane')
    g = lambda cond, k: np.array([r[k] for r in rows if r['cond'] == cond])
    print(f'\nmeans over {len(DRAWS)} cell draws x {len(SEEDS)} seeds ({len(rows)} measurements, '
          f'{time.time() - t0:.0f} s)\n')
    print(f'{"condition":11s} {"arousal":>8s} {"broadcast":>10s} {"cells Hz":>9s} ' +
          ' '.join(f'{r:>10s}' for r in RULES) + f' {"SE=0":>6s} {"SE=0idle":>9s} {"med |m|":>8s}')
    for c in conds:
        print(f'{c:11s} {g(c, "arousal").mean():8.2f} {100 * g(c, "broadcast").mean():9.1f}% '
              f'{g(c, "hz").mean():9.2f} ' + ' '.join(f'{g(c, r).mean():10.3f}' for r in RULES) +
              f' {100 * g(c, "se0").mean():5.0f}% {100 * g(c, "se0_idle").mean():8.0f}% {g(c, "med").mean():8.2f}')
    print(f'\nper cell draw (mean over {len(SEEDS)} seeds), the two rules that matter:')
    print(f'{"draw":>6s} {"cells Hz":>9s} {"tonic shipped":>14s} {"poisson shipped":>16s} {"tonic idle":>11s} '
          f'{"poisson idle":>13s}')
    for k in DRAWS:
        h = lambda cond, key: np.mean([r[key] for r in rows if r['cond'] == cond and r['draw'] == k])
        print(f'{k:6d} {h("tonic", "hz"):9.2f} {h("tonic", "shipped"):14.3f} {h("poisson", "shipped"):16.3f} '
              f'{h("tonic", "idle"):11.3f} {h("poisson", "idle"):13.3f}')

    print('\nhow much of the tonic rise is REGULARITY (tonic - poisson) and how much is just more activity '
          '(poisson - silent)?')
    print(f'{"rule":9s} {"draw":>6s} {"silent":>7s} {"poisson":>8s} {"tonic":>7s} {"activity":>9s} '
          f'{"regularity":>11s} {"% regularity":>13s}')
    for rule in ('shipped', 'idle'):
        for k in list(DRAWS) + ['pooled']:
            sel = (lambda cond: np.mean([r[rule] for r in rows if r['cond'] == cond
                                         and (k == 'pooled' or cond == 'silent' or r['draw'] == k)]))
            si, po, to = sel('silent'), sel('poisson'), sel('tonic')      # silent has no draw: always pooled
            print(f'{rule:9s} {str(k):>6s} {si:7.3f} {po:8.3f} {to:7.3f} {po - si:9.3f} {to - po:11.3f} '
                  f'{100 * (to - po) / (to - si):12.0f}%')

    print(f'\nIDLE_HZ swept (seed {SEEDS[0]}, draw {DRAWS[-1]}; {mind.IDLE_HZ} Hz is what ships, and it was '
          f'calibrated against\nan independent target - arousal ~0.07 Hz on a silent brain - not against any '
          f'of these ratios)')
    print(f'{"IDLE_HZ":>8s} {"silent":>7s} {"tonic":>7s} {"awake":>7s} {"isoflurane":>11s} {"tonic/awake":>12s} '
          f'{"awake/iso":>10s}')
    for hz in SWEEP_HZ:
        si, to, aw, iso = (SWEEP[c, hz] for c in ('silent', 'tonic', 'awake', 'isoflurane'))
        print(f'{hz:8.3f} {si:7.3f} {to:7.3f} {aw:7.3f} {iso:11.3f} {to / aw:12.2f} {aw / iso:10.2f}'
              + ('   <- ships' if hz == mind.IDLE_HZ else ''))

    c = np.array(COST)
    win = mind.PCI_EVERY * 0.05                   # s of game time between submission slots (20 steps/s)
    period = win * np.ceil(c[:, 1].mean() / win)  # a slot is skipped while a measurement is still running
    print(f'\ncost of one measurement: {c[:, 1].mean() / c[:, 0].mean():.1f}x with the idle background '
          f'({c[:, 0].mean():.1f} s -> {c[:, 1].mean():.1f} s on this machine). At PCI_EVERY = {mind.PCI_EVERY} '
          f'({win:.0f} s) the complexity refreshes every {period:.0f} s and the background thread is busy '
          f'{100 * c[:, 1].mean() / period:.0f}% of the time (wall-clock cost against game time, real-time game).')
    print('\nhow much does the artefact depend on WHICH cells pace? (shipped rule, seed %d)' % SEEDS[0])
    spread()

    n = len(g('tonic', 'shipped'))
    sil, ton, poi = (g(c, 'shipped') for c in ('silent', 'tonic', 'poisson'))
    a_ok = int((ton >= 2 * np.repeat(sil, len(DRAWS))).sum())
    b_ok = int((np.abs(poi - np.repeat(sil, len(DRAWS))) <= 0.25 * np.repeat(sil, len(DRAWS))).sum())
    c_ok = int(((g('tonic', 'broadcast') >= 0.4) & (g('poisson', 'broadcast') >= 0.4)).sum())
    print(f'\nclauses over {len(DRAWS)} draws x {len(SEEDS)} seeds, of which {len(DRAWS)} are independent for '
          f'the silent and tonic rows:\n(nothing Poisson drives them, so the noise seed cannot change them - '
          f'only the cell draw can)')
    print(f'(a) tonic >= 2x silent:              {a_ok}/{n}  {"PASS" if a_ok == n else "FAIL"} '
          f'(weakest draw {(ton / np.repeat(sil, len(DRAWS))).min():.1f}x, strongest '
          f'{(ton / np.repeat(sil, len(DRAWS))).max():.1f}x)')
    reg = [(g('tonic', r).mean() - g('poisson', r).mean()) / (g('tonic', r).mean() - g('silent', r).mean())
           for r in ('shipped', 'idle')]
    print(f'(b) poisson within +/-25% of silent: {b_ok}/{n}  {"PASS" if b_ok == n else "FAIL"} '
          f'-- but {100 * reg[0]:.0f}% of the tonic rise is regularity and only {100 * (1 - reg[0]):.0f}% is the '
          f'extra activity\n    (under the idle rule {100 * reg[1]:.0f}%; (b) is a +/-25% tolerance on a '
          f'{g("poisson", "shipped").mean() - g("silent", "shipped").mean():.3f} absolute base, not a direction '
          f'test, and the\n    registered falsifier at >= 2x peaked at '
          f'{(poi / np.repeat(sil, len(DRAWS))).max():.2f}x)')
    print(f'(c) broadcast >= 40% in both:        {c_ok}/{n}  {"PASS" if c_ok == n else "FAIL"}')
    print('\n(d) per rule: do the two baselines agree, is isoflurane still low, and - the test (d) misses - does '
          'the clockwork brain stop outranking the awake one?')
    verdicts = {}
    for r in RULES:
        t, p, aw, iso, base = (g(c, r).mean() for c in ('tonic', 'poisson', 'awake', 'isoflurane', 'silent'))
        gap = abs(t - p) / max(t, p)                 # as a share of the LARGER of the two, as the clause reads
        ok = gap <= 0.25 and iso <= 0.6 * aw and t <= aw
        verdicts[r] = ok
        # POST-HOC, invented after the first fix failed and not part of the registered prediction: how much of
        # the awake signal a rule keeps per unit of artefact it removes.
        ratio = (aw - base) / (t - base) if abs(t - base) > 1e-9 else float('inf')
        print(f'  {r:10s} tonic {t:.3f} poisson {p:.3f} gap {100 * gap:4.0f}% | awake {aw:.3f} isoflurane '
              f'{iso:.3f} ({100 * iso / aw:.0f}%) | tonic/awake {t / aw:.2f} | {"PASS" if ok else "FAIL"}'
              f'   [post-hoc (awake-silent)/(tonic-silent) {ratio:.2f}]')
    d_ok = any(verdicts.values())
    print(f'(d) {"PASS" if d_ok else "FAIL"}: ' + (', '.join(k for k, v in verdicts.items() if v) + ' separates them'
          if d_ok else 'no rule tested separates them'))
    # the falsifier is "the irregular baseline ALSO doubles it", not "the irregular baseline moves at all"
    falsified = bool((poi >= 2 * np.repeat(sil, len(DRAWS))).all())
    best = min(RULES, key=lambda r: g('tonic', r).mean() / g('awake', r).mean())
    bt = g('tonic', best).mean() / g('awake', best).mean()
    st = g('tonic', 'shipped').mean() / g('awake', 'shipped').mean()
    verdict = ('FALSIFIED: the irregular baseline doubles it too, so this is differentiation' if falsified else
               'INCONCLUSIVE: the tonic baseline does not double the silent brain' if a_ok < n else
               'ARTEFACT CONFIRMED, FIXED BY ' + ','.join(k for k, v in verdicts.items() if v).upper() if d_ok else
               f'ARTEFACT CONFIRMED, NOT FIXED: {best} is the best of {len(RULES)} rules and only takes '
               f'tonic/awake {st:.2f} -> {bt:.2f}')
    print('VERDICT:', verdict)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    main()
