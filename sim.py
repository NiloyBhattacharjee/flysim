"""Headless Fly Lab for the Godot game: world + live brain + feelings + learning + missions.

One call to step() = 50 ms of brain time: the fly senses its world, the brain runs, the fly reacts and
walks. Uses the same world rules as the terminal Lab (lab.World) and the same brain (fastbrain).
"""
import csv
import os
import random
import base64
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import room
import valence
from mind import Mind
from brain import super_classes, annotation, WATER, OCELLI
from lab import (World, SENSOR_TYPES, BITTER, TOUCH, FRUITY, MUSTY, VINEGAR, CVA, ODOR_ORNS, CHUNK_MS, FEED_HZ, ESCAPE_HZ,
                 SPEEDS, LEARNED_TURN, SCENE_NOTE, CMD_HZ, MALE_SMELLS, TEMP_TYPES, WIND_TYPES, ROOM_MIN, ROOM_MAX,
                 DN1A_TONIC_HZ, STIM_HZ, PEGS, SAG, PC1D, GOAL_TYPE, GOAL_DEAD, TURN_HZ, DIRS, GAIN_TYPE,
                 GAIN_HZ, OVERSHADOW_MIN_HZ, ODOR_NAME, gut_line, laced_line, touch_line)
import math
from fastbrain import W_SYN, tonic_mv

BAD = object()                 # a command value that is not usable: the caller says so instead of dropping it


def bearing(d):
    """A JSON bearing in degrees -> map radians, None to clear/toggle, BAD for anything else. bool is NOT a number
    here (True would otherwise read as 1 degree), nor is a string, NaN, Infinity or a 400-digit JSON integer."""
    if d is None:
        return None
    if isinstance(d, bool) or not isinstance(d, (int, float)) or not abs(d) < 1e9:
        return BAD
    return math.radians(float(d)) % (2 * math.pi)


SENSES = {'sugar': ['LB3c'], 'bitter': BITTER, 'salt': ['LB3b'], 'salt alarm': ['LB1e'], 'taste pegs': PEGS, 'water': [WATER], 'touch': TOUCH,
          'shadow': ['LPLC2'], 'fruity': FRUITY, 'musty': MUSTY, 'vinegar': VINEGAR, 'cva': CVA,
          'heat': TEMP_TYPES['heat'], 'cold': TEMP_TYPES['cold'], 'moist': TEMP_TYPES['moist'],
          'dry': TEMP_TYPES['dry'], 'wind': WIND_TYPES['C'] + WIND_TYPES['E'],
          'sight': ['L1', 'L2', 'Mi1', 'Tm3', 'Tm1', 'Tm2', 'T4a', 'T4b', 'T4c', 'T4d', 'T5a', 'T5b', 'T5c', 'T5d']}
FEED_STIM = ('mn9', 'sugar_n', 'cb0216', 'cb4149', 'dng98', 'an_gng_109')   # switches that can make a
# mouth bite with no taste behind it. The `veto` and `sated` missions have always refused to count a chunk
# with any of these on; explain() now passes the same predicate to laced_line, which otherwise reported a
# forced spike as the wiring's own decision about poison.
MISSIONS = [  # id, title, how, points
    ('feed', 'Feed the fly', 'Give it food and let it eat 10 bites.', 100),
    ('scare', 'Make it run', 'Scare it with a shadow until it jumps away.', 100),
    ('bliss', 'Pure pleasure', 'Get its pleasure circuits to 90%.', 150),
    # 'bitter cancels the urge to eat' until experiments/laced.py measured it: the brake is graded and has no
    # floor, so "cancels" was two claims too strong. The mission's own condition never changed - six chunks
    # running with MN9 under FEED_HZ - only the sentence describing it.
    ('veto', 'Bitter wins', 'Give it sugar and poison together: the poison holds its mouth shut. Starve it '
                            'enough and it bites anyway - the brake is graded, not a gate.', 150),
    ('give_up', 'Too frustrated', 'Cover its mouth next to sugar until it gives up.', 200),
    ('learn_bad', 'Teach it fear', 'Teach it that the musty smell means pain.', 200),
    ('avoid', 'It remembers', 'Watch it turn away from a smell it learned is bad.', 250),
    ('learn_good', 'Sweet memory', 'Teach it that the fruity smell means food.', 200),
    ('opto_jump', 'Remote control', 'In Brain mode, activate its escape neuron and make it jump with no threat.', 150),
    ('opto_mouth', 'Phantom taste', 'Activate its sugar neurons with no sugar: it reaches out to eat thin air.', 150),
    ('false_memory', 'Implant a memory', 'Pair the musty smell with reward dopamine until it likes poison\'s smell.', 300),
    ('moonwalk', 'Moonwalk', 'Activate its moonwalker neurons (MDN) and make it walk backward.', 150),
    ('circle', 'Puppet steering', 'Activate one DNa02 steering neuron until it turns a full circle.', 200),
    ('sleep', 'Lights out', 'Leave it alone: a calm fly falls asleep, sooner at night.', 100),
    ('deprive', 'Sleep deprivation', 'Use "Keep it awake" until its sleep need passes 120%.', 200),
    ('serenade', 'Serenade', 'Bring in a male: his song reaches her hearing and startles her into a jump.', 150),
    ('bad_company', 'Bad company', 'In Brain mode, pair cVA with punishment dopamine, then bring in a male: she steers away from him.', 250),
    ('sated', 'Full up', 'Feed it until it is full: its sugar neurons barely answer (an added hunger rule) and it stops eating.', 250),
    ('latch', 'Flip the feeding latch', 'In Brain mode, set the CB0216 latch with CB4149, watch it keep eating with no food, '
     'then reset it with DNg98.', 250),
    ('overshadow', 'Drowned out', 'Put poison exactly 3 cells from sugar she is eating: two smells reach her at '
     'once, and only the louder one is learned (a PREDICTION of this model, see experiments/overshadow.py). It is '
     'the only distance that works, by any route: closer and the two are not lopsided enough, further off and '
     'the quiet smell has no memory to lose in the first place.', 250),
    ('left_right', 'Left vs right', 'In Brain mode, activate left then right taste neurons, with corrected wiring on and '
     'off: on the right, il3LN6, a pair of mis-signed GABA antennal-lobe neurons, spreads activity much further.', 250),
]
LB3 = ['LB3', 'LB3a', 'LB3b', 'LB3c', 'LB3d']                    # every labellar taste neuron of the LB3 family
# optogenetics: real neuron groups the player can switch on or silence (Brain mode)
STIM = [  # key, label, neuron types (or prefix*), what it is
    ('sugar_n', 'Sugar taste neurons', ['LB3c'], 'senses'),
    ('bitter_n', 'Bitter taste neurons', BITTER, 'senses'),
    ('loom_n', 'Looming detectors (LPLC2)', ['LPLC2'], 'senses'),
    ('fruity_n', 'Fruity smell receptors', FRUITY, 'senses'),
    ('musty_n', 'Musty smell receptors', MUSTY, 'senses'),
    ('touch_n', 'Head touch bristles', TOUCH, 'senses'),
    ('heat_n', 'Heat sensors (antenna, VP2)', ['TRN_VP2'], 'temperature & air'),
    ('cold_n', 'Cold sensors (antenna, VP3)', ['TRN_VP3a', 'TRN_VP3b'], 'temperature & air'),
    ('moist_n', 'Moist-air sensors (VP5)', ['HRN_VP5'], 'temperature & air'),
    ('dry_n', 'Dry-air sensors (VP4)', ['HRN_VP4'], 'temperature & air'),
    ('sound_n', 'Hearing (Johnston organ A, B)', ['JO-A*', 'JO-B*'], 'temperature & air'),
    ('wind_n', 'Wind and gravity (Johnston organ C, D, E)', ['JO-C*', 'JO-D*', 'JO-E*'], 'temperature & air'),
    ('light_n', 'Photoreceptors R1-6 (motion, brightness)', ['R1-6'], 'eyes'),
    ('colour_n', 'Photoreceptors R7, R8 (colour, UV)', ['R7', 'R8'], 'eyes'),
    ('co2_n', 'CO2 receptors (stress smell)', ['ORN_V'], 'smells'),
    ('geosmin_n', 'Geosmin receptors (mould, toxic)', ['ORN_DA2'], 'smells'),
    ('cva_n', 'cVA receptors (male pheromone)', CVA, 'smells'),
    ('vinegar_n', 'Acid receptors (vinegar)', VINEGAR, 'smells'),
    ('reward', 'Reward dopamine (PAM)', ['PAM*'], 'teaching'),
    ('punish', 'Punishment dopamine (PPL1)', ['PPL1*'], 'teaching'),
    ('mn9', 'Feeding motor neuron (MN9)', ['MN9'], 'decisions'),
    ('gf', 'Escape neuron (giant fiber)', ['DNp01'], 'decisions'),
    ('mdn', 'Moonwalker neurons (MDN): walk backward', ['MDN'], 'decisions'),
    ('dnp09', 'Forward walking (DNp09)', ['DNp09'], 'decisions'),
    ('dna02_l', 'Steering, left DNa02', ['DNa02@left'], 'decisions'),
    ('dna02_r', 'Steering, right DNa02', ['DNa02@right'], 'decisions'),
    ('dnp15_l', 'Head turn, left DNp15 (DNHS1)', ['DNp15@left'], 'decisions'),
    ('dnp15_r', 'Head turn, right DNp15 (DNHS1)', ['DNp15@right'], 'decisions'),
    ('cb0216', 'Feeding latch (CB0216 pair)', ['CB0216'], 'feeding latch'),
    ('cb4149', 'Latch set: mouth touch (CB4149)', ['CB4149'], 'feeding latch'),
    ('dng98', 'Latch reset (DNg98, GABA)', ['DNg98'], 'feeding latch'),
    ('an_gng_109', 'Latch reset (AN_GNG_109, GABA)', ['AN_GNG_109'], 'feeding latch'),
    ('taste_l', 'All LB3 taste neurons, left', [t + '@left' for t in LB3], 'wiring test'),
    ('taste_r', 'All LB3 taste neurons, right', [t + '@right' for t in LB3], 'wiring test'),
]
LATCH_HZ = 50                                             # CB0216 above this: the latch is on
# corrected wiring: signs that disagree with the neuron's published transmitter (fastbrain.set_wiring)
WIRING = [  # key, label, what it does
    ('published', 'Published wiring', 'connectome signs (plus the antennal-lobe smell fix)'),
    ('il3LN6', 'Fix il3LN6 only (default)', 'il3LN6, a pair of GABA antennal-lobe neurons the file makes excitatory, now inhibitory'),
    ('all', 'Fix every known transmitter', 'about 2,900 neurons whose sign disagrees with their known transmitter'),
]
TEACHING = ('reward', 'punish')
# drugs: whole-brain changes, as multipliers on excitatory synapses, inhibitory synapses and sensory drive
DRUGS = [  # key, label, excitation, inhibition, sensory gain, what it does
    ('picrotoxin', 'Picrotoxin, low dose', 1.0, 0.5, 1.0,
     'blocks half of all inhibition (GABA-A and glutamate-gated chloride channels): responses spread further'),
    ('seizure', 'Picrotoxin, seizure dose', 1.0, 0.2, 1.0,
     'blocks 80% of inhibition: activity floods the brain. Heavy: the simulation runs about 20x slower'),
    ('alcohol', 'Alcohol', 0.75, 1.3, 1.0, 'weaker excitation, stronger inhibition (approximation)'),
    ('octopamine', 'Octopamine', 1.1, 1.0, 1.6, 'arousal: senses hit harder (approximation)'),
    ('isoflurane', 'Isoflurane (anaesthetic)', 0.4, 1.0, 1.0,
     'weakens release at excitatory (cholinergic) synapses, as measured in flies (Hines et al. 2024); '
     'its stronger effect on feedback pathways is not modelled'),
]
# region lesions: whole populations silenced at once
LESIONS = [  # key, label
    ('mb', 'Mushroom bodies (all Kenyon cells)'),
    ('dan', 'All dopamine neurons'),
    ('cx', 'Central complex (navigation)'),
    ('optic_l', 'Left optic lobe'),
    ('optic_r', 'Right optic lobe'),
    # not a region: the two cells (one per side) the Kenyon cells excite and that inhibit them straight back
    # (KC|APL 215,532 synapses both ways, the biggest reciprocal pair in the model; apl_sparse.py prints the
    # ranking). Silencing the cell floods the mushroom body, x3.4 on fruity; it also takes away APL's other 11% of
    # output (DPM, MBON05...), so the loop alone is x2.8 (experiments/apl_sparse.py).
    ('apl', 'APL (the mushroom body\'s GABA brake, 2 cells)'),
]
MAX_PINS, RASTER_MAX = 6, 48
# sleep and clock neurons, driven by the sleep layer and the time of day (the molecular clock and the
# biochemistry of sleep need are not in the wiring, so these are driven from outside)
SLEEP_DRIVE = ['ER5']                                     # R2 ring neurons: activity rises with sleep need
MORNING = ['s-LNv_a', 's-LNv_b', 'l-LNv']                 # morning cells, most active around dawn
EVENING = ['LNd_a', 'LNd_b', 'LNd_c']                     # evening cells, most active around dusk
# what its brain is telling its body: descending and motor neurons read out every step
COMMANDS = [('feed', 'MN9', 'eat (MN9)'), ('go_cell', 'CB0553', 'mouth go-cell (CB0553)'),
            ('latch', 'CB0216', 'feeding latch (CB0216)'), ('escape', 'DNp01', 'escape (giant fiber)'), ('back', 'MDN', 'backward (MDN)'),
            ('gut', 'ENS*', 'gut (ENS)'),
            ('fwd', 'DNp09', 'forward (DNp09)'), ('left', 'DNa02@left', 'steer left (DNa02 L)'),
            ('right', 'DNa02@right', 'steer right (DNa02 R)'), ('thermo', 'DNb05', 'heat/humidity (DNb05)'),
            ('dn1a', 'DN1a', 'clock DN1a (wake vote)'),
            ('head_l', 'DNp15@left', 'head left (DNp15 L)'), ('head_r', 'DNp15@right', 'head right (DNp15 R)'),
            ('humid', 'DNp44', 'moist air (DNp44)'), ('ocelli_l', 'DNp28@left', 'ocellus dimmed L (DNp28 L)'),
            ('ocelli_r', 'DNp28@right', 'ocellus dimmed R (DNp28 R)'), ('bitter_dn', 'DNp42', 'bitter DN (DNp42)'),
            ('pc1a', 'pC1a', 'mating status (pC1a)'), ('vpodn', 'DNp37', 'acceptance (vpoDN DNp37)'),
            # dopamine: a smell drives these through the wiring (experiments/dan_odour.py); a taste reaches none of them.
            # PPL106/PPL101 come through the Kenyon cells, PPL107 from the lateral horn. Not compartment names.
            ('ppl101', 'PPL101', 'dopamine PPL101 (KCs)'), ('ppl106', 'PPL106', 'dopamine PPL106 (KCs)'),
            ('ppl107', 'PPL107', 'dopamine PPL107 (LH)'), ('pam', 'PAM*', 'busiest PAM (reward)'),
            # aggression: provocation drives pC1d (a rule, lab.PC1D_HZ), the wiring the rest (experiments/aggression.py)
            ('pc1d', 'pC1d', 'provoked (pC1d)'), ('aipg1', 'aIPg1', 'aggression aIPg1'),
            ('dna11', 'DNa11', 'aggression DN (DNa11)'),
            # object fixation: the mote's bearing drives LC10d (a rule, lab.MOTE_TYPE); the steering is wiring
            ('lc10d_l', 'LC10d@left', 'object left (LC10d L)'), ('lc10d_r', 'LC10d@right', 'object right (LC10d R)'),
            # a goal heading: the bearing error drives PFL3 (a rule, lab.GOAL_TYPE); the crossed steering is wiring
            ('pfl3_l', 'PFL3@left', 'goal: turn right (PFL3 L)'), ('pfl3_r', 'PFL3@right', 'goal: turn left (PFL3 R)'),
            # ...and facing AWAY from it she turns harder: PFL2 is a gain, not a direction (a rule, lab.GAIN_TYPE),
            # so it gets ONE row - both sides carry the same rate. What it does to her legs is wiring.
            ('pfl2', 'PFL2', 'facing away: turn harder (PFL2)'),
            # her memory, in her spikes: punishment depresses the Kenyon-cell input to the MBONs the model marks
            # punishment-fed (MBON14, MBON11) - and the drop then SPREADS, because MBON14 drives the other MBONs
            # (+111 synapse-equivalents onto MBON06, +80 onto MBON07, +17 onto MBON02). MBON06 nearly stops and
            # MBON07 loses about a fifth even though neither is punishment-fed; only MBON02 roughly holds. Silencing
            # MBON14 on the untrained brain reproduces most of that, so it is propagation, not a compartment
            # (experiments/mbon_valence.py clause (e)). Which MBONs the rule depresses is the model's own, not a
            # compartment map. 'valence' is overwritten below with the spike valence index x100: its cmd_idx entry
            # is never read, the row exists only to carry the index.
            ('mbon14', 'MBON14', 'memory MBON14 (punished)'), ('mbon11', 'MBON11', 'memory MBON11 (g1pedc)'),
            ('mbon06', 'MBON06', 'driven down with it (MBON06)'), ('mbon07', 'MBON07', 'partly down (MBON07)'),
            ('mbon02', 'MBON02', 'holds (MBON02)'),
            ('valence', 'MBON*', 'spike valence index x100'),
            # the mushroom body's gain control: APL's rate and how much of it one smell takes up
            # (the KC share, read as experiments/dan_odour.py reads it)
            ('apl', 'APL', 'APL brake (GABA)'), ('kc_share', 'KC*', 'mushroom body busy, KC %')]
