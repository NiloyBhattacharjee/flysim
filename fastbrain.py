"""The same whole-brain model as brain.Brain, simulated only where something is happening.

Same equations, parameters, wiring, 0.1 ms time step, 1.8 ms synaptic delay, refractory period
and Poisson drive as the Brian2 model (model.py, Shiu et al. 2024), and the same order of
operations inside each step: update -> threshold -> deliver -> reset. The difference: a neuron at
rest stays exactly at rest until a spike reaches it, so only neurons that are away from rest are
updated. Neurons that provably can't reach threshold sleep and are fast-forwarded exactly when
input arrives; the step loop is compiled with numba.

python fastbrain.py   compares it with the Brian2 model on the same stimuli, and one silencing case
"""
import copy
import ctypes
import math
import os

import numpy as np
import pandas as pd
try:
    from numba import njit
    _jit = njit(cache=True, nogil=True)        # nogil: the eye model runs in a thread alongside
    _jit_inline = njit(cache=True, nogil=True, inline='always')
except ImportError:                             # Android: no numba, the step loop is fastcore.c
    njit = None
    _jit = _jit_inline = lambda f: f

import re

from brain import Atlas, CON, ANN, annotation

CON_NPZ = './data/con783.npz'                    # the connectome as numpy arrays, for phones without pyarrow
DT = 0.1                                        # ms, Brian2's default clock
TAU_M, TAU_S = 20.0, 5.0                         # membrane and synaptic time constants, ms
V_TH = 7.0                                       # threshold above rest, mV (v_th - v_0)
W_SYN = 0.275                                    # mV per synapse
W_STIM = W_SYN * 250                             # Poisson input kick, mV (f_poi = 250)
DELAY = round(1.8 / DT)                          # synaptic delay in steps
REFRACTORY = round(2.2 / DT)                     # steps
DA_REF = 7.0                                     # Hz of dopamine per synapse that counts as full extinction (a rule)

EM, EG = math.exp(-DT / TAU_M), math.exp(-DT / TAU_S)
K = TAU_S / (TAU_S - TAU_M) * (EG - EM)          # exact solution of dv/dt=(v0-v+g)/tm, dg/dt=-g/ts
_T_PEAK = math.log(TAU_M / TAU_S) * TAU_M * TAU_S / (TAU_M - TAU_S)
_KT = 1 << 15                                    # fast-forward lookup tables: e^(-k dt/tau) for k steps
EMK = EM ** np.arange(_KT)
EGK = EG ** np.arange(_KT)
KMAX = 1.001 * (math.exp(-_T_PEAK / TAU_M) - math.exp(-_T_PEAK / TAU_S)) * TAU_S / (TAU_M - TAU_S)  # peak rise per mV of g


@_jit
def _seed(seed):
    np.random.seed(seed)


U, G, AF, LAST, RFC, TUPD, ACT, BIAS = range(8)      # columns of S, the per-neuron state the kernel works on


def tonic_mv(hz):
    """The steady bias (mV above rest, see FastBrain.set_bias) that makes a cell with no input fire regularly at hz:
    it climbs from reset towards the bias and fires on crossing V_TH, after its refractory period."""
    return V_TH / (1 - math.exp(-(1000 / hz - REFRACTORY * DT) / TAU_M))


@_jit_inline                                         # inlined into the kernel's hot loops
def _advance(S, i, n, ea, tau_a):
    """Bring a sleeping neuron's state forward through step n with the exact solution (no input arrived
    while it slept, so this equals stepping it every 0.1 ms). Refractory steps stay frozen, as in Brian2."""
    start = S[i, TUPD]
    if S[i, LAST] + S[i, RFC] > start:
        start = S[i, LAST] + S[i, RFC]
    k = int(n + 1 - start)
    if k > 0 and (S[i, U] != 0.0 or S[i, G] != 0.0 or S[i, AF] != 0.0):
        if k < EMK.shape[0]:
            em = EMK[k]
            eg = EGK[k]
        else:
            em = EM ** k
            eg = EG ** k
        ui = S[i, U] * em + S[i, G] * (TAU_S / (TAU_S - TAU_M) * (eg - em))
        if S[i, AF] != 0.0:
            eak = ea ** k
            ui -= S[i, AF] * (tau_a / (tau_a - TAU_M)) * (eak - em)
            S[i, AF] = S[i, AF] * eak
        S[i, U] = ui
        S[i, G] = S[i, G] * eg
    S[i, TUPD] = n + 1


