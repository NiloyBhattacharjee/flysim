"""The fly's eyes. Godot samples, facet by facet, what each compound eye sees in the 3D world; a connectome-constrained eye model
(flyvis, Lappalainen et al. 2024, Nature) turns the pictures into the graded activity of every optic lobe
cell type, column by column; the columnar output cells (Tm, T2/T3, T4/T5) then drive the matching FlyWire
cells in the whole-brain spiking model, which carries the signal on to the visual projection neurons and the
rest of the brain.

Facets: Godot (eye_facets.gdshader) gives each of flyvis's 721 ommatidia per eye one blurred, blue-green weighted
sample of the sphere round the head, 5.8 degrees apart (flyvis's ommatidium width), in flyvis's own hex order and
frame (+u down, +v toward the front of the head: T4a and its HS cells prefer front-to-back). Each eye's centre looks 75 degrees out from straight ahead, so
the field runs from ~12 degrees across the midline in front to ~160 degrees behind, as in the real fly.

Why two models: the whole-brain model's spiking neurons cannot compute vision (eye cells use graded
voltages and dis-inhibition: a silent cell at rest can't be switched on by removing inhibition), so light
on its photoreceptors stalls at the lamina. flyvis models the optic lobe with graded neurons trained to see
motion; the whole-brain model does everything downstream.

Mapping: FlyWire's column assignment (Matsliah et al. 2024, data/ol_columns.csv) puts each right optic
lobe cell in a column; the column map is laid out and oriented from wiring (column_layout). Left optic lobe
cells have no published columns, so each takes the column of the mirror-image right cell of its type nearest
to it. A cell fires in proportion to how far its flyvis counterpart rises above rest, scaled per type: only
each type's strongest responses spike, up to MAX_HZ (T4/T5: a denser code, see MOTION_QUIET).

    python vision.py     # self-check: eye -> brain, looming vs receding vs sweep, and cost per 50 ms
"""
import copy
import os
import warnings

import numpy as np

warnings.filterwarnings('ignore')
import h5py
import datamate.directory
import datamate.io


def _write_h5(path, val):
    """datamate deletes an h5 file it still holds open, which fails on Windows; write it plainly."""
    val = np.asarray(val)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    with h5py.File(path, libver='latest', mode='w') as f:
        f['data'] = val


datamate.io._write_h5 = datamate.directory._write_h5 = _write_h5
import logging
logging.getLogger('flyvis').setLevel(logging.WARNING)
logging.getLogger().setLevel(logging.WARNING)
import torch
import flyvis
from flyvis import NetworkView, Network
from flyvis.datasets.rendering import BoxEye

HERE = os.path.dirname(os.path.abspath(__file__))
SUB = ['T4a', 'T4b', 'T4c', 'T4d', 'T5a', 'T5b', 'T5c', 'T5d']
# the optic lobe's columnar outputs, which the visual projection neurons (LC, LPLC, LT) read. flyvis already
# computes the layers before them (R7/8, L1-5, Mi, C2/3, T1); driving those too would make the spiking model
# re-propagate the same signal through them a second time.
DRIVE = SUB + ['Tm1', 'Tm2', 'Tm3', 'Tm4', 'Tm9', 'Tm20', 'T2', 'T2a', 'T3']
DT = 1 / 50                 # flyvis integration step (s)
MAX_HZ = 60.0               # a type's strongest responses (TOP percentile in calibration) fire at this rate
QUIET, TOP = 99.85, 99.99   # responses below the QUIET percentile stay silent: the eye reports what stands out.
                            # ponytail: sparse on purpose, so eyes + brain keep up with real time on a laptop CPU