DAN_ROWS = ('ppl101', 'ppl106', 'ppl107', 'pam')          # charted, but they are dopamine cells, not commands to the body
MBON_ROWS = ('mbon14', 'mbon11', 'mbon06', 'mbon07', 'mbon02', 'valence')
# CB0553 is the last cell before the feeding motor neuron. NOT MN9's biggest excitatory input by synapses - DNge062
# (+1209) beats its +900, and `inspect MN9` prints them in that order - but by far its biggest excitatory DRIVE on a
# meal: +56,875 spikes x synapses per second against DNge062's +13,602, because DNge062 is barely firing then. It is
# where a threat stops the meal: a loom at 150 Hz on LPLC2 takes it from 69 to 0 Hz and MN9 with it, through CB0565
# (0 -> 69 Hz, -251 synapses onto CB0553 and -320 onto its driver DNge059), with LPLC2 making 0 synapses onto any of
# them. Charted, not a command: nothing of CB0553 descends (experiments/threat_meal.py).
# the gut: lab.World.crop drives FlyWire's 79 enteric sensory cells (ENS1-5) at lab.GUT_HZ x how full the crop
# is - a LABELLED RULE - and the wiring does the rest, 0 synapses onto MN9 and three hops through CB0219 onto
# its go-cell CB0553 (ENS -> CB0022 is -16 synapses, net inhibitory, so that half of the route is not a direct
# edge: experiments/gut.py traces what does drive it). THE WHOLE RESULT RESTS ON AN UNMEASURED SIGN: no ENS cell
# has a known_nt, 73 of the 79 are excitatory only on a low-confidence monoamine prediction, and with every ENS
# output made inhibitory instead the brake is GONE - MN9 reads 64/64/66 Hz at 150 Hz of gut rather than 0/0/0.
# AND IT IS UNREACHABLE AT THE SHIPPED PILE SIZE: one pile fills the crop half way, 37.5 Hz - and 24.0 Hz in play,
# where the crop decays on eating chunks too - under the 60 Hz the sweep needs on every draw, so in the shipped
# scenes the gut never is what stops a meal (lab.GUT_BRAKE_HZ, lab.gut_line).
# Charted, not a command: they are sensory cells, nothing of them descends (experiments/gut.py).
# nor are pC1d and aIPg1 (only DNa11 descends), LC10d (an eye cell), APL or the Kenyon-cell share, nor
# PFL3/PFL2 (central: DNa02 and MDN descend), nor CB0553 and the ENS cells (the two comments above)
CHART_ONLY = DAN_ROWS + MBON_ROWS + ('pc1d', 'aipg1', 'lc10d_l', 'lc10d_r', 'apl', 'kc_share', 'go_cell',
                                     'gut', 'pfl3_l', 'pfl3_r', 'pfl2')
REGIONS = ['optic', 'central', 'sensory', 'visual_projection', 'ascending', 'descending', 'sensory_ascending',
           'visual_centrifugal', 'motor', 'endocrine', 'other']


# How strongly what its eyes see drives the brain. Calibration knobs: raise them for jumpier eyes.
# EYE_GAIN scales the brightness and form channels (Tm, T2/T3): with the 721-facet eyes in the bedroom
# (godot test eyetune, 40 s alone, walking), 0.3 never jumped; 0.6 and 1.0 jumped within ~5 s.
# MOTION_GAIN scales the motion detectors (T4/T5), calibrated on their own in vision.py: at 0.3 a looming
# disc no longer drove LPLC2 more than a receding one; at 0.6 and 1.0 it did.
EYE_GAIN = float(os.environ.get('FLY_EYE_GAIN', 0.3))
MOTION_GAIN = float(os.environ.get('FLY_MOTION_GAIN', 1.0))
# Newly opened eyes start adapted to plain grey, so their first look at the room is a flash to them (it fired the
# escape neuron ~0.7 s in): they see for 1 s (15 steps of +1/15) before they drive the brain, then fade in.
EYE_WARM = -1.0
# Head yaw (gaze stabilisation). DNp15 (DNHS1) takes its ipsilateral HS cells' input to the neck motor centre (Suver et
# al. 2016); HS cells are excited by front-to-back motion on their own eye, and switching on the HS cells of one side
# turns the head toward that side (Haikala et al. 2013). So the head turns toward the side whose DNp15 fires harder:
# a clockwise drum fires the right one (experiments/optomotor.py) and the head follows the drum clockwise.
# DNp15 codes slip speed, so its difference sets head SPEED (deg/s per Hz), with a slow leak back to centre and a clamp.
# Calibration knobs: in the closed loop (the eyes turn with the head) gain x delay must stay low or the head rings;
# 0.15 deg/s per Hz is about 0.3-0.45 deg/s per deg/s of slip (DNp15 ~2-3 Hz per deg/s at 60 deg/s), under 1.
# No baseline is subtracted: HS->DNp15 is lopsided like DNa02, and some still scenes fire the right DNp15 alone and
# park the head at ~+7 deg (README, vision.head_check).
HEAD_GAIN, HEAD_LEAK, HEAD_MAX = 0.15, 1.0, 15.0           # deg/s per Hz, s, deg (flies yaw the head roughly +-15 deg)


def head_step(yaw, left_hz, right_hz, dt=CHUNK_MS / 1000):
    """Head yaw (deg, + = to its right, clockwise from above) after dt s of DNp15 left/right firing."""
    yaw += dt * (HEAD_GAIN * (right_hz - left_hz) - yaw / HEAD_LEAK)
    return max(-HEAD_MAX, min(HEAD_MAX, yaw))


OCELLUS_TAU = 1.0       # s: the ocelli's light adaptation (a rule): how fast a steady darkness stops counting
OCELLUS_FLOOR = 0.1     # dark floor (semi-saturation): dimming of a near-black view fades with it instead of reading as
                        # total darkening forever (calibration knob, not measured)


class Ocelli:
    """The three ocelli, from the eyes' facet stream (an approximation: Godot renders no ocellus of its own). Each lateral
    ocellus sees what its side's compound eye sees more than 30 degrees above the horizon (facet_dirs: +y up), the
    median one what both eyes see up there and ahead. A labelled transduction rule, a deliberate double inversion: real
    ocellar receptors depolarise to light and inhibit the L-neurons with histamine, so the L-neurons and DNp28 fire at
    light-off (Hu, Reichert & Stark 1978; Simmons 2002). The model makes 262 of the 273 receptors excitatory, so here
    DIMMING drives them: an ocellus's darkening against its ~1 s running mean, (mean - light) / (mean + OCELLUS_FLOOR),
    times STIM_HZ. Two inversions cancel, and DNp28 fires at light-off, the real sign.
    """

    def __init__(self):
        from vision import facet_dirs
        l, r = facet_dirs(True).mean(1), facet_dirs(False).mean(1)        # hexals x (x right, y up, z back)
        up, no = lambda d: d[:, 1] > 0.5, np.zeros(len(l), bool)
        ahead = lambda d: up(d) & (d[:, 2] < -0.3)
        m = np.array([np.r_[up(l), no], np.r_[no, up(r)], np.r_[ahead(l), ahead(r)]], float)
        self.w, self.hexals, self.mean = m / m.sum(1, keepdims=True), len(l), None   # OCELLI order: left, right, median

    def step(self, sight, seconds):
        """sight: each eye's facet brightness (0..1, flyvis order). Returns {ocellus group: Hz}."""
        light = self.w @ np.concatenate(sight)
        mean = light if self.mean is None else self.mean
        self.mean = mean + (light - mean) * seconds / OCELLUS_TAU
        return dict(zip(OCELLI.values(), STIM_HZ * np.clip((mean - light) / (mean + OCELLUS_FLOOR), 0, 1)))