@_jit
def _simulate(steps, step0, u, g, a, ea, ka, tau_a, ainc, last, rfc, tupd, ptr, post, w, gain, targets, p, A, na, active,
              ring, ring_len, spk, counts, S, bias):
    """The whole step loop, compiled. Same order as Brian2: update -> threshold -> deliver -> reset.

    Lazy updating: a neuron is stepped every 0.1 ms only while it could still reach threshold
    (u + KMAX*g >= threshold: KMAX is the largest rise its current input can ever cause). Otherwise it
    sleeps, and is fast-forwarded with the exact solution the moment input reaches it.

    For the run, each neuron's state is packed into one 64-byte row of S (scratch, n x 8), so a spike reaching
    a neuron touches one cache line instead of seven arrays: 3-5x faster when much of the brain is busy (eating),
    for ~1.5-5 ms of packing per call (all 139k rows, however quiet the brain), so short idle runs got slower: an idle
    game step ~0.2 -> ~5 ms in the kernel, mind.perturb's background runs ~0.2 -> ~1.1 s.
    ponytail: pack only the rows a run touches if idle cost ever matters. Step numbers are whole numbers far below 2^53, exact as float64, so the
    results are bit for bit the same.
    bias: a steady current per neuron (mV it settles at above rest; 0 = none, the published model). Biased neurons never
    sleep (the fast-forward assumes no input), so FastBrain.run keeps them active."""
    for i in range(u.shape[0]):
        S[i, U], S[i, G], S[i, AF], S[i, LAST], S[i, RFC], S[i, TUPD], S[i, ACT], S[i, BIAS] = u[i], g[i], a[i], last[i], rfc[i], tupd[i], active[i], bias[i]
    for s in range(steps):
        n = step0 + s
        slot = n % DELAY
        ns = 0
        m = 0
        for k in range(na):                                   # step the neurons that could fire
            i = A[k]
            if n - S[i, LAST] >= S[i, RFC]:
                gi = S[i, G]
                S[i, U] = S[i, U] * EM + gi * K - S[i, AF] * ka     # AF: fatigue brake (0 in the published model)
                S[i, G] = gi * EG
                S[i, AF] = S[i, AF] * ea
                if S[i, BIAS] != 0.0:                         # exact: dv/dt = (bias - v + g)/tm is linear
                    S[i, U] += S[i, BIAS] * (1.0 - EM)
                if S[i, U] > V_TH:
                    spk[ns] = i
                    ns += 1
                    A[m] = i
                    m += 1
                    continue
            if S[i, U] + KMAX * max(S[i, G], 0.0) >= V_TH - 1e-6 or S[i, BIAS] != 0.0:
                A[m] = i
                m += 1
            else:                                             # can't fire without new input: sleep
                S[i, ACT] = 0.0
                S[i, TUPD] = n + 1
        na = m
        for k in range(targets.shape[0]):                      # Poisson drive lands this step
            if p[k] > 0.0 and np.random.random() < p[k]:
                i = targets[k]
                if S[i, ACT] == 0.0:
                    _advance(S, i, n, ea, tau_a)
                S[i, U] += W_STIM
                if S[i, ACT] == 0.0:
                    S[i, ACT] = 1.0
                    A[na] = i
                    na += 1
        for k in range(ring_len[slot]):                       # spikes from 1.8 ms ago arrive
            j = ring[slot, k]
            for q in range(ptr[j], ptr[j + 1]):
                i = post[q]
                if n - S[i, LAST] >= S[i, RFC]:               # refractory neurons ignore input (as in Brian2)
                    if S[i, ACT] == 0.0:
                        _advance(S, i, n, ea, tau_a)
                    x = w[q]
                    S[i, G] += x * (gain[0] if x > 0.0 else gain[1])
                    if S[i, ACT] == 0.0 and S[i, U] + KMAX * max(S[i, G], 0.0) >= V_TH - 1e-6:
                        S[i, ACT] = 1.0
                        A[na] = i
                        na += 1
        for k in range(ns):
            ring[slot, k] = spk[k]
        ring_len[slot] = ns
        for k in range(ns):                                   # reset
            i = spk[k]
            S[i, U] = 0.0
            S[i, G] = 0.0
            S[i, LAST] = n
            S[i, AF] += ainc
            counts[i] += 1
    for i in range(u.shape[0]):
        u[i], g[i], a[i], last[i], tupd[i], active[i] = S[i, U], S[i, G], S[i, AF], S[i, LAST], S[i, TUPD], S[i, ACT] != 0.0
    return na


