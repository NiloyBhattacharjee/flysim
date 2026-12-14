"""Escape direction: does a shadow on one side drive the FAR side's steering neurons (DNa02, DNa01)?

One eye's looming cells (LPLC2, 210 cells) at 75 Hz for 1 s from rest, fresh seeds 4-6, the game's wiring without the DN1a bias sim.py adds. DNa02/DNa01
L/R = max over each side's cell. Controls: both eyes at 75 Hz, and LC10a (object/courtship cells) on the left, which
should steer the other way. Then a rate sweep, PVLP141 silencing (the top 2-hop link LPLC2 L -> DNa02 R), and the game
check: the shadow's real drive (LPLC2 = 150 Hz x loom, loom ramping 1/8 -> 1 over 8 chunks of 50 ms, no rest between)
on one eye only, chunk by chunk: when does the giant fiber (DNp01 >= ESCAPE_HZ 60, the jump) fire vs when does the far
DNa02 pass 20 Hz?
Prediction (journal 2026-12-14 item 16): LPLC2 left 75 gives DNa02 R >= 20 and L <= 5 in 3/3, mirrored for right; both
75 gives |DNa02 L-R| < 10 in 3/3; LC10a left 75 gives DNa02 L-R >= +30 in 3/3. Falsified if the away sign is wrong in any
seed, if far-near < 10 in 2/3, or if LC10a does not steer the opposite way.
Result (2026-12-14): PASS, but not in the game (the jump comes first). LPLC2 left 75: DNa02 L/R 0/33, 0/25, 0/32 (DNa01
0/33, 0/26, 0/33); right 75: 33/0, 35/0, 35/0 (DNa01 17/0, 19/0, 19/0); both 75: 2/8, 2/6, 5/6 (DNa01 0); LC10a left 75:
86/0, 86/0, 96/0, toward. Sweep, left: 20 Hz 0/0, 40 Hz 0/6, 0/3, 0/2, 150 Hz 0/35, 0/25, 0/30. PVLP141 off: left 75
DNa02 0/23, 0/24, 0/19 (DNa01 0/13, 0/12, 0/12), right 75 20/0, 20/0, 26/0 (DNa01 1-4/0), so PVLP141 carries part of
it, most of DNa01's. Game ramp on one eye: the GF reaches 60 Hz in chunk 1 (50-100 ms) in 5/6 runs, chunk 0 in 1; the
far DNa02 reaches 20 Hz in chunk 1-3; the far-near DNa02 vote summed up to the jump chunk is 0 in 5/6 (+20 in 1).

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\loom_side.py      (about a minute)
"""
import numpy as np
from fastbrain import FastBrain, _seed

SEEDS = (4, 5, 6)
b = FastBrain(seed=1, fix_smell=True, wiring='il3LN6')       # the game's default brain
b.live_start(['LPLC2', 'LC10a'])
sel = lambda t, k: b.groups[t][b.side[b.groups[t]] == k]
mx = lambda r, t, k: r[sel(t, k)].max(initial=0)

def show(name, rates):
    out = []
    for s in SEEDS:
        _seed(s); b.rest(); r = b.live_step(rates, 1000)
        out.append([mx(r, t, k) for t in ('DNa02', 'DNa01', 'PVLP141') for k in ('left', 'right')])
    o = np.array(out)
    print(f'{name:24s} ' + '   '.join(f'{t} L/R ' + ', '.join(f'{a:.0f}/{c:.0f}' for a, c in o[:, 2 * i:2 * i + 2])
                                     for i, t in enumerate(('DNa02', 'DNa01', 'PVLP141'))), flush=True)
    return o[:, 0] - o[:, 1], o[:, 0], o[:, 1]               # DNa02 L - R, L, R per seed

d_l, l_l, r_l = show('LPLC2 left 75', {'LPLC2@left': 75})
d_r, l_r, r_r = show('LPLC2 right 75', {'LPLC2@right': 75})
d_b, _, _ = show('LPLC2 both 75', {'LPLC2': 75})
d_c, _, _ = show('LC10a left 75', {'LC10a@left': 75})
for hz in (20, 40, 150):
    show(f'LPLC2 left {hz}', {'LPLC2@left': hz})
b.silence(['PVLP141'])
show('PVLP141 off: LPLC2 L 75', {'LPLC2@left': 75})
show('PVLP141 off: LPLC2 R 75', {'LPLC2@right': 75})
b.silence(['PVLP141'], False)

far_l, far_r = -d_l, d_r                                     # far - near, each way
ok = (r_l >= 20).all() and (l_l <= 5).all() and (l_r >= 20).all() and (r_r <= 5).all() and (np.abs(d_b) < 10).all() and (d_c >= 30).all()
bad = (far_l <= 0).any() or (far_r <= 0).any() or (far_l < 10).sum() >= 2 or (far_r < 10).sum() >= 2 or (d_c <= 0).any()
print(f'\nfar-near: left shadow {far_l}, right shadow {far_r}; both |L-R| {np.abs(d_b)}; LC10a L-R {d_c}')
print('PASS' if ok and not bad else 'FAIL' + (' (falsified)' if bad else ' (below prediction)'))

# the game: the shadow's ramp on one eye, 50 ms chunks, state carried over as in lab.py; first chunk each crosses
print('\nthe game\'s shadow on one eye (LPLC2 = 150 x loom, 50 ms chunks): GF (DNp01 max) and far DNa02 per chunk')
for side, far in (('left', 'right'), ('right', 'left')):
    for s in SEEDS:
        _seed(s); b.rest(); gf, dn, jump, steer, vote, vote_at_jump = [], [], None, None, 0.0, 0.0
        for k in range(12):
            r = b.live_step({f'LPLC2@{side}': 150 * min(1.0, (k + 1) / 8)}, 50)
            gf.append(max(mx(r, 'DNp01', 'left'), mx(r, 'DNp01', 'right')))   # as lab.py: max of both sides
            dn.append(mx(r, 'DNa02', far))
            vote += dn[-1] - mx(r, 'DNa02', side)
            jump = k if jump is None and gf[-1] >= 60 else jump
            steer = k if steer is None and dn[-1] >= 20 else steer
            if k == jump: vote_at_jump = vote
        print(f'{side} shadow seed {s}: jump chunk {jump}, far DNa02 >= 20 chunk {steer}, far-near vote by the jump '
              f'{vote_at_jump:+.0f}; GF ' + ' '.join(f'{x:.0f}' for x in gf) + ' | far DNa02 ' + ' '.join(f'{x:.0f}' for x in dn), flush=True)
