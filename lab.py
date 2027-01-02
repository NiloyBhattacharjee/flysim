"""The fly, its little world, and the live screen.  Run the app with:  python fly.py

The fly walks around on its own (a simple built-in walking pattern: this model is the brain
only, there is no leg circuitry), and its real brain decides when to override that:
  EAT   feeding neuron MN9 fires while food touches it      -> it stops and eats
  RUN   escape neuron DNp01 (giant fiber) fires              -> it jumps away
  PAIN  its pain circuits light up (it stepped on bitter)    -> it turns away
  TOUCH its head-bristle touch neurons fire (it bumped into something) -> it backs off
What it senses drives real sensory neurons: taste LB3c/LB1a-d, salt LB3b (+ LB1e for brine), water (Shiu's 18 cells), touch BM_*, looming LPLC2.
Pleasure/pain = neurons that respond only to good / only to bad things (see valence.py).
Smell and heat are left out: in this model they set off a runaway in the antennal lobe.

python lab.py   tests the world rules without loading the brain
"""
import math
import random
import threading
import time
from collections import deque

import numpy as np
from rich.text import Text
from textual import on, work
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import Screen
from textual.widget import Widget
from textual.widgets import Button, Footer, Static

import valence
from brain import WATER
from brainmap import BrainMap, VOID, AMBER, BONE, DIM, BLOOD, PINK, RED, GREEN, YELLOW, RAINBOW

BITTER = ['LB1a', 'LB1b', 'LB1c', 'LB1d']
TOUCH = ['BM_Ant', 'BM_Fr', 'BM_FrOr', 'BM_Hau']
FRUITY = ['ORN_DM1', 'ORN_DM2', 'ORN_DM3', 'ORN_VA2', 'ORN_DM4']     # fruit-ester receptors
MUSTY = ['ORN_DL5', 'ORN_DC1', 'ORN_VM7d', 'ORN_VM7v', 'ORN_DL1']    # a different set: no Kenyon-cell overlap
VINEGAR = ['ORN_DP1m', 'ORN_DC4']                                    # acid receptors
CVA = ['ORN_DA1']                                                    # the male pheromone cVA
# smells it can learn. CO2 (ORN_V) and geosmin (ORN_DA2) are left out on purpose: in this connectome they
# reach ~1 and 0 Kenyon cells, so the mushroom body cannot learn them (in real flies they are innate alarms)
ODOR_ORNS = {'fruity': FRUITY, 'musty': MUSTY, 'vinegar': VINEGAR, 'cva': CVA}
ODOR_OF = {'sugar': 'fruity', 'bitter': 'musty'}                      # sugar smells fruity, poison smells musty
ODOR_NAME = {'cva': "male's cVA"}
SMELL_HZ, SMELL_RANGE, SMELL_MIN = 90, 3.0, 0.06                     # receptor rate at the source; fall-off in cells
# each antenna smells at its own spot, 0.15 mm left / right of the midline (real antennae are ~0.3 mm apart;
# 1 cell = 2 mm). A source beside it then reaches the near antenna ~5% stronger. Each side's ORNs are driven
# on their own; FlyWire labels ORNs by the antenna they come from, and their extra ipsilateral output
# (Gaudry et al. 2013) is already in the wiring, so the model adds no bias of its own.
ANTENNA = 0.075
# OVERSHADOWING, A PREDICTION OF THIS MODEL AND NOT ESTABLISHED IN ADULT DROSOPHILA (experiments/overshadow.py).
# When two smells reach her at once the louder one's Kenyon cells silence the quieter one's through APL feedback
# (Lin et al. 2014's sparsening loop, which v783 has: KC->APL +116,878 synapse-equivalents, APL->KC -98,654). It
# runs on the RATIO: musty keeps 4% of its own Kenyon cells beside fruity 90 Hz at musty 30, 50% at musty 90 and
# 66% at musty 150, so a line only claims it below OVERSHADOW_RATIO.
# OVERSHADOW_MIN_HZ IS JUSTIFIED BY A MEMORY, NOT BY A CELL COUNT. The cell ladder (musty alone lights 0 Kenyon
# cells at 10 Hz, 1 at 15, 8 at 20, 23 at 30) says only that cells exist; what the masking branch claims is that
# there was a MEMORY to lose. Trained alone, musty reaches -0.025/-0.023/-0.023 at 20 Hz - under the registered
# 0.08 bar of clause (b) in 3/3, so a 20 Hz floor would have been claiming a loss that was not there - against
# -0.132/-0.135/-0.086 at 30 Hz, which clears it.
# THE RATIO IS SET BY THE GEOMETRY THE FLOOR NEEDS: with a source under her feet (87.8 Hz) the closest placement
# that still reaches 30 Hz is 3 cells off (33.1 Hz), whose ratio is 0.377 - at 0.35 the masking branch could not
# fire at ANY integer placement, which is item 28's lesson. At that placement musty trains to -0.177/-0.181/
# -0.165 alone and -0.027/-0.024/-0.018 in the mixture. IN THE SHIPPED SCENES ONLY THE QUIET BRANCH EVER SHOWS
# - see overshadow_line.
OVERSHADOW_RATIO, OVERSHADOW_MIN_HZ, KC_CELLS = 0.40, 30.0, 5177     # KC_CELLS: v783 Kenyon cells
DNP32_HZ = 40.0            # the floor innate_line needs; measured reachable, and SPECIFIC, in experiments/dnp32.py
LEARNED_TURN = 0.12                                                  # how strong a memory must be to steer it
PEGS = ['claw_tpGRN', 'dorsal_tpGRN']                                # taste-peg GRNs (yeast)
STIM_HZ = 150                           # full-strength drive: what every rule below uses at level 1
# object fixation. LC10 visual projection neurons answer to a small moving object; silencing them abolishes a male's
# orienting toward it and switching them on down one side alone makes him orient that way (Ribeiro, Drews, Bahl,
# Machacek, Borst & Dickson 2018, Cell 174:607). Caveat: that was MALES in courtship and v783 is a female brain.
# THIS IS A RULE, NOT VISION. vision.py feeds T4/T5, Tm, T2/T3 and LPLC2 only, so nothing in the facet stream reaches
# LC10 (whether flyvis can drive LC10 at all is untested). A mote circling her drives LC10d by its BEARING alone, the
# same shape as the LPLC2 shadow rule (rates = STIM_HZ x level): the near eye at MOTE_NEAR of STIM_HZ, the far eye at
# MOTE_FAR, a cosine between them, so a mote dead ahead drives both the same. LC10d only (188 cells, L 93 / R 95):
# LC10a, the other object type, is ipsilateral too but three times more lopsided (at 75 Hz it drives its own side's
# DNa02 to 96 Hz from the left eye and 31 from the right, against LC10d's 91 and 54), so the game never drives it
# (experiments/fixation.py, the off-target panel). What follows from LC10d is wiring.
# ponytail: MOTE_SPIN circles her at a fixed rate whatever she does, so her steering cannot catch the mote up and the
# fixation loop never closes. Make the bearing follow her heading (mote fixed in the world) if closing it ever matters.
MOTE_TYPE, MOTE_NEAR, MOTE_FAR, MOTE_SPIN = 'LC10d', 1.0, 0.3, 0.6      # MOTE_SPIN: radians per second
# a goal heading she can hold (Westeinde, Kellogg, Dawson, Lu, Hamburg, Midler, Druckmann & Wilson 2024, Nature
# 626(8000):819). PFL3 compares her heading with an internal goal and the LEFT MINUS RIGHT PFL3 difference is the
# turn; the two populations' bumps sit about +-90 degrees either side of the goal, so that difference runs with the
# SINE of the bearing error. A RULE TWICE OVER: the goal is set from outside (the server's `goal` command), and so is
# the map from bearing error to PFL3 rate below. Nothing in v783 can set it - EPG at 150 Hz leaves PFL3 at 1.9 Hz
# over the 12 cells a side and carries no heading (EPG driven left alone gives PFL3 L/R 9/5, right alone 0/5);
# Delta7 is why (-1833 synapses onto PFL3 against EPG's +671), and silencing it wakes PFL3 bilaterally EQUAL
# (27/32 Hz); the published goal cells FC2A/B/C reach 0-15 Hz (experiments/goal_steer.py, clause (d)).
# What follows PFL3 is wiring, and it is exactly crossed: PFL3 left -> DNa02 right +258 synapses, PFL3 right ->
# DNa02 left +238, both ipsilateral edges 0. It is the first steering channel here that is EVEN-HANDED - mirrored
# bearing errors agree to 11-12%, against LC10d's 1.7x and LC10a's 3.1x and smell's left-only turn - and it
# overrides a smell outright (DNa02 L-R +52 -> -71 with a 75 Hz goal the other way) but NOT the mote at the game's
# own dose (+127 -> +75: the mote still wins). GOAL_DEAD is half the game's 45 degree heading step: inside it (or
# exactly on it) she is already on the nearest heading she has, so PFL3 is silent. Unlike the mote's, this loop
# CLOSES, and that is measured: with her heading free and a goal 100 degrees off course, her own DNa02 turn takes
# the bearing error 100 -> 55 -> 10 degrees in 5 steps (250 ms) and then holds it there (sim.py self_check).
GOAL_TYPE, GOAL_MIN, GOAL_MAX = 'PFL3', 20.0, 75.0                      # Hz on the driven side: floor and ceiling
GOAL_DEAD = math.radians(22.5)


def goal_sides(err):
    """PFL3 (left, right) Hz from the bearing error: the goal's map bearing minus her course, in radians, on the
    y-down map, so -pi/2 is straight out to her LEFT (World.mote_sides' convention). A RULE - see GOAL_TYPE.

    PFL3 is crossed, so a goal out to her left drives the RIGHT PFL3. Facing exactly away (+-pi) there is no side to
    prefer: the wrap below turns her left at the floor rate. From REST that leaves DNa02 at L-R +55 Hz, under
    TURN_HZ, so she would not turn (0 of 8 seeds, experiments/goal_steer.py) - but that is the experiment's cold
    operating point, not the game's. In the running game the same case reads +60 to +68 Hz with PFL2 SILENCED, at
    or over TURN_HZ in 8 of 8 brain seeds: she turns there on PFL3 alone (sim.py self_check, the paired control)."""
    err = (err + math.pi) % (2 * math.pi) - math.pi
    if abs(err) <= GOAL_DEAD:            # <=, not <: GOAL_DEAD is EXACTLY half the 45 deg step, so a goal at 22.5
        return 0.0, 0.0                  # or 112.5 deg sits on the boundary from both neighbouring headings
    hz = GOAL_MIN + (GOAL_MAX - GOAL_MIN) * abs(math.sin(err))
    return (0.0, hz) if err < 0 else (hz, 0.0)


# facing away from the goal she turns HARDER (same paper). PFL2 is recruited as the heading swings away from the
# goal; it destabilises heading and raises turning speed, and it names no direction. ANOTHER RULE, the same two
# ways as PFL3's: the goal is set from outside, and so is the map from bearing error to PFL2 rate. The shape is the
# mirror of goal_sides' - zero on course, maximum facing exactly away - and both sides get the SAME rate, because
# PFL2 carries no side. GAIN_HZ is not a tuned number: it is STIM_HZ, the full-strength drive every other rule here
# already uses, and clause (d) below is why it is never raised.
# What follows PFL2 is wiring. PFL2 -> DNa02 is only +8 synapses, so DNa02's rise is INDIRECT; PFL2 -> MDN (the
# moonwalker neurons) is +153, PFL2 -> PFL3 +48, and PFL2 -> DNp01, DNp09, DNa01 are all exactly 0. Measured over 8
# seeds (experiments/goal_gain.py): at 150 Hz PFL2 puts BOTH DNa02 sides over TURN_HZ (68/92 Hz) and it is a gain
# and not a direction - at that registered dose the two sides are 25% apart on the mean and 33% in the worst single
# seed, against the 35% the clause asked for and the 50% that would have made it a second steering signal. The
# lean is to the RIGHT and is about 23 Hz; read it as this model's standing DNa02 asymmetry rather than something
# PFL2 brings, because other bilateral central drives lean just as far here (hDeltaA, hDeltaI and PFNp leave
# DNa02 at L-R +35, +31 and +36 - goal_steer.py - to the LEFT).
# Added to a PFL3 goal it leaves PFL3's direction intact - the contralateral DNa02 still wins in 8/8 at all six
# bearing errors - and raises it (92->133, 101->126, 92->100, 81->88, 90->116, 81->125 Hz).
# It also raises what the GAME turns on, the left-minus-right DIFFERENCE, by +9% to +53%, which was registered as
# something that would NOT happen. Two different reasons, and only one of them is the floor: at +-45 and +-90 the
# ipsilateral DNa02 is silent (0.0 Hz) and cannot go below silent, so a bilateral gain lands on one side; at 180
# degrees it is not silent (it leaves 0) and the difference grows because the side already firing gains more - a
# threshold nonlinearity. BOTH are properties of THIS MODEL's floor, not of the fly: a real DNa02 has a
# spontaneous rate and swings both ways. In the running game the rescue has nothing left to do, and not because
# the floor rises: silence PFL2 there and the quiet side reads 0.0 too. It is the DRIVING side that is already
# past TURN_HZ facing away (+64 Hz, 8 of 8 seeds, PFL2 silenced; with the quiet side at 0 that IS the
# driving side).
# WHAT PFL2 ACTUALLY DOES IN THE GAME, measured paired - one world, one seed per pair, silence then release
# (sim.py self_check): it raises the facing-away turn by about 60%, +64 Hz silenced to +104 Hz released on the
# mean of 8 brain seeds. It is NOT what carries her over TURN_HZ: silenced she is already at or over it in 8 of 8.
# The earlier claim that it was came from a control whose two arms sat in different worlds; it is retracted.
# SHE DOES NOT BACK UP - BY ABOUT 2 Hz, AND NOT ON EVERY SEED. PFL2's +153 synapses onto MDN reach 25.4 Hz cold
# and 27.7 on a hotter live set in the experiment, and 27.4 Hz (26.5-30.5 across 8 brain seeds) in a fresh game,
# against CMD_HZ 30 - so on one seed in eight she DOES back up. On MDN's BUSIEST cell the same runs read 55-69 Hz,
# well over; the game charts the mean over the 4 cells, so the game's usual answer is "no". Do not raise GAIN_HZ:
# the 2 Hz is the measurement, not a knob - and at the operating point clause (d) was REGISTERED at (PFL2 alone at
# GAIN_HZ on the hot set) MDN reads 32.4 Hz, over, so (d) fails where it was registered and holds where the rule
# actually puts her. Both verdicts are printed by goal_gain.py; neither is quoted without the other.
GAIN_TYPE, GAIN_HZ = 'PFL2', STIM_HZ                                    # Hz on BOTH sides facing exactly away


def gain_hz(err):
    """PFL2 (left, right) Hz from the bearing error in radians - the SAME on both sides, because PFL2 carries no
    direction. Zero on course, GAIN_HZ facing exactly away, silent inside PFL3's own dead zone. A RULE - see
    GAIN_TYPE."""
    err = (err + math.pi) % (2 * math.pi) - math.pi
    if abs(err) <= GOAL_DEAD:            # on the nearest heading she has: nothing to destabilise
        return 0.0, 0.0
    hz = GAIN_HZ * (1 - math.cos(err)) / 2
    return hz, hz


SENSOR_TYPES = ['LB3c', 'LB3b', 'LB1e', WATER, *PEGS, 'LPLC2', MOTE_TYPE] + BITTER + TOUCH + FRUITY + MUSTY + VINEGAR
CYAN, BLUE = '#00e5ff', '#3d8bff'
FOOD_COLOUR = {'sugar': AMBER, 'salt': '#ffd60a', 'brine': '#ff8c1a', 'yeast': '#c89b5a', 'bitter': RED, 'water': BLUE}
FOOD = {  # kind -> (taste neuron types, icon, floor colour)
    'sugar': (['LB3c'], '▓▓', '#4a2600'),
    # salt both ways (Jaeger et al. 2018 eLife 7:e37167): low salt excites sweet GRNs, high salt adds bitter and
    # Ppk23-glut GRNs, which make it aversive. Weak salt: LB3b ('sugar/low_salt'). Brine adds LB1e, the only
    # GRN class FlyWire labels 'glutamate' (our Ppk23-glut candidate; its predicted transmitter is acetylcholine). Bitter cells are left out of brine: LB1e alone vetoes it.
    # LB3d is unused: v783 labels it 'high_salt/heavy_metal' but its wiring is MN9's strongest driver (label and
    # wiring disagree).
    'salt': (['LB3b'], '▓▓', '#3a3300'),
    'brine': (['LB3b', 'LB1e'], '▓▓', '#3a1a00'),
    # yeast (Steck et al. 2018 eLife 7:e31625): sensillar GRNs start a yeast meal, taste-peg GRNs sustain it, and
    # amino-acid deprivation raises the pegs' gain. Its sugar part is LB3c at a low rate (a rule: yeast's sensillar
    # receptors are not labelled in v783); pegs fire YEAST_HZ x (1 + protein hunger) (gain rule after Steck).
    'yeast': (['LB3c'] + PEGS, '▓▓', '#3a2a10'),
    'bitter': (BITTER, '▓▓', '#4a0018'),
    'water': ([WATER], '≈≈', '#002a5a'),
}
CHUNK_MS = 50
FOOD_UNITS = 80             # bites in a food pile (one bite per 50 ms of eating)
FEED_HZ, ESCAPE_HZ, TOUCH_HZ, PAIN_AVOID = 20, 60, 30, 0.25
MOUTH_STOPS_HZ = 50         # LPLC2 Hz at which a loom pushes MN9 under FEED_HZ on the game's own 106 Hz meal
# (experiments/threat_meal.py measures 48 Hz there; on the pilot's held 150 Hz meal it takes 85, which is where the
# older "about 100 Hz" came from. The ramp passes 50 Hz at chunk 2 of 8; DNp01 is over ESCAPE_HZ at chunk 1, 12/12.)
# It jumps when the escape neuron's mean over the last ESCAPE_MS (two 50 ms chunks: 6 spikes) reaches ESCAPE_HZ. A
# readout rule picked from a pilot, not a property of the giant fiber (in real flies the timing of its spikes, not a
# rate held for 100 ms, selects the short takeoff: von Reyn et al. 2014), and it adds 50 ms of latency. Over one chunk (3 spikes) Poisson flicker crossed it: a heat lamp beside it
# holds DNp01 at ~14 Hz and it jumped in 4/8 seeds within 5 s (150 Hz: 8/8); over 100 ms 0/8, while the shadow still
# jumps 8/8 at 100 ms and song 150 Hz 8/8 (experiments/false_escape.py). The cost: song 75 Hz falls from 8/8 to 2/8,
# and the eye-seen loom, a real collision-timed burst (busiest 100 ms ~40 Hz, median of 8), from 3/8 to 1/8. 40 Hz
# over 100 ms would keep the loom (6/8) but lets the lamp back in (5/8, 8/8) and the walking floor (5.6% of chunks).
ESCAPE_MS = 100
assert ESCAPE_MS == 2 * CHUNK_MS, 'World.react keeps one previous chunk (run_prev)'
# frustration (an added layer on top of the connectome model; per 50 ms brain update)
FRUSTRATE_BLOCKED, FRUSTRATE_BUMP, CALM_EATING, CALM_DECAY = 0.012, 0.08, 0.03, 0.995
GIVE_UP_AT, GIVE_UP_FOR = 0.8, 80       # gives up at 80% and ignores food for 4 s
ATTENTION_LOSS = 0.6                    # at 100% frustration its taste input is cut by 60%
# heat lamps and cold spots: felt by the antenna's temperature receptors, more on the side facing them
# and damp or dry patches, felt the same way by the hygroreceptors: moist (Ir68a, VP5) and dry (Ir40a, VP4) cells
# (Knecht et al. 2017), at STIM_HZ at the source like heat and cold (a rule, like wind's). Through the wiring moist air
# drives its own side's DNb05 (~75 Hz beside a patch; dry only 15-35, and heat and vision drive it too). DNp44 barely
# fires at game rates (0-5 Hz; ~20 needs VP5 at 250 Hz) and dry air's GABA PNs (VP4_vPN) silence it
# (experiments/humidity.py). Nothing reaches thirst; dry air raising thirst is a rule (dry_air).
TEMP_TYPES = {'heat': ['TRN_VP2'], 'cold': ['TRN_VP3a', 'TRN_VP3b'], 'moist': ['HRN_VP5'], 'dry': ['HRN_VP4']}
TEMP_RANGE = 4.0                                                      # fall-off in cells
# room temperature (a rule): 25 C is neutral and drives nothing, as before. Warmer drives both antennae's heat
# receptors, colder their cold receptors, reaching full strength ROOM_SPAN degrees away.
ROOM_C, ROOM_SPAN, ROOM_MIN, ROOM_MAX = 25.0, 10.0, 10.0, 35.0
# wind (a model, off by default): each antenna's arista is deflected by the air and its Johnston's organ JO-C / JO-E
# neurons sense the sustained deflection, C when the arista is pushed forward, E when pushed back (Yorozu et al.
# 2009). Our rule: each arista's backward push = speed x cos(wind angle - 45 deg toward its own side), since each
# antenna is moved most by wind from its own front quarter (Suver et al. 2019). Wind from the front pushes both back
# (both E); wind from the left pushes the left back (E) and the right forward (C); from behind, both forward (C).
# Nothing steers by wind (experiments/wind_steer.py, 20 trials a condition): JO-E drives its own side's second-order
# cells (CB1231b, AMMC028, CB0478 ...) clean and on the side the C/E rule predicts, +65 to +145 Hz left-minus-right for wind from the left
# vs the right, and the ipsilateral DNb05 a little (~8 Hz), but DNa02 and DNa01 stay at 0 Hz, even with one antenna's
# JO-C/E all at 150 Hz, and JO-C reaches almost nothing. So wind is felt, not followed; there is no upwind turning.
WIND_TYPES = {'C': ['JO-CA1', 'JO-CA2', 'JO-CL', 'JO-CM'],
              'E': ['JO-ED1', 'JO-ED2_a', 'JO-ED2_b', 'JO-ED2_c', 'JO-EV1', 'JO-EV2', 'JO-EV3', 'JO-EV4', 'JO-EV5', 'JO-EV6']}