def _c_kernel():
    """_seed and _simulate from fastcore.c through ctypes, for when numba isn't there (Android)."""
    lib = ctypes.CDLL(os.environ.get('FASTCORE_LIB', 'libfastcore.so'))
    I, D, V = ctypes.c_int64, ctypes.c_double, ctypes.c_void_p

    def arr(x, dt):                                   # a wrong dtype or a strided view would corrupt memory
        assert x.dtype == dt and x.flags.c_contiguous, (x.dtype, dt)
        return x.ctypes.data

    lib.fc_init.argtypes = [D] * 8 + [I, V, V, I]
    lib.fc_init(EM, EG, K, V_TH, W_STIM, KMAX, TAU_S, TAU_M, DELAY, arr(EMK, np.float64), arr(EGK, np.float64), len(EMK))
    lib.fc_seed.argtypes = [I]
    lib.fc_simulate.restype = I
    lib.fc_simulate.argtypes = [I, I, V, V, V, D, D, D, D, V, V, V, V, V, V, V, V, I, V, V, I, V, V, I, V, V, V, V]

    def simulate(steps, step0, u, g, a, ea, ka, tau_a, ainc, last, rfc, tupd, ptr, post, w, gain, targets, p, A, na,
                 active, ring, ring_len, spk, counts, S, bias):      # S: the numba kernel's scratch, unused here
        f, i = np.float64, np.int64
        return lib.fc_simulate(steps, step0, arr(u, f), arr(g, f), arr(a, f), ea, ka, tau_a, ainc, arr(last, i),
                               arr(rfc, i), arr(tupd, i), arr(ptr, i), arr(post, np.int32), arr(w, f), arr(gain, f),
                               arr(targets, i), len(targets), arr(p, f), arr(A, i), na, arr(active, np.bool_),
                               arr(ring, i), ring.shape[1], arr(ring_len, i), arr(spk, i), arr(counts, i),
                               arr(bias, f))
    return lib.fc_seed, simulate


if njit is None:
    _seed, _simulate = _c_kernel()


