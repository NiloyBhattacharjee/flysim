"""False escapes: does a heat lamp make the fly jump only because the game reads the giant fiber over one 50 ms chunk?

The game jumps when DNp01 (the giant fiber, max of its 2 cells) reaches ESCAPE_HZ 60 in a 50 ms chunk: 3 spikes. A heat
lamp raises DNp01 to only ~15 Hz on average (VP2_adPN(l) -> PVLP151 -> DNp01, plus DNp70), so Poisson flicker crosses
3 spikes now and then. The proposed readout rule (lab.ESCAPE_MS): jump when the mean of this chunk and the previous one
reaches ESCAPE_HZ (6 spikes in 100 ms). A readout rule picked from a pilot, not a property of the GF; it adds 50 ms of
latency. Conditions, 5 s each from rest, seeds 4-11, the game's brain (il3LN6 + DN1a's bias as sim.py sets it), inputs
at the game's rates: heat lamp on the left (TRN_VP2@left 117 = beside it, 150 = on it), the shadow's ramp (LPLC2 150 x
k/8 per chunk, lab.World.loom), a male's song at 150 and 75 Hz (JO-A*/JO-B*, lab.SONG), and nothing.
Prediction (journal 2026-12-15 item 17): with the 100 ms rule the lamp jumps in <= 1/8 seeds and the shadow and song
150 in 8/8 within 150 ms. Falsified if the lamp jumps in >= 3/8, or any shadow run fails to jump within 200 ms.
`eyes` on the command line also runs vision.py's eye-seen loom / recede / sweep (1 s grey, 1 s stimulus, 0.3 s hold)
at the game's gains (sim.py EYE_GAIN, MOTION_GAIN): do the eye-only jumps survive?

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\false_escape.py [eyes]
"""
import sys
import numpy as np, scipy.sparse as sp
from fastbrain import FastBrain, _seed, W_SYN, tonic_mv
from lab import ESCAPE_HZ, CHUNK_MS, DN1A_TONIC_HZ, STIM_HZ, SONG

SEEDS, SECS = range(4, 12), 5.0
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')
b.set_bias(b.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))
song = [g for p in SONG for g in b.groups if g.startswith(p[:-1])]
eyes = None
if 'eyes' in sys.argv[1:]:
    from vision import Eyes
    from sim import EYE_GAIN, MOTION_GAIN
    eyes = Eyes(b)
b.live_start(['TRN_VP2', 'LPLC2'] + song + (eyes.types if eyes else []))
GF = b.groups['DNp01']


def trace(rates_at, n, extra_at=None):
    """DNp01 (max cell, Hz) per 50 ms chunk; rates_at(k) -> {type: Hz}."""
    return np.array([b.live_step(rates_at(k), CHUNK_MS, extra=extra_at(k) if extra_at else None)[GF].max()
                     for k in range(n)])


def jumps(t):
    """First chunk at which each rule jumps (None = never): one chunk >= ESCAPE_HZ, or the 2-chunk mean."""
    two = (t + np.r_[0.0, t[:-1]]) / 2
    first = lambda x: int(np.argmax(x >= ESCAPE_HZ)) if (x >= ESCAPE_HZ).any() else None
    return first(t), first(two), (t >= ESCAPE_HZ).mean(), (two >= ESCAPE_HZ).mean()


def run(name, rates_at, n=int(SECS * 1000 / CHUNK_MS), extra_at=None, skip=0):
    res = []
    for s in SEEDS:
        _seed(s); b.rest()
        t = trace(rates_at, n, extra_at)[skip:]
        res.append((t, *jumps(t)))
    ms = lambda f: '-' if f is None else f'{(f + 1) * CHUNK_MS}'
    old = [r[1] for r in res]
    new = [r[2] for r in res]
    print(f'{name:22s} mean DNp01 {np.mean([r[0].mean() for r in res]):5.1f} Hz | 50 ms rule: jumps {sum(f is not None for f in old)}/8 '
          f'at {",".join(ms(f) for f in old)} ms, {100 * np.mean([r[3] for r in res]):4.1f}% of chunks | 100 ms rule: '
          f'{sum(f is not None for f in new)}/8 at {",".join(ms(f) for f in new)} ms, {100 * np.mean([r[4] for r in res]):4.1f}%',
          flush=True)
    print(f'{"":22s} seed {SEEDS[0]} chunks (Hz): ' + ' '.join(f'{x:.0f}' for x in res[0][0][:24]), flush=True)
    return old, new