# sleep (an added layer: the wiring alone does not produce sleep). A day lasts 4 minutes.
CLOCK_PER_CHUNK = 24 / (240 * 20)                                     # hours per 50 ms
SLEEP_RISE, SLEEP_FALL = 1 / 3200, 1 / 1600       # need builds over 16 h awake, clears over 8 h asleep
AROUSAL_ASLEEP = 0.3                              # asleep, its senses reach the brain at 30% (higher arousal threshold)
# DN1a clock neurons as a morning wake vote (a model link, not wiring: their real outputs are largely peptidergic).
# Real DN1a fire tonically, ~12 Hz in the early day and ~6 Hz late at night, and cold alone nearly silences them, which
# goes with more morning sleep (Alpert et al. 2020 Curr Biol). The model has no clock to drive them, so the brain gives
# them a steady bias current for DN1A_TONIC_HZ (sim.py; fastbrain.set_bias): a stand-in for their clock-driven
# pacemaking. Their firing around it is the wiring: the GABA cold PN VP3+_vPN silences them, and the heat PNs (VP2_adPN,
# VP2+_adPN) drive them harder, which is the wiring's prediction (Li et al. 2024 Nat Commun saw heat raise DN1a calcium;
# Alpert saw only a brief burst). experiments/cold_sleep.py measures it. The rule, a simplification: from 06:00 to
# 12:00 their smoothed firing above or below their usual morning rate at 25 C, DN1A_MORNING_HZ (the bias plus a little
# from the morning cells s-LNv/l-LNv, which sim.py drives at dawn; measured), outweighs or adds up to DN1A_WAKE of sleep
# need (full at 0 Hz or twice that rate). A cold morning puts it to sleep sooner and keeps it asleep longer; a warm one keeps it
# up. Asleep, its senses reach the brain at 30%, so warmth only lifts DN1a a little then and wakes it only weakly.
# Outside the morning DN1a does nothing here (Alpert found their evening role is not simply less DN1a = more sleep).
# The morning rate drifts ~13 -> ~10 Hz as the dawn drive fades (06 -> 10:00), so +-15% around 11 Hz counts as usual.
DN1A_TONIC_HZ, DN1A_MORNING_HZ, DN1A_WAKE, DN1A_HOURS, DN1A_BAND = 10.0, 11.0, 0.3, (6.0, 12.0), 0.15
# a courting male (scripted): his wing song reaches her hearing organ, his pheromones her antenna
SONG = ['JO-A*', 'JO-B*']
MALE_SMELLS = ['ORN_DA1', 'ORN_VA1v']             # cVA, and male cuticle smells
SONG_RANGE = 4
# virgin or mated (a rule): in a virgin the ascending SAG neurons (FlyWire AN_SMP_2) fire, relaying her uterine sex-peptide
# sensory neurons, which sit in the nerve cord, not in v783; the male's sex peptide silences both (Wang et al. 2020
# Nature 579:101). So a virgin's SAG get SAG_HZ, tonic (the real rate is unknown: 40 is a choice), a mated female's 0.
# What follows is wiring: SAG -> pC1a 387, pC1b 312, pC1c 166 synapses; pC1a -> DNp37 (vpoDN, vaginal plate opening,
# i.e. accepting a male; Wang et al. 2021 Nature 589:577) 382 (experiments/mated.py).
SAG, SAG_HZ = 'AN_SMP_2', 40
# aggressive arousal (a rule). pC1d is the top presynaptic input to the aIPg neurons and aIPg1 wires back to it
# (Schretter, Aso, Robie et al. 2020, eLife 9:e58942). Activating aIPg kept females fighting for tens of seconds
# after the light went off; that persistence was explicitly NOT seen from pC1d, and this model has only fast synapses,
# so the loop holds nothing past ~100 ms (experiments/aggression.py, the pre-registered negative). The lasting part is
# therefore this decay, not wiring: provoking her sets anger to 1 and it falls to 0 over ANGER_SECONDS, driving pC1d at
# PC1D_HZ * anger. The loop's GAIN is real and is this brain's - hold BOTH pC1d and aIPg1 near threshold and the
# aIPg1 -> pC1d edge (+179 synapses) carries ~75% of pC1d's rate, 45.5-51.0 Hz whole against 9.5-13.0 Hz cut
# (experiments/aggression_loop.py). That operating point is hand-chosen and the gain lives only at it: pC1d biased
# on its own recruits aIPg1 not at all through those +377 synapses (0.0/0.0/0.1 Hz), so there is no claim here that
# the fly ever puts the pair near threshold. The PERSISTENCE is not real either: swept 0.90-1.10 x V_TH, every bias
# at which the loop is still up after a provocation is one it also climbs to with no provocation at all, so it is
# one noisy fixed point and not a latch, and ANGER_SECONDS stays a rule.
# pC1d's input is an even split by synapse count (+3387 excitatory, -3418 inhibitory, 50.2%
# inhibitory) but every one of its eight strongest inputs is inhibitory (AOTU064 -146 and -125, PVLP130 -76 and -75,
# AVLP096 -76, AVLP255 -73, CL037 -71, AVLP029 -71; printed by experiments/aggression.py), so nothing in there is a
# plausible provocation drive and its rate has to be a labelled choice, like SAG's 40 Hz.
PC1D, PC1D_HZ, ANGER_SECONDS = 'pC1d', 100, 25
# hunger: starved flies' sugar neurons respond more and their bitter neurons less (Inagaki et al. 2012, 2014)
HUNGER_START, HUNGER_RISE, HUNGER_PER_BITE = 0.7, 0.0004, 0.005     # per 50 ms; 0 -> 1 in about 2 minutes
# thirst (an added rule, like hunger): it scales the water cells' input, 45 Hz quenched to 255 Hz parched. Drinking
# itself is wiring: Shiu's water cells reach MN9 only above ~190 Hz. Thirst also dims sugar (ISN logic, Jourjine et al.
# 2016), a rule too: in this wiring the ISNs' 2-hop path to MN9 is -13 synapses and they slightly raise water's MN9.
THIRST_START, THIRST_RISE, THIRST_PER_SIP = 0.3, HUNGER_RISE / 3, 0.01
# protein hunger (a rule, like hunger): it scales only the taste pegs, 40 Hz sated to 80 Hz deprived (kept <= 80:
# past that the pegs alone drive MN9 less, experiments/yeast.py). Rises over ~8 minutes, falls per yeast bite.
PROTEIN_START, PROTEIN_RISE, PROTEIN_PER_BITE = 0.5, HUNGER_RISE / 4, 0.01
# the gut. Olds & Xu 2014 (eLife 3:e04402) move a fly's food intake about sixfold by changing the activity of its
# posterior enteric neurons. ENS1-5 are FlyWire's 79 enteric sensory cells on the pharyngeal nerve; MATCHING THEM TO
# OLDS & XU'S PENs IS BY ANATOMY AND NOT SHOWN (the paper's are a subset defined by a driver line). The crop is A
# LABELLED RULE like hunger: it fills a bite at a time and empties over CROP_EMPTY, and a full crop drives all 79 at
# GUT_HZ. Everything after that is wiring - ENS makes 0 synapses onto MN9 and reaches it in three hops, through
# CB0219 onto MN9's go-cell CB0553 (ENS -> CB0022 is -16 synapses, NET INHIBITORY, so the CB0022 half of that
# route is not a direct ENS edge: experiments/gut.py traces what does drive it) - and in the SWEEP it is what
# stops the meal: at the game's 106 Hz sugar MN9 goes 68/62/59 Hz with the gut off to 0/0/0 at 150 Hz of it,
# crossing FEED_HZ around GUT_BRAKE_HZ. IT IS UNREACHABLE IN PLAY AT THE SHIPPED PILE SIZE (see GUT_BRAKE_HZ).
# THE SIGN IS A PREDICTION. No ENS cell has a known_nt; 73 of the 79 are excitatory on a low-confidence monoamine
# call (0.34-0.84, mean 0.56 - that spread is over all 79, which is what gut.py measures). Made inhibitory instead,
# the brake is GONE (MN9 64/64/66 at 150 Hz), so this whole rule rests on an unmeasured sign and gut_line says so.
ENS = ['ENS1', 'ENS2', 'ENS3', 'ENS4', 'ENS5']
# The rate is GUT_HZ x crop SQUARED: what a stretch receptor reports is distension, and a crop with a little in it
# is not distended. CROP_BITES, CROP_EMPTY and the square are UNANCHORED CALIBRATION CHOICES - rules, not wiring,
# and no measurement in the paper or the connectome sets any of them. What they fix is how much solid eating it
# takes to put MN9 under FEED_HZ (about 127 continuous bites with the decay, crop ~0.63, ENS ~GUT_BRAKE_HZ) and how
# fast she can keep eating after that (CROP_EMPTY x CROP_BITES = 0.2 bites a chunk).
GUT_HZ, CROP_BITES, CROP_EMPTY = STIM_HZ, 2 * FOOD_UNITS, 1 / 800
# AND THAT CHOICE PUTS THE BRAKE OUT OF REACH OF THE SHIPPED GAME. One pile is FOOD_UNITS bites and CROP_BITES is
# twice that, so eating a whole pile straight through tops out at crop 0.5, which is GUT_HZ x 0.25 = 37.5 Hz -
# and only 24.0 Hz in play, because the crop decays on eating chunks too, so a bite NETS 1/CROP_BITES - CROP_EMPTY
# = 1/200. Either way it is under the GUT_BRAKE_HZ the sweep needs. The gap between 0.5 and ~0.63 is a consequence
# of CROP_BITES, not a fact about flies. GUT_BRAKE_HZ is measured, not chosen - but WHICH measurement matters, and
# this was 45.0 until a review caught that: 45 was the lowest sweep rate whose MN9 MEAN fell under FEED_HZ
# (6/27/24, mean 19), and that mean DOES NOT SURVIVE experiments/gut.py's own 13-draw block of the same condition,
# which reads 6-32 Hz, mean 20.3 - ABOVE FEED_HZ. A mean that flips with the seed block cannot gate a per-chunk
# sentence. 60 is the lowest rate under FEED_HZ on EVERY draw (4/1/1, and far from the bar rather than straddling
# it), so the causal form is harder to earn, which is the only direction a disputed threshold should move.
# Under it gut_line still REPORTS the gut but may not say the gut stopped her; over the shipped scenes, never.
GUT_BRAKE_HZ = 60.0
SENSOR_TYPES += ENS                     # the gut is a sense: live_start has to wire it like any other receptor
# ...AND THAT IS AN IMPORT-TIME GLOBAL THAT RESHUFFLES FIGURES REPO-WIDE: live_start's target array decides the
# Poisson draw order, so adding a type moves every per-build number downstream (it is why sim.py's MBON band was
# re-pinned). Disclosed in the README's limits section; nothing about any rule changed with it.
# LB3c 30 (not 60): alone it gives MN9 0-3 Hz, so the pegs decide; with pegs 40 it hovers at FEED_HZ (13-20), with
# pegs 80 it eats (32-45). At LB3c 60 the fly ate yeast as hard sated as starved (35-47 vs 41-52).
YEAST_HZ = {'LB3c': 30, 'claw_tpGRN': 40, 'dorsal_tpGRN': 40}
# descending command neurons that drive walking (Bidaye et al. 2014, 2020; Rayshubskiy et al. 2020)
FLY_SPEED = 20                 # cells per 50 ms of flight: 0.8 m/s in the 2 mm-cell bedroom
FLY_TURN = 1 / 600             # radians of course change per Hz of DNa02 left-right difference, per 50 ms
TAKE_OFF_CHANCE = 1 / 2400     # per 50 ms of calm walking where there are places to land: ~2 min (scripted: no take-off neurons)
# MDN/DNp09 firing to walk; DNa02 left-right difference to steer. Smells drive the LEFT DNa02 only (~20-45 Hz, the
# right one stays near 0 whichever side the smell is on), below TURN_HZ: a model quirk, see react's smell steering
# What it sees steers through the same DNa02 difference, with nothing added (experiments/optomotor.py, 8 seeds, a
# 30 degree grating rotating round the head for 3 s): HS/H2/DNp15 answer cleanly and symmetrically, and DNa02 has the
# right sign both ways, but lopsided like smell: a world turning left gives left - right +57 Hz at 60 deg/s (+75 at
# 150), turning right only -10 (-12). So only fast leftward rotation crosses TURN_HZ; right turns never do. Not
# boosted: a gain or a lower threshold just for vision would be a scripted fake of the missing half.
CMD_HZ, TURN_HZ, TURN_GAIN = 30, 60, 1 / 320
HIST = 26
SPEEDS = [('slow', 0.3), ('normal', 0.12), ('fast', 0.05)]   # seconds per walking step
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


