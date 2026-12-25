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

Measured (sugar and a smell on, `python sim.py`, seeds 1-3): complexity 0.29 awake, 0.13 under isoflurane, as
anaesthesia lowers PCI in animals; 0.15 with nothing driving it (experiments/baseline.py, 0.149). Broadcast 38%
awake, 8% under isoflurane, 0% with nothing driving it. Earlier, coarser
versions of the same method found sleep unchanged against awake, because the game's sleep only dims the senses,
and about twice the awake value under a seizure dose of picrotoxin, where the echo floods the disinhibited brain
(in people seizures lower PCI).

The complexity can be bought with REGULARITY, and the fix for it failed (experiments/baseline.py, seeds 4-6,
measured; all figures below are that script's). The reliability test is a bare t-test against THIS simulation's
trial-to-trial variance, and a brain with no Poisson input has none: the 12 trials come out bit-identical, the
standard error is 0, and any bin that differs by one spike passes for free. 1,000 central cells (2.5% of the
central brain) held at a regular 5 Hz by a bias current, with no sensory input at all, read complexity 0.369
against the silent brain's 0.149 - 2.5x - at an arousal of 0.13 Hz. The decisive control: the SAME cells at the
SAME mean rate (5.4-5.6 Hz) driven by Poisson input instead read 0.145, within 3% of silent. So the 2.5x was
regularity, not differentiation. Broadcast reads 72% tonic and 76% Poisson against 41% awake, which makes it
close to a liveness test, not a workspace test. Latent in the shipped game: its only tonic cells are DN1a's 4.
SE_FLOOR is the fix, measured and REJECTED: flooring the standard error at the shot noise the counts imply costs
more signal than artefact - (awake - silent) / (tonic - silent) falls from 0.63 to 0.27 (awake 0.288 -> 0.097,
silent 0.149 -> 0.084, tonic 0.369 -> 0.133) - and still ranks the clockwork brain above the awake one.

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
PCI_EVERY = 60                    # a new measurement starts on a multiple of 60 steps (3 s) once the last one ends
PCI_BINS, PCI_BIN = 12, 50        # 12 bins of 50 steps (5 ms) = 60 ms: the reliable echo is over by ~50 ms
TRIALS, T_CRIT = 12, 4.0          # noise seeds per measurement; t > 4 leaves ~0.2% false positive bins
ZAP = 300                         # central neurons zapped (a fixed set)
SE_FLOOR = False                  # floor the reliability test at Poisson shot noise (see perturb). Off: measured
                                  # and rejected, it costs more signal than artefact (experiments/baseline.py)
# awake reference values (sugar and the fruity smell on) and awake-minus-isoflurane differences, measured by
# self_check: calibration knobs
REF = {'arousal': 1.31, 'broadcast': 0.38, 'complexity': 0.29}
REF_DELTA = {'arousal': 1.12, 'broadcast': 0.30, 'complexity': 0.16}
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

    def perturb(self, base, seed):
        """TRIALS paired runs from the same moment: zapped and unzapped copies, 5 ms at a time, with the same
        noise within a pair and new noise for each pair. A group and bin responds when the mean of (zapped -
        unzapped) spike counts is beyond trial-to-trial noise (|mean| > T_CRIT standard errors); that binary
        groups x time matrix goes to complexity()."""
        d = np.zeros((TRIALS, self.ng, PCI_BINS))
        u = np.zeros((TRIALS, self.ng, PCI_BINS))
        for k in range(TRIALS):
            a, z = base.fork(weights=False), base.fork(weights=False)
            z.kick(self.zap, 20.0)
            for t in range(PCI_BINS):
                _seed(seed * 10000 + k * 100 + t)
                ca = self.counts(np.flatnonzero(a.run(PCI_BIN, a.last_r)))
                _seed(seed * 10000 + k * 100 + t)
                d[k, :, t] = self.counts(np.flatnonzero(z.run(PCI_BIN, z.last_r))) - ca
                u[k, :, t] = ca
        m, se = d.mean(0), d.std(0, ddof=1) / math.sqrt(TRIALS)
        if SE_FLOOR:
            # Casali's reliability test assumes the brain's own noise. This one has none to spare: with no Poisson
            # input the TRIALS runs are bit-identical, the standard error is 0, and a one-spike difference passes
            # for free - so regular pacemakers buy complexity without doing anything (experiments/baseline.py).
            # Floor the standard error at the shot noise the counts themselves imply: two Poisson counts with means
            # ca and ca+m differ with variance 2*ca+m, so SE >= sqrt(max(2*ca+m, 1)/TRIALS). Spikes in a real brain
            # are about Poisson; a noiseless clock is an artefact of the simulation, not evidence of reliability.
            se = np.maximum(se, np.sqrt(np.maximum(2 * u.mean(0) + m, 1.0) / TRIALS))
        return complexity((m != 0) & (np.abs(m) > T_CRIT * se))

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
