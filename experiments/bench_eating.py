"""How fast is a 50 ms brain step while the fly eats (sugar: much of the brain busy) and while idle?

    set PYTHONPATH=. && .venv\Scripts\python experiments\bench_eating.py [steps]
Real time needs a 50 ms step to take under 50 ms of wall time. The fly stops and restarts eating by itself,
so the eating figure averages only the steps it spent eating (its brain busiest).
"""
import random, sys, time
import numpy as np
from fastbrain import FastBrain
from lab import ODOR_ORNS
from sim import Sim

N = int(sys.argv[1]) if len(sys.argv) > 1 else 40
random.seed(0)                              # the world's walking is random too
b = FastBrain(seed=3, fix_smell=True, wiring='il3LN6')
b.enable_learning(ODOR_ORNS, rate=0.15)
s = Sim(b)
run, kernel = b.run, []
def timed_run(*a, **k):                     # the kernel alone, apart from the rest of Sim.step
    t = time.perf_counter()
    c = run(*a, **k)
    kernel.append((time.perf_counter() - t, b.na, int(c.sum()), int((c > 0).sum())))
    return c
b.run = timed_run

def bench(label, n, eating):
    rows = []
    for _ in range(6 * n):
        if not s.world.items and eating:
            s.command({'cmd': 'action', 'name': 'sugar'})
        t = time.perf_counter()
        st = s.step()
        if st['eating'] == eating:
            rows.append((time.perf_counter() - t,) + kernel[-1])
            if len(rows) == n:
                break
    k = np.array(rows)
    print(f'{label:7s} {1000 * k[:, 0].mean():6.1f} ms/step (kernel {1000 * k[:, 1].mean():5.1f}, worst step '
          f'{1000 * k[:, 0].max():5.1f})  active {k[:, 2].mean():5.0f}  spikes {k[:, 3].mean():5.0f}  firing {k[:, 4].mean():5.0f}'
          f'  over {len(k)} steps')

s.command({'cmd': 'action', 'name': 'sugar'})   # as the sim.py self-check: sugar from the start, it eats
for _ in range(5):                          # compile, settle
    s.step()
bench('eating', N, True)
s.command({'cmd': 'action', 'name': 'take'})
s.command({'cmd': 'scene', 'name': 'roam'})
for _ in range(20):                         # let the activity die down
    s.step()
bench('idle', N, False)