# T4/T5 get a denser code. LPLC2, the looming detector, sums ~250 T4/T5 synapses from all four lobula plate layers
# over its ~60 degree field and needs outward motion on several arms at once (Klapoetke et al. 2017): with the
# top 0.15% firing at 60 Hz a loom gave it ~0.1 mV of its 7 mV threshold and no LPLC2 fired. T4/T5 answer only
# to motion in one direction (Lappalainen et al. 2024), so firing their top 10% stays cheap (brain ~20 ms / 50 ms).
MOTION_QUIET, MOTION_TOP, MOTION_HZ = 90, 99.5, 400.0     # calibration knobs: LPLC2 selectivity holds from 300 to 1000 Hz
TRIALS = int(os.environ.get("TRIALS", 12))
ADAPT = 0.99                # light adaptation (slow, ~5 s): running mean luminance is mapped to grey (0.5)
torch.set_num_threads(2)    # more threads only fight the brain for the CPU
torch.set_grad_enabled(False)
EXTENT = 15                 # eye radius in columns: 721 ommatidia per eye, as flyvis was trained (real ~750), ~1 per
                            # FlyWire column. ~33 ms per 50 ms on 2 threads; 8 (217) is 5x cheaper but sees only the
                            # middle 90 degrees of each eye. godot/main.gd EYE_EXTENT must match
FACET, CENTRE = 5.8, 75.0   # degrees between facets, and from straight ahead to each eye's centre (eye_facets.gdshader)


def facet_dirs(left, front=1):
    """Unit view direction per facet (hexals x 7 blur samples x 3; Godot axes: +x right, +y up, -z ahead), exactly as
    godot/eye_facets.gdshader samples them. front=-1 replays the old, mirrored frame (experiments/optomotor.py)."""
    n, uv = EXTENT, []
    for u in range(-n, n + 1):
        for v in range(max(-n, -n - u), min(n, n - u) + 1):
            uv.append((u, v))
    uv = np.array(uv, float)
    c = FACET * np.stack([-front * 0.8660254 * uv[:, 1], -(uv[:, 0] + 0.5 * uv[:, 1])], 1)
    a = np.arange(7) * np.pi / 3
    off = 0.4 * FACET * np.stack([np.cos(a), np.sin(a)], 1)
    off[0] = 0
    deg = c[:, None] + off[None]
    r = np.radians(np.linalg.norm(deg, axis=-1))
    w = deg / np.maximum(np.linalg.norm(deg, axis=-1, keepdims=True), 1e-9) * np.sin(r)[..., None]
    d = np.stack([w[..., 0], w[..., 1], -np.cos(r)], -1)
    A = np.radians(CENTRE)
    d = np.stack([d[..., 0] * np.cos(A) - d[..., 2] * np.sin(A), d[..., 1], d[..., 0] * np.sin(A) + d[..., 2] * np.cos(A)], -1)
    if left:
        d[..., 0] *= -1
    return d


def column_types():
    import pandas as pd
    c = pd.read_csv(os.path.join(HERE, 'data', 'ol_columns.csv'))
    return sorted(set(c.iloc[:, 1]))


def preferred_directions(net, ftype, col):
    """Each T4/T5 subtype's preferred motion direction in flyvis's hex frame: the central column's peak
    response to ON (T4) or OFF (T5) edges sweeping across the eye in 12 directions at 13 columns/s."""
    p = col[ftype == 'R1']
    th = np.arange(12) * np.pi / 6
    e = np.stack([np.cos(th), np.sin(th)], 1)
    front = (np.arange(-25, 100) * DT * 13 - 16)[None, :, None]                  # edge position over time
    behind = (p @ e.T).T[:, None, :] < front                                      # 12 dirs x frames x hexals
    centre = (col == 0).all(1)
    out = {}
    for level, subs in ((1.0, SUB[:4]), (0.0, SUB[4:])):
        x = np.where(behind, level, 0.5)[:, :, None].astype(np.float32)
        act = net.simulate(torch.tensor(x), DT, initial_state=net.steady_state(1.0, DT, 12)).numpy()
        for s in subs:
            r = act[:, 25:, (ftype == s) & centre][..., 0].max(1)
            v = (r - r.min()) @ e
            out[s] = v / np.linalg.norm(v)
    return out


