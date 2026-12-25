"""A goal she can hold: is PFL3 a real, SYMMETRIC steering command? (backlog item 26)

Westeinde, Kellogg, Dawson, Lu, Hamburg, Midler, Druckmann & Wilson 2024 (Nature 626(8000):819,
doi:10.1038/s41586-024-07039-2): PFL3 cells compare the fly's heading with an internal goal, and the LEFT minus RIGHT
PFL3 difference is the turn. Their two populations carry bumps offset about +-90 degrees from the goal, so the
difference runs with the SINE of the bearing error: zero on course, largest across the goal, and zero again facing
exactly away.

CAVEAT FIRST, because it is the honest half of this item and it is measured, not assumed: THE GOAL IS A RULE. In v783
nothing this model carries can set it. EPG (the heading compass, 47 cells) at 150 Hz leaves PFL3 at 0-2 Hz, because
EPG -> PFL3 is only +671 synapses against Delta7's -1833 and Delta7 is firing; silencing Delta7 wakes PFL3 but
bilaterally EQUALLY (L 14 / R 16), which is a gate, not a direction; EPG wedge subsets picked by synapse bias give
PFL3 <= 2 Hz either way; and the only inputs that do wake PFL3 (hDeltaA, hDeltaI, PFNp) wake both sides alike and
leave DNa02 at the game's old left bias. The published goal cells cannot do it either: FC2B at 150 Hz leaves PFL3 at
0 Hz despite +785 synapses (piloted, re-checked below). So the connectome here gives the crossed OUTPUT and not the
goal that sets it. The bearing-error -> PFL3 map below is a RULE, labelled one in the docstring, in the code, in
lab.py and in the README.

THE RULE (`goal_sides`, the only invented part, the same shape as lab.World.mote_sides): a goal bearing on the map,
her course from her heading, the error between them, and
    PFL3 on one side = GOAL_MIN + (GOAL_MAX - GOAL_MIN) * |sin(error)|, the other side 0, nothing within GOAL_DEAD.
The driven side is the one whose CROSSED output turns her toward the goal (PFL3 L -> DNa02 R, +258 synapses; PFL3 R ->
DNa02 L, +238; both ipsilateral edges 0). GOAL_DEAD is half the game's 45 degree heading step: inside it she is on the
nearest heading she has and there is nothing to correct. |sin| is the paper's shape, and it has a consequence worth
stating in advance: facing EXACTLY away from the goal the rule gives its floor (20 Hz) and the sign is arbitrary, so
she should NOT turn. That is the PFL3 system's own degeneracy, not a bug, and it is what backlog item 27 (PFL2) is
about; it is predicted here, not counted as a falsifier.

PREDICTION, registered before measuring (8 seeds, 1-8, 1 s from rest, the game's wiring; DNa02 is one cell a side, so
each side's rate is that cell's). Clause (a) is tested at every bearing error the game's 8-way heading can hold off
course, both signs: |error| = 45, 90 and 135 degrees.
  (a) DNa02 CONTRALATERAL to the driven PFL3 >= 60 Hz (the game's TURN_HZ) and IPSILATERAL < 5 Hz, in 8/8 seeds, at
      all six errors.
  (b) SYMMETRY: mirrored errors agree within 25% - |contra(+e) - contra(-e)| / max < 0.25 for e = 45, 90, 135. This
      is the whole point of the item. Every steering channel in this game so far is lopsided (LC10d 1.7x, LC10a 3.1x,
      smell left-only, vision +57 Hz left against -10 right); the pilot puts PFL3 at 0.88, which would make it the
      FIRST one that steers both ways evenly.
  (c) IT OVERRIDES: with a conflicting fruity smell (its ORNs at 150 Hz, the pilot's dose) and with a conflicting
      mote (LC10d one side at 75 Hz, the pilot's dose), a 75 Hz goal pulling the other way FLIPS the steer in 8/8 -
      flip meaning the sign of DNa02 (left - right) reverses. Reported alongside, unregistered and measured the same
      way: whether the flipped difference also clears TURN_HZ, i.e. whether the game would really turn her; and the
      same two conflicts at the GAME's own doses through lab.World.senses() (fruity at SMELL_HZ, the mote at
      STIM_HZ x its bearing level, which is 150/45 Hz and drives DNa02 far harder than the pilot's 75).
  (d) PRE-REGISTERED NEGATIVE, stated as such: the goal CANNOT come from the connectome here. EPG at 150 Hz leaves
      PFL3 under 5 Hz; Delta7 silenced wakes PFL3 bilaterally equal (|L - R| / max < 0.25); hDeltaA, hDeltaI and
      PFNp at 150 Hz wake PFL3 symmetrically and leave DNa02 lopsided the old way (left > right); FC2B at 150 Hz
      leaves PFL3 under 5 Hz. If any of these DID set a lateralised PFL3, that would be a POSITIVE finding - the
      connectome setting its own goal - and must be reported as one.
FALSIFIED if either direction is below 60 Hz, or the asymmetry is over 25%, or the smell or the mote is not flipped in
2 or more of the 8 seeds. Specificity is read out too (DNp01, DNp09, MDN, DNa01), and the one free parameter is the
rule's 20-75 Hz band, which is NOT tuned to make a clause pass: it is the band the prediction was registered with.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\goal_steer.py      (about 10 minutes)
"""
import math

