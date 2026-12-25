"""Its mind: signatures that track conscious state in animals, measured on the live brain.

None of these measures consciousness, and none is validated in insects, let alone in a connectome model.
Each is shown with a confidence score (0-100%) that says how much to trust it:

    confidence = 100 * G^0.35 * R^0.30 * V^0.35        (a weighted geometric mean: any weak factor pulls it down)

    G  grounding: how directly it comes from the wiring. A statistic of the simulated spikes 0.75; when an added
       rule (a drug's gain, the sleep rule) shapes it 0.5; an interpretation ("conscious-like") 0.25.
    R  reliability: 1 - 2 * standard error over its recent values / the awake-minus-anaesthetised difference it is
       meant to detect (REF_DELTA, measured by the self-test). Noise is judged on the scale of the effect.
    V  validation: how well the measure tracks conscious state in real animals (literature), times 0.7 because the
       evidence comes from EEG or field potentials and here it runs on simulated spikes.

The measures, all over the central brain (optic lobes and sensory neurons left out, so the input itself isn't
counted as mind), pooled into about 420 areas: one hemilineage (neurons born from one stem cell, Ito & Lee
annotations) on one side, or the cell class for neurons with no hemilineage. Cell classes alone gave 46 areas;
the finer split separates awake from anaesthetised better (complexity -55% instead of -37%) and more steadily.
Six fallback areas (e.g. all visual projection neurons on one side) still lump ~7,600 neurons together.
  arousal          mean firing rate (context: tracks arousal, not consciousness)
  broadcast        fraction of groups active together in 50 ms (global workspace idea; no insect evidence)
  complexity       perturbational complexity, after the PCI of Casali et al. 2013: zap a fixed set of central
                   neurons in copies of the live brain and compress the pattern of where they reliably answer,
                   groups x 5 ms bins over 60 ms. High when the echo spreads widely AND differently across
                   groups; low when it dies out or every group does the same.
                   The network is chaotic: one extra spike changes later activity in most active groups within
                   about 75 ms, in random directions (measured). So, as in Casali's method, the response is the
                   average over TRIALS noise seeds of (zapped - unzapped, same seed) per group and bin, and a
                   bin counts only if that average is far beyond trial-to-trial noise (t > 4); chaos averages
                   out. The reliable echo lasts about 50 ms. Unlike Casali's PCI the complexity is not divided
                   by the entropy of the response: that division scores a sparse response as random, and the
                   few false positives left dominated it (measured), so validation is weighted lower (V 0.45).

Measured (sugar and a smell on, `python sim.py` seeds 1-3, under RULE 'idle'): complexity 0.27 awake, 0.14
under isoflurane - roughly halved, as anaesthesia lowers PCI in animals - broadcast 38% and 8%, arousal 1.31
and 0.19 Hz. Over experiments/baseline.py's 3 draws x 3 seeds the same pair reads 0.250 and 0.126 under the
idle rule (0.268 and 0.128 without it), with broadcast 42% and 9%; a brain with nothing driving it at all
reads 0.145, broadcast 0%, and the game's own idle (DN1a's 4 tonic cells, no stimulus) 0.157 and 5.2%.
Earlier, coarser
versions of the same method found sleep unchanged against awake, because the game's sleep only dims the senses,
and about twice the awake value under a seizure dose of picrotoxin, where the echo floods the disinhibited brain
(in people seizures lower PCI).

The complexity can be bought with REGULARITY. The numbers below are all experiments/baseline.py's (3 cell draws
x 3 seeds), where the whole argument is laid out.
  The hole. The reliability test is a bare t-test against THIS simulation's trial-to-trial variance, and a brain
  with no Poisson input has none: the 12 trials come out bit-identical, the standard error is 0, and any bin
  that differs by one spike passes for free. It is not a corner case. BEFORE the idle, 100% of the tonic brain's
  surviving bins had SE = 0, and so did 67% of the AWAKE brain's and 97% of isoflurane's, at a median effect of
  exactly 1.00 spike in every condition. WITH the idle shipped it is 60% tonic, 60% awake, 97% isoflurane, 94%
  silent: the idle leaves the test nearly as vacuous as it found it, so most of what it changes is the NUMBER of
  surviving bins, not their reliability. That is also what carries the awake-vs-anaesthetised ordering, and it
  runs the safe way for the headline - isoflurane's bins are the most SE = 0-contaminated, so the true drop is
  if anything larger - with awake > isoflurane under every rule tested (shipped 0.268/0.128, floor 0.106/0.067,
  mineffect 0.121/0.071, signflip 0.227/0.126, idle 0.250/0.126).
  The artefact. 1,000 central cells (2.3% of the 44,076) held at a regular 5 Hz by a bias current, with no
  sensory input at all, read complexity 0.425 against the silent brain's 0.149 and the AWAKE brain's 0.268, at
  an arousal of 0.24 Hz. Over five draws of those cells it is 0.333 to 0.574 (2.2x to 3.8x silent), so it needs
  no lucky draw. Splitting the rise against the rate-matched Poisson control (the same cells, 6.13 Hz tonic vs
  6.28 Hz Poisson) puts 93% of it on REGULARITY and 7% on the extra activity (97/90/88% by draw; 85% under
  the idle rule). Broadcast reads 75% tonic and 79% Poisson against 42% awake: a liveness test.
  Why the idle ships, and it is not the leaderboard. Real brains are never silent (Schaffer et al. 2023, Nat
  Commun 14:5572); a model whose neurons sit at exactly rest until something pokes them is WRONG about the
  biology, whatever PCI then does with it. RULE 'idle' gives every central neuron a faint Poisson background
  for the length of a measurement, so the trials differ at all. That it also helps the number is corroboration,
  not the reason: tonic 0.425 -> 0.312 against awake 0.268 -> 0.250, so tonic/awake 1.59 -> 1.25, with awake
  still 2.0x isoflurane, for 4.8x the compute (see PCI_EVERY). The clockwork brain still outranks the awake one.
  IDLE_HZ is the only free parameter here and it was calibrated against an INDEPENDENT target - the background
  that leaves a silent brain at arousal ~0.07 Hz - never against any of these ratios. Swept (seed 4, draw 25):
  0.0 -> tonic/awake 1.38, awake/isoflurane 2.06; 0.02 -> 1.33, 2.02; 0.069 (ships) -> 1.20, 1.96; 0.2 -> 1.09,
  1.82; 0.5 -> 1.09, 1.53; 1.5 -> 0.96, 1.38. Both fall together (by ~30% each over the sweep): there
  is no sweet spot, only a dial between killing the artefact and keeping the effect the measure exists to show.
  A headline-looking fix was available - at 1.5 Hz the clockwork brain drops below the awake one (0.96) - and
  was not taken: isoflurane rises to 72% of awake there, so (d) still fails (one seed, one draw).
  The three rules that failed, and why they are worth keeping. 'signflip' (a permutation null) cannot work BY
  CONSTRUCTION - with bit-identical trials the difference is reproducible under every sign pattern, so the null
  sees nothing: 0.425 -> 0.425. 'floor' (shot-noise floor on SE) and 'mineffect' (|mean| >= 2 spikes) scale
  signal and artefact down together: tonic/awake 1.26 and 1.24, both still above 1, and 'floor' costs so much
  signal that isoflurane climbs to 64% of awake. 'mineffect' ties 'idle' on tonic/awake (1.24 vs 1.25); 'idle'
  keeps more of the anaesthesia signal (isoflurane 50% of awake vs 59%).

Tried and not used (the model can't support them):
  sleep-like brain state  driving the putative sleep neurons (dorsal fan-shaped body FB6*/FB7*, 139 cells; ER5;
                          ExR1 helicon cells) at 100-150 Hz leaves complexity within noise and raises activity a
                          little. Real sleep works through neuromodulation, which this model doesn't have.
  ignition                global workspace theory predicts all-or-none recruitment as a stimulus strengthens.
                          Sugar, looming and bitter recruit areas gradually (5 to 150 Hz); only a smell jumps,
                          likely the antennal-lobe runaway (philshiu/Drosophila_brain_model#11), not noticing.
  sense of heading        the central-complex compass (EPG ring attractor) stays at 0 Hz for every game input:
                          its landmark (ring) neurons are all GABA, so they can only inhibit, and real EPGs fire
                          on their own, which model neurons don't. EPG wires onto PEN_a, but ExR6 (driven by the
                          same EPGs) and GLNO inhibit PEN_a ~2.5-2.8x harder, so PEN_a stays at 0 Hz. PEN_b
                          excites EPGs too and fires in the kicked wedge, yet a kicked bump is gone within 60 ms
                          in every condition. Silencing ExR6/GLNO frees PEN_a, but the whole ring fires instead
                          of a bump (experiments/compass.py). A heading readout would only echo the heading fed in.
  differentiation         spontaneous Lempel-Ziv complexity of the areas' activity (Schartner et al. 2015) sat at
                          the level of shuffled noise in every state, because the Poisson input dominates it.
"""
import math
import random
from collections import deque
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from brain import super_classes, annotation
from fastbrain import _jit, _seed, njit