def column_layout(brain, dirs):
    """Where every right optic lobe column sits in flyvis's hex frame.

    FlyWire's column assignment says which column each cell is in, not where it is. Layout: each column's
    six most strongly wired partner columns are its neighbours, and classical MDS of hop distances lays the
    796 columns out flat. Orientation: LPLC2 looming detectors collect each motion direction from the side
    of their receptive field that motion moves outward from (Klapoetke et al. 2017), so the rotation or
    reflection that best lines up each LPLC2's per-subtype input offsets with that subtype's preferred
    direction is the true one. Returns (columns x 2, {root_id: column})."""
    import pandas as pd
    from scipy.sparse.csgraph import shortest_path
    c = pd.read_csv(os.path.join(HERE, 'data', 'ol_columns.csv'))
    c.columns = ['root_id', 'type', 'col']
    c = c[c.col != 'not assigned']
    cid = dict(zip(c.root_id, c.col.astype(int) - 1))
    n = max(cid.values()) + 1
    e = pd.read_parquet(os.path.join(HERE, 'Connectivity_783.parquet'),
                        columns=['Presynaptic_ID', 'Postsynaptic_ID', 'Connectivity'])
    ol = e[e.Presynaptic_ID.isin(cid) & e.Postsynaptic_ID.isin(cid)]
    i, j = ol.Presynaptic_ID.map(cid).to_numpy(), ol.Postsynaptic_ID.map(cid).to_numpy()
    W = np.zeros((n, n))
    np.add.at(W, (i, j), ol.Connectivity.to_numpy(float))
    W = W + W.T
    np.fill_diagonal(W, 0)
    A = np.zeros((n, n))
    A[np.arange(n)[:, None], np.argsort(-W, 1)[:, :6]] = 1
    D = shortest_path(np.maximum(A, A.T), unweighted=True, directed=False)
    J = np.eye(n) - 1 / n
    val, vec = np.linalg.eigh(-J @ (D ** 2) @ J / 2)
    X = vec[:, -2:] * np.sqrt(val[-2:])

    lplc2 = set(int(r) for r in brain.ids[brain.groups['LPLC2']])
    typ = dict(zip(c.root_id, c.type))
    t = e[e.Postsynaptic_ID.isin(lplc2) & e.Presynaptic_ID.isin(cid)]
    t = t.assign(s=t.Presynaptic_ID.map(typ), x=t.Presynaptic_ID.map(cid))
    t = t[t.s.isin(SUB)]
    M = np.zeros((2, 2))
    for _, g in t.groupby('Postsynaptic_ID'):
        w = g.Connectivity.to_numpy(float)
        centre = (X[g.x] * w[:, None]).sum(0) / w.sum()
        for s, h in g.groupby('s'):
            hw = h.Connectivity.to_numpy(float)
            M += hw.sum() * np.outer(dirs[s], (X[h.x] * hw[:, None]).sum(0) / hw.sum() - centre)
    U, _, Vt = np.linalg.svd(M)
    X = (X - X.mean(0)) @ (U @ Vt).T                                        # rotation or reflection
    X *= EXTENT / np.percentile(np.linalg.norm(X, axis=1), 98)             # fill flyvis's eye
    return X, cid


def mapping(brain, net):
    """(brain neuron, flyvis unit, eye) for every optic lobe cell that can be placed: eye 0 = left, 1 = right.
    Cached in data/eye_map_<extent>.npz, it takes ~30 s to work out."""
    cache = os.path.join(HERE, 'data', f'eye_map_{EXTENT}.npz')
    if os.path.exists(cache):
        z = np.load(cache)
        return z['cells'], z['units'], z['eyes']
    from brain import positions3d
    nodes = net.connectome.nodes
    ftype = np.array([t.decode() if isinstance(t, bytes) else str(t) for t in nodes.type[:]])
    fu, fv = np.array(nodes.u[:]), np.array(nodes.v[:])
    col = np.stack([fu + fv / 2, fv * np.sqrt(3) / 2], 1)                   # flyvis hex grid, spacing 1
    X, cid = column_layout(brain, preferred_directions(net, ftype, col))
    pos = positions3d(brain.ids)
    cells, units, eyes = [], [], []
    for s in sorted(set(column_types()) & set(ftype) & set(brain.groups)):
        fcol = np.flatnonzero(ftype == s)
        ix = brain.groups[s]
        right = [i for i in ix[brain.side[ix] == 'right'] if int(brain.ids[i]) in cid]
        unit = {}
        for i in right:
            unit[i] = fcol[((col[fcol] - X[cid[int(brain.ids[i])]]) ** 2).sum(1).argmin()]
            cells.append(i), units.append(unit[i]), eyes.append(1)
        if not unit:
            continue
        rp = pos[list(unit)]
        # ponytail: left cells borrow the column of their mirror-image right twin (soma position); a published left column map would replace this
        for i in ix[brain.side[ix] == 'left']:
            m = pos[i] * [-1, 1, 1]
            k = int(((rp - m) ** 2).sum(1).argmin())
            cells.append(i), units.append(unit[list(unit)[k]]), eyes.append(0)
    cells, units, eyes = np.array(cells), np.array(units), np.array(eyes)
    np.savez(cache, cells=cells, units=units, eyes=eyes)
    return cells, units, eyes