class FastBrain(Atlas):
    def __init__(self, seed=None, fatigue_mv=0.0, fatigue_ms=200.0, fix_smell=False, wiring='published'):
        """fatigue_mv: spike-frequency adaptation, the brake each spike adds (mV), fading with
        time constant fatigue_ms. 0 = the published model exactly.
        fix_smell: re-sign antennal-lobe local neurons whose predicted transmitter is a monoamine
        (serotonin, dopamine, octopamine; low-confidence predictions) as GABA, which is what most of
        these cells are. In the published signs they flood the antennal lobe on any odor input.
        wiring: 'published', 'il3LN6' or 'all' (see set_wiring)."""
        super().__init__()
        self.set_fatigue(fatigue_mv, fatigue_ms)
        self.fix_smell = fix_smell
        if os.path.exists(CON_NPZ):                                     # phone build: see save_npz
            d = np.load(CON_NPZ)
            self.post, self.ptr = d['post'], d['ptr']
            self.w0 = d['w'].astype(np.float64) * W_SYN
        else:
            con = pd.read_parquet(CON, columns=['Presynaptic_Index', 'Postsynaptic_Index', 'Excitatory x Connectivity'])
            pre = con['Presynaptic_Index'].to_numpy()
            order = np.argsort(pre, kind='stable')
            self.post = con['Postsynaptic_Index'].to_numpy()[order].astype(np.int32)
            self.w0 = (con['Excitatory x Connectivity'].to_numpy()[order] * W_SYN).astype(np.float64)
            self.ptr = np.searchsorted(pre[order], np.arange(self.n + 1)).astype(np.int64)
        if fix_smell:
            self._fix_smell_signs()
        self.w = self.w0
        self.wiring = 'published'
        if wiring != 'published':
            self.set_wiring(wiring)
        if seed is not None:
            _seed(seed)
        self.rfc = np.full(self.n, REFRACTORY, np.int64)
        self.targets = np.array([], np.int64)
        self.bias = np.zeros(self.n)             # steady current per neuron, mV (set_bias); 0 = the published model
        self.biased = np.array([], np.int64)
        self.rest()

    # ---- state
    def _fix_smell_signs(self):
        ann = (pd.read_csv(ANN, sep='\t', usecols=['root_id', 'cell_class', 'top_nt'], dtype={'root_id': 'int64'})
               .drop_duplicates('root_id').set_index('root_id').reindex(self.ids))
        bad = ((ann.cell_class == 'ALLN') & ann.top_nt.isin(['dopamine', 'serotonin', 'octopamine'])).to_numpy()
        self.resigned = np.flatnonzero(bad)
        for i in self.resigned:
            self.w0[self.ptr[i]:self.ptr[i + 1]] = -np.abs(self.w0[self.ptr[i]:self.ptr[i + 1]])

    def _nt_signs(self):
        """Each neuron's sign from its published transmitter (known_nt: -1 GABA/glutamate, +1 acetylcholine,
        0 none or mixed), its sign in the model, and the neurons where the two disagree."""
        tok = [set(x.strip() for x in re.split('[;,]', k)) for k in annotation(self.ids, 'known_nt')]
        self.nt_sign = np.array([-1 if t & {'gaba', 'glutamate'} and 'acetylcholine' not in t else
                                 1 if 'acetylcholine' in t and not t & {'gaba', 'glutamate'} else 0 for t in tok], np.int8)
        has = np.diff(self.ptr) > 0                                    # every neuron's outputs share one sign
        self.base_sign = np.zeros(self.n, np.int8)
        self.base_sign[has] = np.sign(self.w0[self.ptr[:-1][has]])
        self.sign = self.base_sign.copy()
        self.mismatch = np.flatnonzero((self.nt_sign != 0) & (self.base_sign != 0) & (self.nt_sign != self.base_sign))

    def set_wiring(self, mode):
        """Corrected wiring. 'published': signs as in Connectivity_783. 'il3LN6': flip only il3LN6, a pair of GABA
        antennal-lobe neurons the file makes excitatory (philshiu/Drosophila_brain_model#11). 'all': give every
        neuron with a published transmitter (known_nt) the matching sign."""
        if not hasattr(self, 'mismatch'):
            self._nt_signs()
        fix = {'published': self.mismatch[:0], 'all': self.mismatch,
               'il3LN6': self.mismatch[self.label[self.mismatch] == 'il3LN6']}[mode]
        sign = self.base_sign.copy()
        sign[fix] = self.nt_sign[fix]
        muted = getattr(self, 'muted', {})
        for i in np.flatnonzero(sign != self.sign):                   # flip what changed, learned weights included
            sl = slice(self.ptr[i], self.ptr[i + 1])
            self.w0[sl] *= -1
            if self.w is not self.w0:
                self.w[sl] *= -1
            if i in muted:
                muted[i] = (-muted[i][0], muted[i][1])
        self.sign, self.wiring = sign, mode

    def set_fatigue(self, mv, ms=200.0):
        self.ainc = float(mv)
        self.tau_a = float(ms)
        self.ea = math.exp(-DT / ms)
        self.ka = ms / (ms - TAU_M) * (self.ea - EM)   # exact: brake a decays with tau ms, acts like -g

    def rest(self):
        self.a = np.zeros(self.n)                # fatigue brake, mV
        self.u = np.zeros(self.n)                # v - v_rest, mV
        self.g = np.zeros(self.n)                # synaptic input, mV
        self.last = np.full(self.n, -10 ** 9, np.int64)
        self.tupd = np.zeros(self.n, np.int64)   # sleeping neurons: state is valid up to this step
        self.active = np.zeros(self.n, np.bool_)
        self.A = np.zeros(self.n, np.int64)      # neurons away from rest: A[:na]
        self.na = 0
        self.ring = np.zeros((DELAY, self.n), np.int64)
        self.ring_len = np.zeros(DELAY, np.int64)
        self.spk = np.zeros(self.n, np.int64)
        self.S = np.empty((self.n, 8))           # the kernel's scratch: each neuron's state in one cache line
        self.step_n = 0
        self.gain = np.ones(2)          # excitatory, inhibitory synapse multipliers (drugs change these)
        self.input_gain = 1.0           # sensory drive multiplier

    def fork(self, weights=True):
        """An independent copy of the brain as it is now (wiring shared, learned weights copied): it can run ahead
        in another thread without touching this one. weights=False shares the weights too (run() never writes
        them; only learning does), for copies of a copy."""
        c = copy.copy(self)
        for k in ('u', 'g', 'a', 'last', 'tupd', 'active', 'A', 'ring', 'ring_len', 'spk', 'rfc', 'gain', 'bias') + ('w',) * weights:
            setattr(c, k, getattr(self, k).copy())
        c.S = np.empty_like(self.S)                                    # its own scratch: forks run in other threads
        c.last_r = getattr(self, 'last_r', np.zeros(len(self.targets))).copy()
        return c

    def set_bias(self, idx, mv):
        """A steady current into these neurons: their membrane settles mv above rest (above V_TH they fire on their own,
        regularly; tonic_mv gives the mv for a rate). Not in the published model: 0 takes it away."""
        if not np.isfinite(mv).all():
            raise ValueError(f'bias must be finite, got {mv}')
        self.bias[idx] = mv
        self.biased = np.flatnonzero(self.bias)

    def kick(self, idx, mv):
        """Add mv to these neurons' membranes now (a brief, strong zap: above threshold they fire next step)."""
        for i in idx:
            if not self.active[i]:
                row = np.array([[self.u[i], self.g[i], self.a[i], self.last[i], self.rfc[i], self.tupd[i], 0.0, 0.0]])
                _advance(row, 0, self.step_n - 1, self.ea, self.tau_a)
                self.u[i], self.g[i], self.a[i], self.tupd[i] = row[0, U], row[0, G], row[0, AF], row[0, TUPD]
                self.active[i] = True
                self.A[self.na] = i
                self.na += 1
            self.u[i] += mv

    def run(self, steps, rates=None):
        """Advance `steps` of 0.1 ms. rates: per-target Hz (aligned with self.targets). Returns spike counts."""
        counts = np.zeros(self.n, np.int64)
        p = np.zeros(len(self.targets)) if rates is None else np.asarray(rates, float) * DT / 1000 * self.input_gain
        on = np.flatnonzero(p > 0)                                   # only driven inputs: 45,000 eye cells are mostly quiet
        self.kick([i for i in self.biased if not self.active[i]], 0.0)      # biased neurons are stepped, never asleep
        self.na = _simulate(steps, self.step_n, self.u, self.g, self.a, self.ea, self.ka, self.tau_a, self.ainc, self.last, self.rfc, self.tupd, self.ptr, self.post, self.w, self.gain,
                            self.targets[on], p[on], self.A, self.na, self.active, self.ring, self.ring_len, self.spk, counts, self.S, self.bias)
        self.step_n += steps
        return counts

    # ---- the same interface as brain.Brain
    def _drive(self, types):
        self.rfc[:] = REFRACTORY
        self.targets = np.concatenate([self.groups[t] for t in types]).astype(np.int64) if types else np.array([], np.int64)
        self.rfc[self.targets] = 0                                     # driven neurons have no refractory period

    def probe(self, wake=(), bind=(), will=(), ms_run=300, rate=150):
        """From rest, drive `wake` for ms_run and return every neuron's rate. A live session's inputs, refractory
        periods and drug gains come back afterwards (its activity restarts from rest)."""
        targets, rfc, gain, input_gain = self.targets, self.rfc.copy(), self.gain.copy(), self.input_gain
        self.rest()
        types = list(dict.fromkeys(list(wake) + list(will)))
        self._drive(types)
        learned = self.w
        self.w = self.w0
        if bind:                                                       # silenced: no output, and it can't fire
            self.w = self.w0.copy()
            for i in np.concatenate([self.groups[t] for t in bind]):
                self.w[self.ptr[i]:self.ptr[i + 1]] = 0
                self.rfc[i] = 10 ** 12
        counts = self.run(round(ms_run / DT), np.full(len(self.targets), float(rate)))
        self.rest()
        self.w, self.rfc, self.targets, self.gain, self.input_gain = learned, rfc, targets, gain, input_gain
        return counts / (ms_run / 1000)

    # ---- learning in the mushroom body
    def enable_learning(self, odors, rate=0.08, recovery=2e-4, floor=0.1, extinction=0.01):
        """Dopamine-gated plasticity at Kenyon cell -> mushroom body output neuron (KC->MBON) synapses.

        Each MBON is labelled by the dopamine neurons wired onto it in the connectome: mostly
        punishment cells (PPL1) -> it promotes approach; mostly reward cells (PAM) -> it promotes
        avoidance. A teaching signal depresses the KC->MBON synapses of KCs active at that moment, in
        compartments of the matching dopamine type (the textbook rule). odors: {name: ORN types};
        their KC patterns are measured once so each odor's learned value can be read out."""
        pre_of = np.repeat(np.arange(self.n), np.diff(self.ptr))
        is_kc, is_mbon = np.zeros(self.n, bool), np.zeros(self.n, bool)
        pam, ppl = np.zeros(self.n, bool), np.zeros(self.n, bool)
        for t, ix in self.groups.items():
            is_kc[ix] |= t.startswith('KC')
            is_mbon[ix] |= t.startswith('MBON')
            pam[ix] |= t.startswith('PAM')
            ppl[ix] |= t.startswith('PPL1')
        dan_in = lambda src: np.bincount(self.post[src[pre_of] & is_mbon[self.post]],
                                          weights=np.abs(self.w0[src[pre_of] & is_mbon[self.post]]), minlength=self.n)
        rew, pun = dan_in(pam), dan_in(ppl)
        tot = rew + pun
        self.rew_gain = np.where(tot > 0, rew / np.maximum(tot, 1e-9), 0.0)
        self.pun_gain = np.where(tot > 0, pun / np.maximum(tot, 1e-9), 0.0)
        self.mbon_sign = np.where(self.pun_gain > self.rew_gain, -1.0, 1.0)   # -1 approach MBON, +1 avoid MBON
        self.mbon_sign[tot == 0] = 0.0
        ds = np.flatnonzero((pam | ppl)[pre_of] & is_mbon[self.post])            # the dopamine arriving per MBON,
        self.da_pre, self.da_post, self.da_w, self.da_tot = pre_of[ds], self.post[ds].astype(np.int64), \
            np.abs(self.w0[ds]), np.maximum(tot, 1e-9)                           # weighted by synapse count (learn())
        self.ls = np.flatnonzero(is_kc[pre_of] & is_mbon[self.post] & (tot[self.post] > 0))
        self.ls_pre, self.ls_post = pre_of[self.ls], self.post[self.ls].astype(np.int64)
        self.w = self.w0.copy()
        self.learn_rate, self.recovery, self.floor, self.extinction = rate, recovery, floor, extinction
        self.is_kc, self.is_mbon = is_kc, is_mbon
        self.odor_kc = {}
        for name, types in odors.items():
            types = [t for t in types if t in self.groups]
            on = np.mean([(self.probe(wake=types, rate=80) > 0) for _ in range(3)], axis=0) >= 0.5
            self.odor_kc[name] = on & is_kc
        self.odor_mbons = {n: np.unique(self.ls_post[k[self.ls_pre]]) for n, k in self.odor_kc.items()}
        self.da_hz = {n: 0.0 for n in self.odor_kc}                  # last chunk's dopamine at each memory (explain())
        self.rest()
        return {'approach_mbons': int((self.mbon_sign < 0).sum()), 'avoid_mbons': int((self.mbon_sign > 0).sum()),
                'kc_mbon_synapses': len(self.ls), 'odor_kcs': {k: int(v.sum()) for k, v in self.odor_kc.items()}}

    def learn(self, kc_spiked, reward, punish, rates):
        """Teaching signal for one chunk: depress KC->MBON synapses from KCs that just spiked.

        With nothing following, extinction is ODOUR-DRIVEN: scaled by the dopamine arriving at each MBON this chunk
        (Felsenberg et al. 2018: extinction needs specific DANs met by the cue without the punishment), so a smell
        whose DANs answer forgets fast and a quiet smell barely forgets at all. It is NOT compartment-specific, and
        is not called that: with fruity presented, musty's MBONs get MORE dopamine per synapse than fruity's own
        (7.45 vs 6.56 Hz), the two sets overlap in 60 cells, and one global scalar gives the same gain ratio
        (experiments/dan_extinction.py). What IS specific is the KC gate below - only the synapses of Kenyon cells
        that just spiked relax - so presenting the WRONG odour leaves a memory at the `recovery` floor ((d) there).
        The specificity in this model is the sparse KC code, not the dopamine, which is odour-global."""
        ls = self.ls
        w0 = self.w0[ls]
        self.w[ls] += (w0 - self.w[ls]) * self.recovery                          # memories slowly fade
        on = kc_spiked[self.ls_pre]                                              # the synapses of KCs that just fired
        if not (reward or punish):
            da = np.bincount(self.da_post, weights=self.da_w * rates[self.da_pre],
                             minlength=self.n) / self.da_tot                     # Hz per synapse, per MBON
            self.da_hz = {n: float(da[p].mean()) for n, p in self.odor_mbons.items()}
            if on.any():                                      # smelled with nothing following: extinction undoes part
                idx = ls[on]
                # Hz -> plasticity is a RULE, not biology, and so is 7.0: it is fruity's own 6.56 Hz per synapse
                # rounded up, and the fruity/musty ratio scales with it rather than being independent of it (the
                # sweep is printed by experiments/dan_extinction.py). Measured there, per chunk: fruity 0.49% and
                # musty 0.06% against 1.00% each on the flat rule this replaced, i.e. the odour split is all new.
                # DA_REF <= 0 IS that flat rule (gain exactly 1 everywhere, including MBONs with no dopamine this
                # chunk), which is how the experiment measures the baseline instead of quoting it; a taste
                # delivers 0 Hz, so a taste-held memory decays only at `recovery`.
                gain = np.minimum(1.0, da[self.ls_post[on]] / DA_REF) if DA_REF > 0 else 1.0
                self.w[idx] += (w0[on] - self.w[idx]) * self.extinction * gain
        else:
            if on.any():
                post = self.ls_post[on]
                cut = self.learn_rate * (reward * self.rew_gain[post] + punish * self.pun_gain[post])
                idx = ls[on]
                self.w[idx] = np.maximum(self.w[idx] * (1 - cut), w0[on] * self.floor)
        if getattr(self, 'muted', None):                                         # silenced cells stay silent
            self.w[ls[self.muted_mask()[self.ls_pre]]] = 0.0

    def odor_values(self):
        """What each odor has come to mean: -1 (learned bad) .. +1 (learned good), 0 = no memory."""
        ls, out = self.ls, {}
        change = (self.w0[ls] - self.w[ls]) / np.maximum(self.w0[ls], 1e-9)     # depression 0..1
        alive = ~self.muted_mask()[self.ls_pre]                                  # silenced synapses hold no memory
        for name, kcs in self.odor_kc.items():
            on = kcs[self.ls_pre] & alive
            if not on.any():
                out[name] = 0.0
                continue
            sign = self.mbon_sign[self.ls_post[on]]
            out[name] = float(np.clip(2.5 * (change[on] * sign).sum() / max(1, on.sum()), -1, 1))
        return out

    def muted_mask(self):
        if getattr(self, '_muted_mask', None) is None:                # rebuilt only when the muted set changes
            self._muted_mask = np.zeros(self.n, bool)
            self._muted_mask[list(getattr(self, 'muted', {}))] = True
        return self._muted_mask

    def forget(self):
        self.w = self.w0.copy()
        self._muted_mask = None
        muted = getattr(self, 'muted', {})
        for i in muted:                                               # silenced neurons stay silent, and forget too
            sl = slice(self.ptr[i], self.ptr[i + 1])
            self.w[sl] = 0.0
            muted[i] = (self.w0[sl].copy(), muted[i][1])

    def silence_idx(self, neurons, on=True):
        """Silence (or release) individual neurons: they can't fire and their outputs carry nothing.
        Each call is one hold per neuron: a neuron silenced twice (a stim and a lesion) needs two releases."""
        if self.w is self.w0:
            self.w = self.w0.copy()
        if not hasattr(self, 'muted'):
            self.muted, self.mute_count = {}, {}
        for i in np.unique(np.asarray(neurons, np.int64)):
            i = int(i)
            sl = slice(self.ptr[i], self.ptr[i + 1])
            n = self.mute_count.get(i, 0) + (1 if on else -1 if i in self.mute_count else 0)
            if on and n == 1:
                self.muted[i] = (self.w[sl].copy(), self.rfc[i])
                self.w[sl] = 0.0
                self.rfc[i] = 10 ** 12                         # held silent: it can't fire at all
                self.last[i] = self.step_n
            elif not on and n == 0 and i in self.muted:
                self.w[sl], self.rfc[i] = self.muted.pop(i)
                self.last[i] = -10 ** 9
            if n > 0:
                self.mute_count[i] = n
            else:
                self.mute_count.pop(i, None)
        self._muted_mask = None

    def silence(self, types, on=True):
        """Optogenetic silencing: these neurons can't fire and their output synapses carry nothing."""
        self.silence_idx(np.concatenate([np.empty(0, np.int64)] + [self.groups[t] for t in types]), on)

    def cut_edge(self, pre, post, on=True):
        """Cut (or restore) just the synapses FROM types `pre` ONTO types `post`: one edge of the graph, with both
        cells left firing. silence() takes a whole cell out; this takes one of its projections out.
        Restoring a key that was never cut is a KeyError, not a no-op: a typo there would leave the cut in place
        for every later measurement in the process. NESTING: this and silence() both save/restore slices of
        self.w, so their save/restore pairs must nest - silencing a cell whose edge is cut bakes the cut into
        silence()'s snapshot, and restoring the edge afterwards does not undo it."""
        if self.w is self.w0:
            self.w = self.w0.copy()
        src = np.repeat(np.arange(self.n), np.diff(self.ptr))
        ix = np.flatnonzero(np.isin(src, np.concatenate([self.groups[t] for t in pre]))
                            & np.isin(self.post, np.concatenate([self.groups[t] for t in post])))
        cuts = self.cuts = getattr(self, 'cuts', {})
        key = (tuple(pre), tuple(post))
        if on:
            cuts.setdefault(key, self.w[ix].copy())
            self.w[ix] = 0.0
        else:
            self.w[ix] = cuts.pop(key)                     # KeyError: restoring an edge that was never cut
        return len(ix)

    def live_start(self, types):
        """Wire Poisson input onto these types. Each type can be driven whole ('LB3c') or one side
        at a time ('LB3c@left', 'LB3c@right'): left and right antennae, eyes and legs are separate."""
        self.rest()
        self.live_types = [t for t in dict.fromkeys(types) if t in self.groups]
        self.slices, parts, off = {}, [], 0
        for t in self.live_types:
            ix = self.groups[t]
            left, right = ix[self.side[ix] == 'left'], ix[self.side[ix] == 'right']
            rest = ix[(self.side[ix] != 'left') & (self.side[ix] != 'right')]
            self.slices[t] = slice(off, off + len(ix))
            self.slices[t + '@left'] = slice(off, off + len(left))
            self.slices[t + '@right'] = slice(off + len(left), off + len(left) + len(right))
            parts.append(np.concatenate([left, right, rest]))
            off += len(ix)
        self.rfc[:] = REFRACTORY
        self.targets = np.concatenate(parts).astype(np.int64) if parts else np.array([], np.int64)
        self.rfc[self.targets] = 0

    def live_step(self, rates, ms_run=50, reward=0.0, punish=0.0, extra=None):
        """rates: {type: Hz}. extra: (target slots, Hz) for single neurons, e.g. eye cells column by column."""
        r = np.zeros(len(self.targets))
        for t, hz in rates.items():
            if t in self.slices:                                         # inputs this brain isn't wired for are ignored
                r[self.slices[t]] = hz
        if extra is not None:
            r[extra[0]] = extra[1]
        self.last_r = r                                                  # what drives it now (mind.py's zap copies)
        counts = self.run(round(ms_run / DT), r)
        if hasattr(self, 'ls'):
            self.learn(counts > 0, reward, punish, counts / (ms_run / 1000))
        return counts / (ms_run / 1000)

    def live_stop(self):
        self.rest()
        self._drive([])