CENTRAL = ('central', 'descending', 'ascending', 'visual_projection', 'visual_centrifugal', 'endocrine', 'motor')
PCI_EVERY = 120                   # a new measurement starts on a multiple of 120 steps (6 s) once the last one
                                  # ends. It was 60: with RULE 'idle' a measurement (~6 s wall clock on an
                                  # idle machine, more under load) outlasts the 3 s window, so slots were
                                  # skipped anyway. At 120 the Mind tab's complexity refreshes every 6-12 s
                                  # depending on load, and the thread is still busy most of the time
                                  # (baseline.py prints both: 96% at 6 s on the run quoted here).
PCI_BINS, PCI_BIN = 12, 50        # 12 bins of 50 steps (5 ms) = 60 ms: the reliable echo is over by ~50 ms
TRIALS, T_CRIT = 12, 4.0          # noise seeds per measurement; t > 4 leaves ~0.2% false positive bins
ZAP = 300                         # central neurons zapped (a fixed set)
RULE = 'idle'                     # which bins count as a response (see mask), and whether the measurement runs
                                  # against an idle background. 'idle' halves the regularity artefact and costs
                                  # 6.1 s a measurement against 1.3 s; the other four are kept because
                                  # experiments/baseline.py measures all five and they are informative failures.
IDLE_HZ = 0.069                   # RULE 'idle': background Poisson per central cell DURING a measurement only,
                                  # so the trials differ from one another at all (arousal ~0.07 Hz, calibrated)