class Eyes:
    def __init__(self, brain):
        view = NetworkView(flyvis.results_dir / 'flow/0000/000')
        self.net = view.init_network()
        if EXTENT != view.dir.config.network.connectome.extent:
            cfg = copy.deepcopy(view.dir.config.network)
            cfg.connectome.extent = EXTENT
            small = Network(**cfg)
            small.load_state_dict(self.net.state_dict())
            self.net = small
        self.eye = BoxEye(EXTENT, 13)
        cells, units, eyes = mapping(brain, self.net)
        keep = np.isin(brain.label[cells].astype(str), DRIVE)
        self.cells, self.units, self.eyes = cells[keep], units[keep], eyes[keep]
        self.types = sorted(set(str(brain.label[i]) for i in self.cells))
        self.motion = np.isin(brain.label[self.cells].astype(str), SUB)              # T4/T5: sim.py gains them apart
        self.state0 = self.net.steady_state(1.0, DT, 2)
        self.rest = self.net.simulate(torch.full((2, 5, 1, self.eye.hexals), 0.5), DT,
                                      initial_state=self.state0)[:, -1].numpy()
        self.lo, self.gain, self.hz = self.calibrate(brain)
        # the I panel's map: per facet, its most active motion detector (T4/T5, each type's units are in facet order)
        ftype = np.array([t.decode() if isinstance(t, bytes) else str(t) for t in self.net.connectome.nodes.type[:]])
        label = brain.label[self.cells].astype(str)
        self.flow_units = np.stack([np.flatnonzero(ftype == t) for t in SUB])                  # 8 x hexals
        first = [np.flatnonzero(label == t)[0] for t in SUB]
        self.flow_lo, self.flow_gain = self.lo[first, None], (self.gain / self.hz)[first, None]
        self.flow = None
        self.reset()

    def reset(self):
        self.mean, self.clock, self.prev, self.state = None, 0.0, None, self.state0

    def calibrate(self, brain):
        """Per-cell threshold, gain and top rate from each type's responses to a textured scene drifting past the
        eyes right, left, down and up: each T4/T5 subtype prefers one of the four, so all four are calibrated alike
        (drifting one way only set T4b's threshold 4.5x T4d's)."""
        rng = np.random.default_rng(0)
        tex = np.repeat(np.repeat(rng.random((48, 48)), 8, 0), 8, 1).astype(np.float32)
        drive = []
        for axis, sign in ((1, 1), (1, -1), (0, 1), (0, -1)):
            self.reset()
            acts = [self._run(self.box(np.stack([f, f])), 1)
                    for f in (np.roll(tex, sign * 3 * k, axis)[:128, :128] for k in range(60))]
            drive.append((np.stack(acts[10:]) - self.rest[None]).clip(0)[:, self.eyes, self.units])   # frames x cells
        drive = np.concatenate(drive)
        label = np.array([str(brain.label[i]) for i in self.cells])
        lo, gain, hz = np.zeros(len(self.cells)), np.zeros(len(self.cells)), np.zeros(len(self.cells))
        for t in self.types:
            m = label == t
            q, top, hz[m] = (MOTION_QUIET, MOTION_TOP, MOTION_HZ) if t in SUB else (QUIET, TOP, MAX_HZ)
            a, z = np.percentile(drive[:, m], [q, top])
            lo[m], gain[m] = a, hz[m] / max(z - a, 1e-4)
        self.reset()
        return lo, gain, hz

    def box(self, img):
        """Facets (2 x hexals) from two flat pictures (2 x H x W), for test scenes; the left one is mirrored so
        both look out the same way."""
        img = np.stack([img[0][:, ::-1], img[1]]).astype(np.float32)
        return self.eye(torch.tensor(img)[:, None])[:, 0, 0].numpy()

    def _run(self, facets, n):
        """Feed facets (2 x hexals) for n flyvis steps, easing in from the last ones. Mean activity per unit."""
        hexals = torch.tensor(facets, dtype=torch.float32)[:, None, None]             # 2 x 1 x 1 x hexals
        prev = hexals if self.prev is None else self.prev
        self.prev = hexals
        w = torch.arange(1, n + 1, dtype=torch.float32).view(1, n, 1, 1) / n
        states = self.net.simulate(prev + (hexals - prev) * w, DT, initial_state=self.state, as_states=True)
        self.state = states[-1]
        return torch.stack([s.nodes.activity for s in states], 1).mean(1).numpy()     # eyes x units

    def step(self, left, right, seconds):
        """Each eye's facet brightness (0..1, hexals, flyvis order) seen for `seconds`. Returns firing rates (Hz)
        for self.cells."""
        img = np.stack([left, right]).astype(np.float32)
        m = img.mean(axis=1, keepdims=True)
        self.mean = m if self.mean is None else ADAPT * self.mean + (1 - ADAPT) * m
        img = np.clip(0.5 * img / np.maximum(self.mean, 1e-3), 0, 1)                 # adapted: mean -> 0.5
        self.clock += seconds
        n = int(self.clock / DT)
        self.clock -= n * DT
        if n == 0:
            return None
        act = self._run(img, n)
        f = (act - self.rest).clip(0)[:, self.flow_units]                                       # eyes x 8 x hexals
        self.flow = (255 * np.clip(self.flow_gain * (f - self.flow_lo), 0, 1).max(1)).astype(np.uint8)
        drive = (act - self.rest).clip(0)[self.eyes, self.units]
        return np.clip(self.gain * (drive - self.lo), 0, self.hz)


