"""Item 25: can the complexity number (mind.py's PCI) be bought with REGULARITY alone?

mind.py scores perturbational complexity after Casali et al. 2013 (Sci Transl Med 5:198ra105): zap 300 fixed
central neurons in copies of the live brain, average (zapped - unzapped) over TRIALS noise seeds per group and
5 ms bin, keep a bin when |mean| > T_CRIT * standard error, and compress that binary matrix. The reliability
test is a bare one-sample t-test against the TRIAL-TO-TRIAL variance of this simulation. A simulated brain with
no Poisson input has NO trial-to-trial variance: the 12 trials are bit-identical, the standard error is 0, and
every bin that differs by a single spike passes the test for free. So a brain full of regular pacemakers should
score high without doing anything interesting - the number would measure clockwork, not differentiation.

PREDICTION, registered before measuring (seeds 4, 5, 6; each clause 3/3 unless stated):
  (a) a TONIC baseline - a steady bias current on >= 1,000 central cells, firing them regularly at 5 Hz, with no
      sensory input at all - raises complexity to >= 2x the silent brain's.
  (b) the MATCHED IRREGULAR baseline - the SAME cells, driven by Poisson input tuned to the same mean firing
      rate - leaves complexity within +/-25% of the silent brain's.
  (c) broadcast >= 40% in BOTH baselines, which would show broadcast is a liveness test (anything firing across
      the central brain lights it) and not a workspace test.
  (d) after the fix (mind.SE_FLOOR: floor the standard error at the Poisson shot noise the spike counts imply,
      so a noiseless pacemaker cannot be "reliable" for free), the tonic and irregular baselines score within
      25% of each other, while isoflurane still scores <= 60% of awake.
FALSIFIER: (b) fails - the irregular baseline ALSO raises complexity >= 2x. Then the baseline is a real
differentiation effect, the measure is fine, and the item becomes "give the brain an idle", not "fix the measure".

Both rules are measured on the same runs: SE_FLOOR off reproduces the shipped number, on is the fix.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\baseline.py        (seeds; ~30 min)

RESULT (seeds 4-6, means; the table below is this script's output): the artefact is real and the fix failed.
(a) PASS 3/3: tonic 0.369 against silent 0.149, 2.5x, at arousal 0.13 Hz - above the awake brain's 0.288.
(b) PASS 3/3: the matched Poisson control reads 0.145, within 3% of silent, so the 2.5x was regularity.
(c) PASS 3/3: broadcast 72% tonic, 76% Poisson, against 41% awake - a liveness test, not a workspace test.
(d) FAIL: with the floor, tonic 0.133 vs Poisson 0.081 (64% apart, not 25%), and isoflurane 0.067 is 69% of
    awake 0.097, not <= 60%. The floor crushes the signal harder than the artefact - (awake - silent) /
    (tonic - silent) falls from 0.63 to 0.27 - and the clockwork brain still outranks the awake one. So
    SE_FLOOR ships OFF, the measure is unchanged, and the artefact is documented instead of tuned away.
Latent in the shipped game: its only tonic cells are DN1a's 4. The isoflurane result was measured with no
tonic cells at all and stands. See Readme.md, "The science, and its limits".
"""
import random
import sys
import time

import numpy as np

import mind
from fastbrain import FastBrain, tonic_mv
from mind import Mind

SEEDS = [int(x) for x in sys.argv[1:]] or [4, 5, 6]
NCELL, TONIC_HZ = 1000, 5.0       # 1,000 central cells (~2.5% of the central brain) pacing at 5 Hz
WARM = 40                         # 50 ms chunks run before each measurement (2 s)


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
    """Run `chunks` x 50 ms and return (arousal Hz, broadcast, mean rate of `cells`) over the last second."""
    rates = []
    for _ in range(chunks):
        rates.append(b.run(500, b.last_r) / 0.05)
    r = np.mean(rates[-20:], axis=0)
    return float(r[m.central].mean()), float((m.counts(np.flatnonzero(r)) > 0).mean()), float(r[cells].mean())


def both_rules(m, b, seed):
    """complexity with the shipped t-test and with the shot-noise floor, from the same brain state."""
    out = []
    for floor in (False, True):
        mind.SE_FLOOR = floor
        out.append(m.perturb(b.fork(), seed))
    return out