print(f'ESCAPE_HZ {ESCAPE_HZ} over one {CHUNK_MS} ms chunk (50 ms rule) or two (100 ms rule); seeds {SEEDS[0]}-{SEEDS[-1]}')
run('nothing', lambda k: {})
lamp = {hz: run(f'heat lamp left {hz} Hz', lambda k, hz=hz: {'TRN_VP2@left': hz}) for hz in (117, 150)}
shadow = run('shadow ramp', lambda k: {'LPLC2': STIM_HZ * min(1.0, (k + 1) / 8)}, n=20)
sing = {hz: run(f'song {hz} Hz', lambda k, hz=hz: {t: hz for t in song}) for hz in (150, 75)}

# the path: what carries the lamp into the giant fiber (rate change x signed synapses)
pre = np.repeat(np.arange(b.n), np.diff(b.ptr))
W = sp.csr_matrix((b.w / W_SYN, (pre, b.post)), shape=(b.n, b.n)).tocsc()
rate = lambda r: np.mean([(_seed(s), b.rest(), b.live_step(r, 1000))[2] for s in SEEDS[:3]], axis=0)
d = rate({'TRN_VP2@left': 117}) - rate({})
name = lambda i: f'{b.label[i]}({b.side[i][:1]})'
for g in GF:
    c = W[:, [g]].toarray()[:, 0] * d
    top = np.argsort(-c)[:3]
    print(f'lamp -> DNp01({b.side[g][:1]}) dHz {d[g]:+.0f}: ' + ', '.join(f'{name(i)} {W[i, g]:+.0f} syn x {d[i]:+.0f} Hz' for i in top))
syn = lambda a, c: W[b.groups[a]][:, b.groups[c]].sum()
print(f'synapses: VP2_adPN -> PVLP151 {syn("VP2_adPN", "PVLP151"):+.0f}, PVLP151 -> DNp01 {syn("PVLP151", "DNp01"):+.0f}, '
      f'DNp70 -> DNp01 {syn("DNp70", "DNp01"):+.0f}')

if eyes is not None:                                    # vision.py's self-check stimuli, at the game's gains
    H = W_ = 64
    N, HOLD, LEAD = 20, 6, 20
    yy, xx = np.mgrid[0:H, 0:W_]
    disc = (yy - (H - 1) / 2) ** 2 + (xx - (W_ - 1) / 2) ** 2
    r = [min(32.0, np.degrees(np.arctan2(0.1, (N - k) * 0.05)) / 2.7) for k in range(1, N + 1)]

    def frame(kind, k):
        f = np.full((H, W_), 0.6, np.float32)
        if k < 0:
            if kind == 'recede':
                f[disc < r[-1] ** 2] = 0.6 - 0.55 * (k + LEAD + 1) / LEAD
            return f
        k = min(k, N - 1)
        if kind == 'loom':
            f[disc < r[k] ** 2] = 0.05
        elif kind == 'recede':
            f[disc < r[N - 1 - k] ** 2] = 0.05
        else:
            f[:, (xx[0] > -8 + 80 * k / (N - 1)) & (xx[0] < 80 * k / (N - 1))] = 0.05
        return f

    slot = {int(t): k for k, t in enumerate(b.targets)}
    slots = np.array([slot[int(c)] for c in eyes.cells])
    gain = np.where(eyes.motion, MOTION_GAIN, EYE_GAIN)
    for kind in ('loom', 'recede', 'sweep'):
        eyes.reset()
        hz = [eyes.step(*eyes.box(np.stack([frame(kind, k)] * 2)), CHUNK_MS / 1000) for k in range(-LEAD, N + HOLD)]
        hz = [np.zeros(len(slots)) if h is None else h * gain for h in hz]
        run(f'eyes: {kind}', lambda k: {}, n=len(hz), extra_at=lambda k: (slots, hz[k]), skip=LEAD)

lamp_n = max(sum(f is not None for f in lamp[hz][1]) for hz in lamp)
ok = lamp_n <= 1 and all(f is not None and f <= 2 for f in shadow[1] + sing[150][1])   # chunk index 2 = 150 ms
bad = lamp_n >= 3 or any(f is None or f > 3 for f in shadow[1])                       # > 200 ms
print(f'\n100 ms rule: lamp jumps in at most {lamp_n}/8, shadow and song 150 all within 150 ms: '
      + ('PASS' if ok and not bad else 'FAIL' + (' (falsified)' if bad else ' (below prediction)')))