def self_check():
    """A dark disc looming, receding, or a bar sweeping, in front of both eyes: which drives escape?

    Fair test: every stimulus starts from 1 s of adapted grey and runs 1 s, then holds its last frame 0.3 s.
    The loom is a real approach (half-angle atan(l/v / time to contact), l/v = 100 ms, half-angle 6 to 90 degrees);
    the recede is the same frames backwards, its disc faded in over the grey second so it doesn't arrive as a
    dimming flash; the bar crosses the eye in the same second."""
    import time
    from fastbrain import FastBrain
    b = FastBrain(seed=9, fix_smell=True, wiring='il3LN6')
    t0 = time.perf_counter()
    eyes = Eyes(b)
    print(f'eyes ready in {time.perf_counter() - t0:.0f} s: {len(eyes.cells)} cells of {len(eyes.types)} types '
          f'({(eyes.eyes == 0).sum()} left, {(eyes.eyes == 1).sum()} right)')
    # Godot's facets put +v toward the front, so T4a (among tangential cells it feeds HS/VCH, front-to-back like them) must
    # prefer -v; with +v toward the back every eye was mirrored and turning motion drove the wrong side's HS cells
    nodes = eyes.net.connectome.nodes
    ftype = np.array([t.decode() if isinstance(t, bytes) else str(t) for t in nodes.type[:]])
    u, v = np.array(nodes.u[:]), np.array(nodes.v[:])
    pd = preferred_directions(eyes.net, ftype, np.stack([u + v / 2, v * np.sqrt(3) / 2], 1))   # as mapping()'s frame
    assert pd['T4a'][1] < -0.9 and pd['T4b'][1] > 0.9, ('T4a should prefer -v (front to back)', pd)
    b.live_start(eyes.types + ['LPLC2'])
    slot = {int(t): k for k, t in enumerate(b.targets)}
    slots = np.array([slot[int(c)] for c in eyes.cells])
    H = W = 64                                    # upscaled to the eye's 31 columns: ~2.7 degrees per pixel
    N, HOLD, LEAD = 20, 6, 20                     # 50 ms frames
    yy, xx = np.mgrid[0:H, 0:W]
    disc = (yy - (H - 1) / 2) ** 2 + (xx - (W - 1) / 2) ** 2
    r = [min(32.0, np.degrees(np.arctan2(0.1, (N - k) * 0.05)) / 2.7) for k in range(1, N + 1)]   # px

    def frame(kind, k):
        f = np.full((H, W), 0.6, np.float32)
        if k < 0:
            if kind == 'recede':
                f[disc < r[-1] ** 2] = 0.6 - 0.55 * (k + LEAD + 1) / LEAD
            return f
        k = min(k, N - 1)
        if kind == 'loom':
            f[disc < r[k] ** 2] = 0.05
        elif kind == 'recede':
            f[disc < r[N - 1 - k] ** 2] = 0.05
        elif kind == 'sweep':
            x0 = -8 + 80 * k / (N - 1)
            f[:, (xx[0] > x0) & (xx[0] < x0 + 8)] = 0.05
        return f

    out, lplc2, seen = {}, {}, {}
    for kind in ('loom', 'recede', 'sweep'):
        spikes, lp, opt = [], [], []
        t_eye = t_brain = 0.0
        for _ in range(TRIALS):
            b.rest()
            eyes.reset()
            n = lpk = 0
            for k in range(-LEAD, N + HOLD):
                f = frame(kind, k)
                facets = eyes.box(np.stack([f, f]))               # Godot's job in the app: not timed
                t1 = time.perf_counter()
                hz = eyes.step(*facets, 0.05)
                t2 = time.perf_counter()
                rates = np.zeros(len(b.targets))
                if hz is not None:
                    rates[slots] = hz
                c = b.run(500, rates)
                t_eye, t_brain = t_eye + t2 - t1, t_brain + time.perf_counter() - t2
                if k >= 0:
                    n += c[b.groups['DNp01']].sum()
                    lpk = max(lpk, (c[b.groups['LPLC2']] > 0).sum())
                    opt.append((c[eyes.cells] > 0).mean())
            spikes.append(n)
            lp.append(lpk)
        out[kind], lplc2[kind], seen[kind] = np.mean(spikes), np.mean(lp), np.mean(opt)
        steps = TRIALS * (LEAD + N + HOLD)
        print(f'{kind:7s} escape neuron DNp01 {out[kind]:5.1f} spikes ({np.count_nonzero(spikes)}/{TRIALS} fired), '
              f'LPLC2 firing at once {lplc2[kind]:5.1f} of {len(b.groups["LPLC2"])}, optic cells firing {100 * np.mean(opt):4.1f}%   '
              f'(eyes {t_eye / steps * 1000:.0f} ms, brain {t_brain / steps * 1000:.0f} ms per 50 ms)')
    # only the stimulus frames count now, not the 1 s of grey: ~0.5-1% of optic cells fire, so 0.1% is the floor
    assert max(seen.values()) > 0.001 and min(seen.values()) > 0, 'the optic lobes should fire when the eyes see something'
    assert lplc2['loom'] > max(lplc2['recede'], lplc2['sweep']), 'LPLC2 should prefer looming (Klapoetke et al. 2017)'
    assert out['loom'] > max(out['recede'], out['sweep']), 'looming should drive the escape neuron hardest'
    print('looming drives LPLC2 and the escape neuron hardest')
    head_check(b, eyes)