class Sim:
    def __init__(self, brain, eyes=None):
        if hasattr(brain, 'set_bias'):                 # DN1a's clock-driven pacemaking, as a steady current (lab.DN1A_TONIC_HZ)
            brain.set_bias(brain.groups['DN1a'], tonic_mv(DN1A_TONIC_HZ))
        self.b, self.world = brain, room.world()
        self.eyes, self.sight, self.eye_job, self.eye_hz = eyes, None, None, None    # vision.Eyes: Godot sends what each eye sees
        self.vision = eyes is not None
        try:
            self.ocelli = Ocelli()
        except ImportError:                                            # no flyvis: no eyes, so no facet stream either
            self.ocelli = None
        self.pool = ThreadPoolExecutor(1)
        v = valence.load()
        self.val = v
        n = brain.n
        self.cat = np.zeros(n, np.int8)                        # colour category per neuron (for the 3D brain)
        self.cat[v['pleasure']] = 10
        self.cat[np.concatenate([v['pain_bitter'], v['pain_threat']])] = 11
        self.cat[np.concatenate([ix for t, ix in brain.groups.items() if t.startswith(('KC', 'MBON'))])] = 13
        self.cat[np.concatenate([brain.groups[t] for t in SENSOR_TYPES])] = 6
        self.cat[np.concatenate([brain.groups['MN9'], brain.groups['DNp01']])] = 12
        self.joy = self.hurt = 0.0
        self.latch_on = False
        self.head = 0.0                                        # head yaw, deg (head_step)
        self.dnp42_ago = 99                     # steps since DNp42 last fired (keeps its Mind line from flickering)
        self.mind = Mind(brain)
        self.values, self.teach = {}, (0.0, 0.0)
        self.t, self.slow, self.speed, self.budget = 0.0, 1.0, 1, 0.0
        self.paused = False
        self.done, self.score, self.veto_run = set(), 0, 0
        self.note = SCENE_NOTE['roam']
        expand = lambda ts: [t for p in ts for t in ([g for g in brain.groups if g.startswith(p[:-1])] if p.endswith('*') else [p])]
        self.stim_types = {k: expand(ts) for k, _, ts, _ in STIM}
        self.stim_idx = {k: np.concatenate([self.idx(t) for t in ts]) for k, ts in self.stim_types.items()}
        self.cmd_idx = {k: self.idx(t) for k, t, _ in COMMANDS}
        self.cmds = {k: 0.0 for k in self.cmd_idx}    # step() overwrites it; explain() may be called before one
        # the spike valence index: every MBON type's mean rate weighted by its sign (-1 approach, +1 avoid),
        # as fastbrain.enable_learning derives it from each MBON's PAM-vs-PPL1 input share. 0 without learning.
        self.mbon_idx = {t: ix for t, ix in brain.groups.items() if t.startswith('MBON')}
        sign = getattr(brain, 'mbon_sign', np.zeros(n))
        self.mbon_sign = {t: float(sign[ix].mean()) for t, ix in self.mbon_idx.items()}
        self.cat[np.concatenate([ix for k, ix in self.cmd_idx.items() if k not in CHART_ONLY])] = 12
        for k in STIM:                                               # stimulated senses light up as senses
            if k[3] in ('temperature & air', 'eyes', 'smells'):
                self.cat[self.stim_idx[k[0]]] = 6
        self.nt, self.cls = annotation(brain.ids, 'top_nt'), annotation(brain.ids, 'cell_class')
        self.known = annotation(brain.ids, 'known_nt')
        self.rates = np.zeros(brain.n)
        self.drug = {k: False for k, *_ in DRUGS}
        self.lesion = {k: False for k, _ in LESIONS}
        self.pins, self.rec = [], deque(maxlen=6000)            # recording electrodes; 5 minutes of history
        self.stim = {k: 'off' for k, *_ in STIM}               # off | on | silenced
        self.log = deque(maxlen=7)
        self.was = {'eating': False, 'teach': (0.0, 0.0)}
        regions = super_classes(brain.ids)
        self.region = np.array([REGIONS.index(r) if r in REGIONS else len(REGIONS) - 1 for r in regions], np.int8)
        optic = self.region == REGIONS.index('optic')
        kc = np.array([str(l).startswith('KC') for l in brain.label])
        self.lesion_idx = {'mb': np.flatnonzero(kc), 'dan': np.flatnonzero(self.nt == 'dopamine'),
                           'cx': np.flatnonzero(self.cls == 'CX'),
                           'optic_l': np.flatnonzero(optic & (brain.side == 'left')),
                           'optic_r': np.flatnonzero(optic & (brain.side == 'right')),
                           'apl': brain.groups['APL']}
        drive = [t.split('@')[0] for k, ts in self.stim_types.items() if k not in TEACHING for t in ts]
        brain.live_start(list(dict.fromkeys(SENSOR_TYPES + [SAG, PC1D, GOAL_TYPE, GAIN_TYPE] + drive + MALE_SMELLS + SLEEP_DRIVE + MORNING + EVENING
                                            + list(OCELLI.values())
                                            + (eyes.types if eyes else []))))
        if eyes:
            slot = {int(t): k for k, t in enumerate(brain.targets)}
            self.eye_slots = np.array([slot[int(c)] for c in eyes.cells])
            self.eye_w = np.where(eyes.motion, MOTION_GAIN, EYE_GAIN)

    def idx(self, t):
        """Neurons of a type; 'TYPE@left' / 'TYPE@right' for one side; 'PREFIX*' for every type so named."""
        if t.endswith('*'):
            return np.concatenate([np.empty(0, np.int64)]
                                  + [ix for g, ix in self.b.groups.items() if g.startswith(t[:-1])])
        t, _, side = t.partition('@')
        ix = self.b.groups.get(t, np.array([], np.int64))
        return ix[self.b.side[ix] == side] if side else ix

    # ---- player commands from the game
    def _neuron(self, c):
        """A neuron index off the wire. Out of range is a bad command, not a crash: `{"cmd":"lesion","i":9e9}`
        used to raise IndexError inside fastbrain.silence_idx (past serve()'s handler, killing the brain) and
        `i: -1` silently wrapped around to the last neuron. ValueError is what serve() already ignores."""
        i = c['i']
        if isinstance(i, float) and not math.isfinite(i):   # json.loads gives inf for 1e400/Infinity; int(inf) is an
            raise ValueError(f'neuron index not finite: {i}')     # OverflowError, which serve() did not catch either
        i = int(i)
        if not 0 <= i < self.b.n:
            raise ValueError(f'neuron index out of range: {i}')
        return i

    def command(self, c):
        if not isinstance(c, dict):         # parsed JSON from the game: `[]`, `5` or `"x"` must not kill the brain
            return
        w, name = self.world, c.get('name', '')
        cmd = c.get('cmd')
        if cmd == 'action':
            if name in ('sugar', 'salt', 'brine', 'yeast', 'water', 'bitter'):
                w.give(name)
            elif name == 'scare':
                w.scare()
            elif name == 'keep':
                w.keep_scaring = not w.keep_scaring
                w.next_scare = 0
            elif name == 'mouth':
                w.mouth_blocked = not w.mouth_blocked
            elif name == 'glass':
                w.glass_in_front()
            elif name == 'take':
                w.take_food()
            elif name == 'forget':
                self.b.forget()
            elif name == 'walk':
                w.walking = not w.walking
            elif name == 'speed':
                self.speed = (self.speed + 1) % len(SPEEDS)
            elif name == 'male':
                w.bring_male()
                self.note_event('a male arrives and courts her' if w.male else 'the male leaves')
            elif name == 'mate':                                       # virgin <-> mated (lab.SAG_HZ, a rule)
                w.mated = not w.mated
                self.note_event('she has mated: sex peptide silences her SAG neurons' if w.mated else 'she is a virgin again')
            elif name == 'provoke':                                    # aggressive arousal (lab.ANGER_SECONDS, a rule)
                w.anger = 1.0
                self.note_event('provoked: her pC1d fire, driving the aIPg aggression neurons')
            elif name == 'awake':
                w.keep_awake = not w.keep_awake
            elif name == 'pause':
                self.paused = not self.paused
        elif cmd == 'eyes' and self.ocelli:                            # each facet's brightness per eye, 8-bit, flyvis order
            try:
                sight = [np.frombuffer(base64.b64decode(c[k]), np.uint8) / 255.0 for k in ('l', 'r')]
            except (KeyError, TypeError, ValueError):                  # malformed packet (binascii.Error too): ignored
                sight = [np.zeros(0)] * 2
            if all(len(f) == self.ocelli.hexals for f in sight):
                self.sight = sight
            elif not getattr(self, 'eye_warned', False):
                self.eye_warned = True
                print(f'eyes: {len(sight[0])} facets from the game, the eye model has {self.ocelli.hexals}: '
                      'godot/main.gd EYE_EXTENT and vision.py EXTENT must match', flush=True)
        elif cmd == 'vision' and self.eyes:
            self.vision = not self.vision
            self.eye_hz, self.eye_gain, self.eyes.flow = None, EYE_WARM, None                 # re-opened eyes warm up, then fade in: no startle flash
            self.note_event('Eyes open: the optic lobes see the arena.' if self.vision else
                            'Eyes closed: no light reaches the optic lobes.')
        elif cmd == 'scene' and name in SCENE_NOTE:
            w.scene(name)
            self.note = SCENE_NOTE[name]
        elif cmd == 'place':
            kind, xyl = c.get('kind', 'rock'), [c.get('x'), c.get('y'), c.get('level', 0)]   # malformed: ignored
            if (isinstance(kind, str) and all(isinstance(v, (int, float)) and math.isfinite(v) for v in xyl)
                    and 0 <= int(xyl[2]) <= len(w.surfaces)):
                w.place(int(xyl[0]), int(xyl[1]), kind, int(xyl[2]))
        elif cmd == 'wind':                                            # {dir: degrees it blows from on the map, speed 0..1}
            d = float(c.get('dir', 0.0))
            d = (d + 180) % 360 - 180 if math.isfinite(d) else 0.0            # NaN/Infinity pass json.loads and would crash a step
            speed = max(0.0, min(1.0, float(c.get('speed', 1.0))))
            w.wind = (math.radians(d), speed) if speed else None
            self.note_event(f'wind from {d:.0f} deg at speed {speed:.1f}: it bends its antennae '
                            '(JO-C/E); in this model it does not reach the steering neurons' if speed else 'the air is still')
        elif cmd == 'mote':                                            # {bearing: degrees on the map, or absent to toggle}
            d = bearing(c.get('bearing'))
            if d is BAD:
                self.note_event('that mote bearing is not a number of degrees: ignored')
            else:
                w.mote = (None if w.mote is not None else 0.0) if d is None else d
                self.note_event('a mote circles her: its bearing drives her LC10d object cells (a rule, not vision)'
                                if w.mote is not None else 'the mote is gone')
        elif cmd == 'goal':                                            # {bearing: degrees on the map, or absent to clear}
            d = bearing(c.get('bearing'))
            if d is BAD:
                self.note_event('that goal bearing is not a number of degrees: ignored')
            else:
                w.goal = d
                self.note_event(f'a goal heading {math.degrees(w.goal):.0f} deg on the map: the error between it and '
                                'her heading drives her PFL3 (a rule), and PFL3 steers DNa02 the crossed way'
                                if w.goal is not None else 'she has no goal heading')
        elif cmd == 'room':                                            # {c: room temperature, degrees C}
            t = float(c.get('c', 25.0))
            w.room_c = max(ROOM_MIN, min(ROOM_MAX, t)) if math.isfinite(t) else w.room_c   # NaN/Infinity: ignored
            self.note_event(f'room at {w.room_c:.0f} C: ' + ('its cold receptors fire, and its cold PN quiets the '
                            'clock neurons DN1a' if w.room_c < 25 else 'its heat receptors fire, and its heat PNs '
                            'drive the clock neurons DN1a harder' if w.room_c > 25 else
                            'neutral: its temperature receptors rest, DN1a fire at their tonic rate'))
        elif cmd == 'move':
            w.move(int(c.get('dx', 0)), int(c.get('dy', 0)))
        elif cmd == 'stim' and name in self.stim:
            mode = c.get('mode', 'on')
            new = 'off' if self.stim[name] == mode else mode           # pressing the same mode again turns it off
            label = next(l for k, l, *_ in STIM if k == name)           # before any mutation: an unknown mode is a
            note = {'on': f'you switched on: {label}', 'silenced': f'you silenced: {label}',
                    'off': f'back to normal: {label}'}[new]             # bad command, and must leave stim[] alone
            if hasattr(self.b, 'silence_idx') and name not in TEACHING and (new == 'silenced') != (self.stim[name] == 'silenced'):
                self.b.silence_idx(self.stim_idx[name], new == 'silenced')   # one hold, released only by this switch
            self.stim[name] = new
            self.note_event(note)
        elif cmd == 'wiring' and hasattr(self.b, 'set_wiring') and name in dict((k, l) for k, l, _ in WIRING):
            self.b.set_wiring(name)
            self.note_event(f'wiring: {next(l for k, l, _ in WIRING if k == name)}')
        elif cmd == 'drug' and name in self.drug:
            self.drug[name] = not self.drug[name]
            ge, gi, gs = 1.0, 1.0, 1.0
            for k, label, e, i, s, _ in DRUGS:
                if self.drug[k]:
                    ge, gi, gs = ge * e, gi * i, gs * s
            if hasattr(self.b, 'gain'):
                self.b.gain[:] = (ge, gi)
                self.b.input_gain = gs
            label, what = next((l, w) for k, l, *_, w in DRUGS if k == name)
            self.note_event(f'{label} {"given" if self.drug[name] else "washed out"}: {what}')
        elif cmd == 'lesion_region' and name in self.lesion and hasattr(self.b, 'silence_idx'):
            self.lesion[name] = not self.lesion[name]
            self.b.silence_idx(self.lesion_idx[name], self.lesion[name])
            label = dict(LESIONS)[name]
            self.note_event(f'{"lesioned" if self.lesion[name] else "restored"}: {label} '
                            f'({len(self.lesion_idx[name]):,} neurons)')
        elif cmd == 'pin':
            i = self._neuron(c)
            if i in self.pins:
                self.pins.remove(i)
            elif len(self.pins) < MAX_PINS:
                self.pins.append(i)
            return self.inspect(i)
        elif cmd == 'export':
            return self.export()
        elif cmd == 'inspect':
            return self.inspect(self._neuron(c))
        elif cmd == 'lesion' and hasattr(self.b, 'silence_idx'):         # silence one neuron, or bring it back
            i = self._neuron(c)
            held = self.__dict__.setdefault('lesioned', set())          # releases only its own hold
            on = i not in held
            (held.add if on else held.discard)(i)
            self.b.silence_idx([i], on)
            self.note_event(f'{"you silenced" if on else "you restored"} one neuron: {self.b.label[i]}')
            return self.inspect(i)

    def export(self):
        """Write the recording to recordings/*.csv: time, then one column of firing rate per electrode."""
        if not self.rec:
            self.note_event('nothing recorded yet: pin a neuron first')
            return None
        cols = list(dict.fromkeys(i for _, row in self.rec for i in row))
        os.makedirs('recordings', exist_ok=True)
        path = os.path.join('recordings', time.strftime('rec_%Y%m%d_%H%M%S.csv'))
        with open(path, 'w', newline='') as f:
            out = csv.writer(f)
            out.writerow(['time_s'] + [f'{self.b.label[i]}_{self.b.ids[i]}_Hz' for i in cols])
            for t, row in self.rec:
                out.writerow([f'{t:.2f}'] + [row.get(i, '') for i in cols])
        self.note_event(f'saved {len(self.rec)} samples to {path}')
        return None

    def inspect(self, i):
        """Who one neuron is, how fast it fires now, and its strongest partners in the wiring."""
        b = self.b
        def top(partners, w):
            tot, sign = {}, {}
            for lab, x in zip(b.label[partners], w):
                tot[lab] = tot.get(lab, 0.0) + abs(x)
                sign[lab] = sign.get(lab, 0.0) + x
            best = sorted(tot, key=tot.get, reverse=True)[:6]
            return [[str(l), int(round(tot[l] / W_SYN)), 'excites' if sign[l] > 0 else 'inhibits'] for l in best]
        out = slice(b.ptr[i], b.ptr[i + 1])
        into = np.flatnonzero(b.post == i)
        pre = np.searchsorted(b.ptr, into, 'right') - 1
        return {'type': 'neuron', 'i': i, 'id': str(b.ids[i]), 'label': str(b.label[i]),
                'region': REGIONS[self.region[i]], 'class': str(self.cls[i]), 'side': str(b.side[i]),
                'nt': str(self.nt[i]), 'rate': round(float(self.rates[i])), 'silenced': i in getattr(b, 'muted', {}),
                'lesioned': i in self.__dict__.get('lesioned', ()),
                'pinned': i in self.pins, 'known_nt': str(self.known[i]), 'sign': self.sign_note(i),
                'n_out': int(round(np.abs(b.w0[out]).sum() / W_SYN)), 'n_in': int(round(np.abs(b.w0[into]).sum() / W_SYN)),
                'out': top(b.post[out], b.w0[out]), 'in': top(pre, b.w0[into])}

    def sign_note(self, i):
        """'' if the model's sign agrees with the neuron's published transmitter, else what disagrees and whether
        corrected wiring fixes it now."""
        b = self.b
        if not hasattr(b, 'mismatch'):
            if not hasattr(b, '_nt_signs'):
                return ''
            b._nt_signs()
        if not (b.mismatch == i).any():
            return ''
        pub = 'excitatory' if b.base_sign[i] > 0 else 'inhibitory'
        fixed = b.sign[i] != b.base_sign[i]
        return (f'known {self.known[i]}, but the published wiring makes it {pub}: '
                + ('corrected now' if fixed else 'not corrected (see Wiring)'))

    # ---- one 50 ms step of brain time
    def step(self):
        b, w = self.b, self.world
        t0 = time.perf_counter()
        teach = w.teaching()
        if self.stim['reward'] == 'on':
            teach = (1.0, teach[1])
        if self.stim['punish'] == 'on':
            teach = (teach[0], 1.0)
        if self.stim['reward'] == 'silenced':
            teach = (0.0, teach[1])
        if self.stim['punish'] == 'silenced':
            teach = (teach[0], 0.0)
        if self.lesion['dan']:                                             # the teaching rule is added: gate it by hand
            teach = (0.0, 0.0)
        senses = {}
        for t, hz in w.senses().items():                                  # 'JO-A*' -> every JO-A type
            for x in (self.stim_types.get('sound_n', []) if t.endswith('*') else [t]):
                if not t.endswith('*') or x.startswith(t[:-1]):
                    senses[x] = hz
        senses['ER5'] = 150.0 * min(1.0, w.pressure)
        peak = lambda h: 120.0 * max(0.0, math.cos((w.clock - h) / 24 * 2 * math.pi)) ** 6
        for t in MORNING:
            senses[t] = peak(6.0)
        for t in EVENING:
            senses[t] = peak(19.0)
        for k, mode in self.stim.items():
            if k in TEACHING:
                continue
            for t in self.stim_types[k]:
                if mode == 'on':
                    senses[t] = 150.0
                elif mode == 'silenced':
                    senses.pop(t, None)
        if self.ocelli and self.sight is not None:                         # the ocelli see in flight too
            senses.update(self.ocelli.step(self.sight, CHUNK_MS / 1000))
        if self.eye_job is not None:                                       # last step's pictures, seen while the brain ran
            hz = self.eye_job.result()
            self.eye_hz = hz if hz is not None and self.vision else self.eye_hz
            self.eye_job = None
        if self.vision and self.sight is not None:
            self.eye_job = self.pool.submit(self.eyes.step, *self.sight, CHUNK_MS / 1000)
        # efference copy: real flies discount the visual rush their own flight makes; here its eyes are shut out only
        # while it is in the air, and fade back in over ~0.75 s after landing (switching the whole visual field on
        # at once startles it like a flash)
        own_motion = w.flight is not None
        g = getattr(self, 'eye_gain', EYE_WARM) + (-0.83 if own_motion else 1 / 15)     # fade, 0..1
        self.eye_gain = min(1.0, g if g < 0 and not own_motion else max(0.0, g))        # below 0: still warming up
        extra = ((self.eye_slots, self.eye_hz * self.eye_w * self.eye_gain)
                 if self.vision and self.eye_hz is not None and self.eye_gain > 0 else None)
        rates = b.live_step(senses, CHUNK_MS, *teach, extra=extra)
        self.rates = rates
        self.mind_state = self.mind.step(rates, any(self.drug.values()), w.asleep)
        muted = getattr(b, 'muted', {})
        if self.pins:
            self.rec.append((self.t, {i: 'silenced' if i in muted else round(float(rates[i])) for i in self.pins}))
        self.values, self.teach = b.odor_values() if hasattr(b, 'ls') else {}, teach
        spent = time.perf_counter() - t0
        self.t += CHUNK_MS / 1000
        self.slow += 0.2 * (max(1.0, spent / (CHUNK_MS / 1000)) - self.slow)
        sense = {k: max(b.type_rate(rates, t) for t in ts) for k, ts in SENSES.items()}
        eat, run = b.type_rate(rates, 'MN9'), b.type_rate(rates, 'DNp01')
        v = self.val
        level = lambda k: rates[v[k]].mean() / float(v[k + '_ref'])
        self.joy += 0.35 * (min(1.0, level('pleasure')) - self.joy)
        self.hurt += 0.35 * (min(1.0, max(level('pain_bitter'), level('pain_threat'))) - self.hurt)
        cmds = {k: float(rates[ix].mean()) if len(ix) else 0.0 for k, ix in self.cmd_idx.items()}
        cmds['feed'], cmds['escape'] = eat, run
        cmds['pam'] = float(rates[self.cmd_idx['pam']].max())    # the busiest of the 307 PAM cells: their mean is ~0.2 Hz
        mb = {t: float(rates[ix].mean()) for t, ix in self.mbon_idx.items()}
        mb_tot = sum(mb.values())
        cmds['valence'] = 100 * sum(mb[t] * self.mbon_sign[t] for t in mb) / mb_tot if mb_tot else 0.0
        cmds['apl'] = float(rates[self.cmd_idx['apl']].max())     # one APL per side: the busier one, as the max elsewhere
        kc = self.cmd_idx['kc_share']                             # % of the 5,177 Kenyon cells firing at all: sparseness
        cmds['kc_share'] = 100 * float((rates[kc] > 0).mean())
        self.cmds = cmds
        self.dnp42_ago = 0 if cmds['bitter_dn'] > 0 else self.dnp42_ago + 1
        self.latch_on = cmds['latch'] >= LATCH_HZ
        self.head = head_step(self.head, cmds['head_l'], cmds['head_r'])
        self.track_spread(rates)
        self.song = w.singing()                                          # before she can jump away from it
        events = w.react(eat, run, sense['touch'], self.hurt, self.values,
                         {'back': cmds['back'], 'fwd': cmds['fwd'], 'turn': cmds['left'] - cmds['right'], 'dn1a': cmds['dn1a']})
        self.budget += (CHUNK_MS / 1000) / SPEEDS[self.speed][1]   # walking steps between brain updates
        while self.budget >= 1:
            w.step()
            self.budget -= 1
        new = self.check_missions(events, eat)
        self.brain_events(events, eat, teach, new)
        lit = np.flatnonzero(rates > 0)
        if len(lit) > 2500:                                              # the 2,500 busiest are drawn
            lit = lit[np.argpartition(-rates[lit], 2500)[:2500]]
        # the teaching rule is added, not driven by the model: its PAM/PPL1 cells are shown apart from real firing
        teach_lit = [int(i) for k, x in zip(TEACHING, teach) if x for i in self.stim_idx[k]]
        return {
            'type': 'state', 't': round(self.t, 2), 'slow': round(self.slow, 2), 'paused': self.paused,
            'fly': list(w.fly), 'heading': w.heading, 'flying': w.flight is not None, 'where': w.place_name(),
            'air': [round(w.flight['x'], 1), round(w.flight['y'], 1), round(w.flight['z'], 1), round(w.flight['ang'], 3)]
                   if w.flight else [*w.fly, w.ground(), 0.0], 'doing': w.doing, 'eating': w.eating,
            'escaped': w.escaped, 'mouth': w.mouth_blocked, 'walking': w.walking, 'speed': SPEEDS[self.speed][0],
            'shadow': -1.0 if w.shadow is None else round(w.loom(), 2), 'keep': w.keep_scaring,
            'vision': self.vision if self.eyes else None,
            'eye_flow': (base64.b64encode(self.eyes.flow.tobytes()).decode()      # its motion detectors, per facet
                         if self.eyes and self.vision and self.eyes.flow is not None else None),
            'eat': round(eat), 'run': round(run), 'run_100': round(w.run_100),   # run_100: what the jump reads (lab.ESCAPE_MS)
            'joy': round(self.joy, 3), 'hurt': round(self.hurt, 3),
            'frus': round(w.frustration, 3), 'gave_up': bool(w.gave_up),
            'values': {k: round(x, 3) for k, x in self.values.items()}, 'teach': list(teach),
            'senses': {k: round(x) for k, x in sense.items()}, 'firing': int((rates > 0).sum()),
            'items': [[x, y, v[0], v[1], w.ground(v[2] if len(v) > 2 else 0)] for (x, y), v in w.items.items()],
            'glass': [list(p) for p in w.glass], 'rocks': [list(p) for p in w.rocks],
            'temps': [[x, y, k] for (x, y), k in w.temps.items()],
            'wind': [round(math.degrees(w.wind[0])), w.wind[1]] if w.wind else None,
            'smells': [[x, y, k] for (x, y), k in w.smells.items()],
            'why': self.explain(eat, run, sense['touch']), 'events': events, 'new_missions': new, 'score': self.score,
            'missions': [[m, title, how, pts, m in self.done] for m, title, how, pts in MISSIONS],
            'lit': lit.tolist(), 'teach_lit': teach_lit, 'probing': w.probing, 'stims': self.stim, 'log': list(self.log),
            'hunger': round(w.hunger, 3), 'thirst': round(w.thirst, 3), 'protein': round(w.protein_hunger, 3), 'clock': round(w.clock, 2), 'day': w.day, 'night': w.night(),
            'asleep': w.asleep, 'sleep': round(w.pressure, 3), 'keep_awake': w.keep_awake,
            'room': w.room_c, 'mated': w.mated, 'anger': round(w.anger, 3), 'dn1a': round(w.dn1a, 1), 'dn1a_vote': round(w.dn1a_vote(), 3),
            'male': [*w.male['pos'], w.male['heading'], w.singing() > 0, w.ground(w.male['level'])] if w.male else [], 'motor': w.motor or '', 'turning': w.turning or '',
            'head_yaw': round(self.head, 2),                                    # deg, + = to its right (DNp15 R > L)
            # stable names: the charts key on them. A label ending in '%' is a share, not a rate: one decimal,
            # because the Kenyon-cell row lives in 0-5% and whole percent would flatten it to a step.
            'cmds': [[label, round(cmds[k], 1) if label.endswith('%') else round(cmds[k])] for k, _, label in COMMANDS],
            'drugs': self.drug, 'lesions': self.lesion,
            'rec': [[i, str(b.label[i]), round(float(rates[i])), i in muted] for i in self.pins], 'raster': self.raster(rates),
            'latch': self.latch_on, 'wiring': getattr(b, 'wiring', 'published'), 'mind': self.mind_state,
        }

    def track_spread(self, rates):
        """Left vs right: every neuron that fired while only one side's taste neurons were switched on, per side and
        wiring, leaving out those already firing in the 250 ms before taste was switched on (from all off).
        Restarts whenever the side or the wiring changes."""
        fired = np.flatnonzero(rates > 0)
        recent = self.__dict__.setdefault('recent', deque(maxlen=5))
        on = [k for k in ('taste_l', 'taste_r') if self.stim[k] == 'on']
        key = (on[0], getattr(self.b, 'wiring', 'published')) if len(on) == 1 else None
        if on and not getattr(self, 'taste_was_on', False):
            self.spread_before = np.zeros(self.b.n, bool)
            for ix in recent:
                self.spread_before[ix] = True
        self.taste_was_on = bool(on)
        if key != getattr(self, 'spread_key', None):
            self.spread_key, self.spread_mask, self.spread_n = key, np.zeros(self.b.n, bool), 0
        recent.append(fired)
        if key:
            self.spread_mask[fired] = True
            self.spread_mask &= ~self.spread_before
            self.spread_n += 1
            if self.spread_n == 20:                                    # 1 s of brain time
                spread = self.__dict__.setdefault('spread', {})
                spread[key] = int(self.spread_mask.sum())
                side = 'left' if key[0] == 'taste_l' else 'right'
                self.note_event(f'{side} taste, {key[1]} wiring: {spread[key]:,} neurons fired in 1 s')

    def raster(self, rates):
        """Which cells of the last pinned neuron's type fired in this 50 ms: one character per cell."""
        if not self.pins:
            return {}
        t = self.b.label[self.pins[-1]]
        ix = self.b.groups.get(t, np.array([self.pins[-1]]))[:RASTER_MAX]
        return {'type': str(t), 'n': int(len(self.b.groups.get(t, ix))), 'spk': ''.join('1' if rates[i] > 0 else '0' for i in ix)}

    def check_missions(self, events, eat):
        w, got = self.world, []
        tastes = set(w.contact())
        mn9 = all(self.stim[k] == 'off' for k in FEED_STIM)           # its own choice: no feeding switch on
        self.veto_run = self.veto_run + 1 if {'sugar', 'bitter'} <= tastes and eat < FEED_HZ and mn9 and w.hunger > 0.5 else 0
        full = 'sugar' in tastes and 'bitter' not in tastes and w.hunger < 0.25 and eat < FEED_HZ and not w.mouth_blocked and mn9
        self.sated_run = self.__dict__.get('sated_run', 0) + 1 if full else 0
        # feeding latch: 0 -> set by CB4149 -> holds eating with no food and no CB4149 -> reset by DNg98
        st, ph = self.stim, self.__dict__.get('latch_phase', 0)
        was_on, self.latch_prev = self.__dict__.get('latch_prev', False), self.latch_on
        dng98 = st['dng98'] == 'on'
        if dng98 and not self.__dict__.get('dng98_prev'):             # DNg98 just switched on: was the latch holding?
            self.reset_steps = 0 if was_on else None
        elif dng98 and self.__dict__.get('reset_steps') is not None:
            self.reset_steps += 1
        self.dng98_prev = dng98
        muted = getattr(self.b, 'muted', {})
        reset = (dng98 and self.__dict__.get('reset_steps') is not None and self.reset_steps < 20 and not self.latch_on
                 and not any(int(i) in muted for i in self.stim_idx['cb0216']))   # reset by DNg98, not silenced or decayed
        if ph == 0 and self.latch_on and st['cb4149'] == 'on':
            ph, self.latch_run = 1, 0
        elif ph == 1 and st['cb4149'] != 'on':
            self.latch_run = self.latch_run + 1 if self.latch_on and eat >= FEED_HZ and not w.contact() else 0
            ph = 2 if self.latch_run >= 10 else 1 if self.latch_on else 0
        elif ph == 2 and reset:
            ph = 3
        self.latch_phase = ph
        spread = self.__dict__.get('spread', {})
        hit = {
            'feed': w.eaten >= 10, 'scare': 'escape' in events, 'bliss': self.joy >= 0.9,
            'veto': self.veto_run >= 6, 'give_up': 'gave_up' in events,
            'learn_bad': self.values.get('musty', 0) <= -0.2, 'avoid': 'avoid_smell' in events,
            'learn_good': self.values.get('fruity', 0) >= 0.3,
            'opto_jump': 'escape' in events and self.stim['gf'] == 'on' and w.shadow is None,
            'opto_mouth': self.stim['sugar_n'] == 'on' and w.probing and not w.contact(),
            'false_memory': self.values.get('musty', 0) >= 0.2,
            'moonwalk': w.motor == 'back' and self.stim['mdn'] == 'on',
            'circle': w.turns >= 8,
            # the masking branch of lab.overshadow_line: two smells at a lopsided ratio, the quiet one still loud
            # enough to HAVE a memory to lose, and a teaching signal on. Measured unreachable in the shipped
            # scenes (experiments/overshadow.py section (e): 0 of 7,200 chunks of feast), so the mission names
            # the one distance a player can make it from - poison 3 cells from sugar under her feet, any route.
            'overshadow': any(w.teaching()) and (w.smell_pair() or (0, 0, 0, 0))[3] >= OVERSHADOW_MIN_HZ,
            'sleep': w.asleep, 'deprive': w.pressure >= 1.2,
            'serenade': 'escape' in events and self.song > 0 and w.shadow is None and self.stim['gf'] != 'on',
            'sated': self.sated_run >= 5,                         # tasted the sugar and turned it down
            'bad_company': w.male is not None and w.doing.startswith("avoiding the male's cVA"),
            'latch': ph == 3,
            'left_right': any(s == 'taste_l' for s, _ in spread) and ('taste_r', 'published') in spread
                          and any(s == 'taste_r' and wi != 'published' for s, wi in spread),
        }
        for m, title, _, pts in MISSIONS:
            if hit[m] and m not in self.done:
                self.done.add(m)
                self.score += pts
                got.append(title)
        return got

    def note_event(self, text):
        seen = self.__dict__.setdefault('seen', {})
        if self.t - seen.get(text, -99.0) < 3.0:
            return                                                     # the same event at most every 3 s
        seen[text] = self.t
        self.log.appendleft(f'{self.t:.1f}s   {text}')

    def brain_events(self, events, eat, teach, missions):
        w = self.world
        if 'escape' in events:
            self.note_event('giant fiber fired: it jumped away')
        if 'fell_asleep' in events:
            self.note_event(f'fell asleep (sleep need {100 * w.pressure:.0f}%)')
        if 'woke' in events:
            self.note_event('woke up')
        if 'escape' in events and self.song:
            self.note_event('his song drove her escape neuron')
        if 'back' in events:
            self.note_event('MDN fired: it walks backward')
        if 'fwd' in events:
            self.note_event('DNp09 fired: it walks forward')
        if w.turning:
            self.note_event(f'DNa02 imbalance: it turns {w.turning}')
        if w.hunger >= 0.95:
            self.note_event('it is starving')
        if w.eating and not self.was['eating']:
            self.note_event('feeding command (MN9): it starts to eat')
        if 'gave_up' in events:
            self.note_event('frustration: it gave up on the food')
        if 'avoid_smell' in events and 'avoid_smell' not in self.was.get('events', []):
            self.note_event('memory steered it away from a bad smell')
        if 'seek_smell' in events and 'seek_smell' not in self.was.get('events', []):
            self.note_event('memory pulls it toward a good smell')
        # two smells at once and one much quieter: only the louder one is taught, so the note must not claim
        # both (lab.overshadow_line, experiments/overshadow.py). WHICH REASON depends on the rate, and the note
        # carries both branches as the lab line does: above OVERSHADOW_MIN_HZ the quiet smell has a memory to
        # lose and the louder one takes it (the registered prediction); below it, the quiet smell trains to
        # +0.00 ALONE as well, so "beside it" would be false - it is her Kenyon-cell threshold, not masking.
        pair = w.smell_pair()
        smell = ((f'{pair[0]} only - at {pair[3]:.0f} Hz {pair[2]} has Kenyon cells of its own and the louder '
                  f'smell takes them (a PREDICTION of this model)' if pair[3] >= OVERSHADOW_MIN_HZ else
                  f'{pair[0]} only - at {pair[3]:.0f} Hz {pair[2]} is down at her Kenyon-cell threshold and '
                  f'teaches nothing with the louder smell OR without it') if pair
                 else ', '.join(w.odor_levels()) or 'no smell')
        if teach[0] and not self.was['teach'][0]:
            self.note_event(f'added teaching rule (reward): learning ({smell})')
        if teach[1] and not self.was['teach'][1]:
            self.note_event(f'added teaching rule (punishment): learning ({smell})')
        for m in missions:
            self.note_event(f'mission complete: {m}')
        self.was = {'eating': w.eating, 'teach': teach, 'events': events}

    def explain(self, eat, run, touch=0.0):
        w = self.world
        tastes = w.contact()
        out = [f'It is {w.doing}.']
        if w.shadow is not None:
            out.append('A shadow swoops in: its looming detectors drive the escape neuron.')
        if tastes:
            out.append(f'Its feet touch {" and ".join(tastes)}.')
        if eat >= FEED_HZ and w.mouth_blocked and not w.gave_up:
            out.append(f'Its brain says EAT ({eat:.0f} Hz) but its mouth is covered. Frustration {100 * w.frustration:.0f}%.')
        forced = any(self.stim[k] != 'off' for k in FEED_STIM)        # see FEED_STIM: a driven bite is not
        if lc := laced_line(tastes, w.hunger, eat, w.ate == 'bitter', forced):   # the wiring's, and the
            # line says so instead of quoting MN9's own curve at it. Replaced 'The bitter taste cancels
            out.append(lc)                                      # the urge to eat.' - see laced_line
        # ARBITRATION - the standing open item - AND THE ANSWER IS ORDER, NOT SUPPRESSION. THE PRINCIPLE: a
        # RULE's line must never outrank a line the WIRING carries. touch_line's whole point is "this part is
        # not the brain", so it speaks BESIDE the brain's own lines and never instead of them: it goes last of
        # the ones here and suppresses nothing. A first version made it an elif over gut_line and that was
        # backwards - gut_line over GUT_BRAKE_HZ claims a cause the wiring carries, and a rule's disclaimer
        # must not silence it. Checked for real contradiction and there is none: gut_line under GUT_BRAKE_HZ is
        # an ELIMINATION ("that is NOT what stopped it"), over it a claim about the MOUTH, and touch_line is
        # about the LEGS - complementary either way, so both speak. LEFT FOR LATER, because nothing here can
        # do it today: two lines that both claim a CAUSE for the SAME thing. NOTE this screen has no
        # threat_line - that one is the lab screen's (lab.py), where it sits beside gut_line under the same
        # rule; the shadow here is the plain unconditional message near the top of this function.
        # ONE SOURCE OF TRUTH for both screens: they print the same strings (these used to be hand-copied here,
        # with different wording and a different Hz), and each returns '' to say nothing.
        # laced_line and gut_line cannot both speak, but NOT because one gate is `'bitter' in tastes` and
        # the other `'bitter' not in tastes` - that stopped being the reason when laced_line's quiet form was
        # narrowed to `'sugar' in tastes`. What holds now is the call site below: `eat < FEED_HZ` against
        # `w.ate` only being set when the mouth was over the bar, plus `'bitter' not in tastes` for the quiet
        # half. With poison beside salt, brine, yeast or water, NEITHER speaks. So the pair this screen had to
        # trace is laced_line against touch_line, and the rule
        # above settles it unchanged: the legs are not the mouth, touch_line is the RULE's disclaimer, it goes
        # last and suppresses nothing. laced_line keeps the slot the sentence it replaced had.
        if 'bitter' not in tastes and set(tastes) - {'water'} and eat < FEED_HZ and (g := gut_line(w.crop, w.gut_hz(), eat)):
            out.append(g)
        if t := touch_line(touch, self.cmds['back'], self.cmds['left'] - self.cmds['right']):
            out.append(t)
        if w.doing.startswith('avoiding the'):
            out.append('It remembers that smell means pain, so it turns away before touching anything.')
        elif w.doing.startswith('following the'):
            out.append('It remembers that smell means food, so it heads toward it.')
        if self.teach[1]:
            out.append('Added teaching rule (punishment): it is learning the smell around it means pain.')
        elif self.teach[0] and w.odor_levels():
            out.append('Added teaching rule (reward): it is learning the smell around it means food.')
        if w.asleep:
            out.append(f'It is asleep: sleeping flies respond less, so its senses reach the brain at 30%. Sleep need '
                       f'{100 * w.pressure:.0f}%, falling. (Sleep is an added layer; its R2 sleep-drive neurons glow with it.)')
        elif w.pressure > 1.0:
            out.append(f'It is sleep-deprived (sleep need {100 * w.pressure:.0f}%): sluggish, and its senses are dulled.')
        if w.male is not None:
            out.append('A male is courting her (scripted). His wing song reaches her hearing organ and his cVA pheromone '
                       'her antenna. In this model the song excites her escape neuron but never reaches her song-tuned vpoEN cells.'
                       if w.singing() else 'A male is following her (scripted).')
            pc1, vpo = self.rates[self.idx('pC1a')].mean(), self.cmds['vpodn']
            out.append(f'She has mated (an added rule: his sex peptide has silenced her SAG neurons), so her mating-status '
                       f'neurons pC1a fire at {pc1:.0f} Hz and her acceptance neuron DNp37 (vpoDN) at {vpo:.0f} Hz: in real '
                       'flies a mated female is far less receptive.' if w.mated else
                       f'She is a virgin (an added rule: her SAG neurons fire). Through the wiring they drive her '
                       f'mating-status neurons pC1a ({pc1:.0f} Hz) and those her acceptance neuron DNp37 (vpoDN, '
                       f'{vpo:.0f} Hz), which in real flies opens her to mating; here it moves nothing (no nerve cord).')
        # named whenever a smell is present, even with every dopamine row at 0: the quiet case is the one worth saying
        # out loud (the memory then only decays at `recovery`), and gating it on a row firing is what hid it before
        if w.odor_levels():
            firing = ' and '.join(f'{n} ({self.cmds[k]:.0f} Hz)' for k, n in
                                  (('ppl106', 'PPL106'), ('ppl101', 'PPL101')) if self.cmds[k] > 0)
            kc = (f'{firing} answer through the Kenyon cells of her mushroom body, which synapse back onto them'
                  if firing else 'her Kenyon-cell-fed PPL106 and PPL101 stay quiet')
            lh = (f'PPL107 ({self.cmds["ppl107"]:.0f} Hz) is driven straight from the lateral horn'
                  if self.cmds['ppl107'] > 0 else 'PPL107 (lateral horn) is quiet')
            out.append(f'The smell reaches her dopamine neurons through the wiring: {kc}, while {lh}. A taste reaches '
                       'none of them, which is why the teaching signal is an added rule.')
            if not any(self.teach):                  # no reward or punishment: that dopamine is what does the forgetting
                hz = max((self.b.da_hz.get(o, 0.0), ODOR_NAME.get(o, o)) for o in w.odor_levels())
                # .get, not []: brainproc.py enables learning on a caller-supplied subset of the odours, so a
                # smell the fly can meet need not have a memory - and a missing one really does arrive at 0 Hz
                out.append(f'Nothing follows the smell, so the dopamine arriving at the mushroom-body output neurons '
                           f'that hold the {hz[1]} memory ({hz[0]:.1f} Hz per synapse) is what fades it (extinction, '
                           'Felsenberg et al. 2018) — the Hz-to-forgetting conversion is a rule.' if hz[0] >= 0.05 else
                           f'Nothing follows the smell, and no dopamine is arriving at the output neurons that hold '
                           f'the {hz[1]} memory ({hz[0]:.1f} Hz per synapse), so it only decays at its slow recovery '
                           'rate.')
        if w.odor_levels() and self.values and max(abs(v) for v in self.values.values()) > 0.05:
            out.append(f'Her memory is not only in her synapses, it is in her spikes: the MBONs this model marks '
                       f'punishment-fed go quiet (MBON14 {self.cmds["mbon14"]:.0f} Hz, MBON11 '
                       f'{self.cmds["mbon11"]:.0f} Hz, the cell Hige et al. 2015 recorded), and the quiet then '
                       f'SPREADS to MBON06 ({self.cmds["mbon06"]:.0f} Hz), which is not punishment-fed at all but '
                       f'which MBON14 drives (+111 synapses); MBON07 ({self.cmds["mbon07"]:.0f} Hz) and MBON02 '
                       f'({self.cmds["mbon02"]:.0f} Hz) hold up better. Her spike valence index reads '
                       f'{self.cmds["valence"] / 100:+.2f}. In this game 1 s of fruity with punishment takes '
                       'MBON14 about 76 -> 6 Hz, MBON11 22 -> 0 and MBON06 17 -> 0, while MBON02 55 -> 52 barely '
                       'moves and MBON07 28 -> 24, with the index +0.03 -> +0.37 (sim.py self_check, ONE seed and '
                       'one build). Across seeds MBON07 loses about a fifth (experiments/mbon_valence.py, 3 seeds, '
                       '-18/-21/-12%), and that is the figure to trust. So the memory '
                       'is not held in one compartment here: silencing MBON14 on an untrained brain, with nothing '
                       'learned anywhere, reproduces most of the same pattern. Which MBONs the rule depresses is '
                       "this model's own, from each MBON's PAM-vs-PPL1 input share, not a compartment map.")
        if w.odor_levels():
            # APL: the one GABA cell per side the Kenyon cells excite and that inhibits them straight back
            # (KC -> APL +116,878 synapses, APL -> KC -98,654). experiments/apl_sparse.py: over 1 s at 150 Hz
            # silencing it takes the fruity KC share from 7.3% to 24.6%; in the game's own 50 ms chunks on a smell
            # gradient it is 3.8% -> 14.9% (sim.self_check), so the game quotes its own figure, not the 3.4x.
            if self.lesion['mb']:
                out.append('Her Kenyon cells are lesioned, so her mushroom body answers the smell with nothing at '
                           'all: APL, the GABA cell they drive, has nothing to brake.')
            else:
                out.append(f'{self.cmds["kc_share"]:.1f}% of her Kenyon cells are firing: her mushroom body answers '
                           + (f'the smell sparsely because APL, its one GABA cell per side, fires back at '
                              f'{self.cmds["apl"]:.0f} Hz. Sparse means two smells barely overlap, so a memory of '
                              'one does not poison the other.' if not self.lesion['apl'] else
                              'the smell with no brake: you have silenced APL, so about four times as many Kenyon '
                              'cells fire (3.8% -> 14.9% in the self-check) and a memory of one smell spills onto '
                              'the next. It spills because more Kenyon cells fire, not because APL guards memories: '
                              'a stronger smell with APL intact spills as far at the same Kenyon-cell share '
                              '(experiments/apl_sparse.py).'))
        if w.anger:
            # a chart row is a 50 ms spike count, so below about anger 0.4 these read 0 in most chunks: name every row,
            # the quiet ones as quiet (the discipline the musty-dopamine line above uses), never silently dropped
            now = ', '.join(f'{n} {self.cmds[k]:.0f} Hz' if self.cmds[k] > 0 else f'{n} quiet' for k, n in
                            (('pc1d', 'pC1d'), ('aipg1', 'aIPg1'), ('dna11', 'DNa11'))) + ' in this 50 ms'
            out.append(f'She is provoked (anger {100 * w.anger:.0f}%, an added rule: nothing in the wiring is angry, '
                       'and the drive ignores sleep, as her mating status does). Her pC1d drive her aIPg aggression '
                       f'neurons and DNa11 through the wiring, {now}; aIPg1 wires back onto pC1d. Real flies keep '
                       'fighting for tens of seconds after aIPg is switched off, but this loop holds nothing past '
                       '100 ms, so the anger that lasts here is the decay, not the wiring. There is no rival to '
                       'fight, and DNa11 moves nothing (no nerve cord).')
        if w.motor == 'back':
            out.append('Its moonwalker neurons (MDN) fire: in real flies they reverse the legs and it backs away.')
        elif w.motor == 'fwd':
            out.append('DNp09 fires: the game reads it as forward walking, which is half of what it does - in '
                       'real flies the same neuron drives running AND freezing, depending on how fast she is '
                       'already moving (Zacarias et al. 2018).')
        if w.turning:
            out.append(f'Its {w.turning} DNa02 fires harder than the other: real flies turn toward the stronger side.')
        if 'sugar' in tastes and w.hunger < 0.3:
            out.append(f'It is full (hunger {100 * w.hunger:.0f}%): its sugar neurons barely answer (hunger is an added '
                       'rule: it scales how strongly its sugar neurons answer).')
        elif w.hunger > 0.9:
            out.append('It is starving: hunger makes its sugar neurons more sensitive and bitter ones less (an added rule).')
        air = w.temp_levels()
        felt = [f'{kind}{" air" if kind in ("moist", "dry") else ""} '
                + (f'on its {"left" if l > r else "right"} antenna' if abs(l - r) > 0.05 else 'on both antennae')
                for kind, (l, r) in air.items()]
        if felt:
            out.append(f'It feels {" and ".join(felt)}: these antennal receptors reach DNb05'
                       + (', and moist air its DNp44' if 'moist' in air and self.cmds['humid'] > 0 else '')
                       + ', but in this model nothing leads from there to its legs.'
                       + (' The air is dry, so thirst rises twice as fast: an added rule, the wiring does not reach thirst.'
                          if w.dry_air() else ''))
        l, r = self.cmds['ocelli_l'], self.cmds['ocelli_r']
        if l > 0 or r > 0:
            out.append(('Its left ocellus' if l > 2 * r else 'Its right ocellus' if r > 2 * l else 'Its ocelli')
                       + ' darkened (dimming drives the ocelli: an added rule). Through the wiring the ocellar receptors '
                       f'drive DNp28 ({l:.0f} Hz left, {r:.0f} right), which in real flies helps right the head and body, '
                       'but in this model it reaches none of the neurons that move it.')
        if w.mote is not None:
            l, r = self.cmds['lc10d_l'], self.cmds['lc10d_r']
            out.append(f'A small object is {"to her left" if l > r + 1 else "to her right" if r > l + 1 else "dead ahead"}: '
                       f'its bearing drives her LC10d object cells ({l:.0f} Hz left, {r:.0f} right) by a rule, not by what '
                       'her eyes see (nothing in the facet stream reaches LC10). The steering after that is wiring, and '
                       'it works: in this game, a mote out to her left reads LC10d 148/45 Hz and DNa02 170/0 Hz, out to '
                       'her right 45/146 and 6/60 (sim.py self_check) - toward the object either way, far harder to the '
                       'left. No LC10d synapse touches DNa02: the route runs through the anterior optic tubercle, and no '
                       'single relay in it carries the signal (experiments/fixation.py).')
        if w.goal is not None:
            l, r = self.cmds['pfl3_l'], self.cmds['pfl3_r']
            err = math.degrees(w.goal_err())
            out.append(f'She is holding a goal heading, {abs(err):.0f} degrees {"to her right" if err > 0 else "to her left"}'
                       + (' - near enough that her PFL3 are silent' if w.goal_hz() == (0.0, 0.0) else
                          f': the error drives her PFL3 ({l:.0f} Hz left, {r:.0f} right)') + '. The goal and that map '
                       'are a RULE - nothing in this connectome can set a goal (EPG at 150 Hz leaves PFL3 at 1.9 Hz '
                       'and carries no heading; Delta7 is why) - but everything after PFL3 is wiring, and it is '
                       'crossed: PFL3 on one side drives the OTHER side\'s DNa02 (+258 and +238 synapses, both '
                       'ipsilateral edges 0). In this game a goal 90 degrees out to her left reads PFL3 0/80 Hz and '
                       'DNa02 172/0, out to her right 76/0 and 0/136 - 21% apart, and a fruity patch beside her left '
                       'that pulls DNa02 left-minus-right to +26 Hz reads -82 with a goal the other way (sim.py '
                       'self_check). That makes it the most even-handed steering she has, where object fixation is '
                       '1.7x lopsided and a smell turns her left whichever side it is on - but it does not beat '
                       'everything: the mote at the game\'s own dose still wins (+127 Hz, which a 75 Hz goal only '
                       'pulls back to +75; experiments/goal_steer.py, 8 seeds).')
            out.append(f'The further she faces from that goal, the harder she turns: her PFL2 are at '
                       f'{self.cmds["pfl2"]:.0f} Hz, zero on course and {GAIN_HZ:.0f} facing exactly away. ANOTHER '
                       'RULE - the same bearing error, mapped by (1 - cos) instead of sine - and like PFL3 nothing '
                       'in this connectome sets it. PFL2 names no direction: both sides carry the same rate, which '
                       'is why it has one row and not two, and driven alone at 150 Hz it raises BOTH DNa02 sides '
                       'over TURN_HZ (68 and 92 Hz, 25% apart at that dose and 33% at the worst seed - a gain '
                       'with a slight right lean, not a second steering signal; the lean is about the size this '
                       'model gives any bilateral central drive). Added to the goal it leaves PFL3\'s direction '
                       'alone and makes it bite harder: a goal 90 degrees out to her right takes DNa02 from 90 Hz '
                       'to 116 in the experiment (experiments/goal_gain.py, 8 seeds - the contralateral side wins '
                       'in 8/8 at every bearing error and rises at every one), and reads 136 Hz here. '
                       'FACING EXACTLY AWAY, PFL2 RAISES HER TURN BY ABOUT 60% IN THIS GAME - and does not '
                       'rescue it: '
                       'silence PFL2 there and she still turns +64 Hz, at or over TURN_HZ in 8 of 8 brain seeds, '
                       'against +104 with it (sim.py self_check, a paired control in one world). In the '
                       'experiment\'s colder setup PFL3 alone leaves her under the threshold and PFL2 carries '
                       'her over. That does not transfer, and not because the quiet side rises: silence PFL2 here '
                       'and it reads 0 Hz too, the same floor. It is the side that IS firing that the game lifts '
                       'past the threshold before PFL2 adds anything. '
                       'WHAT SHE DOES NOT DO IS BACK UP - BY ABOUT 2 Hz. PFL2\'s +153 synapses onto MDN (the '
                       f'moonwalker neurons) reach {self.cmds["back"]:.0f} Hz here against the {CMD_HZ:.0f} Hz '
                       'her legs need; a fresh game facing exactly away reads 27.4 Hz over 8 brain seeds and 30.5 '
                       'on one of them, which is over, so on that seed she DOES reverse. Measured and left alone '
                       'rather than tuned.')
        if 'bitter' in tastes and self.dnp42_ago * CHUNK_MS <= 500:      # fired within the last ~0.5 s
            out.append(f'Its bitter neurons drive DNp42 ({self.cmds["bitter_dn"]:.0f} Hz now), a descending neuron sugar, salt '
                       'and water never drive. What DNp42 makes the body do is unknown, and the model has no nerve cord, '
                       'so it moves nothing.')
        alarm = self.rates[self.idx('LB1e')].mean()
        if alarm > 0:
            out.append(f'Strong salt: besides its low-salt cells (LB3b) its salt-alarm cells fire (LB1e, {alarm:.0f} Hz), '
                       'the taste cells FlyWire labels glutamate, our candidate for the Ppk23-glut cells real flies use to refuse '
                       'high salt. Through the wiring they '
                       + ('silence its feeding neuron (MN9): it will not eat here.' if eat < 2 else
                          f'hold its feeding neuron (MN9) at {eat:.0f} Hz, below what it needs to eat.' if eat < FEED_HZ else
                          f'dim its feeding neuron (MN9 {eat:.0f} Hz), but not enough to stop it.'))
        if 'yeast' in tastes:
            pegs = self.rates[self.idx('claw_tpGRN')].mean()
            out.append(f'Protein hunger {100 * w.protein_hunger:.0f}% sets how hard its taste-peg cells fire on yeast (an added '
                       f'rule after Steck et al. 2018; {pegs:.0f} Hz now). Through the wiring a weak sugar signal and the pegs '
                       'together ' + (f'drive its feeding neuron (MN9) to {eat:.0f} Hz: it eats.' if eat >= FEED_HZ
                                             else f'leave its feeding neuron (MN9) at {eat:.0f} Hz: it only tastes.'))
        vote = w.dn1a_vote()
        if abs(vote) > 0.03:
            out.append(f'Its DN1a clock neurons fire at {w.dn1a:.0f} Hz, ' + (
                'above their tonic rate, driven by warmth through the wiring: in the morning that keeps it awake'
                if vote > 0 else 'below their tonic rate, quieted by cold through the wiring: in the morning that '
                'makes it sleepier') + f' (an added link: {100 * abs(vote):.0f}% of sleep need).')
        if tastes == ['water']:
            out.append(f'Thirst {100 * w.thirst:.0f}% sets how hard its water taste neurons fire (an added rule). '
                       + ('Through the wiring they drive its feeding neuron (MN9): it drinks.' if eat >= FEED_HZ else
                          'At this thirst they stay below what its feeding neuron (MN9) needs, so it does not drink.'))
        if len(out) == 1:
            out.append(self.note)
        return ' '.join(out)


