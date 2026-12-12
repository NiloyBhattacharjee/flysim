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
counted as mind), pooled into groups of one cell class on one side:
  arousal          mean firing rate (context: tracks arousal, not consciousness)
  broadcast        fraction of groups active together in 50 ms (global workspace idea; no insect evidence)
  complexity       perturbational complexity (PCI, Casali et al. 2013): zap a fixed set of central neurons in a
                   copy of the live brain, run it twice with identical noise, and compress the pattern of
                   differences the zap made, groups x 5 ms bins over 300 ms. High when the response spreads
                   widely AND differently across groups; low when it dies out or every group does the same.

Measured by self_check (sugar and a smell on): isoflurane lowers complexity by about a quarter, as in
anaesthetised animals; the game's sleep leaves it unchanged, because sleep here only dims the senses; a seizure
dose of picrotoxin doesn't lower it, unlike in people. Spontaneous Lempel-Ziv differentiation (Schartner et al.
2015) was tried and dropped: it sat at the level of shuffled noise in every state, because the Poisson input
dominates it.
"""
import math
import random
from collections import deque
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from brain import super_classes, annotation
from fastbrain import _jit, _seed, njit

CENTRAL = ('central', 'descending', 'ascending', 'visual_projection', 'visual_centrifugal', 'endocrine', 'motor')
PCI_EVERY = 60                    # steps between perturbation measurements (3 s)
PCI_BINS, PCI_BIN = 60, 50        # 60 bins of 50 steps (5 ms) = 300 ms
ZAP = 300                         # central neurons zapped (a fixed set)
# awake reference values (sugar and the fruity smell on) and awake-minus-isoflurane differences, measured by
# self_check: calibration knobs
REF = {'arousal': 1.5, 'broadcast': 0.65, 'complexity': 0.74}
REF_DELTA = {'arousal': 1.3, 'broadcast': 0.32, 'complexity': 0.14}
V = {'arousal': 0.3, 'broadcast': 0.2, 'complexity': 0.55}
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


def pci(m):
    """Casali et al. 2013 normalisation: LZ complexity of the binary response matrix (groups x time, read time
    by time) over that of a random matrix with the same fraction of 1s. 0 = no or stereotyped response."""
    s = m.T.ravel().astype(np.uint8)
    L, p = len(s), s.mean()
    if p == 0 or p == 1:
        return 0.0
    h = -p * math.log2(p) - (1 - p) * math.log2(1 - p)
    return float(lz76(s) * math.log2(L) / (L * h))


def confidence(g, r, v):
    return round(100 * g ** 0.35 * max(r, 1e-3) ** 0.30 * (0.7 * v) ** 0.35)


class Mind:
    def __init__(self, brain):
        self.b = brain
        sc = super_classes(brain.ids)
        cls = annotation(brain.ids, 'cell_class')
        key = np.array([f'{c or s}|{side}' for c, s, side in zip(cls, sc, brain.side)])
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
        """Run the zapped and unzapped copies side by side, 5 ms at a time, with the same noise; the binary
        groups x time matrix of where they differ goes to pci()."""
        pert = base.fork()
        pert.kick(self.zap, 20.0)
        m = np.zeros((self.ng, PCI_BINS), bool)
        for t in range(PCI_BINS):
            _seed(seed + t)
            a = base.run(PCI_BIN, base.last_r)
            _seed(seed + t)
            z = pert.run(PCI_BIN, pert.last_r)
            m[:, t] = self.counts(np.flatnonzero(a)) != self.counts(np.flatnonzero(z))
        return pci(m)

    def step(self, rates, drugged=False, asleep=False):
        """Update every measure from this 50 ms of rates; returns the state for the game."""
        fired = np.flatnonzero(rates)
        c = self.counts(fired)
        v = self.val
        v['arousal'] = float(rates[self.central].mean())                 # Hz, averaged over every central neuron
        v['broadcast'] = float((c > 0).mean())
        self.n += 1
        if self.job is not None and self.job.done():
            v['complexity'] = self.job.result()
            self.hist['complexity'].append(v['complexity'])
            self.job = None
        if self.pool and self.job is None and self.n % PCI_EVERY == 0 and hasattr(self.b, 'fork'):
            self.job = self.pool.submit(self.perturb, self.b.fork(), self.n)
        for k in ('arousal', 'broadcast'):
            self.hist[k].append(v[k])
        return self.state(drugged, asleep)

    def state(self, drugged=False, asleep=False):
        g = 0.5 if drugged or asleep else 0.75                           # added rules shape what it sees
        out, rel = [], []
        for k, (name, unit, what) in INFO.items():
            h = np.array(self.hist[k])
            r = 0.3 if len(h) < 3 else float(np.clip(1 - 2 * h.std() / math.sqrt(len(h)) / REF_DELTA[k], 0, 1))
            rel.append(r)
            shown = self.val[k] * (100 if unit == '%' else 1)
            out.append({'key': k, 'name': name, 'value': round(shown, 3), 'unit': unit,
                        'level': round(min(1.5, self.val[k] / REF[k]), 3), 'conf': confidence(g, r, V[k]),
                        'what': what})
        # the headline: how close broadcast and complexity are to the awake reference. An interpretation (G 0.25),
        # so its confidence stays low by construction.
        lv = [min(1.2, self.val[k] / REF[k]) for k in ('broadcast', 'complexity')]
        index = float(np.mean(lv))
        conf = confidence(0.25, float(np.mean(rel[1:])), float(np.mean([V['broadcast'], V['complexity']])))
        return {'index': round(100 * index), 'index_conf': conf, 'label': self.label(lv), 'metrics': out}

    def label(self, lv):
        if not self.hist['complexity']:
            return 'measuring: the first zap takes a few seconds'
        a = self.val['arousal'] / REF['arousal']
        if a > 10:
            return 'flooded: activity everywhere at once (seizure-like)'
        if lv[1] < 0.85:
            return 'low complexity: the echo of a zap fades, as in an anaesthetised brain'
        if a < 0.1:
            return 'quiet: little is reaching its central brain'
        return 'awake-like: varied activity that spreads and differs'