MIN_SPIKES, PERMS = 2.0, 1000     # RULE 'mineffect' threshold; RULE 'signflip' sign patterns
# awake reference values (sugar and the fruity smell on) and awake-minus-isoflurane differences, measured by
# self_check: calibration knobs
REF = {'arousal': 1.31, 'broadcast': 0.38, 'complexity': 0.27}
REF_DELTA = {'arousal': 1.12, 'broadcast': 0.30, 'complexity': 0.13}
V = {'arousal': 0.3, 'broadcast': 0.2, 'complexity': 0.45}
INFO = {
    'arousal': ('Arousal', 'Hz', 'mean firing of its central brain: how roused it is, not whether it is aware'),
    'broadcast': ('Broadcast', '%', 'share of its brain areas active together: the global workspace idea'),
    'complexity': ('Complexity (PCI)', '', 'zap its brain: does the echo spread widely and differently? (as used '
                   'to tell awake from anaesthetised people)'),
}


@_jit
def lz76(s):
    """Lempel-Ziv 1976 complexity (number of phrases) of a 0/1 array, Kaspar & Schuster 1987."""
    n = s.shape[0]
    if n < 2:
        return n
    c, l, i, k, kmax = 1, 1, 0, 1, 1
    while True:
        if s[i + k - 1] == s[l + k - 1]:
            k += 1
            if l + k > n:
                c += 1
                break
        else:
            if k > kmax:
                kmax = k
            i += 1
            if i == l:
                c += 1
                l += kmax
                if l + 1 > n:
                    break
                i, k, kmax = 0, 1, 1
            else:
                k = 1
    return c


def complexity(m):
    """LZ complexity of the binary response matrix (groups x time, read time by time), scaled so a random
    matrix of 1s and 0s in equal parts scores about 1: c * log2(L) / L. 0 = no response."""
    s = m.T.ravel().astype(np.uint8)
    return float(lz76(s) * math.log2(len(s)) / len(s)) if s.any() else 0.0