class World:
    """The arena, the fly in it, and the rules. No brain, no UI: testable on its own."""

    def __init__(self, w=52, h=24):
        self.w, self.h = w, h
        self.hunger = HUNGER_START
        self.thirst = THIRST_START
        self.protein_hunger = PROTEIN_START
        self.clock, self.day = 8.0, 1    # hours; lights on 06:00-20:00
        self.pressure = 0.2              # sleep need 0..1.5 (over 1 = sleep-deprived)
        self.asleep = False
        self.keep_awake = False
        self.room_c = ROOM_C             # room temperature, C (see ROOM_C)
        self.mated = False               # virgin until you mate her (see SAG_HZ)
        self.anger = 0.0                 # aggressive arousal 0..1: provoke her and it decays (see ANGER_SECONDS)
        self.dn1a = DN1A_MORNING_HZ      # DN1a firing, smoothed (Hz): the morning wake vote
        self.solid = []                  # (x0, y0, x1, y1) cell rectangles, end exclusive: furniture its feet can't cross
        self.surfaces = []               # raised places it can fly to and walk on: {'name', 'z' (cells up), 'rect', 'solid'}
        self.reset()

    def reset(self):
        self.items = {}            # (x, y) -> [kind, amount]; the fly can walk onto food and puddles
        self.glass, self.rocks = set(), set()
        self.temps = {}            # (x, y) -> 'heat' | 'cold' | 'moist' | 'dry'
        self.smells = {}           # (x, y) -> odor: a smell source with no taste (a vinegar drop)
        self.wind = None           # (direction it blows from, map radians like DIRS; speed 0..1), or None
        self.male = None          # {'pos': (x, y), 'heading': k} while a male courts her
        self.mote = None           # a small object circling her: its map bearing in radians, or None (see MOTE_TYPE)
        self.goal = None           # a goal heading she holds: its map bearing in radians, or None (see GOAL_TYPE)
        self.fly = (self.w // 2, self.h // 2)
        self.level = 0             # 0 = the floor, k = self.surfaces[k - 1]
        self.flight = None         # while airborne: position, target, arc (see take_off)
        self.heading = 0           # index into DIRS
        self.walking = True
        self.trail = deque(maxlen=24)
        self.free_to_walk = True   # False while the brain is handling something (food, a bump, pain)
        self.hold = 0              # brain updates to stay put after touching something new
        self.steps = 0             # walking steps taken (drives the leg animation)
        self.frustration = 0.0     # 0..1, builds when it wants to eat but can't, or keeps bumping
        self.gave_up = 0           # brain updates left during which it ignores food
        self.mouth_blocked = False
        self.shadow = None         # chunks since the shadow appeared, or None
        self.keep_scaring = False
        self.next_scare = 0
        self.touch = 0             # chunks of touch input left after a bump
        self.eating = False
        self.ate = ''              # the kind she bit this chunk, '' for nothing (react sets it; see laced_line)
        self.escaped = 0
        self.run_prev = self.run_100 = 0.0   # escape neuron: last chunk's rate, and its mean over ESCAPE_MS (the meters)
        self.eaten = 0
        self.crop = 0.0            # how full its crop is, 0..1: a bite fills 1/CROP_BITES of it (see ENS). Zeroed
        # with the scene, unlike hunger/thirst/protein_hunger, which __init__ sets once and reset() leaves alone.
        self.probing = False
        self.motor = None          # 'back' (MDN) or 'fwd' (DNp09) while a walking command neuron fires
        self.turning = None        # 'left' / 'right' while one DNa02 outfires the other
        self.turn_acc = 0.0
        self.turns = 0             # 45-degree turns made by steering in a row
        self.doing = 'standing still'

    # ---- geometry
    def blocked(self, x, y, level=None):
        """Can't stand here, on the floor or on one raised surface (its edge is a drop it won't walk off)."""
        level = self.level if level is None else level
        if self.male is not None and (x, y) == self.male['pos'] and self.male.get('level', 0) == level:
            return True
        inside = lambda r: r[0] <= x < r[2] and r[1] <= y < r[3]
        if level:
            s = self.surfaces[level - 1]
            return not inside(s['rect']) or any(map(inside, s['solid']))
        return (not (0 <= x < self.w and 0 <= y < self.h) or (x, y) in self.glass or (x, y) in self.rocks
                or any(map(inside, self.solid)))

    def ground(self, level=None):
        """Height of the floor or surface, in cells."""
        level = self.level if level is None else level
        return self.surfaces[level - 1]['z'] if level else 0.0

    def here(self, p):
        """The food at p if it is on the surface the fly is on (an item is [kind, amount] or [kind, amount, level])."""
        v = self.items.get(p)
        return v if v is not None and (v[2] if len(v) > 2 else 0) == self.level else None

    def around(self, p=None):
        fx, fy = p or self.fly
        return [(fx + dx, fy + dy) for dx, dy in DIRS]

    def contact(self):
        """Tastes under or right beside it: its feet and mouth."""
        if self.flight:
            return []
        return sorted({self.items[p][0] for p in [self.fly] + self.around() if self.here(p)})

    # ---- the buttons and the drawing tools
    def give(self, kind):
        for p in self.around() + [self.fly]:          # beside it first, so you can see it
            if not self.blocked(*p) and p not in self.items:
                self.items[p] = [kind, FOOD_UNITS, self.level]
                self.taste_pause()
                return True
        return False

    def place(self, x, y, kind, level=0):
        if not (0 <= x < self.w and 0 <= y < self.h) or ((x, y) == self.fly and kind in ('rock', 'glass')):
            return
        if level and (kind in ('rock', 'glass') or self.blocked(x, y, level)):
            return                                     # food goes on a desk or bed; rocks and glass stay on the floor
        self.items.pop((x, y), None)
        self.temps.pop((x, y), None)
        self.smells.pop((x, y), None)
        self.glass.discard((x, y))
        self.rocks.discard((x, y))
        if kind == 'glass':
            self.glass.add((x, y))
        elif kind == 'rock':
            self.rocks.add((x, y))
        elif kind in FOOD:
            self.items[(x, y)] = [kind, FOOD_UNITS, level]
        elif kind in TEMP_TYPES:
            self.temps[(x, y)] = kind
        elif kind in ODOR_ORNS:
            self.smells[(x, y)] = kind

    def take_food(self):
        self.items.clear()

    def glass_in_front(self):
        kinds = [k for k, _ in self.items.values()] or ['sugar']
        self.items.clear()
        self.glass.clear()
        self.walking = False
        fx, fy = self.fly
        for i, kind in enumerate(kinds[:3]):
            if fx + 3 < self.w and 0 <= fy - 1 + i < self.h:
                self.items[(fx + 3, fy - 1 + i)] = [kind, FOOD_UNITS]
        for y in range(max(0, fy - 12), min(self.h, fy + 13)):    # a pane, not a wall across a whole room
            if fx + 2 < self.w:
                self.glass.add((fx + 2, y))
        self.heading = 0

    def scare(self):
        if self.shadow is None:
            self.shadow = 0

    def move(self, dx, dy):
        """Step the fly (by hand or by its walking pattern). Bumping something registers a touch."""
        if self.flight:
            return False
        x, y = self.fly[0] + dx, self.fly[1] + dy
        if self.blocked(x, y):
            self.touch = 3
            return False
        self.trail.append(self.fly)
        self.fly = (x, y)
        self.steps += 1
        return True

    # ---- senses in
    def loom(self):
        return 0.0 if self.shadow is None else min(1.0, (self.shadow + 1) / 8)

    def senses(self):
        rates = {}
        attention = 1 - ATTENTION_LOSS * self.frustration
        gain = {'sugar': attention * (0.35 + 0.65 * self.hunger) * (1 - 0.4 * self.thirst),
                'bitter': 1.0 - 0.5 * self.hunger, 'water': attention * (0.3 + 1.4 * self.thirst)}
        # ponytail: 7 water cells are LB3c, so sugar + water touching at once gives them two summed Poisson
        # trains (rare in play); take the max per neuron if that ever matters.
        for kind in self.contact():
            for t in FOOD[kind][0]:
                hz = (YEAST_HZ[t] * (1 + self.protein_hunger * (t in PEGS)) * attention if kind == 'yeast'
                      else STIM_HZ * gain.get(kind, attention))
                rates[t] = max(rates.get(t, 0.0), hz)            # sugar beside yeast: sugar's LB3c wins
        if self.touch:
            for t in TOUCH:
                rates[t] = STIM_HZ
        if self.shadow is not None:
            rates['LPLC2'] = STIM_HZ * self.loom()
        if self.mote is not None:
            left, right = self.mote_sides()
            rates[MOTE_TYPE + '@left'], rates[MOTE_TYPE + '@right'] = STIM_HZ * left, STIM_HZ * right
        for odor, (left, right) in self.odor_sides().items():
            for t in ODOR_ORNS[odor]:
                rates[t + '@left'], rates[t + '@right'] = SMELL_HZ * left, SMELL_HZ * right
        for kind, (left, right) in self.temp_levels().items():
            for t in TEMP_TYPES[kind]:
                rates[t + '@left'], rates[t + '@right'] = STIM_HZ * left, STIM_HZ * right
        for zone, (left, right) in self.wind_levels().items():
            for t in WIND_TYPES[zone]:
                rates[t + '@left'], rates[t + '@right'] = STIM_HZ * left, STIM_HZ * right
        song = self.singing()
        if song:
            for t in SONG:
                rates[t] = STIM_HZ * song
        if self.male is not None:
            d = self.male_dist()
            for t in MALE_SMELLS:
                rates[t] = SMELL_HZ * math.exp(-d / SMELL_RANGE)
        out = {t: hz * self.arousal() for t, hz in rates.items()}
        if self.crop:                             # a full crop is tonic too, and it is still full while she sleeps
            for t in ENS:
                out[t] = self.gut_hz()
        if not self.mated:                        # mating status is tonic, not a sense: arousal doesn't scale it
            out[SAG] = SAG_HZ
        if self.anger:                            # aggressive arousal is a rule and tonic too (see ANGER_SECONDS)
            out[PC1D] = PC1D_HZ * self.anger
        if self.goal is not None:                 # her goal is hers, not a sense: arousal doesn't scale it either
            out[GOAL_TYPE + '@left'], out[GOAL_TYPE + '@right'] = self.goal_hz()
            out[GAIN_TYPE + '@left'], out[GAIN_TYPE + '@right'] = gain_hz(self.goal_err())
        return out

    def arousal(self):
        """What fraction of a sense's rate reaches the brain now: 1 awake and rested, AROUSAL_ASLEEP asleep, less
        under sleep pressure. senses() scales every rate by this, so anything that reports a receptor rate in Hz
        (smell_pair, and every threshold calibrated against it) has to multiply by it too."""
        return AROUSAL_ASLEEP if self.asleep else 1 - 0.4 * min(1.0, max(0.0, self.pressure - 1.0))

    def gut_hz(self):
        """How hard a crop this full drives the 79 ENS cells (a LABELLED RULE: see ENS). Squared, because what a
        stretch receptor reports is distension and a crop with a little in it is not distended."""
        return GUT_HZ * self.crop ** 2

    def mote_sides(self):
        """How hard the mote drives each eye's LC10d (left, right), 0..1, from its bearing alone (see MOTE_TYPE: a
        labelled rule, not vision). 1 = MOTE_NEAR out to its side, MOTE_FAR on the far eye, the mean dead ahead."""
        hx, hy = DIRS[self.heading]
        lat = math.cos(self.mote - math.atan2(hy, hx) + math.pi / 2)   # +1 = straight out to its left (y-down map)
        return (MOTE_FAR + (MOTE_NEAR - MOTE_FAR) * (0.5 + 0.5 * lat),
                MOTE_FAR + (MOTE_NEAR - MOTE_FAR) * (0.5 - 0.5 * lat))

    def goal_err(self):
        """Her bearing error in radians, wrapped to +-pi: the goal's map bearing minus her course. None: no goal."""
        if self.goal is None:
            return None
        hx, hy = DIRS[self.heading]
        return (self.goal - math.atan2(hy, hx) + math.pi) % (2 * math.pi) - math.pi

    def goal_hz(self):
        """How hard her goal drives each side's PFL3 (left, right) in Hz, from the bearing error alone - a RULE
        (see GOAL_TYPE), the same shape as mote_sides. No goal: silent. Unlike the mote's, this loop CLOSES, and
        that is measured, not hoped for: see GOAL_TYPE above and sim.py's self_check."""
        if self.goal is None:
            return 0.0, 0.0
        return goal_sides(self.goal_err())

    def temp_levels(self):
        """How warm / cold / moist / dry each antenna feels (0..1 per side), from the strongest source of each kind."""
        fx, fy = self.fly
        hx, hy = DIRS[self.heading]
        lx, ly = hy, -hx                                               # its left, on a y-down map
        warm = max(-1.0, min(1.0, (self.room_c - ROOM_C) / ROOM_SPAN))
        out = {'heat': (warm, warm)} if warm > 0 else {'cold': (-warm, -warm)} if warm < 0 else {}
        for (x, y), kind in self.temps.items():
            vx, vy = x - fx, y - fy
            d = math.hypot(vx, vy)
            c = math.exp(-d / TEMP_RANGE)
            lat = (vx * lx + vy * ly) / (d * math.hypot(lx, ly)) if d else 0.0
            left, right = c * (0.5 + 0.5 * lat), c * (0.5 - 0.5 * lat)
            old = out.get(kind, (0.0, 0.0))
            out[kind] = (max(old[0], left), max(old[1], right))
        return {k: v for k, v in out.items() if max(v) >= 0.05}

    def dry_air(self):
        """Dry air outweighs moist: thirst rises 2x (a rule; in the wiring dry air does not reach thirst)."""
        air = self.temp_levels()
        return max(air.get('dry', (0,))) > max(air.get('moist', (0,)))

    def wind_levels(self):
        """JO-C and JO-E drive (left, right antenna), 0..1, from the wind relative to its head (see WIND_TYPES)."""
        if not self.wind or not self.wind[1]:
            return {}
        frm, speed = self.wind
        hx, hy = DIRS[self.heading]
        rel = math.atan2(hy, hx) - frm                                  # + = from its left, on a y-down map
        push = [speed * math.cos(rel - side * math.pi / 4) for side in (1, -1)]     # backward push, left / right
        return {'E': tuple(max(0.0, x) for x in push), 'C': tuple(max(0.0, -x) for x in push)}

    def odor_spots(self, odor):
        """Every source of one smell: food, smell drops, and the male (he gives off cVA)."""
        spots = [p for p, v in self.items.items() if ODOR_OF.get(v[0]) == odor]
        spots += [p for p, o in self.smells.items() if o == odor]
        if odor == 'cva' and self.male is not None:
            spots.append(self.male['pos'])
        return spots

    def odor_levels(self):
        """How strongly it smells each odor right now (0..1), from the nearest source of each."""
        fx, fy = self.fly
        lv = {o: max((math.exp(-math.hypot(x - fx, y - fy) / SMELL_RANGE) for x, y in self.odor_spots(o)), default=0.0)
              for o in ODOR_ORNS}
        return {o: c for o, c in lv.items() if c >= SMELL_MIN}

    def odor_sides(self, offset=ANTENNA):
        """How strongly each antenna smells each odor (left, right), at its own spot beside the head."""
        fx, fy = self.fly
        hx, hy = DIRS[self.heading]
        n = math.hypot(hx, hy)
        lx, ly = hy / n * offset, -hx / n * offset                     # toward its left, on a y-down map
        at = lambda ax, ay, o: max((math.exp(-math.hypot(x - ax, y - ay) / SMELL_RANGE) for x, y in self.odor_spots(o)),
                                   default=0.0)
        return {o: (at(fx + lx, fy + ly, o), at(fx - lx, fy - ly, o)) for o in self.odor_levels()}

    def smell_pair(self, ratio=OVERSHADOW_RATIO):
        """The two loudest smells at her antennae, each as the louder antenna's own receptor rate (see
        smell_pair; None unless the quieter one is at or below `ratio` of the louder). Scaled by arousal() like
        every other rate senses() hands the brain, so OVERSHADOW_MIN_HZ is read on the receptors' scale: asleep
        on sugar the teaching signal is still on, and the Hz this prints is the Hz the ORNs actually get."""
        a = self.arousal()
        return smell_pair({o: max(lr) * a for o, lr in self.odor_sides().items()}, ratio)

    def odor_source(self, odor):
        fx, fy = self.fly
        return min(self.odor_spots(odor), key=lambda p: math.hypot(p[0] - fx, p[1] - fy), default=None)

    def night(self):
        return self.clock >= 20 or self.clock < 6

    def dn1a_vote(self):
        """How much sleep need DN1a's firing outweighs now (see DN1A_WAKE; below 0 it adds to it): 0 outside the
        morning or at the tonic rate."""
        x = max(-1.0, min(1.0, self.dn1a / DN1A_MORNING_HZ - 1.0))
        x = math.copysign(max(0.0, abs(x) - DN1A_BAND) / (1 - DN1A_BAND), x)   # still full at 0 Hz and at 2x
        return DN1A_WAKE * x if DN1A_HOURS[0] <= self.clock < DN1A_HOURS[1] else 0.0

    def singing(self):
        """How loud the male's song is at her antennae (0..1), or 0 if no male is near."""
        if self.male is None:
            return 0.0
        d = self.male_dist()
        return 0.0 if d > SONG_RANGE else 1.0 - 0.6 * (d - 1) / (SONG_RANGE - 1)

    def male_dist(self):
        m = self.male
        return math.hypot(m['pos'][0] - self.fly[0], m['pos'][1] - self.fly[1], self.ground(m.get('level', 0)) - self.height())

    def bring_male(self):
        if self.male is not None:
            self.male = None
            return
        fx, fy = self.fly
        spots = [(x, y) for x in range(fx - 7, fx + 8) for y in range(fy - 7, fy + 8)
                 if not self.blocked(x, y) and 5 <= max(abs(x - fx), abs(y - fy))]
        if spots:
            self.male = {'pos': random.choice(spots), 'heading': 0, 'level': self.level}

    def male_step(self):
        """The male follows her and faces her, as courting males do (scripted, not simulated)."""
        m = self.male
        if m is None:
            return
        (mx, my), (fx, fy) = m['pos'], self.fly
        dx, dy = (fx > mx) - (fx < mx), (fy > my) - (fy < my)
        if (dx, dy) != (0, 0):
            m['heading'] = DIRS.index((dx, dy))
        if max(abs(fx - mx), abs(fy - my)) > 2 and random.random() < 0.6:
            nx, ny = mx + dx, my + dy
            if self.blocked(nx, ny, m['level']):
                return
            m['pos'] = (nx, ny)

    def teaching(self):
        """Dopamine teaching signal for this moment: (reward, punishment). In real flies taste drives
        reward (PAM) and punishment (PPL1) dopamine cells; in this model that path is too weak, so the
        signal is delivered directly."""
        tastes = self.contact()
        return (1.0 if ('sugar' in tastes or 'salt' in tastes or 'yeast' in tastes) else 0.0,
                1.0 if ('bitter' in tastes or 'brine' in tastes) else 0.0)

    # ---- decisions out
    def react(self, eat_hz, run_hz, touch_hz=0.0, pain=0.0, values=None, cmd=None):
        """What it does in this 50 ms, given what its brain just decided. Returns events.
        cmd: walking command neurons, {'back': MDN Hz, 'fwd': DNp09 Hz, 'turn': DNa02 left - right Hz}."""
        events = []
        cmd = cmd or {}
        self.ate = ''              # what went in her mouth THIS chunk, '' for nothing: set once, in the eating
        # branch below. laced_line needs it because the last bite of a pile DELETES the pile, so by the time a
        # screen reads contact() the poison she just swallowed is gone and "is she biting poison" cannot be
        # inferred from the taste under her. Reset here rather than at each of the six early returns.
        gf, self.run_prev = (run_hz + self.run_prev) / 2, run_hz      # its 100 ms mean (ESCAPE_MS)
        self.run_100 = gf
        self.hunger = min(1.0, self.hunger + HUNGER_RISE)
        self.thirst = min(1.0, self.thirst + THIRST_RISE * (2 if self.dry_air() else 1))
        self.protein_hunger = min(1.0, self.protein_hunger + PROTEIN_RISE)
        self.crop = max(0.0, self.crop - CROP_EMPTY)     # the crop empties a chunk at a time (a rule, like hunger)
        self.anger = max(0.0, self.anger - CHUNK_MS / 1000 / ANGER_SECONDS)
        self.touch = max(0, self.touch - 1)
        self.escaped = max(0, self.escaped - 1)
        if self.shadow is not None:
            self.shadow += 1
            if self.shadow > 40:               # the shadow passes if it never fled
                self.shadow = None
        if self.mote is not None:                                      # the object moves: it circles her
            self.mote = (self.mote + MOTE_SPIN * CHUNK_MS / 1000) % (2 * math.pi)
        if self.keep_scaring and self.shadow is None:
            self.next_scare -= 1
            if self.next_scare <= 0:
                self.shadow = 0
                self.next_scare = random.randint(30, 45)
        self.clock += CLOCK_PER_CHUNK
        if self.clock >= 24:
            self.clock -= 24
            self.day += 1
        if self.flight:                                  # in the air: its steering neurons bend the course
            turn = cmd.get('turn', 0.0)
            self.turning = None if abs(turn) < TURN_HZ else ('left' if turn > 0 else 'right')
            self.probing = self.eating = False
            if self.fly_step(-turn * FLY_TURN if self.turning else 0.0):
                self.doing = f'landed on the {self.place_name()}'
                self.free_to_walk = True
                return events + ['landed']
            self.doing = f'flying to the {self.place_name(self.flight["to"][2])}' + (
                f', steering {self.turning} (DNa02)' if self.turning else '')
            return events
        self.probing = eat_hz >= FEED_HZ                 # the feeding command reaches its mouth
        if gf >= ESCAPE_HZ:                              # the escape neuron fired for 100 ms: it jumps, threat or not
            self.jump()
            self.eating = False      # the ONE early return that used to leave this standing from the chunk
            # before (flight, asleep, walking, mouth-blocked and the main path all clear it), so both screens
            # and the Godot client read 'eating' while she was mid-jump. 9 of 60 seeds reach it with poison
            # under her, where the panel then printed that she was eating the poison as she fled it.
            self.doing = 'jumping away (escape)'
            self.free_to_walk = True
            if self.asleep:
                self.asleep = False
                events.append('woke')
            return events + ['escape']
        self.dn1a += 0.05 * (cmd.get('dn1a', DN1A_MORNING_HZ) - self.dn1a)   # ~1 s; a brain that doesn't say: as usual
        vote = self.dn1a_vote()
        if self.asleep:
            self.pressure = max(0.0, self.pressure - SLEEP_FALL)
            disturbed = self.touch or self.shadow is not None or self.contact() or self.keep_awake or self.singing()
            if disturbed or self.pressure <= max(0.02, (0.05 if self.night() else 0.2) + vote):
                self.asleep = False
                events.append('woke')
                self.doing = 'waking up'
            else:
                self.eating, self.probing, self.free_to_walk = False, False, False
                self.doing = 'asleep'
                return events
        else:
            self.pressure = min(1.5, self.pressure + SLEEP_RISE)
            calm = not (self.contact() or self.touch or self.shadow is not None or self.eating or self.escaped
                        or self.singing() or cmd.get('back', 0) >= CMD_HZ or cmd.get('fwd', 0) >= CMD_HZ)
            if calm and self.pressure + (0.25 if self.night() else 0.0) - vote >= 1.0:
                if self.keep_awake:
                    self.touch = 2                                       # a gentle shake, like a deprivation rig
                    self.doing = 'shaken awake (you keep it awake)'
                    return events + ['shaken']
                self.asleep = True
                self.free_to_walk = False
                self.doing = 'falling asleep'
                return events + ['fell_asleep']
        turn = cmd.get('turn', 0.0)
        self.turning = None if abs(turn) < TURN_HZ else ('left' if turn > 0 else 'right')
        if self.turning:
            self.turn_acc += turn * TURN_GAIN
            if abs(self.turn_acc) >= 1:                  # the stronger DNa02 turns it toward its own side
                self.heading = (self.heading + (-1 if self.turn_acc > 0 else 1)) % 8
                self.turn_acc -= 1 if self.turn_acc > 0 else -1
                self.turns += 1
        else:
            self.turn_acc, self.turns = 0.0, 0
        self.motor = 'back' if cmd.get('back', 0) >= CMD_HZ else 'fwd' if cmd.get('fwd', 0) >= CMD_HZ else None
        if self.motor:
            self.eating = False
            self.free_to_walk = True
            self.doing = ('walking backward (moonwalker neurons, MDN)' if self.motor == 'back' else
                          'walking forward (DNp09 command)')
            return events + [self.motor]
        # THIS LINE PICKS WHICH PILE, AND IT NEVER DECIDED WHETHER. There used to be an
        # `and self.items[p][0] != 'bitter'` in this comprehension. BE PRECISE ABOUT WHAT IT DID: with sugar
        # beside the poison it did not stop her eating, it aimed her bite at the sugar, and MN9 did exactly
        # the same thing either way. Measured on this loop, filter vs no filter, hunger 1.00 seeds 600-615:
        # 39.5 vs 40.9 bites a run, and the poison chunks cleared FEED_HZ in 40.1% vs 39.2% of steps - the
        # same fly. The filter only ever mattered where the poison was ALL there was (then she chewed
        # nothing, but MN9 was silent there too: see the POISON ALONE arm, 0 of 16 both ways).
        # So: experiments/laced.py measured what MN9 does with poison in the picture and it brakes the mouth
        # gradedly (see laced_line); experiments/laced_loop.py counts that in this loop. The filter is gone
        # so that `eat_hz >= FEED_HZ` below is the only gate and the rule no longer quietly picks for her.
        # WHICH pile is STILL a rule either way - nothing in v783 aims a proboscis - and the rule is now
        # POISON FIRST among what is in reach, which is a choice, not a measurement: the old rule picked the
        # safe pile, this one picks the risky one, and laced_line says so on screen. It is load-bearing where
        # she stands on the sugar: drop the sort and that arm falls to 4 and 5 of 16 runs from 16 and 16
        # (laced_loop.py's swapped arm). sorted() is stable, so her own cell still beats a neighbour's.
        food_here = sorted([p for p in [self.fly] + self.around() if self.here(p)],
                           key=lambda p: self.items[p][0] != 'bitter')
        if self.gave_up:
            self.gave_up -= 1
            food_here = []                 # it has given up on food for now
        blocked = eat_hz >= FEED_HZ and bool(food_here) and self.mouth_blocked
        if blocked:
            self.frustration = min(1.0, self.frustration + FRUSTRATE_BLOCKED)
        else:
            self.frustration *= CALM_DECAY
        if blocked and self.frustration >= GIVE_UP_AT:
            self.give_up()
            return events + ['gave_up']
        if food_here and self.mouth_blocked:          # at food it can't eat: it stays and keeps trying
            self.eating = False
            self.doing = 'trying to eat (mouth covered)' if blocked else 'tasting the food (mouth covered)'
            self.free_to_walk = False
            return events
        self.eating = eat_hz >= FEED_HZ and bool(food_here) and not self.mouth_blocked
        if self.eating:
            p = food_here[0]
            self.ate = self.items[p][0]        # BEFORE the decrement: the last bite deletes the pile below
            if p != self.fly:
                self.heading = DIRS.index((p[0] - self.fly[0], p[1] - self.fly[1]))
            self.items[p][1] -= 1
            if self.items[p][0] == 'water':
                self.thirst = max(0.0, self.thirst - THIRST_PER_SIP)
            else:
                self.eaten += 1                          # bites only: sips don't count toward "Feed the fly"
                # POISON COUNTS HERE TOO, and that is new since the bitter filter came out of food_here: the
                # 'feed' mission is completable on poison, and a poison bite takes HUNGER_PER_BITE off her
                # hunger and fills her crop exactly as a sugar bite does. Left alone deliberately - this game
                # models no nutrition and no poisoning, and inventing either would be a rule nothing measured
                # supports - but laced_line says it on screen rather than letting a player infer otherwise.
                self.crop = min(1.0, self.crop + 1 / CROP_BITES)     # and the bite goes into its crop (see ENS)
                if self.items[p][0] == 'yeast':
                    self.protein_hunger = max(0.0, self.protein_hunger - PROTEIN_PER_BITE)
                else:
                    self.hunger = max(0.0, self.hunger - HUNGER_PER_BITE)
            if self.items[p][1] <= 0:
                del self.items[p]
                events.append('finished')
            self.doing = 'eating'
            self.free_to_walk = False
            self.frustration = max(0.0, self.frustration - CALM_EATING)
            return events
        if not self.walking:
            self.doing = 'standing still'
            return events
        if self.hold and self.contact() and not self.gave_up:
            self.hold -= 1             # still tasting: give its brain a moment to decide
            return events
        self.hold = 0
        self.free_to_walk = True
        if pain >= PAIN_AVOID and 'bitter' in self.contact():
            self.flee_bitter()
            self.doing = 'turning away from pain'
            return events + ['avoid']
        if touch_hz >= TOUCH_HZ:
            self.back_off()
            self.frustration = min(1.0, self.frustration + FRUSTRATE_BUMP)
            self.doing = 'backing off an obstacle'
            return events + ['bump']
        # Following a smell is scripted: the mushroom body's learned value says whether, the map says where. Tried
        # and not used (experiments/smell_steer.py, 30 trials a side): its brain does not steer by itself. With one
        # antenna only, left DNa02 fires ~26 Hz more when the smell is on the left than on the right (z ~20), the
        # right sign, but the right DNa02 stays near silent, so it would always turn left; the difference is the
        # same after learning the smell as good or bad (vinegar +26 / +23 Hz), so it can't turn away; and at a real
        # 0.3 mm antenna spacing (~5% more on the near side) it is 2-3 Hz, z < 2, and flips sign for fruity.
        if values and not self.contact():                 # what its mushroom body learned about smells
            lv = self.odor_levels()
            if lv:
                odor = max(lv, key=lambda o: lv[o] * abs(values.get(o, 0.0)))
                v = values.get(odor, 0.0)
                if abs(v) >= LEARNED_TURN:
                    self.steer(self.odor_source(odor), toward=v > 0)
                    name = ODOR_NAME.get(odor, odor)
                    self.doing = (f'following the {name} smell (it learned it means food)' if v > 0 else
                                  f'avoiding the {name} smell (it learned it means pain)')
                    return events + ['seek_smell' if v > 0 else 'avoid_smell']
        self.landed = max(0, getattr(self, 'landed', 0) - 1)
        if (self.surfaces and self.free_to_walk and not self.contact() and not self.touch and not self.landed
                and random.random() < TAKE_OFF_CHANCE and self.take_off()):
            self.doing = 'taking off on its own (scripted: the model has no take-off neurons)'
            return events + ['take_off']
        if self.gave_up:
            self.doing = 'walking away (gave up)'
        elif self.probing and not self.contact():
            self.doing = 'reaching out its proboscis at nothing (its brain says eat)'
        elif self.turning:
            self.doing = f'turning {self.turning} (DNa02 steering neuron)'
        elif self.doing not in ('walking',) and not self.contact():
            self.doing = 'walking'
        return events

    def steer(self, target, toward=True):
        """Point its heading at (or away from) a place, preferring directions it can actually walk."""
        if target is None:
            return
        fx, fy = self.fly
        tx, ty = target[0] - fx, target[1] - fy
        sign = 1 if toward else -1
        def score(k):
            dx, dy = DIRS[k]
            free = not self.blocked(fx + dx, fy + dy)
            return sign * (dx * tx + dy * ty) / (math.hypot(dx, dy) * max(math.hypot(tx, ty), 1e-9)) + (0 if free else -5)
        self.heading = max(range(8), key=score)

    def give_up(self):
        """Too frustrated: turn away from the food it can't have and walk off for a while."""
        self.gave_up = GIVE_UP_FOR
        food = [p for p in self.around() if self.here(p)]
        if food:
            fx, fy = self.fly
            away = (fx - food[0][0], fy - food[0][1])
            self.heading = DIRS.index(away) if away in DIRS else (self.heading + 4) % 8
        self.hold = 0
        self.free_to_walk = True
        self.doing = 'giving up (too frustrated)'

    def step(self):
        """One walking step between brain updates. It stops on anything new so the brain can react."""
        if self.flight:
            return False
        if self.motor and not self.escaped:          # a command neuron walks it, even if it was standing
            dx, dy = DIRS[self.heading]
            self.move(*((-dx, -dy) if self.motor == 'back' else (dx, dy)))
            return True
        self.male_step()
        if not (self.walking and self.free_to_walk) or self.escaped or self.asleep:
            return False
        if self.pressure > 1.0 and random.random() < 1.5 * (self.pressure - 1.0):
            return False                                                 # sleep-deprived: sluggish
        before = set(self.contact())
        self.wander()
        if self.doing == 'bumped into something':
            self.free_to_walk = False
        elif set(self.contact()) - before and not (self.gave_up and 'bitter' not in set(self.contact()) - before):
            self.taste_pause()
            self.doing = f'stopping: its feet touch {" and ".join(sorted(set(self.contact()) - before))}'
        return True

    def taste_pause(self):
        self.free_to_walk = False
        self.hold = 4

    def wander(self):
        if random.random() < 0.2 + 0.5 * self.frustration:     # frustrated flies are restless
            self.heading = (self.heading + random.choice((-1, 1))) % 8
        if self.move(*DIRS[self.heading]):
            self.doing = 'walking'
        else:
            self.doing = 'bumped into something'

    def back_off(self):
        dx, dy = DIRS[self.heading]
        self.move(-dx, -dy)
        self.touch = 0
        self.heading = (self.heading + random.choice((3, 4, 5))) % 8

    def flee_bitter(self):
        fx, fy = self.fly
        bad = [p for p in [self.fly] + self.around() if self.here(p) and self.items[p][0] == 'bitter']
        bx = sum(p[0] for p in bad) / len(bad)
        by = sum(p[1] for p in bad) / len(bad)
        best = max(range(8), key=lambda k: (fx + DIRS[k][0] - bx) ** 2 + (fy + DIRS[k][1] - by) ** 2
                   - (100 if self.blocked(fx + DIRS[k][0], fy + DIRS[k][1]) else 0))
        self.heading = best
        self.move(*DIRS[best])

    def place_name(self, level=None):
        level = self.level if level is None else level
        return self.surfaces[level - 1]['name'] if level else 'floor'

    def height(self):
        """How high its body is now, in cells."""
        return self.flight['z'] if self.flight else self.ground()

    def landing(self, px, py):
        """Where it comes down near (px, py): the highest surface under that spot, else the nearest free floor."""
        px, py = int(min(max(px, 0), self.w - 1)), int(min(max(py, 0), self.h - 1))
        for lv in sorted(range(1, len(self.surfaces) + 1), key=lambda k: -self.surfaces[k - 1]['z']):
            if not self.blocked(px, py, lv):
                return px, py, lv
        for r in range(0, 400, 4):
            for dx, dy in [(0, 0)] if r == 0 else [(r, 0), (-r, 0), (0, r), (0, -r), (r, r), (-r, -r), (r, -r), (-r, r)]:
                if not self.blocked(px + dx, py + dy, 0):
                    return px + dx, py + dy, 0
        return (*self.fly, self.level)

    def take_off(self):
        """Fly somewhere else in the room: onto a raised surface or a far spot on the floor."""
        fx, fy = self.fly
        for _ in range(80):
            lv = random.randrange(len(self.surfaces) + 1)
            x0, y0, x1, y1 = self.surfaces[lv - 1]['rect'] if lv else (0, 0, self.w, self.h)
            p = (random.randrange(x0, x1), random.randrange(y0, y1))
            if lv != self.level or math.hypot(p[0] - fx, p[1] - fy) > 150:
                if not self.blocked(*p, lv):
                    break
        else:
            return False
        z0, z1 = self.ground(), self.ground(lv)
        d = math.hypot(p[0] - fx, p[1] - fy)
        self.flight = {'x': float(fx), 'y': float(fy), 'z': z0, 'z0': z0, 'to': (*p, lv), 'done': 0.0,
                       'arc': min(60 + 0.25 * d, 300), 'ang': math.atan2(p[1] - fy, p[0] - fx)}
        self.trail.clear()
        self.eating = self.probing = False
        return True

    def fly_step(self, turn=0.0):
        """50 ms of flight toward its landing spot; a turn (radians) swings that spot round it. True when it lands."""
        f = self.flight
        tx, ty, lv = f['to']
        if turn:
            vx, vy = tx - f['x'], ty - f['y']
            c, s_ = math.cos(turn), math.sin(turn)
            f['to'] = tx, ty, lv = self.landing(f['x'] + vx * c - vy * s_, f['y'] + vx * s_ + vy * c)
        left = math.hypot(tx - f['x'], ty - f['y'])
        if left <= FLY_SPEED:
            self.flight = None
            self.fly, self.level = (tx, ty), lv
            self.escaped = 10                                         # settling after landing (and its eyes ignore it)
            self.landed = 100                                         # 5 s before it takes off again on its own
            self.heading = round(f['ang'] / (math.pi / 4)) % 8      # DIRS run clockwise on a y-down map, like atan2 here
            return True
        f['ang'] = math.atan2(ty - f['y'], tx - f['x'])
        f['x'] += (tx - f['x']) / left * FLY_SPEED
        f['y'] += (ty - f['y']) / left * FLY_SPEED
        f['done'] += FLY_SPEED
        k = f['done'] / (f['done'] + left - FLY_SPEED)
        z1 = self.ground(lv)
        f['z'] = min(1300.0, f['z0'] + (z1 - f['z0']) * k + (f['arc'] + abs(z1 - f['z0']) * 0.3) * math.sin(math.pi * k))   # ponytail: ceiling height in cells is the bedroom's
        self.fly = (int(f['x']), int(f['y']))
        return False

    def jump(self):
        self.shadow = None
        self.escaped = 6
        if self.surfaces and not self.flight and self.take_off():   # in the room the escape jump is a take-off
            return
        fx, fy = self.fly
        spots = [(x, y) for x in range(fx - 12, fx + 13) for y in range(fy - 12, fy + 13)
                 if not self.blocked(x, y) and 6 <= abs(x - fx) + abs(y - fy) <= 12]
        if spots:
            self.trail.clear()
            self.fly = random.choice(spots)
        self.shadow = None
        self.escaped = 6

    # ---- scenes
    def scene(self, name):
        """Scenes are laid out on a 52 x 24 patch; in a bigger world (the bedroom) the patch sits in its middle."""
        big, solid = (self.w, self.h), self.solid
        self.w, self.h, self.solid = min(self.w, 52), min(self.h, 24), []
        try:
            self._scene(name)
        finally:
            ox, oy = (big[0] - self.w) // 2, (big[1] - self.h) // 2
            self.w, self.h = big
            self.solid = solid
            sh = lambda p: (p[0] + ox, p[1] + oy)
            self.fly = sh(self.fly)
            self.trail.clear()
            self.items = {sh(p): v for p, v in self.items.items()}
            self.temps = {sh(p): v for p, v in self.temps.items()}
            self.smells = {sh(p): v for p, v in self.smells.items()}
            self.glass, self.rocks = {sh(p) for p in self.glass}, {sh(p) for p in self.rocks}

    def _scene(self, name):
        self.reset()
        w, h = self.w, self.h
        if name == 'obstacles':
            for x in range(6, w - 6, 8):
                gap = random.randint(2, h - 4)
                for y in range(h):
                    if not gap <= y <= gap + 2:
                        self.rocks.add((x, y))
            self.fly = (2, h // 2)
            self.items[(w - 3, h // 2)] = ['sugar', FOOD_UNITS]
        elif name == 'pain':
            for x in range(12, 20):
                for y in range(h // 2 - 4, h // 2 + 5):
                    self.items[(x, y)] = ['bitter', 99]
            self.fly = (6, h // 2)
            self.heading = 0
        elif name == 'threat':
            self.keep_scaring = True
            self.next_scare = 8
            self.give('sugar')
        elif name == 'maze':
            for x in range(4, w - 4):
                self.glass.add((x, 3))
                self.glass.add((x, h - 4))
            for y in range(3, h - 3):
                self.glass.add((4, y))
                self.glass.add((w - 5, y))
            for y in range(3, h - 6):
                self.glass.add((w // 2, y))
            self.glass.discard((4, h // 2))
            self.items[(w // 2 + 3, h // 2)] = ['sugar', FOOD_UNITS]
            self.fly = (1, h // 2)
            self.heading = 0
        elif name == 'learn':
            for x in range(14, 20):
                for y in range(h // 2 - 3, h // 2 + 4):
                    self.items[(x, y)] = ['bitter', 99]
            for x in (w - 8, w - 7):
                for y in (h // 2 - 1, h // 2):
                    self.items[(x, y)] = ['sugar', FOOD_UNITS]
            self.fly = (5, h // 2)
            self.heading = 0
        elif name == 'frustrate':
            self.give('sugar')
            self.mouth_blocked = True
        elif name == 'feast':
            for _ in range(10):
                p = (random.randrange(w), random.randrange(h))
                if p != self.fly:
                    self.items[p] = [random.choice(['sugar', 'sugar', 'salt', 'bitter', 'water']), FOOD_UNITS]


class Arena(Widget):
    DEFAULT_CSS = 'Arena { height: 1fr; }'

    def __init__(self, world, **kw):
        super().__init__(**kw)
        self.world = world
        self.tool = None
        self.mood = 0.0            # >0 pleasure, <0 pain, for the glow around the fly
        self.frame = 0             # animation tick: wing flutter, proboscis pulse

    def on_mount(self):
        self.set_interval(0.2, self.tick)

    def tick(self):
        self.frame += 1
        self.refresh()

    def origin(self):
        w = self.world
        return max(0, (self.size.width - 2 * w.w) // 2), max(0, (self.size.height - w.h) // 2)

    def on_click(self, e):
        if self.tool:
            ox, oy = self.origin()
            self.world.place((e.x - ox) // 2, e.y - oy, self.tool)
            self.refresh()

    def sprite(self):
        """The fly as three cells in a line along its heading: striped abdomen, body, head with red
        eyes. Returns {cell: (markup, style, background or None)}; the abdomen and head only cover
        free floor (the head sits on the food while it eats)."""
        w = self.world
        fx, fy = w.fly
        dx, dy = DIRS[w.heading]
        mood = ('#7a3d00' if w.eating else '#6a0060' if self.mood > 0.25 else
                '#70001e' if self.mood < -0.25 else '#3a4266' if w.mouth_blocked else '#5a3a14')
        parts = {}

        def put(p, text, bg=None, over=False):
            if 0 <= p[0] < w.w and 0 <= p[1] < w.h and (over or not (p in w.items or p in w.glass or p in w.rocks)):
                parts[p] = (text, '', bg)

        if w.escaped:
            put((fx, fy), f'[bold {PINK}]**[/]', '#2a1a6a', over=True)
            return parts
        flutter = w.shadow is not None and self.frame % 2
        put((fx - dx, fy - dy), '[bold #ffd60a]▚▞[/]', '#5a3a00')                         # abdomen
        put((fx, fy), f'[bold {"#9fdcff" if flutter else "#d08a3a"}]██[/]', mood, over=True)  # body + wings
        if w.eating:
            head, bg, over = f'[bold #ff3b3b]●[/][bold {AMBER}]{"◆" if self.frame % 2 else "◇"}[/]', '#7a3d00', True
        elif w.mouth_blocked:
            head, bg, over = '[bold #ff3b3b]●[/][bold #ffffff]■[/]', None, False
        else:
            head, bg, over = '[bold #ff3b3b]●●[/]', None, False                            # big red eyes
        put((fx + dx, fy + dy), head, bg, over)
        return parts

    def clouds(self):
        """Faint smell clouds around food (fruity, green) and poison (musty, olive)."""
        w = self.world
        out = {}
        for odor, colour in (('musty', ('#26260c', '#1d1d0e')), ('fruity', ('#0d2e1c', '#0f2417'))):
            src = np.array([p for p, (kind, _) in w.items.items() if ODOR_OF.get(kind) == odor], float)
            if not len(src):
                continue
            ys, xs = np.mgrid[0:w.h, 0:w.w]
            d = np.sqrt((xs[..., None] - src[:, 0]) ** 2 + (ys[..., None] - src[:, 1]) ** 2).min(-1)
            for y, x in zip(*np.nonzero((d > 0) & (d <= SMELL_RANGE * 1.6))):
                out.setdefault((int(x), int(y)), colour[0] if d[y, x] <= SMELL_RANGE * 0.8 else colour[1])
        return out

    def render(self):
        w = self.world
        ox, oy = self.origin()
        loom = w.loom()
        trail = {p: i for i, p in enumerate(w.trail)}
        fx, fy = w.fly
        sprite = self.sprite()
        clouds = self.clouds()
        out = Text(no_wrap=True, overflow='crop')
        out.append('\n' * oy)
        for y in range(w.h):
            out.append(' ' * ox)
            for x in range(w.w):
                bg = '#101a3a' if (x + y) % 2 else '#0c1430'
                if (x, y) in clouds:
                    bg = clouds[(x, y)]
                if w.shadow is not None:
                    d = ((x - fx) ** 2 + ((y - fy) * 2) ** 2) ** 0.5
                    r = 2 + 14 * loom
                    if d <= r:
                        bg = '#3f24a0' if d < r * 0.5 else '#2a1a6a'
                p = (x, y)
                if p in sprite:
                    text, style, own_bg = sprite[p]
                    out.append_text(Text.from_markup(text, style=f'{style} on {own_bg or bg}'.strip()))
                elif p in w.rocks:
                    out.append('██', '#8a93c8 on #2a3060')
                elif p in w.glass:
                    out.append('▒▒', f'{CYAN} on #003a4a')
                elif p in w.items:
                    kind, amount = w.items[p][:2]
                    icon, floor = FOOD[kind][1], FOOD[kind][2]
                    out.append(icon if amount > FOOD_UNITS // 4 else '░░', f'{FOOD_COLOUR[kind]} on {floor}')
                elif p in trail:
                    out.append('• ', f'bold {RAINBOW[trail[p] % len(RAINBOW)]} on {bg}')
                else:
                    out.append('  ', f'on {bg}')
            out.append('\n')
        return out


def smell_pair(levels, ratio=OVERSHADOW_RATIO):
    """The two loudest smells reaching her now, in receptor Hz: (loud, loud Hz, quiet, quiet Hz) - or None if
    fewer than two reach her, or the quieter one is not far enough below the louder one for the masking measured
    in experiments/overshadow.py to apply (see OVERSHADOW_RATIO, which `ratio` defaults to)."""
    lv = sorted(levels.items(), key=lambda kv: -kv[1])
    if len(lv) < 2 or lv[1][1] > ratio * lv[0][1]:
        return None
    return lv[0][0], SMELL_HZ * lv[0][1], lv[1][0], SMELL_HZ * lv[1][1]


def spark(values, top):
    bars = ' ▁▂▃▄▅▆▇█'
    top = max(top, 1e-9)
    return ''.join(bars[min(8, int(v / top * 8 + 0.5))] for v in values)


def gauge(frac, colour, width=18):
    n = int(round(min(1.0, max(0.0, frac)) * width))
    return f'[{colour}]' + '▰' * n + f'[/][#2a3366]' + '▱' * (width - n) + '[/]'


ACTIONS = [  # (id, label, css class)
    ('sugar', 'Give it sugar', 'food'), ('salt', 'Give it salt', 'food'), ('brine', 'Give it brine', 'danger'), ('yeast', 'Give it yeast', 'food'),
    ('water', 'Give it water', 'food'), ('bitter', 'Give it bitter poison', 'danger'),
    ('scare', 'Scare it once', 'danger'), ('keep', 'Keep scaring it', 'danger'),
    ('mouth', 'Cover its mouth', 'ctl'), ('glass', 'Glass in front of food', 'ctl'),
    ('take', 'Take the food away', 'ctl'), ('forget', 'Forget everything it learned', 'ctl'),
]
TITLE = '[b #ff3b3b]F[/][b #ff8c1a]L[/][b #ffd60a]Y[/] [b #00e5ff]B[/][b #3d8bff]R[/][b #9b5cff]A[/][b #ff3df2]I[/][b #ff3b3b]N[/] [b #ffd60a]L[/][b #2ee86b]A[/][b #00e5ff]B[/]'
SCENES = [
    ('roam', 'Free roam'), ('obstacles', 'Obstacle course'), ('pain', 'Pain zone'),
    ('threat', 'Constant threat'), ('maze', 'Glass maze'), ('feast', 'Mixed buffet'),
    ('frustrate', 'Frustration test'), ('learn', 'Learning test'),
]
SCENE_NOTE = {
    'roam': 'An empty floor. Watch it walk. Draw rocks or food in its way.',
    'obstacles': 'Rock walls with gaps, sugar at the far end. Every bump fires its touch neurons and it backs off.',
    'pain': 'A floor of bitter poison ahead. When its pain circuits light up, it turns away.',
    'threat': 'It has sugar, but a shadow keeps coming back. Food or fear?',
    'maze': 'Sugar inside a glass box with one way in. It can bump around for a long time.',
    'feast': 'Sugar, salt, water and poison scattered around.',
    'frustrate': 'Sugar right beside it, but its mouth is covered. Watch frustration build until it gives up.',
    'learn': 'Poison that smells musty, then fruity-smelling sugar. The first time it walks into the poison. '
             'Run the scene again: its mushroom body remembers, and it turns away from the musty smell.',
}
TOOLS = [('rock', 'rock'), ('glass', 'glass'), ('sugar', 'sugar'), ('bitter', 'poison'), ('erase', 'erase')]


def overshadow_line(loud, loud_hz, quiet, quiet_hz):
    """What the screen says when two smells reach her at once, at a lopsided ratio, while a teaching signal is on.

    MEASURED BEFORE IT SHIPPED (experiments/overshadow.py, section (e)): of the eight shipped scenes only 'feast'
    can ever put two smells on her antennae at once. 'learn' has both a musty poison and a fruity sugar in it, but
    the two piles are 25 cells apart and SMELL_RANGE is 3.0, so NOT ONE of the 1,248 cells she could stand on
    smells both - that scene can never show this line. In 'feast', over 6 seeds x 1200 chunks of the shipped loop,
    two smells reach her in 1,059 chunks of 7,200, the ratio is at or below OVERSHADOW_RATIO in 524 of them, and
    the teaching signal is on in 453 of those - which is when this line shows, 6.3% of that scene.

    AND IN EVERY ONE OF THOSE 453 THE QUIET SMELL IS UNDER OVERSHADOW_MIN_HZ (5.8-22.9 Hz, median 10, against a
    loud 56-88, measured over those 453 and not over the 524). At 10 Hz the quiet smell lights 0 Kenyon cells
    ON ITS OWN if it is musty and 2 if it is fruity,
    so in the shipped scenes there is next to nothing for the loud smell to take and the quiet branch below is
    the only one a player sees without placing the two sources by hand 3 cells apart. The two odours do NOT share
    one threshold - fruity has 290 receptor cells to musty's 209 and lights 0 / 2 / 7 / 25 Kenyon cells alone at
    5 / 10 / 15 / 20 Hz against musty's 0 / 0 / 1 / 8 - so the quiet branch says "down at her threshold" with
    both ladders in it, and not "none", which would be false whenever fruity is the quiet one. Measured both ways
    round: at the median shipped pair (10 Hz against 64) the quiet smell trains to +0.00 either way, while the
    loud one takes -0.66/-0.64/-0.65 (fruity loud) or -0.76/-0.73/-0.72 (musty loud). That is why this line
    carries the reason and not just the claim: the
    conclusion ("only the louder smell is learned") is the same either way, but at game distances it is her
    Kenyon-cell threshold doing it, not APL. The masking branch is the registered prediction; the threshold branch
    is what the shipped game shows. Both are measured, neither is dressed as the other.

    THE MASKING BRANCH CARRIES BOTH LADDERS, because either odour can be the quiet one and every figure the
    registered clauses rest on is musty-alone. Beside a 90 Hz background of the other smell, musty 30 Hz keeps
    1 of its own 23 Kenyon cells and fruity 30 Hz keeps 10 of its own 82; trained alone they reach
    -0.132/-0.135/-0.086 and -0.222/-0.234/-0.203, and in that mixture -0.008/-0.008/-0.012 and
    -0.053/-0.052/-0.055 - 6-14% of the alone value for musty and 22-27% for fruity, per seed, not a
    round "quarter": seed 3 of the fruity arm is 27.1%."""
    why = (f'and here it is NOT the overshadowing prediction doing it: at {quiet_hz:.0f} Hz the {quiet} smell is '
           f'down at her Kenyon-cell threshold - alone, musty lights 0 of her {KC_CELLS:,} Kenyon cells at '
           f'10 Hz, 8 at 20, 17 at 25, and fruity 2, 25, 59 - and at 20 Hz musty alone trains to only -0.02, '
           f'under the 0.08 the prediction needed. Below {OVERSHADOW_MIN_HZ:.0f} Hz the prediction is not '
           f'claimed, and between 20 and 30 Hz the memory it would take is not measured'
           if quiet_hz < OVERSHADOW_MIN_HZ else
           f'- a PREDICTION of this model, not established in real flies: at {quiet_hz:.0f} Hz the {quiet} smell '
           f'does have Kenyon cells of its own and the louder smell takes them. Measured both ways round at 30 Hz '
           f'beside a 90 Hz background: musty keeps 1 of its own 23 Kenyon cells and fruity 10 of its own 82, '
           f'and each then learns a fraction of what it learns alone - musty 6-14%, fruity 22-27%')
    return (f'[{GREEN}]The two loudest smells reaching it are lopsided ({loud} {loud_hz:.0f} Hz, {quiet} '
            f'{quiet_hz:.0f} Hz) and only the louder of them is being learned[/] [{DIM}]{why} '
            f'(experiments/overshadow.py).[/]')


def threat_line(eat, loom_drive):
    """What the screen says when a shadow is over her while her feet are on food - the whole of the 'threat' scene.
    `loom_drive` is the RULE's own drive on her looming cells at the shadow's current level (STIM_HZ x World.loom,
    so 18.8 Hz at the first step of the ramp). That is the scale MOUTH_STOPS_HZ is measured on, and the two have to
    match: the earlier version printed hist['shadow'][-1] instead, the measured max over the 210 LPLC2 cells, which
    reads 80-100 Hz at that same first rung - so the line announced a number above its own threshold while saying
    the mouth was still going, in 27 of 65 showings - and reads 0 whenever react() made the shadow after senses()
    had already been read.

    There used to be a "Fear beats food: the threat shuts down the urge to eat" line here, and it was wrong on
    screen. Measured over 12 seeds x 1200 chunks of this scene as it ships (experiments/threat_meal.py): shadow +
    food under her comes up in 65 chunks, she is still eating in 57 of them, and of the 8 where her mouth was
    quiet, 3 were just as quiet when the same run was replayed with the shadow taken out, none saw more than 19 Hz
    of loom - where her mouth still runs at ~51 Hz - and 2 had no loom drive at all. MN9 is 2 cells read over 50 ms,
    so one spike reads 20 Hz, an empty chunk reads 0, and `eat < FEED_HZ` therefore means exactly `eat == 0`: the
    quiet branch below can only ever print 0 Hz, and it says so rather than calling it one spike. There is a real
    veto in the wiring, but it needs MOUTH_STOPS_HZ of LPLC2 and DNp01 is over ESCAPE_HZ at 37.5, chunk 1 of the
    8-step ramp, before the mouth gets there: she jumps first, every time."""
    head = (f'Food is winning: its mouth is still going ({eat:.0f} Hz) with the shadow over it'
            if eat >= FEED_HZ else
            f'Its mouth is silent for this instant ({eat:.0f} Hz): not one spike in {CHUNK_MS} ms, since one spike '
            f'from its two MN9 cells would already read {FEED_HZ} Hz')
    return (f'[{BLOOD}]{head}. The shadow is driving its looming cells at {loom_drive:.0f} Hz; the mouth only '
            f'stops past about {MOUTH_STOPS_HZ} Hz of them, and its escape neuron is over its own threshold at '
            '37.5. What ends this meal is the jump.[/]')


def innate_line(dnp32, musty_hz):
    """What the screen says when a musty smell has DNp32 going: the one descending neuron measured here that the
    mushroom body does not reach.

    WHAT DNp32 DOES TO THE BODY IS UNKNOWN - and the reason is the missing ventral nerve cord, NOT a missing
    output. Inside the brain this cell is well traced: its two cells make 1,429 output edges onto 1,374 distinct
    cells, +2,157 excitatory synapse-equivalents, including 72 DN* and 36 AN_* target types. An earlier version
    of this docstring said it had "no traced output", which was false. v783 simply stops at the neck, so what it
    does to the BODY is unknown, and this line says "a line its memory cannot touch" and NEVER a behaviour - not
    avoidance, not a turn, not escape. It carries NO DIRECTION either: musty on the left antenna gives L54/R29
    and on the right L62/R26, so the bias LEANS the same way whichever antenna (and is 39% larger for a smell on
    the FAR antenna). The RATES are not the same - 54 Hz one way, 62 the other, a change a player can make by
    moving the source - which is why the line claims only that it cannot say which side (experiments/dnp32.py).

    THE REGISTERED LESION CLAUSE FAILED. "Silencing all KCs and all MBONs changes DNp32 by < 3 Hz in 3/3" came
    out at 3.0 Hz in one seed of three for each, so clause (b) of experiments/dnp32.py is a FAIL and is left as
    one. What this line rests on is the paired arm that is not registered. Over 20 seeds x 1 s the two lesions
    move this cell +0.85 and +0.60 Hz against a null - the 77,529 optic cells that do not fire under musty IN
    THE 3 x 1 s WINDOW THEY ARE PICKED IN, 8 of which do fire somewhere in those 20 seeds - of exactly 0.00 Hz
    in all 20, so at 1 s those are real deterministic effects, small ones. At 10 s the sign does not survive a
    fresh block of seeds (KC* -0.18 on seeds 1-6, +0.18 on seeds 7-12) and the null drifts 0.13 Hz itself as a
    block mean (0.8 Hz in its worst single seed), so the 10 s figure is published as a BOUND, |effect| <= 0.4
    Hz, and never as a signed estimate. (An earlier version of this docstring called a lesion of ALL 77,530
    optic cells a sham "with no path to it". That was false: one of them fires under musty and another
    synapses onto DNp32, and that one firing cell carried the whole of the old sham's +0.55/-0.37 Hz. That one
    cell is also the activity-matched control, and the awkward one: 0 synapses onto DNp32 and 32 spikes/s
    removed move this cell +0.55 Hz, 65% of what the whole Kenyon family's 2,922 spikes/s does, which is about
    60x more per spike.) The functional test that did pass is clause
    (c): 20 punishments that take musty's odor_value to -0.93 move DNp32 by 1 Hz, and the same 20 with
    reward=1.0 move it as much with the opposite memory, so even that is warm-up. BUT (c) IS A WEAKER
    PERTURBATION THAN (b), NOT A PROOF THAT (b)'S ANATOMY DOES NOT MATTER - this docstring used to have that
    backwards. Learning here lives at the 62,261 KC->MBON synapses and NONE of them land on DNp32, so it can
    reach this cell only through the MBONs, and only by depressing those synapses to a floor of 10% of w0;
    removing MBON drive outright, which is (b), is the ceiling of that whole pathway. The 0.1% of synaptic
    weight is ANATOMY, and a tiny synapse count can still matter functionally.

    MEASURED BEFORE IT SHIPPED (experiments/dnp32.py): over 3 shipped scenes x 3 seeds x 1,200 chunks, DNp32's
    busier cell - which is what b.type_rate gives this function - reaches DNP32_HZ in 148 of the 1,573 chunks
    with any musty on her antennae and in 0 of the 9,227 with none. THAT SPECIFICITY IS SCOPED TO SENSOR_TYPES,
    not to the cell: every non-musty type in that set driven at once at 150 Hz reaches 25 Hz and fruity+vinegar
    28, but CO2 (ORN_V), which SENSOR_TYPES does not contain, reaches 40 - exactly DNP32_HZ. If CO2 is ever
    wired into the game, this gate stops being musty-specific. AS SHIPPED the other five scenes have no musty
    source at all, so the line cannot show in them - but the poison brush (TOOLS) paints bitter and ODOR_OF
    makes bitter smell musty, so a player can put a musty source, and this line, into any scene.
    THE Hz IS QUANTISED TO 20. It comes off one CHUNK_MS step, so every value it can print is a MULTIPLE OF 20:
    the gate is 2 spikes in 50 ms, and the line prints that spike count beside the rate. At the shipped dose all
    10,800 loop chunks measured in dnp32.py land in 0..80, but 80 is no ceiling of this readout - fastbrain's
    2.2 ms refractory leaves room for about 22 spikes in a 50 ms chunk, which would print 440 Hz.
    WHY THE LINE SAYS "not musty alone": that is ANATOMY, not a measured excess. 2,653 edges reach this cell and
    most are not olfactory, so the rate is whatever everything reaching it does. Dose-matched, the loop shows no
    excess the test could see - the 36 chunks at musty 55-66 Hz average 51.1 Hz against 52.7 Hz for musty 60 Hz
    alone from rest - BUT THAT IS A WEAK TEST AND NOT "none": n = 36, sd 13.0 Hz, 95% CI -5.8..+2.7 Hz, so the
    smallest excess it could have found is about 6.1 Hz. The loop's 80 Hz peak is no evidence of extra drive
    either: it is 4 spikes in 50 ms, and the most seen in those chunks - reached in 3 of the 1,573 with musty on
    her antennae - not a ceiling. The wiring behind the memory claim: KC* -> DNp32 is +3 synapses over 3 edges
    and MBON* -> DNp32 +6 over 13, against 6,602 excitatory and -3,064 inhibitory over the 2,653 edges onto
    it."""
    return (f'[#c8b84a]That musty smell is also on a line its memory cannot touch: DNp32 at {dnp32:.0f} Hz - '
            f'{dnp32 * CHUNK_MS / 1000:.0f} spikes in this {CHUNK_MS} ms step, which is all the resolution there '
            f'is - with musty {musty_hz:.0f} Hz at its antennae. All {KC_CELLS:,} Kenyon cells and all 96 MBONs '
            f'are 0.1% of that cell\'s input, and 20 punishments move it by 1 Hz. That Hz is its busier cell '
            f'under everything reaching it this instant, not musty alone. It leans the same way whichever '
            f'antenna the smell is on, so it cannot say which side the smell came from, and what it does to the '
            f'body is unknown: this connectome stops at the neck.[/]')


def gut_line(crop, gut_hz, eat):
    """What the screen says about her gut when food is under her and her mouth is shut. '' = say nothing.

    TWO FORMS, AND ONLY ONE OF THEM CLAIMS A CAUSE. The first version of this line said "it stops because the
    wiring says stop" whenever the crop held anything at all, and THAT WAS NOT MEASURED: over the eight shipped
    scenes the gut never gets near the dose that brakes, so the line was reporting a true gut state and
    attributing a stop to it that it had not caused. Above GUT_BRAKE_HZ - the lowest rate in experiments/gut.py's
    sweep that takes MN9 under FEED_HZ on EVERY draw, not the lowest whose MEAN does, which is how it came to be
    45 until a review found that mean is 20.3 over 13 draws and so ABOVE FEED_HZ - the causal form ships. Below it the line REPORTS the crop and the
    rate and says plainly that this is not what shut the mouth. `eat < FEED_HZ` is two MN9 cells over a 50 ms
    chunk, so one spike already reads FEED_HZ and "under it" means EXACTLY ZERO SPIKES, which satiety, a shadow
    and plain noise all produce (see threat_line, which documents the same quantisation). A bitter taste does
    too, but never where this line can see it: the gate it ships behind drops out on poison.
    THE STRONG FORM IS UNREACHABLE AS SHIPPED and gut.py counts it: one pile is FOOD_UNITS bites against
    CROP_BITES = 2 x FOOD_UNITS, so a whole pile eaten straight through is crop 0.5 and 37.5 Hz - and 24.0 Hz
    in play, where the crop decays on eating chunks too and a bite nets 1/200 of a crop rather than 1/160. That gap is a
    consequence of CROP_BITES, an unanchored calibration choice, and not a fact about flies.
    THE REST OF THE CAVEATS SHIP IN THE STRING TOO. Crop fullness -> an ENS rate is a LABELLED RULE this project
    invents (see ENS); matching FlyWire's enteric group to the posterior enteric neurons Olds & Xu 2014 recorded
    from is BY ANATOMY AND NOT SHOWN; and no ENS cell has a measured transmitter, so the sign is a prediction -
    made inhibitory instead, the brake disappears. What is wiring is everything after the ENS cells: 0 synapses
    onto MN9, three hops through CB0219 onto CB0553."""
    if round(gut_hz) < 1:            # nothing to report: this is the decay tail, where the line read "0 Hz" - and
        return ''                    # under 0.5% of a crop, "0% full" as well. `if w.crop` let both of them ship.
    caveat = (f' How full the crop is is a rule this game invents; so is calling them a gut, and their sign is a '
              f'prediction the connectome has never measured: make those cells inhibitory instead and the brake '
              f'disappears entirely.')
    head = (f'Its crop is {100 * crop:.0f}% full and its gut is telling its brain so: {gut_hz:.0f} Hz on 79 '
            f'enteric sensory cells')
    if gut_hz >= GUT_BRAKE_HZ:
        return (f'{head}, past the {GUT_BRAKE_HZ:.0f} Hz where this brain\'s own sweep takes its feeding motor '
                f'neuron under the {FEED_HZ:.0f} it needs to bite - and it is down to {eat:.0f} Hz. It stops '
                f'because the wiring says stop: those cells make no synapse onto the mouth and reach it three '
                f'hops away.{caveat}')
    return (f'{head}. THAT IS NOT WHAT STOPPED IT: this brain needs about {GUT_BRAKE_HZ:.0f} Hz of gut before '
            f'its feeding motor neuron falls under the {FEED_HZ:.0f} it needs to bite, and one whole pile of '
            f'food eaten straight through only reaches '
            f'{GUT_HZ * (FOOD_UNITS * (1 / CROP_BITES - CROP_EMPTY)) ** 2:.1f} Hz - the crop empties while it '
            f'eats, so a bite nets 1/{round(1 / (1 / CROP_BITES - CROP_EMPTY))} of one. Its '
            f'mouth is shut for some other reason - the busier of its two MN9 cells managed '
            f'{eat * CHUNK_MS / 1000:.0f} spikes in this {CHUNK_MS} ms step, and one alone would already read '
            f'{FEED_HZ:.0f} Hz, so "under {FEED_HZ:.0f}" means none at all - and satiety, a shadow and plain '
            f'noise all do that (not a bitter taste: this line is never shown with poison in reach, and '
            f'with SUGAR beside the poison the poison line has that case instead - the two never speak '
            f'together).{caveat}')


def laced_line(tastes, hunger, eat, biting, forced=False):
    """What the screen says when poison is in reach AND something she bites is too: laced food. '' = nothing.

    WHAT THE GAME CHANGE ACTUALLY WAS, STATED ACCURATELY, BECAUSE THE FIRST VERSION OF THIS DOCSTRING DID NOT.
    lab.py's food_here comprehension carried `and self.items[p][0] != 'bitter'` and it was described here as a
    veto that stopped her eating before her brain was consulted. IT WAS NOT. That comprehension is built AFTER
    the brain has run, and senses() depends on contact(), which the filter never entered, so it could not move
    MN9 even in principle - and experiments/laced_loop.py measured it rather than arguing it: with the filter
    restored she ate 39.5 / 13.6 / 8.4 / 3.2 / 0.5 bites a run at hunger 1.00 / 0.85 / 0.70 / 0.50 / 0.20
    against the shipped 40.9 / 13.7 / 8.4 / 3.2 / 0.5, and her mouth cleared FEED_HZ in 40.1% / 15.3% / 4.8% /
    0.0% / 0.0% of laced chunks against the shipped 39.2% / 15.3% / 4.8% / 0.0% / 0.0%. SHE ATE AT THE SAME
    RATE AND HER MOUTH DID THE SAME THING; what the filter decided was WHICH PILE. So the change this line
    reports is not that the wiring was handed back a decision it never had - it always had it - but that the
    decision is now ACTED ON instead of re-aimed at the safe pile, and WHICH pile she bites is still a rule
    either way. The string says that in the player's own words and never claims the filter held her mouth shut.
    The sentence it replaces on both screens was 'The bitter taste cancels the urge to eat.' - one unqualified
    clause, shown whenever her mouth happened to be quiet with both tastes in reach. It was not measured, and
    what was measured contradicts the word "cancels" twice over.

    TWO FORMS, AND ONLY ONE OF THEM CLAIMS A CAUSE - gut_line's shape, for gut_line's reason. The gate is
    `eat >= FEED_HZ`, which over a CHUNK_MS window on two MN9 cells is EXACTLY "at least one spike" (see
    threat_line, which documents the same quantisation): over it the mouth is past the bar and the line says
    the wiring let the bite through; under it, `eat < FEED_HZ` means EXACTLY ZERO SPIKES, which satiety, a
    shadow and plain noise all produce too, so the line REPORTS the brake and explicitly refuses to call it a
    refusal.

    IT IS A POSITIVE RESULT, and it is bitter that does it rather than bulk drive: experiments/laced.py put
    seven other sensory populations at the same 75 Hz beside the same 132 Hz sugar and none took the bite
    fraction under 98%, with 32 sugar cells against 42 bitter so population size is not the confound.
    THE STRING QUOTES LOOP FIGURES, NOT BENCH FIGURES, AND THAT IS NOT A STYLE CHOICE. laced.py holds one
    drive on for 5 s from rest; this line only ever appears inside the game loop, where she walks off the
    cell, finishes a pile and sits in taste_pause. The same quantity in the same unit reads 4.8% / 15.3% /
    39.2% of laced chunks at hunger 0.70 / 0.85 / 1.00 on one seed block and 9.4% / 16.4% / 47.5% on another
    (experiments/laced_loop.py) against the bench's 8.8% / 28.1% / 60.8%. The 0.70 rung is off by about 2x,
    so the first version of this string quoted a player the wrong condition. Name the bench as the bench.

    HUNGER IS A LABELLED RULE (World.senses, citing Inagaki, Panse & Anderson 2014) AND THIS LINE MUST NOT
    LAUNDER IT INTO WIRING: what is wiring is everything downstream of the two receptor rates, the
    arbitration itself. Keep hunger named as the game's own number wherever the string quotes one.

    THE SIGN IS UNMEASURED AND IT IS HALF THE RESULT, SO IT SHIPS IN THE STRING AT THE SAME SIZE AS THE
    HEADLINE - lab.gut_line does the same for its own ENS sign, and for the same reason. NOT ONE of the 42
    bitter GRNs has a known_nt; FlyWire predicts serotonin for 26 at mean confidence 0.50 and ACh for 16, and
    LB3c at the other end has no measured transmitter either. Flip the bitter GRNs to inhibitory and THE BRAKE
    DOES NOT WEAKEN, IT VANISHES: 97.1% / 99.0% / 99.6% of steps carry a bite at the same three hungers. The
    string ships that as a one-sided bound ("over 90% at every hunger tried"), which is laced.py's own assert,
    because the three means each move between blocks and only the direction is stable.

    THE ARBITRATION HAS NO FLOOR IN THE RANGE MEASURED, AND THE STRING'S CLAIM ABOUT THAT IS SCOPED. laced.py
    registered "0 bites in 8 of 8 runs at hunger <= 0.5" as clause (c) and FAILED it: 7 of 8 runs bit, and 5
    of 8 on a second block. Its sweep then runs out: 0.40 gives 2 of 8, 0.30 gives 1 of 8, and 0.20 and below
    give 0 of 8. SO THE STRING SAYS "graded down to at least 0.30" AND CALLS 0.20 A BOUND ON EIGHT RUNS
    RATHER THAN A REFUSAL - an earlier version said "there is no hunger at which this wiring turns laced food
    down", which is a universal with its own counterexample one sentence away, and sim.py's self-check
    rendered it at hunger 4%. Nothing in this repo distinguishes "never" from "rarer than eight runs can
    see"; if you widen the claim, measure the runs that would let you.

    THE MECHANISM IS REPORTED, NOT PREDICTED, so the string states it flatly: bitter makes 0 synapses onto
    MN9 and 0 onto CB0553, MN9's go-cell, so the brake is at least two hops, and it works by switching MN9's
    excitatory drivers off while the inhibitory rows fall too. The rate-weighted drive figures behind that
    are in laced.py's output and in the README bullet; nothing in this function depends on them.

    THE GATE IS `'sugar' in tastes` AND NOT "poison plus anything", BECAUSE SUGAR IS THE ONLY CONDITION
    ANYTHING HERE WAS MEASURED IN. An earlier version gated on `set(tastes) - {'bitter', 'water'}` and so
    printed this byte-identical string beside SALT, BRINE and YEAST, where the numbers in it are wrong and in
    one case inverted. Measured over 6 held-out seeds (300-305), bite fraction at hunger 1.00, alone and with
    poison: sugar 99.2% -> 51.7%, salt 92.0% -> 0.0%, yeast 92.5% -> 1.3%, brine 0.0% -> 0.0% - brine's LB1e
    salt-alarm cells hold MN9 silent on their own, so there is nothing there for poison to brake at all, and a
    player standing on brine and poison was reading "THAT IS THE BRAKE AND NOT A REFUSAL ... 9% / 28% / 61% of
    steps carry a bite" where the measured value is 0.0% at every hunger. Water was already excluded for that
    same reason, written down as a special case and then not applied to the other three; `'sugar' in tastes`
    is the general form of it and deletes the special case.
    POISON ALONE SAYS NOTHING EITHER, and that is a measured negative rather than tidiness. laced_loop.py
    stood her on poison with nothing else in reach, 16 seeded runs on each of two blocks at hunger 1.00 and at
    0.50, and she bit it in 0 of 64 runs with MN9 clearing FEED_HZ in 0.00% of chunks. THAT IS NOT THE WIRING
    REFUSING - without sugar MN9 has no excitatory drive at all - so a line there would invite exactly the
    wrong reading.
    `biting` IS THE OTHER HALF OF THE GATE AND IT IS NOT REDUNDANT WITH IT. `self.ate` is what went in her
    mouth THIS chunk, set in react()'s eating branch BEFORE the pile is decremented, and the gate takes it
    because THE LAST BITE OF A PILE DELETES THE PILE: react() drops the entry at 0 units, so by the time a
    screen calls contact() the poison she has just swallowed is no longer a taste under her, the first
    conjunct fails, and the line would have said NOTHING on the one chunk it most needs to speak. That was a
    real bug in the shipped version of this function - events ['finished'], eating True, contact ['sugar'],
    line '' - and "a poison bite with no line" is the one outcome this whole item exists to prevent. Inferring
    it from the taste under her could never have worked; `w.ate == 'bitter'` is the fact itself. check() pins
    the deleted-pile case specifically.

    WHICH PILE SHE BITES IS A RULE, IT WAS A RULE BEFORE, AND THE STRING SAYS SO. Nothing in v783 aims a
    proboscis. The old rule picked the safe pile; react() now takes the poison first among what is in reach.
    Neither is the brain's and the string does not pretend otherwise - it says the game used to aim the bite
    at the safe pile and that it never stopped it. The sort is load-bearing where she is standing on the
    SUGAR: laced_loop.py measured it gone and that arm falls to 4 and 5 of 16 runs from 16 and 16, which is
    the old filter's effect rebuilt out of list order. Where she is standing on the poison it buys almost
    nothing (13 and 15 of 16 without it against 15 and 16 of 16 with it).
    NOTHING IN THIS GAME MODELS BEING POISONED: a bite of laced food takes HUNGER_PER_BITE off her hunger and
    fills her crop exactly as a sugar bite does, and it counts toward the 'feed' mission. The line says that
    rather than letting a player infer a consequence that is not there.
    """
    if not (biting or ('bitter' in tastes and 'sugar' in tastes)):
        return ''
    if forced:
        # THE PLAYER DROVE MN9 AND THE LINE MUST NOT TAKE THE WIRING'S CREDIT FOR IT. Every figure below is a
        # reading of what MN9 did on its own; with a feeding cell switched on from the Brain panel the bite is
        # the switch. sim.py's `veto` and `sated` missions already refuse to count a chunk on this same
        # predicate, and this is the same refusal said out loud. (lab.py's own screen has no stimulation, so
        # `forced` is False there by default and this branch is sim.py's and the Godot client's.)
        return (('IT IS EATING THE POISON, AND THE SWITCH IS WHY. ' if biting else '')
                + 'A feeding neuron is being driven directly from the Brain panel, so what its mouth does '
                  'this instant is the switch and not the arbitration. Everything this game publishes about '
                  'laced food was read off MN9 LEFT ALONE and none of it describes a stimulated brain. Turn '
                  'the stimulation off to see it decide.')
    if 'sugar' not in tastes:
        # REACHED ONLY BY `biting`, because the gate above already required sugar in every other case: so she
        # HAS just bitten poison with nothing sweet in reach, and NOT ONE FIGURE IN THE LONG FORM WAS MEASURED
        # THERE. laced.py drove bitter beside sugar and nothing else; laced_loop.py's own taste panel reads
        # 0.0% for salt and brine and 1.3% for yeast beside poison against sugar's 51.7%, so the curve below
        # is not merely unsupported there, it is wrong by an order of magnitude. The long form also tells the
        # player the old filter "never stopped it", which IS TRUE with a second pile in reach and FALSE with
        # poison alone: food_here went EMPTY, `bool(food_here)` was in the eating condition, and that bite was
        # impossible. So this short form quotes no curve and says that instead. A poison bite with no line at
        # all stays the one outcome this item exists to prevent - hence a form, not silence.
        others = ' and '.join(t for t in tastes if t != 'bitter')
        return ('IT IS EATING THE POISON, AND NOTHING THIS GAME MEASURED APPLIES TO THIS ONE. ' + (
            f'There is no sugar in reach of its feet, only {others}, and every figure in the line you would '
            f'otherwise read here - the graded brake, the hunger curve, the unmeasured sign that removes it - '
            f'came from poison beside SUGAR. Beside {others} the measurement that exists says its mouth is '
            f'near silent, poison or not. It bit; that is the whole of what this game can honestly tell you.'
            if others else
            'Its feet are on poison and nothing else, and in THAT state its feeding neuron did not fire once '
            'in 64 seeded runs of this loop - without sugar there is no excitatory drive on it to brake. The '
            'old rule DID stop this bite, and not by choosing a pile: with no other pile in reach the list it '
            'chose from was empty. So this one is the game driving its mouth, not the fly.'))
    curve = ('in this game\'s own loop its mouth clears the bar in about 5% / 15% / 39% of the steps with '
             'poison in reach at hunger 0.70 / 0.85 / 1.00, on one seed block, and 9% / 16% / 48% on another '
             '(experiments/laced_loop.py); held at one drive on the bench it is 9% / 28% / 61% against 99% on '
             'clean sugar, 13 held-out seeds, experiments/laced.py')
    floor = ('IT IS GRADED DOWN TO AT LEAST HUNGER 0.30 AND NEVER GATED OFF ANYWHERE IN THAT RANGE: at '
             'hunger 0.50 it still bit in 7 of 8 bench '
             'runs and 5 of 8 on a second block, and at 0.30 in 1 of 8. At 0.20 and below no run bit at all - '
             'but that is a bound on eight runs, not a refusal, and nothing here tells "never" from "rarer '
             'than eight runs can see".')
    caveat = ('Which pile goes in its mouth is a rule - nothing in this connectome aims a proboscis, and the '
              'game hands it the poison rather than quietly steering it to the safe pile, which is the only '
              'thing the old filter ever decided either - and nothing here makes it ill: a bite of poison '
              'feeds it exactly as a sugar bite does, the same crop, the same hunger. AND THE SIGN OF THOSE '
              '42 BITTER CELLS IS A PREDICTION NO EXPERIMENT HAS MEASURED: not one of them has a known '
              'transmitter, and FlyWire predicts serotonin for 26 at mean confidence 0.50. Make them '
              'inhibitory instead and the brake does not weaken, IT VANISHES - over 90% of steps carry a bite '
              'at every hunger tried, including the ones where it hardly ever bites now.')
    if eat >= FEED_HZ:
        head = ('IT IS EATING THE POISON' if biting else
                'Its mouth is past the bar with poison in reach, and the poison is not what is holding the '
                'bite back')
        return (f'{head}: its feeding neuron cleared the {FEED_HZ:.0f} Hz it takes to bite ({eat:.0f} Hz) with '
                f'bitter in reach of its feet, at {100 * hunger:.0f}% hunger. The game used to aim that bite '
                f'at the safe pile instead - with sugar in reach it never stopped the bite - and now it '
                f'does not, so WHETHER IT EATS follows its own feeding neuron. Which pile it eats is still a '
                f'rule, said again below. The poison BRAKES that mouth GRADEDLY rather than '
                f'closing it: {curve}. Bitter makes no synapse onto MN9 and none onto its go-cell, so the '
                f'brake is at least two hops, and it works by switching MN9\'s excitatory drivers off rather '
                f'than by inhibiting it. {floor} {caveat}')
    # The quiet head deliberately does NOT re-explain the one-spike quantisation: threat_line and gut_line
    # both carry that sentence, and in the shadow-over-laced-food collision the panel was printing the same
    # eighteen words twice in a row. Said once, in a shorter form, and the pair reads as two findings again.
    return (f'Its mouth is quiet for this instant ({eat:.0f} Hz - zero spikes, not a low rate). THAT IS THE '
            f'BRAKE AND NOT A REFUSAL. At {100 * hunger:.0f}% hunger most steps are empty and the next one '
            f'may not be: {curve}. {floor} {caveat}')


def touch_line(touch_hz, mdn, turn):
    """What the screen says when its head bristles are over TOUCH_HZ and the game backs it off. '' = say nothing.

    BOTH NUMBERS THIS LINE LEADS WITH ARE THE RULE, AND THE LINE HAS TO SAY SO. An earlier version called the
    afferent half "real: read off the wiring". IT IS NOT - though it IS a measurement, of the driven cell's
    own spiking; what it contains no trace of is wiring. `touch_hz` is lab.STIM_HZ driven into the bristle
    cells by World.senses() and read straight back out - brain.type_rate, the busiest cell in a CHUNK_MS
    window, which is what lifts a 150 Hz drive to a 260 Hz reading. THE RECIPE, because the ranges below are
    only checkable with it: FastBrain(seed=1, fix_smell=True, wiring='il3LN6'), live_start over SENSOR_TYPES +
    the 15 BM_* + heat + LPLC2 + SAG (groom.py's own live set), all four TOUCH types at STIM_HZ on both sides,
    seeds 300-319, each TOUCH type read with type_rate and the 20 x 4 readings pooled. Against that, with
    EVERY SYNAPSE IN THE CONNECTOME cut to zero: 140-380 Hz normally and 140-380 Hz cut at 50 ms, 160-250 both
    ways at 200 ms, 150-195 both ways at 1 s, MAX |DIFFERENCE| 0.00 Hz AT ALL THREE. That last figure is the
    load-bearing one and it does not move with the recipe; the ranges do (five seeds instead of twenty gave
    200-320 / 165-230 / 158-193). groom.py:30-32 says the rest outright - everything DOWNSTREAM of the
    bristles is wiring, and the bristle rate is the one quantity that is not downstream of them. threat_line's
    docstring records this project making and fixing the same mistake; do not make it a third time.

    SO THE ONLY THING THE CONNECTOME CONTRIBUTES HERE IS THE NEGATIVE, and it is strong. experiments/groom.py
    clause (f), registered with its falsifier before anything was measured, and it passed. Re-measured here on
    seeds 300-319, 400-419 and 500-519, all held out from that file: lab.TOUCH at STIM_HZ on the left, on the
    right and on both leaves MDN at EXACTLY 0 Hz in 180 of 180 readings (189 of 189 with groom's own three
    seeds), and the DNa02 left-right difference has not passed 36 Hz on any of the three blocks (worst per
    block 36, 34, 35) against TURN_HZ. The best case touch can have - all 15 BM_* types at once, which this
    game cannot produce - reads 9-15 Hz on the first block, 8-16 on the second and 10-17 on the third.

    EVERY FIGURE IN THE STRING IS A ONE-SIDED BOUND, AND THAT IS THE WHOLE LESSON OF THIS FUNCTION'S HISTORY.
    The first version shipped three block maxima as absolute bounds: 31 Hz (3 seeds) became 36 on a wider
    block, and the all-15 range has now moved THREE TIMES - 10-16 over groom's 13 draws, 9-15, 8-16, 10-17.
    Pooling blocks into a range does not stabilise a range; only the upper side was ever the claim, and the
    conclusion never moved because the gates are 60 and 30. So both ship as "has not passed N on any block
    tried", with the scope in the PLAYER'S string and not only here, and never as a maximum or a range.

    WHAT ELSE IS IN THERE: the two-hop route the original proposal pointed at is +19 synapse-equivalents over 6
    edges, not the +299 it reported, and holding DNge132 at twice the rate the bristles drive it to still
    leaves MDN at 0. Plenty of descending cells DO answer this touch - 15 types over 75 Hz, topped by DNg15
    171, DNg35 162, DNg84 158, DNge054 119, DNg81 109 Hz (seeds 300-319, busiest-cell read) - so "touch
    reaches no descending neuron" would be false and the line does not say it. None of those cells is given a
    behaviour, here or anywhere in this project, because none of them has a published function: that is a
    statement about what is NOT known and it is the only kind allowed about a DNg*/DNge*.
    THE CENSUS IS ON super_class == 'descending', WHICH IS WHAT THE PLAYER'S WORD "DESCENDING" MEANS: 472
    types, 1,299 cells. Do NOT use `startswith('DN')` on the type labels, which an earlier draft did and got
    473 / 1,312: that set sweeps in four CIRCADIAN CLOCK types - DN1-l, DN1a, DN1pA, DN1pB, 18 cells, and
    DN1a is this game's own wake vote (sim.py COMMANDS, 'clock DN1a') - while EXCLUDING MDN, the very cell the
    sentence is about. (1,301 vs 1,299 is a third reading: two types are mixed, DNge102 4 cells/3 descending
    and DNg36_a 4/3, so counting whole types gives two cells more. The strict count ships.) A CENSUS IS
    STRUCTURAL: it does not depend on seeds or window, so a difference in one is a filter difference and never
    a sampling one - the earlier draft's excuse that "those are the seeds it ran" was not a reason.

    WHAT WOULD CHANGE THE VERDICT: MDN reaching CMD_HZ, or the DNa02 difference reaching TURN_HZ, under the
    game's own touch set in any seed - groom.py's registered falsifier, and then the back-off would be in the
    wiring after all. The bigger one is outside this dataset: v783 HAS NO VENTRAL NERVE CORD, so this is touch
    not reaching MDN or DNa02 INSIDE THE BRAIN and it says nothing about a real fly's legs. The two live rates
    the line prints are means over each type's cells, which is what the chart shows and NOT the busiest-cell
    statistic the 0 Hz above is - the line says which is which, because mixing them silently is how a
    cross-reference starts lying."""
    if touch_hz < TOUCH_HZ:
        return ''
    return (f'Its head bristles read {touch_hz:.0f} Hz, and that number contains no wiring: it is this '
            f'game\'s own {STIM_HZ} Hz drive echoing back out of the {len(TOUCH)} bristle types, and cutting '
            f'every synapse in the connectome leaves it unchanged to 0.00 Hz. THE BACKING OFF IS A RULE TOO - '
            f'one step, bristles at or over {TOUCH_HZ:.0f} Hz -> reverse. Both numbers above are the rule; '
            f'the connectome\'s contribution is the negative. Drive that touch set at '
            f'{STIM_HZ} Hz, left, right or both, and its backward-walking neurons (MDN) sit at EXACTLY 0 Hz in '
            f'189 of 189 readings on four blocks of seeds, while the left-right difference between its '
            f'steering cells (DNa02) has not passed 36 Hz on any block tried, against the {TURN_HZ:.0f} Hz it '
            f'takes to count as a turn; and all 15 head-bristle types at once - more touch than this game can '
            f'make - have not taken MDN past 17 Hz, against the {CMD_HZ:.0f} Hz it needs to walk backward. That '
            f'is touch not reaching those two cells INSIDE THE BRAIN: this connectome stops at the neck and '
            f'says nothing about a real fly\'s legs. Plenty of descending neurons DO answer the touch - 15 '
            f'types over 75 Hz - and not one of them has a published function. Live this instant: MDN '
            f'{mdn:.0f} Hz, DNa02 left-minus-right {turn:+.0f} Hz (cell means, as the chart reads them; the '
            f'0 Hz above is a busiest-cell figure). experiments/groom.py clause (f).')


class LabScreen(Screen):
    BINDINGS = [
        Binding('up', 'move(0,-1)', 'Move fly', priority=True), Binding('down', 'move(0,1)', show=False, priority=True),
        Binding('left', 'move(-1,0)', show=False, priority=True), Binding('right', 'move(1,0)', show=False, priority=True),
        Binding('w', 'walk', 'Walk on/off'), Binding('f', 'speed', 'Speed'), Binding('space', 'pause', 'Pause'), Binding('ctrl+q', 'app.quit', 'Quit'),
    ]
    SENSES = [('sugar', ['LB3c'], AMBER), ('bitter', BITTER, RED), ('salt', ['LB3b'], YELLOW), ('salt alarm', ['LB1e'], '#ff8c1a'),
              ('water', [WATER], BLUE), ('touch', TOUCH, CYAN), ('shadow', ['LPLC2'], VOID),
              ('fruity', FRUITY, GREEN), ('musty', MUSTY, '#c8b84a')]

    def __init__(self, brain, map_xy):
        super().__init__()
        self.brain, self.map_xy = brain, map_xy
        self.world = World()
        self.val = valence.load()
        self.hist = {k: deque([0.0] * HIST, maxlen=HIST) for k in
                     [s[0] for s in self.SENSES] + ['pleasure', 'pain', 'frustration', 'eat', 'run']}
        self.joy = self.hurt = 0.0
        self.values = {}
        self.teach = (0.0, 0.0)
        self.forget_now = False
        self.t = 0.0
        self.slow = 1.0
        self.paused = False
        self.stop = threading.Event()
        self.flash = ''
        self.scene_note = SCENE_NOTE['roam']

    def compose(self) -> ComposeResult:
        with Horizontal(id='top'):
            yield Static(TITLE + f'  [{DIM}]a real fruit fly brain · 138,639 neurons wired as in a real fly[/]', id='brand')
            yield Static('', id='clock')
            yield Button('Pause', id='pause')
        with Horizontal(id='main'):
            with VerticalScroll(id='left'):
                yield Static('DO SOMETHING', classes='eyebrow')
                for key, label, cls in ACTIONS:
                    yield Button(label, id=f'a_{key}', classes=f'act {cls}')
                yield Static('SCENES', classes='eyebrow')
                for key, label in SCENES:
                    yield Button(label, id=f's_{key}', classes='act scene')
                yield Static('DRAW  (pick, then click the floor)', classes='eyebrow')
                with Horizontal(classes='tools'):
                    for key, label in TOOLS[:3]:
                        yield Button(label, id=f't_{key}', classes='tool')
                with Horizontal(classes='tools'):
                    for key, label in TOOLS[3:]:
                        yield Button(label, id=f't_{key}', classes='tool')
                yield Button('Walks on its own: ON  (w)', id='walk', classes='act ctl')
                yield Button('Speed: normal  (f)', id='speed', classes='act ctl')
            with Vertical(id='center'):
                yield Arena(self.world, id='arena')
                with Horizontal(id='decide'):
                    yield Static('', id='eat', classes='box')
                    yield Static('', id='run', classes='box')
                    yield Static('', id='joy', classes='box')
                    yield Static('', id='hurt', classes='box')
                    yield Static('', id='frus', classes='box')
                yield Static('', id='why')
            with Vertical(id='right'):
                yield Static('', id='signals')
                yield Static('', id='memory')
                yield Static(f'[{PINK}]■[/] pleasure  [{RED}]■[/] pain  [{AMBER}]■[/] senses  [{GREEN}]■[/] memory  [{YELLOW}]■[/] decisions\n[#ff3b3b]■[/][#ffd60a]■[/][#2ee86b]■[/][#00e5ff]■[/][#3d8bff]■[/] other neurons, coloured by brain area', id='legend')
                yield BrainMap(id='map')
        yield Footer()

    def on_mount(self):
        b, v = self.brain, self.val
        self.colour = np.full(b.n, 5, np.uint8)
        self.colour[v['pleasure']] = 10
        self.colour[np.concatenate([v['pain_bitter'], v['pain_threat']])] = 11
        self.colour[np.concatenate([b.groups[t] for t in SENSOR_TYPES])] = 6
        self.colour[np.concatenate([ix for t, ix in b.groups.items() if t.startswith(('KC', 'MBON'))])] = 13
        self.colour[np.concatenate([b.groups['MN9'], b.groups['DNp01']])] = 12
        self.query_one(BrainMap).setup(*self.map_xy)
        self.query_one('#eat').border_title = 'EAT?'
        self.query_one('#run').border_title = 'RUN?'
        self.query_one('#joy').border_title = 'PLEASURE'
        self.query_one('#hurt').border_title = 'PAIN'
        self.query_one('#joy').border_subtitle = 'good-only circuits'
        self.query_one('#hurt').border_subtitle = 'bad-only circuits'
        self.query_one('#frus').border_title = 'FRUSTRATION'
        self.query_one('#frus').border_subtitle = 'added layer'
        self.paint_boxes(0, 0)
        self.query_one('#why', Static).update(f'[{DIM}]{self.scene_note}[/]')
        self.speed = 1
        self.walker = self.set_interval(SPEEDS[self.speed][1], self.walk_step)
        self.run_brain()

    def walk_step(self):
        if not self.paused and self.world.step():
            self.query_one(Arena).refresh()

    def action_speed(self):
        self.speed = (self.speed + 1) % len(SPEEDS)
        self.walker.stop()
        self.walker = self.set_interval(SPEEDS[self.speed][1], self.walk_step)
        self.query_one('#speed', Button).label = f'Speed: {SPEEDS[self.speed][0]}  (f)'

    # ---- live loop: what it senses -> 50 ms of brain -> what it does
    @work(thread=True, exclusive=True, group='lab')
    def run_brain(self):
        b = self.brain
        b.live_start(SENSOR_TYPES)
        try:
            while not self.stop.is_set():
                if self.paused:
                    self.stop.wait(0.1)
                    continue
                if self.forget_now:
                    b.forget()
                    self.forget_now = False
                t0 = time.perf_counter()
                teach = self.world.teaching()
                rates, values = b.live_step(self.world.senses(), CHUNK_MS, *teach)
                spent = time.perf_counter() - t0
                self.app.call_from_thread(self.after_chunk, rates, spent, values, teach)
                if spent < CHUNK_MS / 1000:              # faster than real time: wait, so brain time = real time
                    self.stop.wait(CHUNK_MS / 1000 - spent)
        finally:
            b.live_stop()

    def after_chunk(self, rates, spent=CHUNK_MS / 1000, values=None, teach=(0.0, 0.0)):
        b, w, v = self.brain, self.world, self.val
        self.t += CHUNK_MS / 1000
        for name, types, _ in self.SENSES:
            self.hist[name].append(max(b.type_rate(rates, t) for t in types))
        eat, run = b.type_rate(rates, 'MN9'), b.type_rate(rates, 'DNp01')
        level = lambda k: rates[v[k]].mean() / float(v[k + '_ref'])
        self.joy += 0.35 * (min(1.0, level('pleasure')) - self.joy)
        self.hurt += 0.35 * (min(1.0, max(level('pain_bitter'), level('pain_threat'))) - self.hurt)
        for k, x in (('eat', eat), ('run', run), ('pleasure', 100 * self.joy), ('pain', 100 * self.hurt)):
            self.hist[k].append(x)
        self.values, self.teach = values or {}, teach
        events = w.react(eat, run, self.hist['touch'][-1], self.hurt, self.values)
        self.hist['frustration'].append(100 * w.frustration)
        if 'gave_up' in events:
            self.flash = f'[b {YELLOW}]Too frustrated: it gave up on the food and walked away.[/]'
        arena = self.query_one(Arena)
        arena.mood = self.joy - self.hurt
        idx = np.flatnonzero(rates > 0)
        self.query_one(BrainMap).show(idx, np.maximum(rates[idx], 30), self.colour[idx])
        if 'escape' in events:
            self.flash = f'[b {VOID}]It ran! Its escape neuron fired at {run:.0f} Hz and it jumped clear of the shadow.[/]'
        self.paint_boxes(eat, w.run_100)                 # RUN: the 100 ms mean the jump is decided on
        self.query_one('#why', Static).update(self.explain(eat, run, b.type_rate(rates, 'DNp32')))
        self.draw_signals(int((rates > 0).sum()))
        self.draw_memory()
        self.slow += 0.2 * (max(1.0, spent / (CHUNK_MS / 1000)) - self.slow)
        pace = '[#2ee86b]real time[/]' if self.slow < 1.15 else f'[{AMBER}]{self.slow:.1f}x slow motion[/]'
        self.query_one('#clock', Static).update(f'[{DIM}]brain time[/] [b]{self.t:5.2f} s[/]  {pace}')
        arena.refresh()

    def paint_boxes(self, eat, run):
        def box(sel, on, big, frac, colour, sub):
            node = self.query_one(sel, Static)
            node.set_class(on, 'on')
            node.update(f'[b {colour if on else DIM}]{big}[/]  [{DIM}]{sub}[/]\n{gauge(frac, colour)}')
        box('#eat', eat >= FEED_HZ, 'YES' if eat >= FEED_HZ else 'no', eat / 150, AMBER, f'{eat:.0f} Hz')
        box('#run', run >= ESCAPE_HZ, 'YES' if run >= ESCAPE_HZ else 'no', run / 200, BLOOD, f'{run:.0f} Hz')
        box('#joy', self.joy >= 0.2, f'{100 * self.joy:3.0f}%', self.joy, PINK, '')
        box('#hurt', self.hurt >= 0.2, f'{100 * self.hurt:3.0f}%', self.hurt, RED, '')
        f = self.world.frustration
        box('#frus', f >= 0.2, f'{100 * f:3.0f}%', f, YELLOW, '')

    def explain(self, eat, run, dnp32=0.0):
        w = self.world
        tastes = w.contact()
        threat = w.shadow is not None and bool({'sugar', 'salt'} & set(tastes))
        lines = [f'[b]It is {w.doing}.[/]']
        if w.shadow is not None and not threat:          # threat_line says it better when there is food under her
            lines.append('A shadow is coming at it: its looming detectors fire and drive the escape neuron.')
        if tastes:
            lines.append(f'Its feet touch [b]{" and ".join(tastes)}[/].')
        if eat >= FEED_HZ and w.mouth_blocked and not w.gave_up:
            lines.append(f'[{AMBER}]Its brain keeps saying EAT ({eat:.0f} Hz) but its mouth is covered.[/] '
                         f'[{YELLOW}]Frustration is building ({100 * w.frustration:.0f}%).[/]')
        elif w.gave_up:
            lines.append(f'[{YELLOW}]It has given up on food for now and walks away, restless.[/]')
        elif w.frustration >= 0.3:
            lines.append(f'[{YELLOW}]It is frustrated ({100 * w.frustration:.0f}%): restless, and tastes matter less to it.[/]')
        # This was 'The bitter taste cancels the urge to eat.' - unmeasured, and the measurement contradicts
        # the word "cancels" twice: the brake is graded, and it is not gated off down to at least hunger 0.30 -
        # laced_line REPLACES the sentence rather
        # than speaking beside it, because two lines claiming a cause for the same silent mouth is the one
        # collision the ARBITRATION note below says nothing here can resolve - and this pair is not two
        # claims, it is a claim and its own measured correction.
        if lc := laced_line(tastes, w.hunger, eat, w.ate == 'bitter'):
            lines.append(f'[{RED}]{lc}[/]')
        if threat:
            lines.append(threat_line(eat, STIM_HZ * w.loom()))   # the rule's drive, the scale MOUTH_STOPS_HZ is on
        # ARBITRATION (sim.py's explain() carries the same rule; touch_line lives there, not here). A first
        # version made this an elif, so a shadow suppressed the gut. THAT WAS WRONG: in the overlap both lines
        # are in their NEGATIVE branches - threat_line says the mouth is silent but the shadow is not yet why,
        # gut_line under GUT_BRAKE_HZ says the gut is not what shut it - two complementary ELIMINATIONS, neither
        # claiming a cause, and the gut one is the more useful of the two because a full crop is the cause a
        # player assumes. The collision is routine in the 'threat' scene, not a corner case. So: both speak.
        # gut_line also returns '' while the rate it would print rounds to 0 Hz, instead of reporting the tail.
        # LACED_LINE JOINED THIS AND EVERY PAIR IT MAKES WAS TRACED BEFORE IT SHIPPED. Against gut_line the
        # two never speak together, BUT NOT BY THE BITTER PREDICATE ANY MORE and the next gate change will
        # break it silently if you think they do: laced_line's quiet form now needs `'sugar' in tastes` too,
        # so with poison beside salt, brine, yeast or water - or poison alone - NEITHER line speaks, and the
        # deleted-pile case has laced_line LOUD with no bitter in contact() at all. What actually holds them
        # apart is `eat < FEED_HZ` at gut_line's call site against `w.ate` being set only when the mouth was
        # over the bar, plus `'bitter' not in tastes` there for the quiet half. Against threat_line there IS one - a shadow over sugar with
        # poison beside it - and BOTH SPEAK, by the same reasoning as above: in the quiet branch both are
        # ELIMINATIONS about the same silent mouth ("the shadow is not yet why" and "this is the brake, not a
        # refusal"), in the loud branch both report a mouth past the bar and neither contradicts the other.
        # laced_line goes FIRST, where the sentence it replaced stood, because it is the more specific cause -
        # the poison is under her feet where the shadow is only overhead - and the self-check pins that order.
        # innate_line, overshadow_line and the joy/hurt lines can all co-occur and are about smells, memory
        # and valence, not the mouth. The rule's-line-must-not-outrank-the-wiring's principle does not arise
        # here: every line in this collision is carried by wiring.
        if 'bitter' not in tastes and set(tastes) - {'water'} and eat < FEED_HZ and (g := gut_line(w.crop, w.gut_hz(), eat)):
            lines.append(f'[{AMBER}]{g}[/]')
        if self.joy >= 0.2:
            lines.append(f'[{PINK}]Its pleasure circuits are lit ({100 * self.joy:.0f}%).[/]')
        if self.hurt >= 0.2:
            lines.append(f'[{RED}]Its pain circuits are lit ({100 * self.hurt:.0f}%).[/]')
        if tastes == ['water']:
            lines.append(f'[{DIM}]Thirst {100 * w.thirst:.0f}% sets how hard its water cells fire (an added rule); '
                         'whether that reaches the feeding neuron is the wiring.[/]')
        if w.doing.startswith('avoiding the'):
            lines.append(f'[b {GREEN}]It remembers: it learned that smell means pain, so it turns away before touching anything.[/]')
        elif w.doing.startswith('following the'):
            lines.append(f'[b {GREEN}]It remembers: it learned that smell means food, so it heads toward it.[/]')
        musty_hz = SMELL_HZ * max(w.odor_sides().get('musty', (0.0,))) * w.arousal()   # receptor Hz, as senses()
        if musty_hz > 0 and dnp32 >= DNP32_HZ:        # the innate arm, beside the memory: see innate_line
            lines.append(innate_line(dnp32, musty_hz))
        reward, punish = self.teach
        pair = w.smell_pair()
        if pair and (reward or punish):     # two smells, lopsided, and the dopamine is on: see overshadow_line
            lines.append(overshadow_line(*pair))
        if punish:
            lines.append(f'[{RED}]Punishment dopamine fires: it is learning that the smell around it means pain.[/]')
        elif reward and w.odor_levels():
            lines.append(f'[{GREEN}]Reward dopamine fires: it is learning that the smell around it means food.[/]')
        if self.flash:
            lines.append(self.flash)
            if not w.escaped:
                self.flash = ''
        if len(lines) == 1:
            lines.append(f'[{DIM}]{self.scene_note}[/]')
        return '  '.join(lines)

    def draw_memory(self):
        rows = [f'[b {GREEN}]WHAT IT HAS LEARNED[/]  [{DIM}](mushroom body memory)[/]']
        for odor in ('fruity', 'musty'):           # the terminal lab has no vinegar drops or male to learn from
            v = self.values.get(odor, 0.0)
            n = int(round(abs(v) * 10))
            bar = (' ' * (10 - n) + f'[{RED}]' + '█' * n + '[/]' + '│' + ' ' * 10) if v < 0 else \
                  (' ' * 10 + '│' + f'[{GREEN}]' + '█' * n + '[/]' + ' ' * (10 - n))
            word = '= pain' if v <= -LEARNED_TURN else '= food' if v >= LEARNED_TURN else 'unknown'
            rows.append(f'  {odor:7s}{bar} {100 * v:+4.0f}% [{DIM}]{word}[/]')
        reward, punish = self.teach
        rows.append(f'  [{DIM}]teaching now:[/] ' + (f'[b {GREEN}]reward dopamine (PAM)[/]' if reward else
                                                      f'[b {RED}]punishment dopamine (PPL1)[/]' if punish else f'[{DIM}]none[/]'))
        self.query_one('#memory', Static).update('\n'.join(rows))

    def draw_signals(self, firing):
        rows = [f'[b #00e5ff]WHAT IT SENSES[/]']
        for name, _, colour in self.SENSES:
            h = self.hist[name]
            rows.append(f'  {name:9s}[{colour}]{spark(h, 200)}[/] {h[-1]:4.0f} Hz')
        rows.append(f'[b {PINK}]HOW IT FEELS[/]')
        for name, colour in (('pleasure', PINK), ('pain', RED), ('frustration', YELLOW)):
            h = self.hist[name]
            rows.append(f'  {name:9s}[{colour}]{spark(h, 100)}[/] {h[-1]:4.0f} %')
        rows.append(f'[b {YELLOW}]WHAT IT DECIDES[/]')
        for name, label, colour in (('eat', 'EAT', AMBER), ('run', 'RUN', BLOOD)):
            h = self.hist[name]
            rows.append(f'  {label:9s}[{colour}]{spark(h, 200)}[/] {h[-1]:4.0f} Hz')
        rows.append(f'[{DIM}]  {firing:,} of {self.brain.n:,} neurons firing[/]')
        self.query_one('#signals', Static).update('\n'.join(rows))

    # ---- buttons and keys
    @on(Button.Pressed)
    def pressed(self, e: Button.Pressed):
        bid = e.button.id or ''
        w, arena = self.world, self.query_one(Arena)
        kind, _, key = bid.partition('_')
        if bid == 'pause':
            return self.action_pause()
        if bid == 'walk':
            return self.action_walk()
        if bid == 'speed':
            return self.action_speed()
        if kind == 'a':
            if key in FOOD:
                if not w.give(key):
                    self.notify('No room around it. Take the food away first.', severity='warning')
            elif key == 'scare':
                w.scare()
            elif key == 'keep':
                w.keep_scaring = not w.keep_scaring
                w.next_scare = 0
                e.button.label = 'Stop scaring it' if w.keep_scaring else 'Keep scaring it'
            elif key == 'mouth':
                w.mouth_blocked = not w.mouth_blocked
                e.button.label = 'Uncover its mouth' if w.mouth_blocked else 'Cover its mouth'
            elif key == 'glass':
                w.glass_in_front()
                self.sync_walk()
            elif key == 'take':
                w.take_food()
            elif key == 'forget':
                self.forget_now = True
                self.notify('Its mushroom body memories are wiped.', timeout=2)
        elif kind == 's':
            w.scene(key)
            self.scene_note = SCENE_NOTE[key]
            self.query_one('#a_mouth', Button).label = 'Cover its mouth'
            self.query_one('#a_keep', Button).label = 'Stop scaring it' if w.keep_scaring else 'Keep scaring it'
            self.sync_walk()
        elif kind == 't':
            arena.tool = None if arena.tool == key else key
            for b in self.query('.tool'):
                b.set_class(b.id == f't_{arena.tool}', 'picked')
            if arena.tool:
                self.notify(f'Click the floor to place {key}. Click {key} again to stop.', timeout=2)
        self.flash = ''
        arena.refresh()

    def sync_walk(self):
        self.query_one('#walk', Button).label = f'Walks on its own: {"ON" if self.world.walking else "OFF"}  (w)'

    def action_walk(self):
        self.world.walking = not self.world.walking
        self.sync_walk()

    def action_move(self, dx, dy):
        self.world.move(dx, dy)
        self.query_one(Arena).refresh()

    def action_pause(self):
        self.paused = not self.paused
        self.query_one('#pause', Button).label = 'Resume' if self.paused else 'Pause'


def check():
    random.seed(1)
    w = World()
    w.hunger, w.thirst = 1.0, 0.0                                    # starving, not thirsty: full sugar response
    assert w.give('sugar') and w.contact() == ['sugar'] and w.senses()['LB3c'] == STIM_HZ
    w.hunger = 0.0                                                   # full: sugar barely registers
    assert w.senses()['LB3c'] < 0.4 * STIM_HZ
    w.hunger = HUNGER_START
    w.react(eat_hz=80, run_hz=0)
    assert w.eating and w.eaten == 1 and w.doing == 'eating', 'EAT + food touching = a bite, and it stays put'
    w.mouth_blocked = True
    start = w.fly
    w.react(eat_hz=80, run_hz=0)
    assert not w.eating and w.fly == start, 'covered mouth: wants to eat, does not walk off'
    w.reset()
    w.give('water')
    w.thirst = 1.0                                                   # parched: water at 1.7x, sugar dimmed
    assert w.senses()[WATER] == 1.7 * STIM_HZ
    hunger = w.hunger
    w.react(eat_hz=80, run_hz=0)
    assert w.eating and w.thirst < 1.0 and w.hunger > hunger, 'a sip quenches thirst, not hunger'
    w.thirst = THIRST_START
    w.reset()
    for p in w.around():
        w.place(*p, 'rock')
    w.step()
    assert w.doing == 'bumped into something' and 'BM_Ant' in w.senses() and not w.step(), 'a rock stops it, it feels the bump and waits for its brain'
    before = w.heading
    w.react(0, 0, touch_hz=150)
    assert w.doing == 'backing off an obstacle' and w.heading != before, 'touch neurons firing -> back off and turn'
    # ...and the screen has to SAY that BOTH halves are the rule, not just the back-off (touch_line, groom (f)).
    # Every phrase below is pinned in a form that can actually fail: TOUCH_HZ == CMD_HZ == 30 and
    # ESCAPE_HZ == TURN_HZ == 60, so a bare f'{CMD_HZ:.0f} Hz' is already in the string from the rule clause
    # and pins nothing - the gate figures are matched with the words that make them unambiguous.
    bumped = touch_line(STIM_HZ, 0.0, 0.0)
    assert 'contains no wiring' in bumped and 'BACKING OFF IS A RULE TOO' in bumped \
        and 'INSIDE THE BRAIN' in bumped and f'{CMD_HZ:.0f} Hz it needs to walk backward' in bumped \
        and f'{TURN_HZ:.0f} Hz it takes to count as a turn' in bumped \
        and touch_line(TOUCH_HZ - 1, 0.0, 0.0) == '' and touch_line(TOUCH_HZ, 0.0, 0.0), \
        'on a bump touch_line calls BOTH halves the rule and names the gates and the missing cord; under '\
        'TOUCH_HZ it says nothing, and TOUCH_HZ itself speaks'
    w.reset()
    fx, fy = w.fly
    w.place(fx + 1, fy, 'bitter')
    assert set(BITTER) <= set(w.senses())
    w.react(0, 0, pain=0.8)
    assert w.doing == 'turning away from pain' and abs(w.fly[0] + 1 - (fx + 1)) + abs(w.fly[1] - fy) > 1, 'pain -> moves away from the bitter'
    w.reset()
    assert 'escape' not in w.react(0, run_hz=100) and 'escape' not in w.react(0, run_hz=0), 'one chunk of 5 spikes: no jump (ESCAPE_MS)'
    w.reset()
    w.scare()
    start = w.fly
    assert 'escape' in w.react(0, run_hz=150) and w.fly != start and w.shadow is None, 'RUN = jump'
    w.reset()
    w.keep_scaring = True
    scares = 0
    for _ in range(200):
        had = w.shadow is not None
        w.react(0, 0)
        scares += (w.shadow == 0)
    assert scares >= 3, 'keep scaring: the shadow keeps coming back'
    # what the screen says about a shadow over food - the whole of the 'threat' scene, so it is pinned here. Both
    # branches, through explain() itself (a LabScreen needs no terminal for this: it reads the world and the hist).
    w.scene('threat')
    scr = LabScreen.__new__(LabScreen)
    scr.world, scr.joy, scr.hurt, scr.flash, scr.teach = w, 0.0, 0.0, '', (0.0, 0.0)
    scr.hist, scr.scene_note = {'shadow': deque([0.0, 19.0])}, SCENE_NOTE['threat']
    w.scare()
    # the 19 Hz below is not a fixture: scare() puts the shadow at level 0, so the rule's own drive is
    # STIM_HZ x 1/8 = 18.8 Hz, the ramp's first rung and the same scale as MOUTH_STOPS_HZ.
    eating, quiet = scr.explain(100.0, 0.0), scr.explain(0.0, 0.0)
    assert STIM_HZ * w.loom() == 18.75 and 'Food is winning' in eating and 'still going (100 Hz)' in eating, eating
    assert 'driving its looming cells at 19 Hz' in eating, eating
    assert 'silent for this instant (0 Hz)' in quiet and 'not one spike' in quiet, quiet
    assert f'past about {MOUTH_STOPS_HZ} Hz' in eating and 'A shadow is coming at it' not in eating, eating
    w.reset()
    moved = sum(w.step() and w.doing == 'walking' for _ in range(5))
    assert moved >= 3 and len(w.trail) >= 3, 'it walks on its own and leaves a trail'
    w.reset()
    w.fly, w.heading = (5, 5), 0
    w.items[(7, 5)] = ['sugar', FOOD_UNITS]
    w.step()
    assert not w.free_to_walk and 'sugar' in w.contact(), 'it stops when its feet reach food'
    w.react(eat_hz=80, run_hz=0)
    assert w.eating, 'then its brain decides to eat'
    for name in SCENE_NOTE:
        w.scene(name)
        assert not w.blocked(*w.fly), f'scene {name}: fly starts on open floor'
    w.reset()
    w.scene('frustrate')
    taste_before = w.senses()['LB3c']
    for _ in range(200):
        ev = w.react(eat_hz=80, run_hz=0)
        if 'gave_up' in ev:
            break
    assert 'gave_up' in ev and w.frustration >= GIVE_UP_AT, 'blocked from eating -> frustration builds until it gives up'
    w.gave_up = 0
    assert w.senses().get('LB3c', 0) < taste_before, 'a frustrated fly pays less attention to the taste'
    w.give_up()
    assert w.step() and w.gave_up, 'after giving up it walks away'
    peak = w.frustration
    for _ in range(300):
        w.react(eat_hz=0, run_hz=0)
    assert w.frustration < peak / 3, 'frustration cools down when nothing frustrates it'
    w.reset()
    fx, fy = w.fly
    w.place(fx + 4, fy, 'bitter')
    assert 'musty' in w.odor_levels() and w.senses().get('ORN_DL5@left', 0) > 0, 'poison gives off the musty smell'
    w.heading = 0
    ev = w.react(0, 0, values={'musty': -0.5})
    assert 'avoid_smell' in ev and DIRS[w.heading][0] < 0, 'a smell learned as bad: it turns away'
    w.reset()
    w.place(fx + 4, fy, 'sugar')
    w.heading = 4
    ev = w.react(0, 0, values={'fruity': 0.6})
    assert 'seek_smell' in ev and DIRS[w.heading][0] > 0, 'a smell learned as good: it heads toward it'
    w.reset()
    ev = w.react(0, 0, values={'fruity': 0.0})
    assert 'seek_smell' not in ev, 'no memory: no steering'
    w.place(fx + 3, fy, 'vinegar')
    assert 'vinegar' in w.odor_levels() and w.senses().get('ORN_DC4@left', 0) > 0, 'a vinegar drop smells of vinegar'
    w.heading = 6                                                    # facing north (y - 1): the drop is on its right
    sn = w.senses()
    assert 1.03 < sn['ORN_DC4@right'] / sn['ORN_DC4@left'] < 1.08, ('the near antenna smells it ~5% stronger', sn)
    w.heading = 0                                                    # facing it: both antennae alike
    sn = w.senses()
    assert abs(sn['ORN_DC4@right'] - sn['ORN_DC4@left']) < 1e-9, sn
    w.heading = 4
    ev = w.react(0, 0, values={'vinegar': 0.6})
    assert 'seek_smell' in ev and DIRS[w.heading][0] > 0, 'vinegar learned as good: it heads toward the drop'
    w.reset()
    w.male = {'pos': (fx - 3, fy), 'heading': 0}
    w.heading = 4
    ev = w.react(0, 0, values={'cva': -0.5})
    assert 'avoid_smell' in ev and DIRS[w.heading][0] > 0 and 'cVA' in w.doing, 'cVA learned as bad: it steers off the male'
    w.reset()
    w.give('bitter')
    assert w.teaching() == (0.0, 1.0), 'tasting bitter = punishment signal'
    w.reset()
    w.give('sugar')
    assert w.teaching() == (1.0, 0.0), 'tasting sugar = reward signal'
    w.scene('learn')
    assert not w.blocked(*w.fly)
    w.reset()
    assert w.wind_levels() == {} and not any(t.startswith('JO-') for t in w.senses()), 'no wind by default'
    w.heading = 0                                                    # facing +x; its left is -y
    w.wind = (-math.pi / 2, 1.0)                                     # blowing from -y: from its left
    wl, sn = w.wind_levels(), w.senses()
    assert wl['E'][0] > 0.7 and wl['E'][1] == 0 and wl['C'][1] > 0.7 and wl['C'][0] == 0, wl
    assert sn['JO-EV1@left'] > 100 and sn['JO-CL@right'] > 100 and sn['JO-EV1@right'] == 0, sn
    w.wind = (0.0, 1.0)                                              # from the front: both pushed back alike
    wl = w.wind_levels()
    assert abs(wl['E'][0] - wl['E'][1]) < 1e-9 and wl['E'][0] > 0.7 and max(wl['C']) == 0, wl
    w.reset()
    assert w.temp_levels() == {} and not any(t.startswith('TRN_') for t in w.senses()), 'a 25 C room drives nothing'
    w.room_c = 15.0
    assert w.temp_levels() == {'cold': (1.0, 1.0)} and w.senses()['TRN_VP3a@left'] == STIM_HZ, w.temp_levels()
    w.room_c = 30.0
    assert w.temp_levels() == {'heat': (0.5, 0.5)}, w.temp_levels()
    w.room_c = ROOM_C
    w.walking, w.keep_awake, w.clock, w.pressure, w.dn1a = False, False, 8.0, 1.0, 40.0   # a calm, sleepy morning
    w.react(0, 0, cmd={'dn1a': 40.0})
    assert not w.asleep and w.dn1a_vote() > 0, 'warm DN1a firing in the morning keeps it up'
    w.dn1a = DN1A_MORNING_HZ
    w.react(0, 0)
    assert w.asleep and w.dn1a_vote() == 0, 'tonic DN1a (25 C): the same need puts it to sleep, as without the link'
    w.asleep, w.pressure, w.dn1a = False, 0.75, 0.0
    w.react(0, 0, cmd={'dn1a': 0.0})
    assert w.asleep, 'silent DN1a (cold): it falls asleep at a lower need'
    w.clock, w.dn1a = 14.0, 40.0
    assert w.dn1a_vote() == 0.0, 'only in the morning'
    w.reset()                                                        # the mote's bearing rule (see MOTE_TYPE)
    w.asleep, w.pressure = False, 0.2                                # awake: senses reach the brain at full strength
    assert not any(t.startswith('LC10') for t in w.senses()), 'no mote by default'
    w.heading, w.mote = 0, -math.pi / 2                              # facing +x, mote at -y: straight out to its left
    sn = w.senses()
    assert sn['LC10d@left'] == STIM_HZ * MOTE_NEAR and sn['LC10d@right'] == STIM_HZ * MOTE_FAR, sn
    w.mote = math.pi / 2                                             # the other side, mirrored
    sn = w.senses()
    assert sn['LC10d@right'] == STIM_HZ * MOTE_NEAR and sn['LC10d@left'] == STIM_HZ * MOTE_FAR, sn
    w.mote = 0.0                                                     # dead ahead: both eyes alike
    assert abs(w.mote_sides()[0] - w.mote_sides()[1]) < 1e-9, w.mote_sides()
    w.react(0, 0)
    assert w.mote == MOTE_SPIN * CHUNK_MS / 1000, 'the mote moves (it circles her)'
    w.reset()                                                        # the goal heading rule (see GOAL_TYPE)
    w.asleep, w.pressure = False, 0.2
    assert GOAL_TYPE + '@left' not in w.senses(), 'no goal by default'
    w.heading, w.goal = 0, -math.pi / 2                              # facing +x, goal at -y: straight out to its left
    sn = w.senses()
    assert sn[GOAL_TYPE + '@right'] == GOAL_MAX and sn[GOAL_TYPE + '@left'] == 0, ('a goal out to her left drives '
                                                                                   'the RIGHT PFL3: it is crossed', sn)
    w.goal = math.pi / 2                                             # the other side, mirrored exactly
    sn = w.senses()
    assert sn[GOAL_TYPE + '@left'] == GOAL_MAX and sn[GOAL_TYPE + '@right'] == 0, sn
    # on course, inside GOAL_DEAD either way, and EXACTLY on it: a goal at 22.5 or 112.5 deg sits half a heading
    # step from two of her eight headings at once, so the boundary has to be silent or she oscillates between them
    for deg in (0.0, -20.0, 20.0, 22.5, -22.5):
        w.goal = math.radians(deg)
        assert w.goal_hz() == (0.0, 0.0), (deg, w.goal_hz())
    w.heading, w.goal = 2, math.radians(112.5)                       # the knife edge, from both adjacent headings
    assert w.goal_hz() == (0.0, 0.0), w.goal_hz()
    w.heading = 3
    assert w.goal_hz() == (0.0, 0.0), w.goal_hz()
    w.heading = 0
    for deg in (45, 90, 135):                                        # the rule itself is symmetric; the brain is not
        w.goal = math.radians(deg)
        l = w.goal_hz()
        w.goal = math.radians(-deg)
        assert l == w.goal_hz()[::-1] and GOAL_MIN <= max(l) <= GOAL_MAX, (deg, l, w.goal_hz())
    w.goal = math.pi                                                 # facing exactly away: the floor, one side only
    assert abs(max(w.goal_hz()) - GOAL_MIN) < 1e-9 and min(w.goal_hz()) == 0, w.goal_hz()
    # PFL2, the turning GAIN (see GAIN_TYPE): the mirror shape, and the same on both sides at every error.
    # The rule's OUTPUT at the four headings off course the game's 8-way grid can hold, both signs - symmetry,
    # monotonicity and the ceiling in one line. (Asserting symmetry on its own would be a tautology on cos.)
    assert gain_hz(0) == (0.0, 0.0) and gain_hz(GOAL_DEAD) == (0.0, 0.0), 'on course: PFL2 silent, like PFL3'
    for deg, hz in ((45, 22.0), (90, 75.0), (135, 128.0), (180, 150.0)):
        assert all(abs(x - hz) < 0.5 for sg in (1, -1) for x in gain_hz(math.radians(sg * deg))), (deg, hz)
    # the hand-off: where PFL3 is weakest (its floor, facing away) PFL2 is strongest. That is the whole item.
    assert abs(max(goal_sides(math.pi)) - GOAL_MIN) < 1e-9 and gain_hz(math.pi)[0] == GAIN_HZ
    sn = w.senses()                                                  # and it reaches senses() off the same error
    assert sn[GAIN_TYPE + '@left'] == sn[GAIN_TYPE + '@right'] == GAIN_HZ, sn
    w.goal = None
    assert GAIN_TYPE + '@left' not in w.senses(), 'no goal: no PFL2 either'
    # overshadowing: both branches of overshadow_line, through explain() itself, and the cases it must NOT fire in.
    # New blocks go at the END of check() so nothing above moves (its figures are quoted in the README).
    w.reset()
    w.hunger, w.thirst, w.asleep, w.pressure = HUNGER_START, THIRST_START, False, 0.2
    fx, fy = w.fly
    w.place(fx, fy, 'sugar')                                     # under her feet: fruity at the full SMELL_HZ
    assert w.smell_pair() is None, 'one smell is not a pair'
    scr = LabScreen.__new__(LabScreen)
    scr.world, scr.joy, scr.hurt, scr.flash, scr.teach = w, 0.0, 0.0, '', w.teaching()
    scr.hist, scr.scene_note = {}, SCENE_NOTE['feast']
    assert scr.teach == (1.0, 0.0), 'her feet are on sugar, so the reward teaching signal is on'
    w.place(fx + 1, fy, 'bitter')                                # 1 cell off: musty 64.4 Hz, ratio 0.73 - no line
    assert w.smell_pair() is None, 'two smells, but not lopsided: the gate is a gate'
    assert 'louder of them' not in scr.explain(100.0, 0.0), 'and no line without the gate'
    w.place(fx + 1, fy, 'erase')
    w.place(fx + 3, fy, 'bitter')                                # 3 cells off: musty at 87.8 x exp(-3/3) = 33.1 Hz,
    loud, loud_hz, quiet, quiet_hz = w.smell_pair()              # the CLOSEST placement over OVERSHADOW_MIN_HZ
    assert (loud, quiet) == ('fruity', 'musty') and quiet_hz / loud_hz <= OVERSHADOW_RATIO, w.smell_pair()
    assert quiet_hz >= OVERSHADOW_MIN_HZ, (quiet_hz, 'the masking branch needs a memory to take')
    masked = scr.explain(100.0, 0.0)
    assert 'only the louder of them is being learned' in masked and 'PREDICTION of this model' in masked, masked
    assert 'musty keeps 1 of its own 23' in masked and 'fruity 10 of its own 82' in masked, masked
    assert 'Kenyon-cell threshold' not in masked, masked
    scr.teach = (0.0, 0.0)                                       # no dopamine: nothing is being learned, so no line
    assert 'only the louder' not in scr.explain(100.0, 0.0), 'the line needs a teaching signal'
    scr.teach = w.teaching()
    w.place(fx + 3, fy, 'erase')
    w.place(fx + 8, fy, 'bitter')                                # 8 cells off: musty 6.3 Hz, no Kenyon cells at all
    assert w.smell_pair()[3] < OVERSHADOW_MIN_HZ, w.smell_pair()
    thin = scr.explain(100.0, 0.0)
    assert 'NOT the overshadowing prediction doing it' in thin and 'Kenyon-cell threshold' in thin, thin
    assert f'0 of her {KC_CELLS:,} Kenyon cells at 10 Hz, 8 at 20, 17 at 25' in thin, thin
    assert 'fruity 2, 25, 59' in thin and 'PREDICTION of this model' not in thin, thin
    # the 20-30 Hz band is reachable (nine placements) and the trained-alone value in it was never measured,
    # so the branch must say so rather than claim there is nothing there to teach.
    assert 'between 20 and 30 Hz the memory it would take is not measured' in thin, thin
    assert 'of its own 23' not in thin, 'the masking branch must not claim cells that are not there'
    # THE OTHER DIRECTION, musty loud and fruity quiet: the masking branch fires for either odour, so pin both.
    w.place(fx + 8, fy, 'erase')
    w.place(fx, fy, 'bitter')                                    # poison under her feet now, sugar 3 cells off
    w.place(fx + 3, fy, 'sugar')
    scr.teach = w.teaching()
    assert scr.teach == (0.0, 1.0), 'her feet are on poison, so the punishment teaching signal is on'
    rev = w.smell_pair()
    assert (rev[0], rev[2]) == ('musty', 'fruity') and rev[3] >= OVERSHADOW_MIN_HZ, rev
    both = scr.explain(0.0, 0.0)
    assert 'fruity smell does have Kenyon cells of its own' in both and 'musty keeps 1' in both, both
    # arousal: senses() scales every rate, so smell_pair has to as well or the floor is read on the wrong scale
    w.asleep = True
    assert w.teaching() == (0.0, 1.0) and w.smell_pair() is not None, 'asleep on poison still teaches'
    assert abs(w.smell_pair()[3] - rev[3] * AROUSAL_ASLEEP) < 1e-9, (w.smell_pair(), 'asleep drives at 30%')
    assert w.smell_pair()[3] < OVERSHADOW_MIN_HZ, 'so asleep it takes the threshold branch, not the masking one'
    assert 'Kenyon-cell threshold' in scr.explain(0.0, 0.0), scr.explain(0.0, 0.0)
    # DNp32, the innate line: it shows only with musty on her AND the cell over DNP32_HZ, and says neither
    # a behaviour nor a side. Measured reachable (148 of 1,573 musty chunks, 0 of 9,227 without) in dnp32.py.
    w.asleep = False
    innate = scr.explain(0.0, 0.0, DNP32_HZ)
    assert 'a line its memory cannot touch' in innate and 'stops at the neck' in innate, innate
    # the caveats have to be in the STRING a player reads, not only in innate_line's docstring
    assert 'busier cell under everything reaching it this instant, not musty alone' in innate, innate
    assert 'leans the same way' in innate and 'cannot say which side' in innate, innate
    assert 'spikes in this 50 ms step' in innate, 'the shipped Hz is quantised to 20: say so, it is 2 spikes'
    # the one property this whole readout hangs on: v783 stops at the neck, so no behaviour may be implied.
    # ON innate_line's OWN STRING, not on explain()'s whole output: explain() legitimately says "turns away"
    # for the LEARNED-memory line above, so the ban only passed here by luck of which branches were live.
    _innate = innate_line(DNP32_HZ, SMELL_HZ)
    assert not any(x in _innate.lower() for x in ('avoid', 'escape', 'flee', 'turn', 'reject')), _innate
    assert 'DNp32' not in scr.explain(0.0, 0.0, DNP32_HZ - 1), 'under the floor it must not show'
    w.place(fx, fy, 'erase')
    w.place(fx + 3, fy, 'erase')
    assert not w.odor_levels() and 'DNp32' not in scr.explain(0.0, 0.0, 150.0), 'no musty, no line, at any rate'
    # the gut. The crop fills a bite at a time and decays a chunk at a time, gut_hz is GUT_HZ x crop squared, and
    # gut_line is allowed to claim a cause ONLY over GUT_BRAKE_HZ. Under it the line still reports the gut and
    # says plainly that the gut is not what stopped her - which is the only form the shipped game can reach.
    w.reset()
    fx, fy = w.fly
    w.place(fx, fy, 'sugar')
    w.react(eat_hz=80, run_hz=0)
    assert w.crop == 1 / CROP_BITES, (w.crop, 'a bite fills the crop')
    w.react(eat_hz=0, run_hz=0)
    assert abs(w.crop - (1 / CROP_BITES - CROP_EMPTY)) < 1e-12, (w.crop, 'and it empties a chunk at a time')
    w.crop = 0.5                                          # biting from a crop that is NOT empty: at 0 the decay
    w.react(eat_hz=80, run_hz=0)                          # is clamped away and this rule cannot be seen at all
    assert abs(w.crop - (0.5 + 1 / CROP_BITES - CROP_EMPTY)) < 1e-12, \
        (w.crop, 'the decay runs on eating chunks too, so a bite NETS 1/200 - which is what "about 127 '
                 'continuous bites" and the in-play 24.0 Hz for one pile both rest on')
    w.crop = FOOD_UNITS / CROP_BITES                       # one whole pile eaten straight through: the game's most
    assert w.gut_hz() == GUT_HZ / 4 < GUT_BRAKE_HZ, (w.gut_hz(), 'half a crop is a QUARTER of GUT_HZ (squared), '
                                                                 'and a whole pile cannot reach the braking dose')
    weak = scr.explain(FEED_HZ - 1, 0.0)
    assert 'THAT IS NOT WHAT STOPPED IT' in weak and '79 enteric sensory cells' in weak, weak
    assert 'because the wiring says stop' not in weak, 'under the braking dose it may not claim a cause'
    w.crop = 1.0
    strong = scr.explain(FEED_HZ - 1, 0.0)
    assert 'because the wiring says stop' in strong and 'NOT WHAT STOPPED IT' not in strong, strong
    for s in (weak, strong):                               # the caveats ship in the string, not in the docstring
        assert 'rule this game invents' in s and 'inhibitory instead and the brake disappears' in s, s
    assert 'enteric' not in scr.explain(FEED_HZ, 0.0), 'her mouth is open: no gut line at all'
    w.crop = 4 * CROP_EMPTY                                # the decay tail: it used to read "0% full, 0 Hz"
    assert gut_line(w.crop, w.gut_hz(), 0.0) == '' and 'enteric' not in scr.explain(FEED_HZ - 1, 0.0), w.crop
    # THE POISON. food_here used to carry `and self.items[p][0] != 'bitter'`, which aimed her bite at the
    # SAFE pile rather than stopping it - laced_loop.py measured her eating at the same rate either way, and
    # MN9 doing the same thing. experiments/laced.py measured the arbitration that was always there and
    # laced_loop.py counted this loop acting on it; what is pinned here is the LOGIC, with
    # every rate injected as everywhere else in check(), so it fails the moment the filter or the gate comes
    # back. The rates below are not a brain reading: FEED_HZ is one MN9 spike in a chunk, by construction.
    w.reset()
    w.hunger, w.asleep, w.pressure = 1.0, False, 0.2
    fx, fy = w.fly
    w.place(fx, fy, 'bitter')
    w.place(fx + 1, fy, 'sugar')
    assert w.contact() == ['bitter', 'sugar'], w.contact()
    w.react(eat_hz=FEED_HZ - 1, run_hz=0)
    assert not w.eating and w.items[(fx, fy)][1] == FOOD_UNITS, 'under the bar she bites nothing, poison or not'
    w.react(eat_hz=FEED_HZ, run_hz=0)
    assert w.eating and w.items[(fx, fy)][1] == FOOD_UNITS - 1, \
        'ONE MN9 SPIKE AND SHE TAKES THE POISON: the comprehension no longer re-aims the bite at the sugar'
    w.reset()                                      # and the pile rule is POISON FIRST, not her own cell first
    w.hunger = 1.0
    w.place(fx, fy, 'sugar')
    w.place(fx + 1, fy, 'bitter')
    w.react(eat_hz=FEED_HZ, run_hz=0)
    assert w.eating and w.items[(fx + 1, fy)][1] == FOOD_UNITS - 1 and w.items[(fx, fy)][1] == FOOD_UNITS, \
        'poison first among what is in reach: the old rule picked the safe pile and neither is the brain\'s'
    # THE LINE. Its gate, both forms, and everything it has to carry - in the PLAYER'S string, not the
    # docstring. The quiet form may not call the brake a refusal and the loud form may not call it a rule.
    w.reset()
    w.hunger, w.eating = 0.85, False
    w.place(fx, fy, 'bitter')
    assert w.contact() == ['bitter'] and laced_line(w.contact(), w.hunger, 0.0, False) == '', \
        'POISON ALONE SAYS NOTHING: 0 bites in 64 seeded runs of the loop with MN9 over the bar in 0.00% of '\
        'chunks, so there is no brake there to report and a line would invite the wrong reading (laced_loop.py)'
    for other in ('water', 'salt', 'brine', 'yeast'):
        w.place(fx + 1, fy, other)
        assert laced_line(w.contact(), w.hunger, 0.0, False) == '', \
            (other, 'the gate is `sugar in tastes` because sugar is the only thing any of these numbers was '
                    'measured in: beside poison, salt bites 0.0% of steps and brine 0.0% where this string '
                    'would have claimed 9-61%, and brine is 0.0% WITHOUT the poison too (LB1e holds MN9 down '
                    'on its own), so there is nothing there for the poison to brake')
    w.place(fx + 1, fy, 'water')                  # BUT SHE CAN STILL TAKE THE POISON THERE, and then it speaks
    w.react(eat_hz=FEED_HZ, run_hz=0)
    assert w.eating and w.ate == 'bitter' and w.items[(fx + 1, fy)][1] == FOOD_UNITS, \
        'poison beside water: the bite lands on the poison, not the water - she does not even get a sip'
    assert 'IT IS EATING THE POISON' in laced_line(w.contact(), w.hunger, FEED_HZ, w.ate == 'bitter'), \
        '`biting` opens the gate on its own: a poison bite with no line is the one outcome this item exists '\
        'to prevent'
    # THE GATE, EXHAUSTIVELY, because two checkers found the same hole from two directions: `biting` opened
    # the LONG form on its own and nothing narrowed it afterwards, so the sugar curve was quoted at a bite
    # beside salt, brine, yeast or water, at a bite on poison ALONE - where the old filter did stop it, by
    # emptying food_here - and at a bite driven straight out of the Brain panel. Two rules, pinned over every
    # combination rather than the three states that were noticed: every poison bite still gets a LINE, and
    # only sugar in reach with the feeding switches off gets the long form that quotes figures.
    CURVE = '9% / 28% / 61%'                    # the long form's fingerprint: laced.py's bench bite fractions
    for others in ([], ['water'], ['salt'], ['brine'], ['yeast'], ['sugar'], ['sugar', 'water']):
        ts = sorted(['bitter'] + others)
        for bit in (False, True):
            for forced in (False, True):
                ln = laced_line(ts, 1.0, FEED_HZ if bit else 0.0, bit, forced)
                assert bool(ln) == (bit or 'sugar' in ts), (ts, bit, forced, 'a poison bite always says so')
                assert (CURVE in ln) == (bool(ln) and 'sugar' in ts and not forced), \
                    (ts, bit, forced, 'the figures need sugar in reach and MN9 left alone - beside poison, '
                                      'salt bites 0.0% of steps and brine 0.0% where this curve claims 9-61%')
                if ln and forced:
                    assert 'the switch and not the arbitration' in ln, (ts, bit, 'a driven bite is the switch')
                if ln and not forced and 'sugar' not in ts:
                    assert 'NOTHING THIS GAME MEASURED APPLIES' in ln and 'IT IS EATING' in ln, \
                        (ts, 'the short form: it bit, and that is all this game can honestly say')
    # AND THE CASE THAT CANNOT BE INFERRED FROM contact() AT ALL: the LAST bite of a pile DELETES the pile, so
    # the poison is gone from under her before any screen reads her tastes. This is why the gate takes
    # `w.ate` and not `w.eating`, and it shipped broken once - line '' on the chunk it most needs to speak.
    w.reset()
    w.hunger = 1.0
    w.items[(fx, fy)] = ['bitter', 1, 0]          # one unit left: this bite finishes it
    w.place(fx + 1, fy, 'sugar')
    ev = w.react(eat_hz=FEED_HZ, run_hz=0)
    assert 'finished' in ev and w.eating and w.ate == 'bitter' and 'bitter' not in w.contact(), \
        ('the pile is gone and so is the taste', ev, w.contact())
    assert 'IT IS EATING THE POISON' in laced_line(w.contact(), w.hunger, FEED_HZ, w.ate == 'bitter'), \
        'the last bite of a poison pile must still say so: contact() can no longer tell anyone it happened'
    # and `ate` is per-chunk, so the line does not keep claiming it on the chunks after
    w.react(eat_hz=0, run_hz=0)
    assert w.ate == '' and not w.eating, 'ate is cleared every chunk'
    # THE JUMP USED TO LEAVE `eating` STANDING, and the panel read "IT IS EATING THE POISON" mid-flight.
    w.reset()
    w.hunger = 1.0
    w.place(fx, fy, 'bitter')
    w.place(fx + 1, fy, 'sugar')
    w.react(eat_hz=FEED_HZ, run_hz=0)
    assert w.eating and w.ate == 'bitter'
    w.react(eat_hz=FEED_HZ, run_hz=2 * ESCAPE_HZ)
    assert w.doing == 'jumping away (escape)' and not w.eating and w.ate == '', \
        'the escape branch clears eating: she is not biting the poison while she jumps off it'
    assert 'IT IS EATING THE POISON' not in \
        laced_line(['bitter', 'sugar'], w.hunger, FEED_HZ, w.ate == 'bitter'), \
        'so even with both tastes still named the line cannot announce a bite on a jump chunk'
    w.reset()
    w.hunger = 0.85
    w.place(fx, fy, 'bitter')
    w.place(fx + 1, fy, 'sugar')
    quiet = laced_line(w.contact(), w.hunger, 0.0, False)
    loud = laced_line(w.contact(), w.hunger, 3 * FEED_HZ, True)
    held = laced_line(w.contact(), w.hunger, 3 * FEED_HZ, False)        # mouth past the bar, something else stops it
    assert 'THAT IS THE BRAKE AND NOT A REFUSAL' in quiet and 'IT IS EATING THE POISON' not in quiet, quiet
    assert 'IT IS EATING THE POISON' in loud and 'BRAKES that mouth GRADEDLY' in loud, loud
    assert 'IT IS EATING THE POISON' not in held and 'not what is holding the bite back' in held, held
    for s in (quiet, loud, held):         # the sign is half the result, so it ships at the headline's size
        assert 'A PREDICTION NO EXPERIMENT HAS MEASURED' in s and 'IT VANISHES' in s, s
        assert 'nothing in this connectome aims a proboscis' in s, s
        assert 'feeds it exactly as a sugar bite does' in s, \
            'a poison bite runs through the same branch as sugar: same crop, same HUNGER_PER_BITE. The line '\
            'used to say it made her "no less hungry", which is measurably false'
        # the floor claim is SCOPED. A universal here would be contradicted by laced.py's own sweep one
        # sentence later, and sim.py's self-check renders this string at hunger 4%.
        assert 'GRADED DOWN TO AT LEAST HUNGER 0.30 AND NEVER GATED OFF' in s and 'at 0.30 in 1 of 8' in s, s
        assert 'a bound on eight runs, not a refusal' in s and 'TURNS LACED FOOD DOWN OUTRIGHT' not in s, s
        # and it quotes the LOOP, because the loop is the only place this line is ever shown
        assert "in this game's own loop" in s and 'held at one drive on the bench' in s, s
        assert 'aim that bite at the safe pile instead - with sugar in reach it never stopped the bite' in loud, \
            'the filter re-aimed her bite, it did not hold her mouth shut: she ate at the same rate with it in'
        assert 'cancels the urge to eat' not in s, 'the unmeasured sentence it replaced may not come back'
        assert 'under its feet' not in s, \
            'contact() reaches the eight cells around her, so the poison can be a cell away: "in reach of"'
    # ORDER, and it is relied on: a shadow over laced food puts threat_line and laced_line in the same
    # reading. BOTH speak - both are eliminations in their quiet branch - and the poison comes FIRST, because
    # it is under her feet where the shadow is only overhead. gut_line cannot join them: its gate is the
    # complement of this one, which is pinned here rather than left to be read off two comprehensions.
    w.crop = 1.0
    w.scare()
    shade = scr.explain(0.0, 0.0)
    assert 'THAT IS THE BRAKE AND NOT A REFUSAL' in shade and 'What ends this meal is the jump' in shade, shade
    assert shade.index('THAT IS THE BRAKE') < shade.index('What ends this meal'), \
        'a shadow over laced food: both lines speak, and the poison line comes first'
    assert shade.count('not one spike') == 1, \
        'and they do not print the same eighteen words twice: threat_line keeps the quantisation sentence, '\
        'laced_line says "zero spikes, not a low rate" instead'
    assert 'enteric' not in shade and gut_line(w.crop, w.gut_hz(), 0.0), \
        'gut_line has plenty to say about a full crop and is silent here: the two gates are disjoint'
    print('lab world OK')


if __name__ == '__main__':
    check()
