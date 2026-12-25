"""A shadow over the food: does the threat shut her mouth, and does it get there before she jumps?

Gibson, Gonzalez, Fernandez, Ramasamy, Tabachnik, Du, Felsen, Maire, Perona & Anderson 2015 (Current Biology 25:1401,
doi:10.1016/j.cub.2015.03.058): a repeated overhead shadow disperses feeding flies from the food, and they are slow to
come back - a defensive internal state that outlasts the shadow by tens of seconds.

THE SHADOW ITSELF IS A LABELLED RULE, not vision: lab.World.senses drives LPLC2 at STIM_HZ x (chunks + 1) / 8
(lab.py, World.loom). Everything after LPLC2 is wiring. The game reads MN9 as EAT (>= FEED_HZ 20) and DNp01's 100 ms
mean as RUN (>= ESCAPE_HZ 60), and a jump clears the shadow, so the ORDER of those two crossings decides what the
player ever sees.

Registered 2026-12-26, before anything was driven: this commit holds REGISTERED and nothing else. The numbers, and
the graded verdict per clause, land in the next commit.

    set PYTHONPATH=. && .venv\\Scripts\\python experiments\\threat_meal.py
"""
# Each clause: what it predicts, and what would falsify it. Measured on FastBrain(fix_smell=True, wiring='il3LN6'),
# seeds 1-3, 1 s from rest unless the clause says chunks, the meal being LB3c at 150 Hz throughout.
REGISTERED = [
    ('a', 'veto',
     'LB3c 150 Hz + LPLC2 150 Hz: MN9 = 0 Hz in 3/3 and CB0553 = 0 Hz in 3/3; at LPLC2 40 Hz MN9 stays >= 55 Hz',
     'MN9 > 10 Hz at LPLC2 150 Hz in any seed'),
    ('b', 'mechanism',
     'silencing CB0565 alone restores MN9 to >= 30 Hz under sugar + loom 150 Hz',
     'MN9 stays below 10 Hz - the veto is carried by something other than CB0565 and the mechanism claim is wrong'),
    ('c', 'specificity',
     'of touch (BM_*), CO2 (ORN_V), musty and fruity at 150 Hz on the same meal, none drops MN9 below 40 Hz, '
     'while bitter does',
     'any of those four drops MN9 below 20 Hz'),
    ('d', 'no persistence',
     'after the loom stops, MN9 is back above FEED_HZ (20) within 3 chunks of 50 ms, 3/3 - Gibson\'s decaying '
     'state is not in this wiring',
     'MN9 stays below FEED_HZ for more than 3 chunks in any seed'),
    ('e', 'ordering',
     "with the game's own ramp on a fly already eating, the chunk at which DNp01's 100 ms mean first crosses "
     'ESCAPE_HZ (60) is EARLIER than the chunk at which MN9 first falls below FEED_HZ (20), in 3/3 - she jumps '
     "before the meal stops, and lab.py's \"Fear beats food\" line can never fire",
     'MN9 falls below FEED_HZ first (or at the same chunk) in any seed'),
]

if __name__ == '__main__':
    for key, name, claim, falsifier in REGISTERED:
        print(f'({key}) {name}: {claim}\n      FALSIFIED IF {falsifier}')