def head_check(b, eyes, speed=60.0, secs=2.0, still=4.5):
    """Head yaw through the game's own step (sim.Sim), with the eyes riding the head as the game's cameras do, so the
    loop is closed. First a still textured scene (a checker floor and a striped wall, contrast 0.4) for `still` s after
    the eyes have faded in: the head should stay centred, but it doesn't. In this scene the right DNp15 fires ~40-60 Hz
    and the left 0 (the right HSE fires harder too; T4/T5-driven, gone with the motion channels off), so the head parks
    at about +7 deg. Other still scenes (finer or coarser checks, a near wall) gave
    0 Hz, and a still drum ~10 Hz left and ~5 right (experiments/optomotor.py): it depends on the scene. HS to DNp15 is lopsided like DNa02 (README). Nothing is subtracted to hide it. Then a striped drum (30 degree period, contrast 0.8) turns clockwise, then
    counter-clockwise: the head must follow it each way."""
    import random
    from sim import Sim, HEAD_MAX
    random.seed(1)
    s = Sim(b, eyes)
    dirs = [facet_dirs(True), facet_dirs(False)]

    def look(scene, drum):
        """Both eyes' facets with the head turned s.head degrees (+ = right, clockwise from above)."""
        h = np.radians(s.head)
        out = []
        for d in dirs:
            x, y, z = d[..., 0] * np.cos(h) - d[..., 2] * np.sin(h), d[..., 1], d[..., 0] * np.sin(h) + d[..., 2] * np.cos(h)
            az = np.degrees(np.arctan2(x, -z))
            if scene == 'drum':
                f = 0.5 + 0.4 * np.sign(np.sin(2 * np.pi * (az - drum) / 30))
            elif scene == 'room':                 # experiments/optomotor.py's walk scene, standing: a floor of 2 mm checks
                s_f = np.where(y < -1e-6, 1.0 / np.maximum(-y, 1e-6), np.inf)    # (0.5 +- 0.4) 1 mm below the eyes,
                s_w = 300.0 / np.sqrt(x ** 2 + z ** 2)                           # a wall of 30 degree stripes 300 mm round
                s_ = np.minimum(s_w, s_f)
                fade = np.clip(2.0 / (s_ * np.radians(FACET)), 0, 1)             # checks smaller than a facet fade
                floor = 0.5 + 0.4 * fade * np.sign(np.sin(np.pi * s_ * x / 2.0) * np.sin(np.pi * s_ * z / 2.0))
                f = np.where(s_f < s_w, floor, 0.5 + 0.4 * np.sign(np.sin(2 * np.pi * az / 30)))
            else:
                f = np.full(x.shape, 0.5)
            out.append(f.mean(1))
        return out

    def run(scene, secs, sign=0):
        drum, yaws = 0.0, []
        for _ in range(round(secs / 0.05)):
            drum += sign * speed * 0.05
            s.sight = look(scene, drum)
            s.world.flight = None                 # in the air its eyes are shut (efference copy): keep it down
            st = s.step()
            yaws.append(st['head_yaw'])
        c = dict(st['cmds'])
        print(f'{scene} {["still", "clockwise", "counter-clockwise"][sign]}: head {yaws[-1]:+.1f} deg (path '
              + ' '.join(f'{y:+.0f}' for y in yaws[::10]) + f'), DNp15 L {c["head left (DNp15 L)"]} R {c["head right (DNp15 R)"]} Hz')
        return np.array(yaws)

    run('grey', 1.5)                              # the eyes warm up and fade in (sim.EYE_WARM)
    room = run('room', still)
    # measured: +7.1 deg at 4.5 s, creeping toward ~9 (0.15 deg/s per Hz x ~60 Hz x 1 s leak). The bound only catches
    # a runaway to the clamp; the offset itself is the model's, and is printed
    assert np.abs(room).max() < 12, ('the head ran away in a still room', room)
    hse = [s.rates[s.idx('HSE@' + k)].mean() for k in ('left', 'right')]
    print(f'still room: HSE L {hse[0]:.0f} R {hse[1]:.0f} Hz (lopsided wiring, see README)')
    offset, s.head = room[-1], 0.0                # the drum starts from a centred head
    for sign in (1, -1):
        y = sign * run('drum', secs, sign)
        assert y[-10:].min() > 3, ('the head should follow the drum', sign, y)
        assert np.abs(y).max() <= HEAD_MAX
    print(f'the head follows the drum both ways (DNp15, gaze stabilisation); still room offset {offset:+.1f} deg')


if __name__ == '__main__':
    self_check()