# The RULE. Not wiring: see the caveat above. Kept here until the measurements say whether it belongs in the game.
GOAL_TYPE = 'PFL3'
GOAL_MIN, GOAL_MAX = 20.0, 75.0                     # Hz on the driven side, floor and ceiling of the registered band
GOAL_DEAD = math.radians(22.5)                      # half the game's 45 degree heading step: inside it, on course


def goal_sides(err):
    """PFL3 (left, right) Hz from the bearing error: the goal's map bearing minus her course, in radians, on the
    y-down map, so -pi/2 is straight out to her LEFT - World.mote_sides' convention exactly. A RULE, not vision.

    PFL3 is crossed (left -> the right DNa02), so a goal out to her left drives the RIGHT PFL3. Facing exactly away
    (+-pi) the rule has no side to prefer; the wrap below turns her left at the floor rate, which is under TURN_HZ, so
    she does not turn - see the docstring."""
    err = (err + math.pi) % (2 * math.pi) - math.pi
    if abs(err) < GOAL_DEAD:
        return 0.0, 0.0
    hz = GOAL_MIN + (GOAL_MAX - GOAL_MIN) * abs(math.sin(err))
    return (0.0, hz) if err < 0 else (hz, 0.0)


if __name__ == '__main__':
    d = math.degrees
    for e in (0, 10, 22, 23, 45, 90, 135, 179, 180, 181, -45, -90, -135):
        print(f'error {e:+4.0f} deg -> PFL3 L/R {goal_sides(math.radians(e))[0]:5.1f} / '
              f'{goal_sides(math.radians(e))[1]:5.1f} Hz')
    assert goal_sides(0) == (0.0, 0.0) and goal_sides(math.radians(22)) == (0.0, 0.0), 'on course: PFL3 silent'
    assert goal_sides(math.radians(-90)) == (0.0, GOAL_MAX), 'goal out to her left -> the RIGHT PFL3 at full rate'
    assert goal_sides(math.radians(90)) == (GOAL_MAX, 0.0), 'and mirrored'
    for e in (45, 90, 135):                                    # the rule itself is symmetric; the brain is the test
        assert goal_sides(math.radians(e))[0] == goal_sides(math.radians(-e))[1], e
        assert GOAL_MIN <= max(goal_sides(math.radians(e))) <= GOAL_MAX, e
    assert abs(max(goal_sides(math.pi)) - GOAL_MIN) < 1e-9, 'facing exactly away: the floor rate, and no side to prefer'
    print('rule self-check PASS (the measurement is not in this commit: the prediction is registered first)')