def confidence(g, r, v):
    return round(100 * g ** 0.35 * max(r, 1e-3) ** 0.30 * (0.7 * v) ** 0.35)


class Mind:
    def __init__(self, brain):
        self.b = brain
        sc = super_classes(brain.ids)
        cls = annotation(brain.ids, 'cell_class')
        hl = annotation(brain.ids, 'ito_lee_hemilineage')                 # developmental lineage: ~420 areas
        key = np.array([f'{h if h not in ("", "putative_primary") else c or s}|{side}'
                        for h, c, s, side in zip(hl, cls, sc, brain.side)])
        central = np.isin(sc, CENTRAL)
        names, gid = np.unique(key[central], return_inverse=True)
        size = np.bincount(gid)
        keep = size >= 5
        remap = np.full(len(names), -1)
        remap[keep] = np.arange(keep.sum())
        self.gid = np.full(brain.n, -1)
        self.gid[np.flatnonzero(central)] = remap[gid]
        self.ng = int(keep.sum())
        self.gsize = size[keep]
        self.central = np.flatnonzero(self.gid >= 0)
        self.zap = np.array(sorted(random.Random(7).sample(self.central.tolist(), ZAP)))
        self.hist = {k: deque(maxlen=20) for k in INFO}
        self.val = {k: 0.0 for k in INFO}
        self.pool = ThreadPoolExecutor(1) if njit is not None else None   # Android: no background perturbation
        self.job, self.n = None, 0

    def counts(self, fired):
        g = self.gid[fired]
        return np.bincount(g[g >= 0], minlength=self.ng)

    def trials(self, base, seed, bg=0.0, want_u=False):
        """TRIALS paired runs from the same moment: zapped and unzapped copies, 5 ms at a time, with the same
        noise within a pair and new noise for each pair. Returns (zapped - unzapped) spike counts per trial,
        group and bin, and (when want_u) the unzapped counts. bg: Hz of independent Poisson on every central
        neuron for the length of the measurement - the idle the model otherwise lacks."""
        if bg:
            base = base.fork(weights=False)
            idle = np.setdiff1d(self.central, base.targets)      # cells already driven keep their own input
            base.targets = np.concatenate([base.targets, idle])
            base.last_r = np.concatenate([base.last_r, np.full(len(idle), float(bg))])
        d = np.zeros((TRIALS, self.ng, PCI_BINS))
        u = np.zeros((TRIALS, self.ng, PCI_BINS)) if want_u else None
        for k in range(TRIALS):
            a, z = base.fork(weights=False), base.fork(weights=False)
            z.kick(self.zap, 20.0)
            for t in range(PCI_BINS):
                _seed(seed * 10000 + k * 100 + t)
                ca = self.counts(np.flatnonzero(a.run(PCI_BIN, a.last_r)))
                _seed(seed * 10000 + k * 100 + t)
                d[k, :, t] = self.counts(np.flatnonzero(z.run(PCI_BIN, z.last_r))) - ca
                if want_u:
                    u[k, :, t] = ca
        return d, u

    def mask(self, d, u=None, rule=None):
        """Which group and bin counts as a response. 'shipped' is Casali's test: the mean of (zapped - unzapped)
        is beyond the trial-to-trial noise (|mean| > T_CRIT standard errors). That test is near-vacuous here,
        because with no Poisson input the TRIALS runs come out bit-identical, the standard error is 0, and a
        one-spike difference passes for free - which is how regular pacemakers buy complexity. The rules below
        are the four answers to that which experiments/baseline.py measured; only 'idle' (noise in trials(),
        this test unchanged) works, and the other three are kept because they are informative failures."""
        rule = RULE if rule is None else rule
        m, se = d.mean(0), d.std(0, ddof=1) / math.sqrt(TRIALS)
        if rule == 'floor':
            # floor the standard error at the shot noise the counts imply: two Poisson counts with means ca and
            # ca+m differ with variance 2*ca+m. Rejected: it costs more signal than artefact.
            se = np.maximum(se, np.sqrt(np.maximum(2 * u.mean(0) + m, 1.0) / TRIALS))
        ok = (m != 0) & (np.abs(m) > T_CRIT * se)
        if rule == 'mineffect':                      # also demand a real effect, not just a reliable one
            ok &= np.abs(m) >= MIN_SPIKES
        if rule == 'signflip':                       # a permutation null over sign patterns in place of the t-test
            sg = np.random.default_rng(0).choice([-1.0, 1.0], (PERMS, TRIALS))
            null = np.abs(sg @ d.reshape(TRIALS, -1) / TRIALS)
            ok = (m != 0) & (np.abs(m).ravel() > np.quantile(null, 1 - 2 / PERMS, axis=0)).reshape(m.shape)
        return ok

    def perturb(self, base, seed):
        """One complexity measurement under RULE: run the trials, mark the reliable bins, compress them."""
        d, u = self.trials(base, seed, IDLE_HZ if RULE == 'idle' else 0.0, want_u=RULE == 'floor')
        return complexity(self.mask(d, u))

    def step(self, rates, drugged=False, asleep=False):
        """Update every measure from this 50 ms of rates; returns the state for the game."""
        fired = np.flatnonzero(rates)
        c = self.counts(fired)
        v = self.val
        v['arousal'] = float(rates[self.central].mean())                 # Hz, averaged over every central neuron
        v['broadcast'] = float((c > 0).mean())
        self.n += 1
        if self.job is not None and self.job.done():
            try:
                v['complexity'] = self.job.result()
                self.hist['complexity'].append(v['complexity'])
            except Exception as e:                                      # a failed measurement mustn't stop the game
                print('mind: perturbation failed:', e, flush=True)
            self.job = None
        if self.pool and self.job is None and self.n % PCI_EVERY == 20 and hasattr(self.b, 'fork'):   # first at 1 s
            self.job = self.pool.submit(self.perturb, self.b.fork(), self.n)
        for k in ('arousal', 'broadcast'):
            self.hist[k].append(v[k])
        return self.state(drugged, asleep)

    def state(self, drugged=False, asleep=False):
        g = 0.5 if drugged or asleep else 0.75                           # added rules shape what it sees
        out, rel = [], []
        for k, (name, unit, what) in INFO.items():
            if k == 'complexity' and not (self.pool and self.hist[k]):       # not measured (yet) on this device
                continue
            h = np.array(self.hist[k])
            r = 0.3 if len(h) < 3 else float(np.clip(1 - 2 * h.std() / math.sqrt(len(h)) / REF_DELTA[k], 0, 1))
            rel.append(r)
            shown = self.val[k] * (100 if unit == '%' else 1)
            out.append({'key': k, 'name': name, 'value': round(shown, 3), 'unit': unit,
                        'level': round(min(1.5, self.val[k] / REF[k]), 3), 'conf': confidence(g, r, V[k]),
                        'what': what})
        # the headline: how close broadcast and complexity are to the awake reference. An interpretation (G 0.25),
        # so its confidence stays low by construction.
        keys = ['broadcast'] + ['complexity'] * bool(self.pool)
        lv = [min(1.2, self.val[k] / REF[k]) for k in keys]
        waiting = self.pool and not self.hist['complexity']               # no complexity yet: no index yet
        conf = confidence(0.25, float(np.mean(rel[1:])), float(np.mean([V[k] for k in keys])))
        return {'index': None if waiting else round(100 * float(np.mean(lv))), 'index_conf': conf,
                'label': self.label(lv, asleep), 'metrics': out}

    def label(self, lv, asleep=False):
        if not self.pool:
            return 'complexity is not measured on this device; broadcast only'
        if not self.hist['complexity']:
            return 'measuring: the first zaps take a few seconds'
        a = self.val['arousal'] / REF['arousal']
        if a > 10:
            return 'flooded: activity everywhere at once (seizure-like)'
        if a < 0.1:
            return 'quiet: little is reaching its central brain'
        if lv[1] < 0.7:
            return 'low complexity: the echo of a zap fades, as in an anaesthetised brain'
        if asleep:
            return ('asleep, by the sleep rule: its senses are dimmed, but this model has no sleep-like brain state '
                    '(driving its sleep neurons does not lower complexity)')
        return 'awake-like: varied activity that spreads and differs'