def main():
    rng = random.Random(25)
    rows = []
    for seed in SEEDS:
        t0 = time.time()
        b = FastBrain(seed=seed, fix_smell=True, wiring='il3LN6')
        b.live_start([])
        m = Mind(b)
        cells = np.array(sorted(rng.sample(m.central.tolist(), NCELL))) if seed == SEEDS[0] else cells
        setup(b)
        a, bc, ch = warm(b, m, cells)
        rows.append(('silent', seed, a, bc, ch, *both_rules(m, b, seed)))
        setup(b, cells, bias_hz=TONIC_HZ)
        a, bc, tonic_hz = warm(b, m, cells)
        rows.append(('tonic', seed, a, bc, tonic_hz, *both_rules(m, b, seed)))
        # match the Poisson drive to the tonic condition's own firing rate (bisection on the input rate)
        lo, hi = 1.0, 3000.0
        for _ in range(7):
            mid = (lo * hi) ** 0.5
            setup(b, cells, drive_hz=mid)
            hz = warm(b, m, cells, 12)[2]
            lo, hi = (mid, hi) if hz < tonic_hz else (lo, mid)
        setup(b, cells, drive_hz=mid)
        a, bc, ch = warm(b, m, cells)
        rows.append(('poisson', seed, a, bc, ch, *both_rules(m, b, seed)))
        print(f'  seed {seed}: matched Poisson drive {mid:.0f} Hz -> {ch:.2f} Hz vs tonic {tonic_hz:.2f} Hz '
              f'({time.time() - t0:.0f} s)', flush=True)
        del b, m

    # awake and isoflurane, the README's headline pair, on the game's own brain (sugar and the fruity smell on)
    import sim as simmod
    b = FastBrain(seed=3, fix_smell=True, wiring='il3LN6')
    s = simmod.Sim(b)
    s.command({'cmd': 'scene', 'name': 'roam'})
    s.world.walking = False
    for k in ('sugar_n', 'fruity_n'):
        s.command({'cmd': 'stim', 'name': k, 'mode': 'on'})
    for label in ('awake', 'isoflurane'):
        if label == 'isoflurane':
            s.command({'cmd': 'drug', 'name': 'isoflurane'})
        for _ in range(WARM):
            s.step()
        for seed in SEEDS:
            rows.append((label, seed, s.mind.val['arousal'], s.mind.val['broadcast'], float('nan'),
                         *both_rules(s.mind, s.b, seed)))

    print(f'\n{"condition":10s} {"seed":>4s} {"arousal":>8s} {"broadcast":>10s} {"cells Hz":>9s} '
          f'{"PCI now":>8s} {"PCI fixed":>10s}')
    for name, seed, a, bc, ch, c0, c1 in rows:
        print(f'{name:10s} {seed:4d} {a:8.2f} {100 * bc:9.1f}% {ch:9.2f} {c0:8.3f} {c1:10.3f}')
    g = lambda name, i: np.array([r[i] for r in rows if r[0] == name])
    print(f'\n{"condition":10s} {"arousal":>8s} {"broadcast":>10s} {"PCI now":>8s} {"PCI fixed":>10s}  (means)')
    for name in ('silent', 'tonic', 'poisson', 'awake', 'isoflurane'):
        print(f'{name:10s} {g(name, 2).mean():8.2f} {100 * g(name, 3).mean():9.1f}% '
              f'{g(name, 5).mean():8.3f} {g(name, 6).mean():10.3f}')

    sil, ton, poi = (g(n, 5) for n in ('silent', 'tonic', 'poisson'))
    a_ok = int((ton >= 2 * sil).sum())
    b_ok = int((np.abs(poi - sil) <= 0.25 * sil).sum())
    c_ok = int(((g('tonic', 3) >= 0.4) & (g('poisson', 3) >= 0.4)).sum())
    tf, pf, aw, iso = (g(n, 6) for n in ('tonic', 'poisson', 'awake', 'isoflurane'))
    d_ok = (np.abs(tf - pf) <= 0.25 * np.maximum(tf, pf)).all() and iso.mean() <= 0.6 * aw.mean()
    n = len(SEEDS)
    print(f'\n(a) tonic >= 2x silent:            {a_ok}/{n}  {"PASS" if a_ok == n else "FAIL"}')
    print(f'(b) poisson within +/-25% of silent: {b_ok}/{n}  {"PASS" if b_ok == n else "FAIL"}')
    print(f'(c) broadcast >= 40% in both:        {c_ok}/{n}  {"PASS" if c_ok == n else "FAIL"}')
    print(f'(d) fixed: tonic ~ poisson within 25% and isoflurane <= 60% of awake: '
          f'{"PASS" if d_ok else "FAIL"}  (iso {iso.mean():.3f} vs awake {aw.mean():.3f})')
    # is the floor worth shipping? signal (awake - silent) against artefact (tonic - silent), under each rule
    for i, rule in ((5, 'shipped t-test'), (6, 'shot-noise floor')):
        s_, a_, t_ = (g(n, i).mean() for n in ('silent', 'awake', 'tonic'))
        print(f'    signal/artefact, {rule:16s}: (awake {a_:.3f} - silent {s_:.3f}) / (tonic {t_:.3f} - silent) '
              f'= {(a_ - s_) / (t_ - s_):.2f}')
    verdict = ('ARTEFACT CONFIRMED, FIX WORKS' if a_ok == n and b_ok == n and d_ok else
               'ARTEFACT CONFIRMED, FIX DOES NOT SEPARATE THEM' if a_ok == n and b_ok == n else
               'FALSIFIED: the irregular baseline raises it too' if a_ok == n and (poi >= 2 * sil).all() else
               'INCONCLUSIVE')
    print('VERDICT:', verdict)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    main()