def save_npz():
    """Write CON_NPZ, the connectome as numpy arrays, for the phone build (no pyarrow on Android)."""
    b = FastBrain()
    np.savez(CON_NPZ, post=b.post, ptr=b.ptr, w=np.rint(b.w0 / W_SYN).astype(np.int32))


if __name__ == '__main__':
    import sys
    import time
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    t = time.time()
    fb = FastBrain(seed=1)
    print(f'FastBrain loaded in {time.time() - t:.1f} s')
    n = fb.cut_edge(['aIPg1'], ['pC1d'])                            # cut_edge: one edge out, both cells intact
    into = np.isin(fb.post, fb.groups['pC1d'])
    pre1 = np.repeat(np.arange(fb.n), np.diff(fb.ptr))[into]
    assert n and not fb.w[into][np.isin(pre1, fb.groups['aIPg1'])].any() and fb.w[into].any(), 'cut_edge cut wrongly'
    # n comes from the same call, so comparing it with the changed count cannot catch an over-cut: count the
    # changes OUTSIDE the edge instead, which also catches a clobbered w0
    assert not (fb.w != fb.w0)[~into].any(), 'cut_edge cut outside that edge'
    fb.cut_edge(['aIPg1'], ['pC1d'], False)
    assert (fb.w == fb.w0).all(), 'cut_edge did not restore'
    try:
        fb.cut_edge(['aIPg1'], ['pC1d'], False)                                # a second restore is a typo
        raise AssertionError('cut_edge restored an edge that was not cut')
    except KeyError:
        pass
    from brian2.utils.logger import BrianLogger
    BrianLogger.log_level_error()
    from brain import Brain
    t = time.time()
    bb = Brain()
    print(f'Brian2 brain loaded in {time.time() - t:.1f} s')
    BIT = ['LB1a', 'LB1b', 'LB1c', 'LB1d']
    cases = [('sugar', ['LB3c']), ('salt', ['LB3d']), ('sugar+bitter', ['LB3c'] + BIT), ('bitter', BIT),
             ('looming', ['LPLC2']), ('sugar+looming', ['LB3c', 'LPLC2']), ('low salt (runaway)', ['LB3b'])]
    cases = [(name, wake, []) for name, wake in cases]
    into = np.isin(fb.post, fb.groups['MN9'])                       # MN9's strongest input type, silenced
    pre = np.repeat(np.arange(fb.n), np.diff(fb.ptr))[into]
    top = pd.Series(np.abs(fb.w0[into])).groupby(fb.label[pre]).sum().drop('MN9', errors='ignore').idxmax()
    cases.append((f'sugar, {top} silenced', ['LB3c'], [top]))
    ok = True
    print(f'{"stimulus":26s} {"":8s} {"MN9 Hz":>8s} {"DNp01 Hz":>9s} {"firing":>7s} {"time":>6s}')
    for name, wake, bind in cases:
        res = {}
        for label, b in (('brian2', bb), ('fast', fb)):
            runs, t = [], time.time()
            for _ in range(3):
                r = b.probe(wake=wake, bind=bind)
                if bind:                                             # silenced: not a single spike in either model
                    ok &= not r[np.concatenate([b.groups[x] for x in bind])].any()
                runs.append((b.type_rate(r, 'MN9'), b.type_rate(r, 'DNp01'), int((r > 0).sum())))
            m = np.mean(runs, axis=0)
            res[label] = m
            print(f'{name:26s} {label:8s} {m[0]:8.1f} {m[1]:9.1f} {m[2]:7.0f} {(time.time() - t) / 3:5.2f}s')
        a, f = res['brian2'], res['fast']
        close = all(abs(x - y) <= max(15, 0.25 * max(x, y)) for x, y in zip(a[:2], f[:2])) and abs(a[2] - f[2]) <= max(60, 0.2 * a[2])
        ok &= close
        if not close:
            print('   ^ MISMATCH')
    assert ok, 'fast brain does not match the Brian2 model'
    print('fast brain matches the Brian2 model')
    dn = fb.groups['DN1a']                                           # the bias (not in Brian2): a cell with no input
    fb.set_bias(dn, tonic_mv(10))                                    # fires at the rate asked for, asleep or not
    fb.live_start([])
    n = fb.live_step({}, 1000)[dn]
    fb.set_bias(dn, 0.0)
    assert (n == 10).all() and not fb.live_step({}, 1000).any(), n
    print('bias: DN1a with no input at 10 Hz, as asked; off again, silent')