def self_check():
    """Run a few seconds of the real brain: sugar -> eat -> 'feed' mission."""
    from fastbrain import FastBrain, _seed
    random.seed(1)                       # the lab world rolls stdlib dice (take-offs, turns, spots): same run every time
    b = FastBrain(seed=3, fix_smell=True, wiring='il3LN6')
    b.enable_learning(ODOR_ORNS, rate=0.15)
    s = Sim(b)
    s.command({'cmd': 'action', 'name': 'sugar'})
    for _ in range(60):
        st = s.step()
    assert st['eat'] >= 0 and 'feed' in s.done and st['joy'] > 0.3, (st['eat'], s.done, st['joy'])
    s.command({'cmd': 'scene', 'name': 'roam'})
    s.command({'cmd': 'action', 'name': 'scare'})
    for _ in range(30):
        st = s.step()
    assert 'scare' in s.done, s.done
    s.command({'cmd': 'scene', 'name': 'roam'})
    s.command({'cmd': 'stim', 'name': 'gf', 'mode': 'on'})            # escape neuron on: jumps, no threat
    for _ in range(20):
        st = s.step()
    assert 'opto_jump' in s.done, ('opto', s.done, st['run'])
    s.command({'cmd': 'stim', 'name': 'gf', 'mode': 'on'})            # off again
    s.command({'cmd': 'stim', 'name': 'mn9', 'mode': 'silenced'})     # silence the feeding neuron
    s.command({'cmd': 'action', 'name': 'sugar'})
    for _ in range(30):
        st = s.step()
    assert st['eat'] < 20 and not st['eating'], ('silenced MN9 still eats', st['eat'])
    s.command({'cmd': 'stim', 'name': 'mn9', 'mode': 'silenced'})     # back to normal
    s.command({'cmd': 'scene', 'name': 'roam'})
    s.command({'cmd': 'stim', 'name': 'mdn', 'mode': 'on'})
    for _ in range(10):
        st = s.step()
    assert 'moonwalk' in s.done, ('moonwalk', st['cmds'])
    s.command({'cmd': 'stim', 'name': 'mdn', 'mode': 'on'})
    s.command({'cmd': 'stim', 'name': 'dna02_l', 'mode': 'on'})
    for _ in range(40):
        st = s.step()
    assert 'circle' in s.done, ('circle', st['cmds'], s.world.turns)
    s.command({'cmd': 'stim', 'name': 'dna02_l', 'mode': 'on'})
    s.command({'cmd': 'scene', 'name': 'roam'})
    s.world.hunger = 0.05                                             # a full fly on sugar
    s.command({'cmd': 'action', 'name': 'sugar'})
    for _ in range(30):
        st = s.step()
    print('full fly on sugar: MN9', st['eat'], 'Hz, eating', st['eating'])
    s.command({'cmd': 'scene', 'name': 'roam'})
    fx, fy = s.world.fly
    s.world.heading = 0                                               # facing east: north (y - 1) is its left
    s.command({'cmd': 'place', 'x': fx, 'y': fy - 2 if fy >= 2 else fy + 2, 'kind': 'heat'})   # on the map, either side
    for _ in range(10):
        # held beside it. Before lab.ESCAPE_MS a lamp here made it jump off now and then: single-chunk counting noise
        # (DNp01 ~15 Hz from the wiring, 3 spikes in 50 ms), not a real escape; the 100 ms readout ends that
        s.world.fly, s.world.heading, s.world.walking = (fx, fy), 0, False
        st = s.step()
    l = s.rates[s.idx('TRN_VP2@left')].mean()
    r = s.rates[s.idx('TRN_VP2@right')].mean()
    lv = s.world.temp_levels()['heat']                               # it may have moved: check against what it feels now
    assert (l > r) == (lv[0] > lv[1]) and st['temps'], ('heat side', l, r, lv, st['run'], s.world.fly)
    print(f'heat beside it: VP2 left {l:.0f} Hz, right {r:.0f} Hz;', dict(st['cmds'])['heat/humidity (DNb05)'], 'Hz DNb05')
    s.command({'cmd': 'scene', 'name': 'roam'})                       # a damp patch on its left: moist cells, its side only
    s.command({'cmd': 'place', 'x': fx, 'y': fy - 2 if fy >= 2 else fy + 2, 'kind': 'moist'})
    for _ in range(10):
        s.world.fly, s.world.heading, s.world.walking = (fx, fy), 0, False
        st = s.step()
    lv = s.world.temp_levels()['moist']
    l, r = (s.rates[s.idx('DNb05@' + k)].mean() for k in ('left', 'right'))
    assert lv[0] > lv[1] and l > r + 20, ('moist DNb05 side', l, r, lv)   # held: the patch is on its left
    print(f'damp patch beside it: DNb05 {l:.0f} Hz left, {r:.0f} Hz right; DNp44', dict(st['cmds'])['moist air (DNp44)'], 'Hz')
    for bad in ({'kind': ['x'], 'x': 1, 'y': 1}, {'kind': 'rock', 'x': 'a', 'y': 1}, {'kind': 'rock', 'y': 1},
                {'kind': 'rock', 'x': float('nan'), 'y': 1}, {'kind': 'sugar', 'x': 1, 'y': 1, 'level': 99}):
        s.command(dict(bad, cmd='place'))                             # malformed place commands are ignored
    s.command({'cmd': 'scene', 'name': 'roam'})                       # a vinegar drop on its left: each antenna's
    s.command({'cmd': 'place', 'x': fx, 'y': fy - 2 if fy >= 2 else fy + 2, 'kind': 'vinegar'})   # ORNs on their own
    s.world.fly, s.world.heading, s.world.walking = (fx, fy), 0, False
    lv = s.world.odor_sides()['vinegar']                              # what it smells as this step starts
    s.step()
    l, r = (s.b.last_r[s.b.slices['ORN_DP1m@' + k]].mean() for k in ('left', 'right'))
    assert l != r and (l > r) == (lv[0] > lv[1]) and abs(l / r - lv[0] / lv[1]) < 1e-6, ('smell side', l, r, lv)
    print(f'vinegar beside it: DP1m ORNs driven at {l:.1f} Hz left, {r:.1f} Hz right')
    info = s.inspect(int(s.b.groups['MN9'][0]))
    assert info['label'] == 'MN9' and info['in'], info
    print('inspect MN9:', info['nt'], info['class'], 'inputs', info['in'][:3])
    # sleep: keep it awake past 120%, then let it sleep
    s.command({'cmd': 'scene', 'name': 'roam'})
    s.world.walking = False
    s.world.pressure = 1.19
    s.command({'cmd': 'action', 'name': 'awake'})
    for _ in range(40):
        st = s.step()
    assert 'deprive' in s.done and not st['asleep'], ('deprive', st['sleep'], st['doing'])
    s.command({'cmd': 'action', 'name': 'awake'})
    for _ in range(40):
        st = s.step()
    assert 'sleep' in s.done and st['asleep'], ('sleep', st['sleep'], st['doing'])
    s.world.asleep, s.world.pressure = False, 0.2
    # the male: his song reaches her hearing organ
    s.command({'cmd': 'action', 'name': 'male'})
    jo = 0.0
    for _ in range(10):
        s.world.male['pos'] = (s.world.fly[0] + 1, s.world.fly[1])     # right beside her (she may jump away)
        st = s.step()
        jo = max(jo, max(b.type_rate(s.rates, t) for t in s.stim_types['sound_n']))
    print('male singing:', st['male'], 'hearing organ', round(jo), 'Hz, escape', st['run'], 'Hz')
    assert st['male'] and jo > 0, (st['male'], jo)
    print('serenade mission:', 'serenade' in s.done)
    vote, says = {}, {}                                               # virgin vs mated: SAG -> pC1a -> DNp37, wiring
    for mated in (False, True):
        s.world.mated = mated
        hz = np.mean([(s.step(), [s.rates[s.idx('pC1a')].mean(), s.cmds['vpodn']])[1] for _ in range(20)][5:], 0)
        vote[mated], says[mated] = hz, s.explain(0, 0)
    assert vote[False][0] > 10 > vote[True][0] + 8 and vote[False][1] > vote[True][1] + 5, vote
    assert 'She is a virgin' in says[False] and 'She has mated' in says[True], (says[False], says[True])
    print(f'virgin: pC1a {vote[False][0]:.0f} Hz, DNp37 {vote[False][1]:.0f}; mated: pC1a {vote[True][0]:.0f}, DNp37 {vote[True][1]:.0f}')
    s.world.mated = False
    s.command({'cmd': 'action', 'name': 'male'})
    # dopamine answers a smell but no taste (experiments/dan_odour.py): sugar leaves every DAN row at 0, fruity drives PPL106
    s.command({'cmd': 'scene', 'name': 'roam'})
    s.world.walking = False
    s.command({'cmd': 'stim', 'name': 'sugar_n', 'mode': 'on'})
    taste = max((s.step(), max(s.cmds[k] for k in DAN_ROWS))[1] for _ in range(6))
    s.command({'cmd': 'stim', 'name': 'sugar_n', 'mode': 'on'})
    s.command({'cmd': 'stim', 'name': 'fruity_n', 'mode': 'on'})
    smell = max((s.step(), s.cmds['ppl106'])[1] for _ in range(8))
    s.command({'cmd': 'stim', 'name': 'fruity_n', 'mode': 'on'})
    assert taste == 0 and smell >= 20, ('dopamine on taste/smell', taste, smell)
    print(f'sugar taste: every dopamine row 0 Hz; fruity smell: PPL106 {smell:.0f} Hz (through the Kenyon cells)')
    s.world.smells[s.world.fly] = 'musty'       # musty drives PPL107 alone: explain() must not claim the KC route too
    # READ OVER A WINDOW, not one 50 ms chunk, AND CHECK explain() ON EVERY CHUNK OF IT. Re-measured on this tree:
    # over 40 chunks from a clean start PPL107 fires in 29 of them (mean 37.2 Hz, peak 80) while PPL106 and PPL101
    # manage ONE spike each, in one chunk apiece (mean 0.5 Hz) - the comment here used to say "0 in 40 of 40" and
    # "PPL107 in 12-17", and the print rounded 0.5 Hz to 0. A SINGLE chunk is a coin toss either way, which is how
    # the old assert passed on the draw at chunk 10. The dopamine claim is judged on the means. explain() is judged
    # on all 40, because on one chunk it can pass with every row silent and nothing checked at all.
    dan, named = {k: [] for k in DAN_ROWS}, 0
    for _ in range(40):
        s.step()
        for k in DAN_ROWS:
            dan[k].append(s.cmds[k])
        says = s.explain(0, 0)         # pure: it draws no randomness and writes no state, so 40 reads cost nothing
        for k, n in (('ppl107', 'PPL107'), ('ppl106', 'PPL106'), ('ppl101', 'PPL101')):
            assert (f'{n} ({s.cmds[k]:.0f} Hz)' in says) == (s.cmds[k] > 0), (k, s.cmds[k], says)
        named += f'PPL107 ({s.cmds["ppl107"]:.0f} Hz)' in says
    mean = {k: float(np.mean(v)) for k, v in dan.items()}
    assert mean['ppl107'] > 20 and max(mean['ppl106'], mean['ppl101']) < 2, mean
    assert named >= 20, (named, 'and explain() must have had PPL107 to name in most of them, or it checked nothing')
    # and the forgetting line quotes the dopamine really arriving at musty's own MBONs; a row reading 0.0 Hz there must
    # be named as quiet, never dressed up as a drive (the standing defect: musty dopamine, aggression twice)
    da = s.b.da_hz['musty']
    assert f'the musty memory ({da:.1f} Hz per synapse)' in says and ('no dopamine is arriving' in says) == (da < 0.05), \
        (s.b.da_hz, says)
    s.world.smells.clear()
    print(f'musty smell: PPL107 fired in {sum(1 for x in dan["ppl107"] if x)} of 40 chunks, mean '
          f'{mean["ppl107"]:.1f} Hz, against PPL106 {mean["ppl106"]:.1f} and PPL101 {mean["ppl101"]:.1f} (one '
          f'spike each, not none), and explain() named exactly the rows that fired in every one of the 40')
    print(f'extinction dopamine at musty\'s own output neurons {da:.2f} Hz per synapse')
    # aggression: provoking her drives pC1d (a rule) and the wiring carries it to aIPg1 and DNa11; with anger gone the
    # loop keeps nothing (experiments/aggression.py (d)), which is why the lasting part is lab.ANGER_SECONDS, not wiring
    assert all(s.command(bad) is None for bad in ([], 5, 'x', None)), 'non-object JSON must not reach command()'
    import json                 # the other half of that trust boundary, which never reaches command() at all:
    import server               # json.loads raises RecursionError (a RuntimeError) on deeply nested input, and
    try:                        # unless server.BAD_COMMAND lists it, it escapes serve() and kills the server
        json.loads('[' * 100000)
        raise AssertionError('deeply nested JSON parsed without raising: this check no longer tests anything')
    except server.BAD_COMMAND:
        pass
    for bad in ({'cmd': 'lesion', 'i': 10 ** 9}, {'cmd': 'inspect', 'i': -1}, {'cmd': 'pin', 'i': s.b.n},
                {'cmd': 'pin', 'i': float('inf')}, {'cmd': 'lesion', 'i': float('nan')}):
        try:                            # out of range must raise ValueError, which serve() ignores, not IndexError
            s.command(bad); raise AssertionError(('an out-of-range neuron index was accepted', bad))
        except ValueError:
            pass
    s.command({'cmd': 'action', 'name': 'provoke'})
    peak = dict.fromkeys(('pc1d', 'aipg1', 'dna11'), 0.0)
    for _ in range(10):
        s.step()
        peak = {k: max(v, s.cmds[k]) for k, v in peak.items()}
    says = s.explain(0, 0)
    s.world.anger = 0.0
    s.step()                                                          # the chunk the last spikes still land in
    # 20 IS THE TIGHTEST BAR THAT HOLDS, AND IT IS NOT "one spike": MEASURED ON THIS TREE, because the previous
    # comment got the arithmetic wrong. s.cmds is a GROUP MEAN over the chunk, so on the 2-cell rows pc1d and
    # DNa11 a reading of 20 Hz is BOTH cells firing once, and on 7-cell aIPg1 (=CB2131) the same 20 would permit
    # all seven - which is exactly what this clause forbids, and why aIPg1 carries its own `== 0` below instead
    # of leaning on the group bound. Over the four chunks after anger is removed this tree reads pc1d 0/20/0/10
    # and DNa11 0/20/0/20 with aIPg1 0/0/0/0, so the old `quiet == 0` is simply false here; shortening the musty
    # window above from 40 chunks back to 10 only moves it to pc1d 10/0/0/10, still not 0, so that bar was a draw
    # on both trees. This is LOOSER than the 10 Hz in experiments/aggression.py (d), which is measured on its own
    # scene and window; what the clause needs and what is checked here is that nothing SUSTAINS and that the cell
    # which would hold the anger, aIPg1, never fires at all.
    after = [(s.step(), {k: s.cmds[k] for k in peak})[1] for _ in range(4)]
    quiet = max(max(d.values()) for d in after)
    aipg = max(d['aipg1'] for d in after)          # item 19's own invariant, kept beside main's: aIPg1
    # is the cell that would HOLD the anger, it is sparse, and it fires only while pC1d drives it. The
    # background described above is on pC1d and DNa11, which a never-provoked control has shown at 30 Hz -
    # so the bound belongs on all three and the zero belongs on aIPg1 alone.
    assert peak['pc1d'] > 30 and peak['aipg1'] > 0 and peak['dna11'] > 0 and quiet <= 20 and aipg == 0, \
        (peak, quiet, aipg)
    assert 'She is provoked' in says and 'holds nothing past 100 ms' in says, says
    print(f'provoked: pC1d {peak["pc1d"]:.0f} Hz -> aIPg1 {peak["aipg1"]:.0f} Hz, DNa11 {peak["dna11"]:.0f} Hz; '
          f'anger back to 0 -> aIPg1 exactly {aipg:.0f} Hz and the group mean of all three at or under '
          f'{quiet:.0f} Hz from the second chunk on - both of two cells firing once in a 50 ms chunk, not one '
          f'(the loop sustains nothing)')
    print('explain() on the aggression rows: ' + says[says.index('She is provoked'):][:120] + '...')
    # drugs: picrotoxin removes most inhibition, so the same stimulus spreads much further
    s.command({'cmd': 'scene', 'name': 'roam'})
    s.world.walking = False
    s.command({'cmd': 'stim', 'name': 'sugar_n', 'mode': 'on'})
    calm = np.mean([(s.step(), int((s.rates > 0).sum()))[1] for _ in range(10)])
    s.command({'cmd': 'drug', 'name': 'seizure'})
    t0 = time.perf_counter()
    wild = np.mean([(s.step(), int((s.rates > 0).sum()))[1] for _ in range(10)])
    print(f'picrotoxin: {calm:.0f} -> {wild:.0f} neurons firing per 50 ms; {(time.perf_counter() - t0) / 10 * 1000:.0f} ms per step')
    assert wild > 1.5 * calm, (calm, wild)
    s.command({'cmd': 'drug', 'name': 'seizure'})
    s.command({'cmd': 'stim', 'name': 'sugar_n', 'mode': 'on'})
    # lesion: no Kenyon cells, no learning
    s.b.forget()
    s.command({'cmd': 'lesion_region', 'name': 'mb'})
    s.command({'cmd': 'stim', 'name': 'fruity_n', 'mode': 'on'})
    s.command({'cmd': 'stim', 'name': 'reward', 'mode': 'on'})
    for _ in range(20):
        st = s.step()
    assert abs(st['values'].get('fruity', 0)) < 0.05, ('learned without a mushroom body', st['values'])
    s.command({'cmd': 'lesion_region', 'name': 'mb'})
    s.command({'cmd': 'stim', 'name': 'reward', 'mode': 'on'})
    s.command({'cmd': 'stim', 'name': 'fruity_n', 'mode': 'on'})
    # the new smells: vinegar paired with reward is learned as good, and only vinegar
    s.b.forget()
    s.command({'cmd': 'stim', 'name': 'vinegar_n', 'mode': 'on'})
    s.command({'cmd': 'stim', 'name': 'reward', 'mode': 'on'})
    for _ in range(20):
        st = s.step()
    print('learned values after vinegar + reward:', st['values'])
    v = st['values']                                  # fruity shares 17 Kenyon cells with vinegar, so it generalises a bit
    assert v['vinegar'] >= 0.2 and v['vinegar'] > 3 * max(abs(v['musty']), abs(v['cva'])), v
    s.command({'cmd': 'stim', 'name': 'reward', 'mode': 'on'})
    s.command({'cmd': 'stim', 'name': 'vinegar_n', 'mode': 'on'})
    s.b.forget()
    # the memory in her spikes: punishing fruity silences the punishment-fed MBONs, and the quiet spreads from
    # MBON14 to the MBONs it drives (experiments/mbon_valence.py; clause (e) there shows silencing MBON14 on an
    # untrained brain does most of the same). NB: b.probe() swaps the learned weights for w0, so it is blind to this.
    # The bands below also pin the figures explain() quotes, so drift can't leave the player-facing line lying.
    s.command({'cmd': 'stim', 'name': 'fruity_n', 'mode': 'on'})
    rows = MBON_ROWS
    for _ in range(6):
        s.step()
    pre = {k: np.mean([(s.step(), s.cmds[k])[1] for _ in range(6)]) for k in rows}
    s.command({'cmd': 'stim', 'name': 'punish', 'mode': 'on'})
    for _ in range(20):
        s.step()
    s.command({'cmd': 'stim', 'name': 'punish', 'mode': 'on'})
    post = {k: np.mean([(s.step(), s.cmds[k])[1] for _ in range(6)]) for k in rows}
    print('fruity + punish, MBON rows (Hz, valence index x100): '
          + ', '.join(f'{k} {pre[k]:.0f} -> {post[k]:.0f}' for k in rows))
    # MBON06's clause is RELATIVE TO MBON02, not an absolute fraction. An absolute one ("down 65%") was fitted to
    # whatever the last build happened to read and had 6% headroom left; the claim it stands for is comparative -
    # MBON06 goes down WITH MBON14 although it is not punishment-fed, where MBON02 does not - so it is written
    # that way and survives the next live_start change. 0.33 against 1.02 on this build, 0.13 against 1.04 on the
    # one before. experiments/mbon_valence.py reads the same comparison on 3 seeds of its own.
    assert post['mbon14'] <= 0.2 * pre['mbon14'] and post['mbon11'] <= 2 \
        and abs(post['mbon02'] - pre['mbon02']) <= 0.25 * pre['mbon02'] \
        and post['mbon06'] / pre['mbon06'] < 0.5 * post['mbon02'] / pre['mbon02'] \
        and post['valence'] - pre['valence'] >= 30, (pre, post)
    # the numbers explain() quotes, within a band: if these drift the player-facing sentence must be rewritten
    # Re-transcribed 2026-12-25 when PFL3 joined the driven types (the goal heading). NOT because PFL3 does
    # anything here: it is the live_start TARGET ARRAY itself. Adding ANY type reorders the Poisson draws and
    # zeroes that type's refractory period, and a learning read that depends on spike coincidences moves with it -
    # substituting FC2C, which nothing in the game ever drives, shifts these same rows just as far (MBON06
    # 6.7 -> 0.0, MBON07 35.8 -> 24.2), and removing GOAL_TYPE restores the old figures exactly. Nothing about the
    # memory rule changed - the relational asserts above all held - but the figures the player reads are per-build
    # and had to be measured again.
    # Re-transcribed AGAIN 2026-12-25 when GAIN_TYPE (PFL2, the turning gain) joined them, and the same control was
    # run: take GAIN_TYPE back out of live_start and these rows return to 72 -> 6, 25 -> 0, 15 -> 2, 34 -> 23,
    # 55 -> 57 exactly. Same target-array effect, nothing to do with PFL2, which is 0 Hz in every run here. One
    # assert moved with it and was then rewritten scale-free (above): MBON06's drop is 10 -> 3.3 on this build
    # against 15 -> 2 on the last, which left "down by at least 65%" with 6% headroom - a threshold fitted to one
    # build. The memory claim is unchanged; MBON06 is still driven down with MBON14 without being punishment-fed.
    # Re-transcribed a THIRD time merging main (the gut: item 31). THE CAUSE NAMED HERE USED TO BE WRONG -
    # it said "feeding changed on main's side and the chain that reaches here with it", which is not what
    # moves these rows. Both controls, run on the current tree: take the 79 ENS cells back out of
    # live_start's target array (the SAME target-array effect as PFL3 and PFL2 above, nothing to do with
    # what the gut does) and these rows go 75.8 -> 68.3, 21.7 -> 16.7, 16.7 -> 11.7, 27.5 -> 34.2; put the
    # musty window 14 lines up back to the 10 chunks it was before this same commit lengthened it to 40 and
    # they go 75.8 -> 71.7, 21.7 -> 8.3, 27.5 -> 33.3, valence 3.2 -> -3.0. So it is the target array plus
    # ~30 extra simulated chunks, both bookkeeping, and NOT a change in how she feeds.
    # Re-transcribed a FOURTH time merging main again, where the gut met item 20's dopamine-driven
    # extinction (PR #8). Extinction is ACTIVE during these untrained reads, so it moves them on its own -
    # main measured MBON11 18 -> 27 Hz from that change alone. Same rule as the three times above: the
    # relational asserts are the claim, these are the figures the player reads, and they are re-measured
    # from the merged tree. Neither side's numbers are right here - main's were read without PFL3/PFL2 in
    # live_start and this branch's without extinction.
    quoted = {'mbon14': (76, 6), 'mbon11': (22, 0), 'mbon06': (17, 0), 'mbon07': (28, 24), 'mbon02': (55, 52),
              'valence': (3, 37)}
    assert all(abs(pre[k] - q0) <= max(3, 0.15 * abs(q0)) and abs(post[k] - q1) <= max(3, 0.15 * abs(q1))
               for k, (q0, q1) in quoted.items()), ('explain() quotes figures the game no longer makes', pre, post)
    s.world.smells[s.world.fly] = 'fruity'            # explain() names the MBON rows only with a smell in the air
    s.step()
    assert 'in her spikes' in s.explain(0, 0), s.explain(0, 0)
    s.world.smells.clear()
    s.command({'cmd': 'stim', 'name': 'fruity_n', 'mode': 'on'})
    s.b.forget()
    # recording
    s.command({'cmd': 'pin', 'i': int(s.b.groups['MN9'][0])})
    for _ in range(5):
        st = s.step()
    assert st['rec'] and st['raster']['spk'], st['rec']
    print('recording:', st['rec'], st['raster'])
    print('log:', st['log'][:4])
    # silenced electrode: shows 'silenced', and the CSV says so instead of 0 Hz
    mn9 = int(s.b.groups['MN9'][0])
    s.command({'cmd': 'lesion', 'i': mn9})
    st = s.step()
    assert st['rec'][0][3] and s.rec[-1][1][mn9] == 'silenced', st['rec']
    s.command({'cmd': 'lesion', 'i': mn9})
    s.command({'cmd': 'pin', 'i': mn9})
    # feeding latch: CB4149 sets it, it keeps eating with no food, DNg98 resets it
    s.command({'cmd': 'scene', 'name': 'roam'})
    s.world.walking = False
    s.command({'cmd': 'stim', 'name': 'cb4149', 'mode': 'on'})
    for _ in range(8):
        st = s.step()
    assert st['latch'], ('latch not set', st['cmds'])
    s.command({'cmd': 'stim', 'name': 'cb4149', 'mode': 'on'})
    for _ in range(15):
        st = s.step()
    assert st['latch'] and st['eat'] >= FEED_HZ, ('latch did not hold', st['eat'], st['cmds'])
    print('latch holds with no input: MN9', st['eat'], 'Hz, CB0216', round(s.cmds['latch']), 'Hz')
    s.command({'cmd': 'stim', 'name': 'dng98', 'mode': 'on'})
    for _ in range(4):
        st = s.step()
    assert not st['latch'] and 'latch' in s.done, ('latch not reset', st['cmds'], s.done)
    s.command({'cmd': 'stim', 'name': 'dng98', 'mode': 'on'})
    random.seed(1)                                                    # seeded AND rested here, so the figures the README
    _seed(1)                                                          # quotes hold when a check is added above (seeding
    s.b.rest()                                                        # alone left the membrane state behind). Seeded is
    #        not frozen: taste_l, which nothing quotes, still drifts a neuron or two with what runs before it.
    # the published wiring's mis-signed il3LN6 pair is on the right, so right-side taste runs away there. Her tonic SAG
    # input damps the runaway, so the gap is wide and tight once she has mated and narrow and noisy in the state the
    # game ships in (virgin); the left-vs-right asymmetry itself only appears mated (experiments/mated.py).
    spread = {}
    for mated, wiring, side in ((False, 'published', 'taste_l'), (False, 'published', 'taste_r'),
                                (False, 'il3LN6', 'taste_r'), (True, 'published', 'taste_r'),
                                (True, 'il3LN6', 'taste_r')):
        s.world.mated = mated
        s.command({'cmd': 'wiring', 'name': wiring})
        s.command({'cmd': 'stim', 'name': side, 'mode': 'on'})
        for _ in range(20):
            s.step()
        s.command({'cmd': 'stim', 'name': side, 'mode': 'on'})
        for _ in range(20):                                            # let the activity die down
            s.step()
        spread[('mated' if mated else 'virgin', side, wiring)] = s.spread[(side, wiring)]
    s.world.mated = False
    print('taste spread, neurons firing in 1 s:', spread)
    assert 'left_right' in s.done and \
        spread[('mated', 'taste_r', 'published')] > 2 * spread[('mated', 'taste_r', 'il3LN6')], spread
    # virgin (the default) only gets the direction: per-seed published/corrected runs 1.05-1.90 over seeds 1-7, as the
    # damped runaway is the same size as the seed-to-seed swing (mated: 2.45-2.74, hence the 2x above)
    assert spread[('virgin', 'taste_r', 'published')] > spread[('virgin', 'taste_r', 'il3LN6')], spread
    il3 = int(s.b.groups['il3LN6'][0])
    assert 'corrected now' in s.inspect(il3)['sign'], s.inspect(il3)
    # every wiring keeps the core behaviours: sugar -> MN9, the bitter brake, looming -> escape
    for wiring in ('published', 'il3LN6', 'all'):
        s.b.set_wiring(wiring)
        r = lambda wake, t: np.mean([s.b.type_rate(s.b.probe(wake=wake), t) for _ in range(3)])
        sugar, veto, loom = r(['LB3c'], 'MN9'), r(['LB3c'] + BITTER, 'MN9'), r(['LPLC2'], 'DNp01')
        print(f'{wiring} wiring: sugar MN9 {sugar:.0f} Hz, sugar+bitter MN9 {veto:.0f} Hz, looming DNp01 {loom:.0f} Hz')
        assert sugar >= 40 and veto < 0.3 * sugar and loom >= 60, wiring
    s.b.set_wiring('il3LN6')
    # its mind: isoflurane lowers perturbational complexity, as anaesthesia does in animals (measured directly, so the
    # background job's timing doesn't matter)
    s.command({'cmd': 'scene', 'name': 'roam'})
    s.world.walking = False
    for k in ('sugar_n', 'fruity_n'):
        s.command({'cmd': 'stim', 'name': k, 'mode': 'on'})
    pci = {}
    for label in ('awake', 'isoflurane'):
        if label == 'isoflurane':
            s.command({'cmd': 'drug', 'name': 'isoflurane'})
        for _ in range(40):
            st = s.step()
        pci[label] = float(np.mean([s.mind.perturb(s.b.fork(), k + 1) for k in range(3)]))
        print(f'mind, {label}: complexity {pci[label]:.2f}, broadcast {s.mind.val["broadcast"]:.2f}, '
              f'arousal {s.mind.val["arousal"]:.2f} Hz')
    assert pci['isoflurane'] < 0.85 * pci['awake'], pci           # measured: about 0.45
    s.command({'cmd': 'drug', 'name': 'isoflurane'})
    for k in ('sugar_n', 'fruity_n'):
        s.command({'cmd': 'stim', 'name': k, 'mode': 'on'})
    # wind, water, ocelli and bitter come last, so the earlier checks see the same run as before (some, e.g. the
    # left-vs-right spread, have little margin)
    s.command({'cmd': 'scene', 'name': 'roam'})                       # wind from its left bends each antenna its own
    s.command({'cmd': 'wind', 'dir': -90, 'speed': 1})                # way: left pushed back (JO-E), right forward (JO-C)
    for _ in range(4):
        s.world.fly, s.world.heading, s.world.walking = (fx, fy), 0, False
        st = s.step()
    jo = lambda z, k: s.rates[np.concatenate([s.idx(t + '@' + k) for t in WIND_TYPES[z]])].mean()
    assert jo('E', 'left') > 50 > 5 > jo('E', 'right') and jo('C', 'right') > 50 > 5 > jo('C', 'left'), \
        ('wind side', [jo(z, k) for z in 'CE' for k in ('left', 'right')])
    assert st['wind'] == [-90, 1.0] and st['senses']['wind'] > 50, (st['wind'], st['senses'])
    print(f'wind from its left: JO-E {jo("E", "left"):.0f}/{jo("E", "right"):.0f} Hz, JO-C {jo("C", "left"):.0f}/'
          f'{jo("C", "right"):.0f} Hz (L/R); DNa02 L-R {dict(st["cmds"])["steer left (DNa02 L)"] - dict(st["cmds"])["steer right (DNa02 R)"]} Hz')
    s.command({'cmd': 'wind', 'dir': float('nan'), 'speed': 1})       # bad input must not crash the next step
    st = s.step()
    assert st['wind'] == [0, 1.0]
    s.command({'cmd': 'wind', 'speed': 0})
    assert s.world.wind is None and not s.world.wind_levels()
    for k, sign in (('dnp15_r', 1), ('dnp15_l', -1)):                # switching on one DNp15 turns its head that way
        s.head = 0.0
        s.command({'cmd': 'stim', 'name': k, 'mode': 'on'})
        for _ in range(10):
            st = s.step()
        s.command({'cmd': 'stim', 'name': k, 'mode': 'on'})
        assert sign * st['head_yaw'] > 3, (k, st['head_yaw'], st['cmds'])
        print(f'{k} on: head yaw {st["head_yaw"]:+.1f} deg')
    # DN1a fire tonically (a bias current), cold quiets them, warmth drives them (experiments/cold_sleep.py)
    s.command({'cmd': 'scene', 'name': 'roam'})
    dn1a = {}
    for c, cold in ((25, False), (15, False), (35, False), (35, True)):
        s.command({'cmd': 'room', 'c': c})
        s.world.temps = {s.world.fly: 'cold'} if cold else {}
        hz = []
        for k in range(24):
            s.world.walking, s.world.asleep, s.world.clock, s.world.pressure = False, False, 8.0, 0.2
            st = s.step()
            hz += [dict(st['cmds'])['clock DN1a (wake vote)']] if k >= 4 else []
        dn1a[c, cold] = sum(hz) / len(hz)
    assert 7 < dn1a[25, False] < 13 and dn1a[15, False] < 2 and dn1a[35, False] > 2 * dn1a[25, False] \
        and dn1a[35, True] < 0.85 * dn1a[35, False], dn1a
    print('DN1a (Hz): 25 C {:.0f}, 15 C {:.1f}, 35 C {:.0f}, 35 C + cold spot {:.0f}'.format(*dn1a.values()))
    s.world.temps = {}
    awake = {}
    for c in (25, 15):                                                # a calm morning at the same sleep need
        s.command({'cmd': 'room', 'c': c})
        for _ in range(60):                                           # DN1a settle at the new temperature (3 s)
            s.world.walking, s.world.asleep, s.world.clock, s.world.pressure = False, False, 8.0, 0.5
            st = s.step()
        s.world.pressure = 0.85
        for _ in range(10):
            s.world.walking, s.world.clock = False, 8.0
            st = s.step()
        awake[c] = (not st['asleep'], st['dn1a_vote'])
    assert awake[25][0] and not awake[15][0], ('a cold morning puts it to sleep sooner', awake)
    print(f'calm morning at sleep need 85%: 25 C awake (wake vote {awake[25][1]}), 15 C asleep (vote {awake[15][1]})')
    s.command({'cmd': 'room', 'c': float('inf')})                     # bad input is ignored
    assert s.world.room_c == 15
    s.command({'cmd': 'room', 'c': 25})
    s.command({'cmd': 'scene', 'name': 'roam'})                       # a parched fly on water drinks, through the wiring
    s.world.thirst = 1.0
    s.command({'cmd': 'action', 'name': 'water'})
    drank = 0
    for _ in range(30):
        st = s.step()
        drank += st['eating']
    assert drank and st['thirst'] < 1.0, ('thirsty fly did not drink', st['eat'], st['thirst'])
    print(f'parched fly on water: drank {drank} of 30 steps, MN9 {st["eat"]} Hz, thirst now {st["thirst"]}')
    from vision import facet_dirs                                     # a shadow over its left dorsal field, as packets
    packet = lambda dark: {'cmd': 'eyes', **{k: base64.b64encode(np.round(255 * np.where(
        dark & (d[..., 1] > 0.3) & (d[..., 0] < 0), 0.1, 0.5).mean(1)).astype(np.uint8).tobytes()).decode()
        for k, d in zip('lr', (facet_dirs(True), facet_dirs(False)))}}
    s.command({'cmd': 'eyes', 'l': '!!'})                            # malformed packets are ignored
    s.command({'cmd': 'eyes', 'l': 'AAAA', 'r': 'AAAA'})
    for dark in (False, True):
        s.command(packet(dark))
        dnp28 = np.mean([[s.rates[s.idx('DNp28@' + k)].mean() for k in ('left', 'right')] for _ in range(10)
                         if s.step()], 0)
    assert dnp28[0] >= 30 and dnp28[1] < 5, ('ocellus side', dnp28)
    print(f'shadow over its left ocellus: DNp28 {dnp28[0]:.0f} Hz left, {dnp28[1]:.0f} right')
    s.command({'cmd': 'scene', 'name': 'roam'})                       # a mote out to one side: that side's DNa02 steers
    import server                                                     # malformed input must only raise what the
    for bad in ({'cmd': 'mote', 'bearing': 'left-ish'}, {'cmd': 'mote', 'bearing': float('inf')},
                {'cmd': 'goal', 'bearing': 'north'}, {'cmd': 'goal', 'bearing': float('nan')},
                {'cmd': 'goal', 'bearing': float('inf')}, {'cmd': 'goal', 'bearing': True},   # True is not 1 degree
                {'cmd': 'mote', 'bearing': 10 ** 400}, {'cmd': 'goal', 'bearing': 10 ** 400},   # a 400-digit JSON
                {'cmd': 'room', 'c': 10 ** 400}, {'cmd': 'wind', 'dir': 10 ** 400}):    # integer: sim.bearing refuses
        try:                                    # it, and room/wind overflow float()/isfinite() for server.py to catch
            s.command(bad)
        except Exception as e:
            assert isinstance(e, server.BAD_COMMAND), (bad, repr(e))
    assert sum('bearing is not a number of degrees' in e for e in s.log) == 2, (      # note_event dedupes within
        'a bad bearing must be refused out loud, not dropped in silence', list(s.log))   # 3 s: one mote, one goal
    assert s.world.mote is None and s.world.goal is None and s.world.room_c == 25 and s.world.wind is None, (
        s.world.mote, s.world.goal, s.world.room_c)
    mote = {}
    for deg in (-90, 90):                                             # -90 = out to her left (facing +x, y-down map)
        s.command({'cmd': 'mote', 'bearing': deg})                    # the valid path, through the server boundary
        hz = []
        for k in range(20):      # then held still each step against MOTE_SPIN and her walking (see lab.MOTE_SPIN)
            s.world.heading, s.world.walking, s.world.mote = 0, False, math.radians(deg) % (2 * math.pi)
            s.step()
            hz += [[s.cmds[j] for j in ('lc10d_l', 'lc10d_r', 'left', 'right')]] if k >= 10 else []
        mote[deg] = np.mean(hz, 0)
        assert 'LC10d object cells' in s.explain(0, 0), s.explain(0, 0)
        s.command({'cmd': 'mote'})                                    # toggle it off again
        assert s.world.mote is None
    assert mote[-90][2] > mote[-90][3] and mote[90][3] > mote[90][2], ('the mote steers her toward it', mote)
    print('mote out to her left: LC10d {:.0f}/{:.0f} Hz (L/R), DNa02 {:.0f}/{:.0f}; out to her right: '
          'LC10d {:.0f}/{:.0f}, DNa02 {:.0f}/{:.0f}'.format(*mote[-90], *mote[90]))
    goal = {}                     # a goal heading: the bearing error drives PFL3 (a rule), PFL3 steers DNa02 crossed
    for deg in (-90, 90):                                             # -90 = goal out to her left; she turns LEFT
        s.command({'cmd': 'goal', 'bearing': deg})                    # the valid path, through the server boundary
        hz = []
        for k in range(20):                   # heading held, so the error stays exactly 90 deg while it settles
            s.world.heading, s.world.walking = 0, False
            s.step()
            hz += [[s.cmds[j] for j in ('pfl3_l', 'pfl3_r', 'left', 'right')]] if k >= 10 else []
        goal[deg] = np.mean(hz, 0)
        assert 'holding a goal heading' in s.explain(0, 0), s.explain(0, 0)
        s.command({'cmd': 'goal'})                                    # clear it again
        assert s.world.goal is None
    # the chart rows are PFL3's own FIRING rate, not the rule's drive: at GOAL_MAX in it reads a little either way
    assert goal[-90][0] < 1 < goal[-90][1] and goal[90][1] < 1 < goal[90][0], (
        'the rule is crossed: a goal out to her left drives the RIGHT PFL3', goal)
    assert goal[-90][2] >= TURN_HZ > goal[-90][3] and goal[90][3] >= TURN_HZ > goal[90][2], (
        'the goal must steer her toward it, past TURN_HZ, on both sides', goal)
    asym = abs(goal[-90][2] - goal[90][3]) / max(goal[-90][2], goal[90][3])
    assert asym < 0.25, ('PFL3 is the even-handed one: the two directions must agree within 25%', asym, goal)
    s.command({'cmd': 'scene', 'name': 'roam'})                       # does the goal beat a conflicting smell?
    fx, fy = s.world.fly
    s.command({'cmd': 'place', 'kind': 'fruity', 'x': fx, 'y': fy - 1})       # a fruity patch beside her left
    smell = []
    for with_goal in (False, True):
        s.command({'cmd': 'goal', 'bearing': 90} if with_goal else {'cmd': 'goal'})   # goal out to her RIGHT
        lr = []
        for k in range(20):
            s.world.heading, s.world.walking, s.world.fly = 0, False, (fx, fy)
            s.step()
            lr += [s.cmds['left'] - s.cmds['right']] if k >= 10 else []
        smell.append(float(np.mean(lr)))
    assert smell[0] > 0 > smell[1] and -smell[1] >= TURN_HZ, ('the goal must flip a conflicting smell past TURN_HZ',
                                                              smell)
    s.command({'cmd': 'goal'})
    print('goal 90 deg out to her left: PFL3 {:.0f}/{:.0f} Hz (L/R), DNa02 {:.0f}/{:.0f}; out to her right: '
          '{:.0f}/{:.0f} and {:.0f}/{:.0f} - {:.0f}% apart. A fruity patch beside her left pulls DNa02 L-R '
          '{:+.0f} Hz; with a goal out to her right it is {:+.0f}'.format(*goal[-90], *goal[90], 100 * asym, *smell))
    # Every figure explain() and the Readme quote for the goal, pinned: if a build moves them the player-facing
    # sentences have to be rewritten, as they were when PFL3 and then PFL2 joined the live types. (PFL2's own
    # figures are pinned in the LAST block of this check, which measures them in a brain reset to rest.)
    pinned = {'goal L PFL3 R': (goal[-90][1], 80), 'goal L DNa02 L': (goal[-90][2], 172),
              'goal R PFL3 L': (goal[90][0], 76), 'goal R DNa02 R': (goal[90][3], 136),
              'asym %': (100 * asym, 21), 'smell alone': (smell[0], 26), 'smell + goal': (smell[1], -82)}
    assert all(abs(v - q) <= max(3, 0.15 * abs(q)) for v, q in pinned.values()), (
        'explain() and the Readme quote figures this build no longer makes', {k: v for k, (v, _) in pinned.items()})
    random.seed(1)                                                    # seeded here: not hostage to the checks before
    _seed(1)
    s.command({'cmd': 'scene', 'name': 'roam'})
    s.world.hunger = 0.0                                              # bitter at full strength (150 Hz) drives DNp42
    s.command({'cmd': 'action', 'name': 'bitter'})
    dnp42 = 0.0
    for _ in range(3):                                                # it walks off after its taste pause (~4 steps)
        st = s.step()
        dnp42 += s.cmds['bitter_dn'] / 3
    assert dnp42 >= 5 and 'DNp42' in st['why'], ('bitter DNp42', dnp42)
    print(f'bitter at full strength: DNp42 {dnp42:.0f} Hz (mean of 3 steps)')
    s.command({'cmd': 'scene', 'name': 'roam'})                       # brine: its salt-alarm cells veto eating
    s.command({'cmd': 'action', 'name': 'brine'})
    mn9 = max(s.step()['eat'] for _ in range(4))                    # 200 ms: sugar drives MN9 well within this
    assert mn9 < 5 and 'LB1e' in s.explain(0, 0), ('brine', mn9)
    print(f'brine: MN9 at most {mn9} Hz in 4 steps, LB1e {s.rates[s.idx("LB1e")].mean():.0f} Hz')
    s.command({'cmd': 'scene', 'name': 'roam'})                       # yeast when protein-starved: the pegs make it eat
    s.world.protein_hunger = 1.0
    s.command({'cmd': 'action', 'name': 'yeast'})
    mn9 = max(s.step()['eat'] for _ in range(4))
    assert mn9 >= FEED_HZ and 'taste-peg' in s.explain(0, 0), ('yeast', mn9)
    print(f'yeast at protein hunger 1: MN9 at most {mn9} Hz in 4 steps, pegs {s.rates[s.idx("claw_tpGRN")].mean():.0f} Hz')
    seen = {}       # a chunk is a 50 ms spike count, so at low anger a row often reads 0: explain() must then name it
    for anger in (0.02, 0.2, 1.0):  # 0.02: even pC1d falls silent; 0.2: DNa11 flips; 1.0: the sparse aIPg1 fires too
        for _ in range(12):
            s.world.anger = anger           # held against the decay, so all 12 chunks probe the same drive
            s.step()
            low = s.explain(0, 0)
            for k, n in (('pc1d', 'pC1d'), ('aipg1', 'aIPg1'), ('dna11', 'DNa11')):
                fired = s.cmds[k] > 0
                assert (f'{n} {s.cmds[k]:.0f} Hz' in low) == fired, (k, s.cmds[k], low)
                assert fired or f'{n} quiet' in low, ('explain() dropped a silent aggression row', k, low)
                seen.setdefault(n, set()).add(fired)
    assert all(v == {True, False} for v in seen.values()), ('a row never flipped: the check is vacuous', seen)
    s.world.anger = 0.0
    print('explain() names every aggression row at anger 0.02, 0.2 and 1.0, the quiet ones as quiet')
    # the other half of the extinction sentence, kept last so it perturbs no figure above: with every dopamine cell
    # silenced nothing arrives at all, so the quiet wording MUST appear. Without this case `da` is 0.75 Hz in the musty
    # scene every run and the "no dopamine is arriving" branch is never reached by any check - the exact defect class
    # this project has shipped three times. The sentence switches at >= 0.05 so it agrees with the < 0.05 asserted up
    # there; at exactly 0.05 the two used to disagree.
    s.command({'cmd': 'scene', 'name': 'roam'})                       # off the yeast: nothing follows the smell here
    s.world.protein_hunger = 0.0
    s.b.forget()                                   # and no memory, so walking into a musty smell scores no mission
    s.world.smells[s.world.fly] = 'musty'
    dans = [t for t in s.b.groups if t.startswith(('PAM', 'PPL1'))]
    s.b.silence(dans)
    for _ in range(10):
        s.step()
    mute = s.explain(0, 0)
    s.b.silence(dans, False)
    s.world.smells.clear()
    assert s.b.da_hz['musty'] == 0.0 and 'no dopamine is arriving' in mute and 'slow recovery rate' in mute, \
        (s.b.da_hz, mute)
    print('every PAM/PPL1 silenced on a musty smell: 0.00 Hz at musty\'s output neurons, and explain() says no '
          'dopamine is arriving and the memory only decays at its recovery rate')
    # APL, the mushroom body's one GABA cell per side: break the loop and one smell floods the Kenyon cells
    # (experiments/apl_sparse.py). explain() must say which way round it is. It was written to run LAST, so
    # that the checks above kept the random stream they were measured against; merging auto/2026-12-25 put
    # the goal-loop and PFL2 blocks after it. It still runs FIRST of the four, which is the position it was
    # measured in - the two blocks below re-seed both RNGs or build their own Sim, so being after it costs
    # them nothing, while moving this one would move the Kenyon-cell share it pins.
    s.command({'cmd': 'scene', 'name': 'roam'})
    s.world.walking = False
    s.world.smells[s.world.fly] = 'fruity'
    for _ in range(10):
        s.step()
    on, says = (s.cmds['apl'], s.cmds['kc_share']), s.explain(0, 0)
    s.command({'cmd': 'lesion_region', 'name': 'apl'})
    for _ in range(10):
        s.step()
    off, broke = (s.cmds['apl'], s.cmds['kc_share']), s.explain(0, 0)
    s.command({'cmd': 'lesion_region', 'name': 'apl'})                    # released: the loop is back
    s.command({'cmd': 'lesion_region', 'name': 'mb'})                    # no Kenyon cells: APL has nothing to brake,
    for _ in range(4):                                                   # and the line must not blame the brake
        s.step()
    gone = s.explain(0, 0)
    s.command({'cmd': 'lesion_region', 'name': 'mb'})
    s.world.smells.clear()
    assert on[0] >= 20 and off[0] == 0 and off[1] >= 2 * on[1], ('APL silenced did not flood the KCs', on, off)
    # the two shares explain() quotes, within a band, like the MBON rows above: a Kenyon-cell share moves with
    # whatever ran before it (the mote and MBON checks shifted it 2.8 -> 3.0% when they landed in between), so
    # pin the player-facing sentence against real drift, not against its last digit.
    # Re-quoted merging auto/2026-12-25: the intact share moved 2.8 -> 3.8% because that branch's goal and
    # PFL3 self-checks - about 80 brain steps - now run between the MBON checks and this block. It is POSITION
    # and NOT the two cells that branch drives: measured against a brain built without GOAL_TYPE and GAIN_TYPE
    # in live_start, both shares come out bit-identical (3.59% intact, 16.28% silenced, either way), so adding
    # those types to the driven list does nothing to this readout - unlike the MBON rows above, which the same
    # addition does move. The SILENCED share did not shift at all (14.9%), and the claim itself - silenced at
    # least twice intact - is the assert above and held throughout at 14.9 against 3.8.
    assert abs(on[1] - 3.8) <= 0.2 * 3.8 and abs(off[1] - 14.9) <= 0.2 * 14.9, \
        ('explain() quotes 3.8% -> 14.9% and the game no longer makes them: re-quote both', on, off)
    assert 'fires back at' in says and 'you have silenced APL' in broke, (says[-300:], broke[-300:])
    assert 'nothing to brake' in gone and s.cmds['kc_share'] == 0, ('mushroom body lesioned', gone[-200:])
    print(f'fruity smell: APL {on[0]:.0f} Hz, {on[1]:.1f}% of her Kenyon cells firing; with APL silenced '
          f'{off[1]:.1f}% ({off[1] / max(on[1], 1e-9):.1f}x), and explain() says so')
    # Does the goal loop CLOSE? The mote circles her at a fixed rate whatever she does (lab.MOTE_SPIN), so its
    # loop cannot. A goal is a fixed MAP bearing, so her own turn should shrink the error until it is inside
    # GOAL_DEAD and then hold. Heading FREE (every block above pinned it), position pinned, so the only thing
    # moving is her heading and the only thing moving it is DNa02. -100 deg is deliberately off her 8-way grid:
    # the error cannot reach 0, only the dead zone, which is also the test that she stops instead of oscillating.
    # Freshly seeded, so it is not hostage to the checks above. The PFL2 block below it resets the brain to rest
    # and re-seeds for every read, so it does not perturb this one either - but this block's step count HAS moved
    # once already (6 -> 5 when a block was inserted above it), so it is printed, not asserted, and re-transcribed.
    random.seed(1)
    _seed(1)
    s.command({'cmd': 'scene', 'name': 'roam'})
    s.command({'cmd': 'goal', 'bearing': -100})
    s.world.heading, spot, err = 0, s.world.fly, []
    for _ in range(24):
        s.world.walking, s.world.fly = False, spot
        s.step()
        err.append(math.degrees(s.world.goal_err()))
    closed = next(i for i, e in enumerate(err) if abs(e) <= math.degrees(GOAL_DEAD)) + 1
    held = [abs(e) for e in err[closed:]]                 # EVERY step after it closes, not the back half:
    # hunting across the dead-zone edge would show in exactly the steps a back-half window skips
    assert abs(err[0]) > math.degrees(GOAL_DEAD) and max(held) <= math.degrees(GOAL_DEAD) and 3 <= closed <= 8, (
        'the goal loop must close: her DNa02 turn has to bring the error inside the dead zone and keep it there, '
        'and within a few steps - the Readme quotes the count, so a build that moves it has to re-transcribe', err)
    print(f'goal 100 deg off course, heading FREE: bearing error {abs(err[0]):.0f} -> '
          + ' -> '.join(f'{abs(e):.0f}' for e in sorted({round(abs(e)) for e in err[:closed]}, reverse=True)[1:])
          + f' deg in {closed} steps ({CHUNK_MS * closed} ms), then held within {max(held):.0f} deg for the '
            f'{len(err) - closed} after - the loop closes')
    s.command({'cmd': 'goal'})
    # ---- what does PFL2 actually add in the GAME, facing exactly away from the goal?
    # It ran LAST until main's threat-meal and overshadow blocks were merged in below it. It still reads
    # the same: this block measures a SECOND Sim (`g`) and re-seeds both RNGs for every read, and the two
    # blocks below only touch `s`, so nothing they do can reach these figures. The reverse is not true -
    # probe() rests `s`'s brain - which is why they stay after this one and not before it.
    # The first version of this block was CONFOUNDED and its answer was wrong, which is worth recording because
    # the mistake is easy to make again. It measured the PFL2-ON arm in the middle of the self-check and the
    # PFL2-OFF arm here at the end - so the two arms differed by a `scene roam` that had wiped the fruity patch
    # (worth ~26 Hz of leftward DNa02 on its own), by ~30 steps of sleep pressure (0.90 by then, which halves
    # everything downstream), and by a different RNG state. Three confounds, each bigger than the +8 Hz it
    # reported. PAIRED and in one world it comes out the other way: see the retraction below.
    # So: both arms here, back to back, same seed, same world, same patches, in a brain reset to rest. b.rest()
    # zeroes the membrane state (not live_start's target array), and re-seeding plus a fresh `scene roam` gives
    # each read the same starting point - which is also what makes the brain seed the only thing that varies in
    # the sweep. Checked against eight separately-constructed Sims: same figures to 0.5 Hz, in a tenth of the time.
    # It runs on a SECOND, freshly built Sim and not on the one above: this is what a player's game reads, and the
    # one above has 1000 steps and a trained mushroom body in it, worth about 2 Hz of MDN on its own.
    # silence() snapshots the refractory periods, so no live_start may run between a silence and its release.
    g = Sim(FastBrain(seed=1, fix_smell=True, wiring='il3LN6'))

    def away_hold(sd, mute=None, deg=180):
        """One second held at a fixed bearing error, from rest, on brain seed `sd`: heading and position pinned so
        the error cannot move. Returns the last 10 steps' mean of PFL2, PFL3 L/R, DNa02 L/R, MDN.
        The WORLD's dice are held at seed 1 for every read, so `sd` means the brain's seed and nothing else -
        otherwise a sweep mixes the brain's Poisson draws with a different scatter of patches."""
        random.seed(1)
        _seed(sd)
        g.b.rest()
        g.command({'cmd': 'scene', 'name': 'roam'})
        g.command({'cmd': 'goal', 'bearing': deg})
        if mute is not None:
            g.b.silence([GAIN_TYPE], mute)
        hz = []
        for k in range(20):
            g.world.heading, g.world.walking = 0, False
            g.step()
            hz += [[g.cmds[j] for j in ('pfl2', 'pfl3_l', 'pfl3_r', 'left', 'right', 'back')]] if k >= 10 else []
        return np.array(hz).mean(0)

    SEEDS = range(1, 9)
    sweep = np.array([away_hold(sd) for sd in SEEDS])                 # the game as a player gets it, per brain seed
    turn, mdn = sweep[:, 3] - sweep[:, 4], sweep[:, 5]
    n90 = away_hold(1, deg=90)                                        # half strength by the rule, same brain seed
    # THE PAIRED CONTROL: silence PFL2, 20 steps, release it, 20 more, same seed and world for both arms.
    pair = np.array([[away_hold(sd, True), away_hold(sd, False)] for sd in SEEDS])
    off, on = pair[:, 0, 3] - pair[:, 0, 4], pair[:, 1, 3] - pair[:, 1, 4]
    prints = ('facing exactly away, {} brain seeds from rest: PFL2 {:.0f} Hz (both sides), PFL3 down to its floor '
              '{:.0f}/{:.0f}, DNa02 {:.0f}/{:.0f} = {:+.0f} Hz turn (TURN_HZ {:.0f}), MDN {:.1f} Hz ({:.1f}-{:.1f}, '
              'over CMD_HZ {:.0f} in {}/{}). At 90 deg off course PFL2 is {:.0f} Hz.'
              .format(len(sweep), sweep[:, 0].mean(), sweep[:, 1].mean(), sweep[:, 2].mean(), sweep[:, 3].mean(),
                      sweep[:, 4].mean(), turn.mean(), TURN_HZ, mdn.mean(), mdn.min(), mdn.max(), CMD_HZ,
                      (mdn >= CMD_HZ).sum(), len(mdn), n90[0]),
              'PAIRED PFL2 control, one world and one brain seed per pair, silence then release: {:+.0f} Hz turn '
              'silenced ({:+.0f} to {:+.0f}, at or over TURN_HZ {:.0f} in {}/{} seeds), {:+.0f} released ({:+.0f} to '
              '{:+.0f}, {}/{}). PFL2 raises the turn by about 60% (x{:.1f}) - but she is at or over TURN_HZ WITHOUT it on '
              'every seed, so it is NOT what carries her over the threshold.'
              .format(off.mean(), off.min(), off.max(), TURN_HZ, (np.abs(off) >= TURN_HZ).sum(), len(off),
                      on.mean(), on.min(), on.max(), (np.abs(on) >= TURN_HZ).sum(), len(on), (on / off).mean()))
    print(*prints, sep='\n')                      # printed BEFORE the asserts: a failure should still show the run
    assert (pair[:, 0, 0] == 0).all() and (pair[:, 1, 0] > 0).all(), ('PFL2 was meant to be silenced, then released',
                                                                      pair[:, :, 0])
    assert n90[0] < sweep[:, 0].mean(), ('PFL2 must grow as she turns away from the goal - the paper\'s point', n90)
    assert max(sweep[:, 1].mean(), sweep[:, 2].mean()) < max(n90[1], n90[2]), (
        'and PFL3 must FALL to its floor facing exactly away - the degeneracy PFL2 was meant to rescue', n90, sweep)
    # THE RETRACTION, asserted so the old sentence cannot quietly come back. PFL2 raises the turn by about 60%,
    # and she is ALREADY at or over TURN_HZ without it on EVERY seed: it is not the thing that carries her over.
    # 8 of 8 is what the Readme and lab.py quote, so that is what this pins - a slacker count is how a stale
    # "7 of 8" survived one re-transcription already.
    # (pair[:, 0, 4] is the quiet DNa02 with PFL2 silenced: pinning it at 0 is the REPLACEMENT claim, that the
    # game does not raise the floor, so it has to be asserted and not just written down.)
    assert (on > 1.3 * off).all() and (np.abs(off) >= TURN_HZ).all() and (pair[:, 0, 4] == 0).all(), (
        'the game-side claim is that PFL2 raises a turn she already makes without it by about 60% - not that it is '
        'what carries her over TURN_HZ. If the silenced arm has moved clear of the threshold either way, '
        're-measure and rewrite the Readme rather than restoring the old sentence. And the quiet DNa02 must stay '
        'at 0 with PFL2 silenced: that is the OTHER half of the claim - the game does not transfer the rescue '
        'because the driving side is already past the threshold, NOT because the floor rises', off, on,
        pair[:, 0, 4])
    # (d) in a FRESH game: MDN is NOT the 3.5 Hz the confounded block read, and the margin is the experiment's
    # ~2 Hz, not 26. It must still CROSS CMD_HZ on at least one seed - that is the honest reading of "marginal".
    assert 24 <= mdn.mean() <= 30 and mdn.max() >= CMD_HZ - 2 and (mdn >= CMD_HZ).sum() <= 3, (
        'MDN sits about 2 Hz under CMD_HZ on the mean and the worst seed is within a Hz or two of it - the same '
        'margin goal_gain.py measures, NOT a comfortable one, and on some seeds she DOES back up. Do NOT raise '
        'lab.GAIN_HZ to move this either way', mdn, CMD_HZ)
    pinned = {'away PFL2': (sweep[:, 0].mean(), 148), 'away PFL3 R': (sweep[:, 2].mean(), 21),
              'away DNa02 L': (sweep[:, 3].mean(), 121), 'away DNa02 R': (sweep[:, 4].mean(), 21),
              'away turn': (turn.mean(), 100), 'away MDN': (mdn.mean(), 27.4), '90 deg PFL2': (n90[0], 76),
              'silenced turn': (off.mean(), 64), 'PFL2 adds': ((on - off).mean(), 40)}
    assert all(abs(v - q) <= max(3, 0.12 * abs(q)) for v, q in pinned.values()), (
        'explain() and the Readme quote figures this build no longer makes', {k: v for k, (v, _) in pinned.items()})
    # LAST, after everything the README quotes: probe() rests the brain and draws, so run anywhere earlier it shifts
    # every figure below it (it moved the complexity pair to 0.24 / 0.13 once already).
    random.seed(1)                                                    # and seeded here too, like the blocks above:
    _seed(1)                                                          # merging a branch can put a new check in front
    s.b.rest()                                                        # of this one, and these figures must not move
    # A loom over the meal UNPLUGS the mouth rather than inhibiting it: CB0553, which carries nearly all of MN9's
    # push on a meal, goes quiet and MN9 with it, through CB0565 (silent on the meal alone). In the same breath
    # DNp01 is far over ESCAPE_HZ, which is why the game shows the race and not a "fear beats food" line: she jumps
    # first (experiments/threat_meal.py). Ratios, not pinned levels.
    meal, fear = s.b.probe(wake=['LB3c']), s.b.probe(wake=['LB3c', 'LPLC2'])       # one probe gives every rate
    hz = lambda r, t: s.b.type_rate(r, t)
    print('meal: MN9 {:.0f} Hz, go-cell CB0553 {:.0f}, CB0565 {:.0f}. + loom: MN9 {:.0f}, CB0553 {:.0f}, CB0565 '
          '{:.0f}, DNp01 {:.0f} Hz (escape at {})'.format(*[hz(meal, t) for t in ('MN9', 'CB0553', 'CB0565')],
          *[hz(fear, t) for t in ('MN9', 'CB0553', 'CB0565', 'DNp01')], ESCAPE_HZ))
    assert hz(meal, 'CB0553') >= 40 and hz(meal, 'CB0565') < 1, 'on a meal the go-cell runs and its brake is silent'
    assert hz(fear, 'MN9') < 0.1 * hz(meal, 'MN9') and hz(fear, 'CB0553') < 0.1 * hz(meal, 'CB0553'), 'loom veto'
    assert hz(fear, 'CB0565') > hz(fear, 'CB0553') and hz(fear, 'DNp01') >= ESCAPE_HZ, 'the veto cell, and the jump'
    # the 'overshadow' mission, LAST so nothing above it moves (no probe, no RNG): sugar under her feet and
    # poison 3 cells off, which is the MASKING branch of lab.overshadow_line. The shipped scenes never reach that
    # branch on their own (experiments/overshadow.py section (e): 0 of 7,200 chunks of feast), so it is checked
    # here, with the shipped condition and not a copy of it, to prove a player who places the two can reach it.
    # 3 cells is the ONLY integer placement that reaches it, so the mission text names that and this pins it.
    s.command({'cmd': 'scene', 'name': 'roam'})
    fx, fy = s.world.fly
    s.world.place(fx, fy, 'sugar')
    s.world.place(fx + 3, fy, 'bitter')
    loud, loud_hz, quiet, quiet_hz = s.world.smell_pair()
    s.check_missions([], 0.0)
    assert 'overshadow' in s.done, (s.world.smell_pair(), s.world.teaching())
    assert s.world.smell_pair(ratio=0.1) is None, 'and the gate is a gate: at ratio 0.1 this pair does not qualify'
    prev = 3
    for d, why in ((2, 'not lopsided enough'), (4, 'no memory left to lose')):
        s.world.place(fx + prev, fy, 'erase')
        s.world.place(fx + d, fy, 'bitter')
        prev = d
        p = s.world.smell_pair()
        assert p is None or p[3] < OVERSHADOW_MIN_HZ, (d, p, why)   # the placements either side both miss
    print(f'overshadow mission: {loud} {loud_hz:.0f} Hz against {quiet} {quiet_hz:.0f} Hz, over OVERSHADOW_MIN_HZ '
          f'({OVERSHADOW_MIN_HZ:.0f}), reward signal on -> the masking branch is reachable by hand, at 3 cells '
          f'and only 3 (2 cells gives ratio 0.53, 4 cells gives 23.7 Hz)')
    # THE BUMP LINE AND THE ARBITRATION BEHIND IT (lab.touch_line, experiments/groom.py clause (f)). Sugar is
    # under her from the block above and the crop is filled here, so gut_line has something to say and BOTH
    # lines are seen speaking - the rule's disclaimer must not suppress a line the wiring carries, and it must
    # come after it. Pure: no brain step, no probe, no RNG, so it cannot move anything measured above it.
    s.world.crop, crop = 1.0, s.world.crop
    bump, calm = s.explain(0, 0, STIM_HZ), s.explain(0, 0)
    s.world.crop = crop
    assert 'contains no wiring' in bump and 'BACKING OFF IS A RULE TOO' in bump and 'INSIDE THE BRAIN' in bump \
        and f'{CMD_HZ:.0f} Hz it needs to walk backward' in bump, ('the bump line', bump)
    assert 'enteric' in bump and bump.index('enteric') < bump.index('BACKING OFF IS A RULE TOO'), \
        ('on a bump BOTH speak, and the wiring-carried line comes before the rule\'s disclaimer', bump)
    assert 'BACKING OFF IS A RULE TOO' not in calm and 'enteric' in calm, ('no touch: silent, gut speaks', calm)
    print(f'a bump says BOTH halves are the rule, with MDN and DNa02 live beside the {CMD_HZ:.0f}/{TURN_HZ:.0f} '
          f'Hz gates; it speaks after the gut line and suppresses nothing, and with the bristles quiet it is '
          f'silent')
    # THE POISON LINE ON THIS SCREEN (lab.laced_line, whose own content lab.py's check pins), and the one new
    # pair it makes here. lab.py:799 no longer filters laced food out of reach, so this line is what a player
    # reads instead of the unmeasured 'The bitter taste cancels the urge to eat.' Pure: place + explain, no
    # brain step and no RNG, so it moves nothing above it. The crop is filled so gut_line WOULD have spoken.
    s.world.place(fx + 1, fy, 'bitter')                  # poison beside the sugar already under her feet
    s.world.crop, s.world.eating, s.world.ate = 1.0, False, ''
    quiet = s.explain(0, 0, STIM_HZ)
    s.world.ate = 'bitter'                               # the LOUD form, which no screen's check covered
    loud = s.explain(3 * FEED_HZ, 0, STIM_HZ)
    s.world.crop, s.world.ate = crop, ''                 # leave the world as the blocks above left it
    s.world.place(fx + 1, fy, 'erase')
    assert 'THAT IS THE BRAKE AND NOT A REFUSAL' in quiet and 'cancels the urge to eat' not in quiet, quiet
    assert 'IT IS EATING THE POISON' in loud and 'THAT IS THE BRAKE' not in loud, loud
    for s_ in (quiet, loud):
        assert 'A PREDICTION NO EXPERIMENT HAS MEASURED' in s_ and 'a bound on eight runs' in s_, s_
        assert 'enteric' not in s_, 'gut_line drops out on poison: the two gates are exact complements'
        assert 'BACKING OFF IS A RULE TOO' in s_ and s_.index('poison') < s_.index('BACKING OFF'), \
            'and the rule\'s disclaimer still comes last and suppresses nothing, poison in reach or not'
    assert not s.world.ate and 'bitter' not in s.world.contact(), 'and this block leaves no poison behind'
    print('the poison line speaks here too in BOTH forms, before the bump line and in place of the gut line, '
          'and it carries the unmeasured sign and the scoped floor')
    print('sim OK: missions', sorted(s.done), 'score', s.score, 'state keys', len(st))


if __name__ == '__main__':
    self_check()
