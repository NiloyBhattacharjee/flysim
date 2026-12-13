"""Can the brain itself steer toward a smell? Trial-averaged left/right readouts (results: Readme, "Smell steering").

Vinegar or fruity ORNs driven harder on one side (a source 2 cells beside it, or one antenna only), naive and after
learning it as good or bad; 400 ms of every 500 ms trial from rest, N trials per side. Prints, per readout, how
much more its left side fires than its right with the source on the left than on the right (+ = toward the source).

    set PYTHONPATH=. && .venv\Scripts\python experiments\smell_steer.py 30      (about 11 minutes)
"""
import sys, time, math
import numpy as np
from fastbrain import FastBrain, DT
from brain import super_classes
from lab import ODOR_ORNS, SMELL_HZ, SMELL_RANGE

N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
MS, SKIP = 500, 100
b = FastBrain(seed=11, fix_smell=True, wiring='il3LN6')
b.enable_learning(ODOR_ORNS, rate=0.15)
types = [t for ts in ODOR_ORNS.values() for t in ts]
b.live_start(types)
sc = super_classes(b.ids)
def sideix(ix, s): return ix[b.side[ix] == s]
def grp(pred): return np.flatnonzero([pred(str(l)) for l in b.label])
GLOM = {'vinegar': ['DP1m', 'DC4'], 'fruity': ['DM1', 'DM2', 'DM3', 'VA2', 'DM4']}
read = {}
for odor, gl in GLOM.items():
    ix = grp(lambda l, gl=gl: 'PN' in l and l.split('_')[0] in gl)
    read[f'{odor} uPNs'] = ix
read['all ORNs driven'] = np.concatenate([b.groups[t] for t in types])
read['all PNs'] = grp(lambda l: 'PN' in l and not l.startswith('ORN'))
read['LH neurons'] = grp(lambda l: l.startswith('LH'))
read['MBONs'] = grp(lambda l: l.startswith('MBON'))
read['all DNs'] = np.flatnonzero(sc == 'descending')
DNS = ['DNa02', 'DNa01', 'DNa03', 'DNa04', 'DNa05', 'DNa11', 'DNb05', 'DNb01', 'DNb06', 'DNg13']
for t in DNS:
    read[t] = b.groups[t]

def trial(odor, cl, cr):
    b.rest()
    r = np.zeros(len(b.targets))
    for t in ODOR_ORNS[odor]:
        r[b.slices[t + '@left']] = cl
        r[b.slices[t + '@right']] = cr
    b.run(round(SKIP / DT), r)
    c = b.run(round((MS - SKIP) / DT), r) / ((MS - SKIP) / 1000)
    return {k: (c[sideix(ix, 'left')].mean(), c[sideix(ix, 'right')].mean()) for k, ix in read.items()}

def cond(odor, cl, cr):
    rows = [trial(odor, cl, cr) for _ in range(N)]
    return {k: np.array([row[k] for row in rows]) for k in read}   # k -> (N, 2)

real_i = SMELL_HZ * math.exp(-(2 - 0.075) / SMELL_RANGE)
real_c = SMELL_HZ * math.exp(-(2 + 0.075) / SMELL_RANGE)
CONTRAST = {'realistic (2 cells, antennae 0.15 mm off midline)': (real_i, real_c), 'one antenna only': (SMELL_HZ, 0.0)}

def learn(odor, reward, punish):
    b.forget()
    if reward or punish:
        rates = {t: SMELL_HZ for t in ODOR_ORNS[odor]}
        for _ in range(20):
            b.live_step(rates, 50, reward, punish)
    return b.odor_values()[odor]

t0 = time.time()
for odor in ('vinegar', 'fruity'):
    for mem, (rw, pn) in {'naive': (0, 0), 'learned good': (1, 0), 'learned bad': (0, 1)}.items():
        v = learn(odor, rw, pn)
        for cname, (hi, lo) in CONTRAST.items():
            L, R = cond(odor, hi, lo), cond(odor, lo, hi)     # source on the left / on the right
            print(f'\n== {odor}, {mem} (value {v:+.2f}), {cname}: ORN {hi:.1f} vs {lo:.1f} Hz, N={N}  [{time.time()-t0:.0f}s]')
            for k in read:
                dl = L[k][:, 0] - L[k][:, 1]     # left-right when source left
                dr = R[k][:, 0] - R[k][:, 1]
                d = dl.mean() - dr.mean()
                se = math.sqrt(dl.var(ddof=1) / N + dr.var(ddof=1) / N)
                print(f'  {k:18s} srcL: L {L[k][:,0].mean():6.1f} R {L[k][:,1].mean():6.1f} | srcR: L {R[k][:,0].mean():6.1f} R {R[k][:,1].mean():6.1f} | '
                      f'(L-R)srcL-(L-R)srcR = {d:+6.2f} +- {se:4.2f} (z {d / se if se else 0:+.1f})')
            sys.stdout.flush()
