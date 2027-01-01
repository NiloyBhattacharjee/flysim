# flybrain autonomous improvement journal

Each run appends: date/time, branch, what the neuroscientist proposed (with sources), what the developer built
(commits), the simulator's verdict and confidence score, and what to do next. The next run starts from here.

## Backlog (neuroscientist adds, developer takes from the top)
Neuroscientist, 2026-12-13. Each item was checked against v783 annotations and connectivity. Pilot runs used FastBrain
(seed 1-2, fix_smell, il3LN6), with 3 x 1 s per condition. The numbers below are pilot means, not final results.

1. **Cold silences the clock's DN1a neurons, which shifts sleep (temperature, clock, sleep)**. Feasibility 85.
   - Why: cold makes real flies sleep more in the morning, and this is the one sleep-timing path the wiring carries.
     Alpert et al. 2020 Curr Biol (https://pmc.ncbi.nlm.nih.gov/articles/PMC7314653): cold TPN-IIs make GABA synapses
     onto DN1a, cold keeps DN1a quiet, and silencing DN1a increases morning sleep.
   - Cells: TRN_VP3a 7 and TRN_VP3b 2 (cold), TRN_VP2 7 (heat), VP3+_vPN 2 (GABA, our TPN-II candidate),
     VP2_adPN 2, VP2+_adPN 2, DN1a 4. Direct inputs to DN1a: VP2+_adPN +266 and VP2_adPN +142 synapses,
     VP3+_vPN -202.
   - Pilot: heat alone puts DN1a at 25.8 Hz. Heat plus cold gives 3.2 Hz, and strong cold gives 0 Hz while VP3+_vPN
     fires at 97 Hz. Cold alone gives 0, but DN1a is silent at rest, so that test can't separate anything.
     Careful: driving DN1a directly with Poisson input (40 Hz) is suprathreshold, so cold can't suppress it. DN1a's
     baseline must come through the wiring (heat or ambient PN drive) or a weak bias.
   - Prediction: with ambient warmth, DN1a falls more than 80% under cold. Falsified if it drops less than 30%.
   - Build: lab.py gets an ambient temperature, either room-wide or from cold spots, that drives VP2/VP3 weakly. sim.py
     reads out DN1a (add it to COMMANDS or the clock row). The sleep rule takes DN1a as a wake vote: low DN1a in the
     morning raises the sleep threshold. This is labelled a rule, since DN1a's real outputs are peptidergic. Add
     `experiments/cold_dn1a.py`. About 120 lines. Effort: 1 run.

2. **Head optomotor: the head follows the drum through DNp15 (DNHS1)**. Feasibility 85.
   - Why: this half of the visual system works on both sides (DNp15 ~122 Hz vs 0, mirrored). It is the fly's gaze
     stabilisation, the most visible thing it does with what it sees, while DNa02 steering is lopsided.
     Suver et al. 2016 J Neurosci (descending visual interneurons, DNHS1); Kim, Fitzgerald & Maimon 2015 Nat Neurosci.
   - Cells: HSS, HSE, HSN 2 each, H2 2, PS234 2, DNp15 2. DNp15's inputs: PS234 +365, PS233 +215, H2 +159.
   - Read out DNp15 right minus left, and turn the head with it in Godot (about ±15 deg at most).
   - Prediction: |L-R| for clockwise and anticlockwise within 25% of each other, with the sign following the drum.
     Falsified if it is as lopsided as DNa02 (+57 / -10).
   - Build: one cmd in sim.py COMMANDS, `head_yaw` in the state, and head yaw with a ~100 ms smoothing in main.gd.
     Add a check to experiments/optomotor.py. About 60 lines. Effort: under 1 run.

3. **Thirst: real water taste cells plus a thirst state, with hunger and thirst trading off**. Feasibility 60.
   - Why: the README says "this model has no thirst". Jourjine et al. 2016 Cell (https://pmc.ncbi.nlm.nih.gov/articles/PMC4983267)
     found that ISNs push the fly toward sugar when hungry and toward water when thirsty. González-Segarra et al.
     2023 eLife (https://elifesciences.org/articles/88143) showed the ISN outputs go to peptide centres (BiT, IPC, CCAP).
   - Cells: LB3a 30 is the game's water group. Shiu et al.'s 18 water GRN IDs (figures.ipynb) are 11 LB3a + 7 LB3c, so
     LB3a is not a clean water class. ISN 4; SMP746 4 (top ISN partner, 722 synapses); IPC 18. ISN to IPC is 0
     synapses, and the 2-hop signed path from ISN to MN9 is -13.
   - Pilot: MN9 reaches 0 Hz with all LB3a at 150 Hz, 2.2 Hz at 250 Hz, and 3.2 Hz with Shiu's water IDs, against
     61.5 Hz for sugar. ISN at 100 Hz leaves MN9 at 0 and sugar-driven MN9 unchanged (63 Hz).
   - Prediction to test first: does thirst gain on water cells (up to 300 Hz, both sides, Shiu IDs mirrored by type)
     bring MN9 above FEED_HZ? If not, drinking has to be a labelled rule.
   - Build: lab.py gets thirst that rises over time and when the air is dry (HRN_VP4), and falls on drinking. Water
     gain is about 0.3 + thirst, and thirst lowers sugar gain (ISN logic, labelled a rule). sim.py and the HUD get a
     thirst meter. About 150 lines. Effort: 1-2 runs.

4. **Octopamine as a real arousal state: flight and wind boost motion vision**. Feasibility 45.
   - Why: real flies' motion vision is stronger in flight and while walking. Suver, Mamiya & Dickinson 2012 Curr Biol
     found octopamine cells necessary and sufficient for this, and wind alone gives a transient boost.
     Strother et al. 2018 PNAS (https://pmc.ncbi.nlm.nih.gov/articles/PMC5776785) found OA acts on Mi1, Tm3 and Mi4.
     This would replace the global "octopamine" drug with cell-anchored arousal.
   - Cells: OA-AL2b2 4 (known_nt tyramine, while top_nt is ACh, so the model treats it as excitatory). Its outputs:
     Mi1 21,089 synapses (1,519 cells, ~14 each), C3 16,378, Lawf2 15,513, Tm3 9,554. Also OA-AL2i1-4 to
     Dm/TmY/Pm.
   - Pilot: OA-AL2b2 at 50 Hz alone gives Mi1, Tm3, T4 and HS 0 Hz, which is subthreshold and so gain-like.
     Catch: Mi1, C3 and Mi4 are computed in flyvis, and vision.py only drives T4/T5, Tm and T2/T3 into the spiking
     model. The effect has to be applied in vision.py, as a per-column gain on flyvis Mi1/Tm3 activity (or the drive
     they produce), weighted by OA-AL2b2 synapses per column.
   - Prediction: in experiments/optomotor.py, HS preferred minus null rises at least 30% with OA on, and the
     direction-selectivity index stays within 10%. Also test whether wind (JO-C/E) reaches any OA-* cell; if none
     does, flight sets the drive by rule.
   - Build: vision.py gets a gain hook, sim.py drives OA-AL2b2 when flying or in wind, and the Mind tab gets an
     arousal line. About 120 lines. Effort: 1-2 runs.

5. **Compass, revisited: why PEN_a stays silent, and a bump with ExR6 lifted**. Feasibility 25.
   - Why: a sense of heading is the clearest internal model a fly has. Kakaria & de Bivort 2017
     (https://pmc.ncbi.nlm.nih.gov/articles/PMC5306390) got a persistent bump from a LIF model of the
     protocerebral bridge. Seelig & Jayaraman 2015.
   - Cells: EPG 47, PEN_a 20, PEN_b 22, Delta7 42, ExR6 2, GLNO 4, LPsP 2. EPG to PEN_a is 143 synapses per cell
     and PEN_a to EPG is 5,399 synapses in all. mind.py's "EPG drives no PEN_a" is about firing, not wiring.
   - Pilot: EPG at 100 Hz gives PEN_b 73 Hz but PEN_a 0. In the same run ExR6 fires at 236 Hz, GLNO at 63 and LPsP at
     77. These inhibit PEN_a (ExR6 -3,291, GLNO -4,102), so EPG input reaches PEN_a only through feedforward
     inhibition.
   - Test: silence ExR6 (and GLNO), add a weak tonic bias to EPG/PEN/Delta7, kick one EB wedge for 200 ms, then
     measure bump persistence and width. Prediction: if it is an attractor, the bump stays in one place for more than
     500 ms after the kick. Falsified if it is gone within 100 ms, as before.
   - Build: experiments/compass.py first, about 150 lines. fastbrain needs a sub-threshold bias input for tonic cells
     (Poisson kicks are suprathreshold); this is also needed by item 1. Only if the bump persists: a heading needle in
     the HUD. Effort: 1 run for the test, 2-3 for the game.

Dropped after pilot: antennal grooming. BM_Ant drives DNg15, DNg35 and DNg84 at 120-140 Hz, but DNg12 and DNg11 (the
published anterior-grooming DNs) stay at 0, and JO-C/E reaches none of them. A dFB/ExR1 sleep loop was also dropped:
dFB outputs mostly inhibit hDelta and FC columnar cells, which is CX navigation, not sensory gating.

Neuroscientist, 2026-12-14. Thirst pilot for item 3, then two new items. FastBrain (fix_smell, il3LN6), seeds 1-3, 1 s per
run, MN9 = mean over seeds of the faster MN9 cell. Pilot scripts are in the session scratchpad; nothing committed.

**Item 3, thirst: drinking CAN come from the wiring, but only with the right cells.** The game's water group (all LB3a)
is the wrong group.
   - Group check: Shiu's 18 water IDs are all `side=left` in v783 (Shiu calls it the right hemisphere): 11 LB3a + 7
     LB3c. Shiu's 20 sugar IDs are LB3c 9, LB3d 5, LB4b 4, LB3b 2. So the game's sugar (all 32 LB3c) contains the
     7 water cells. Annotations: no ppk28, Gr or Ir labels. `cell_sub_class=water` marks the 30 LB3a, and
     `water_PN` marks BiT (2 cells).
   - MN9 Hz at 150 / 250 / 400 Hz input. All LB3a: 0 / 1.7 / 18. Shiu 18 IDs: 5 / 50.7 / 85.7 (dose curve
     45:0 100:0 150:5 200:28 225:44 250:51 300:63, threshold about 190 Hz). Shiu IDs mirrored by output similarity
     (36 cells): 2 / 15.3 / 29. Adding the other side halves MN9: other-side LB3a alone gives 0 but recruits
     inhibition. Within Shiu's set, the 11 LB3a alone give 0.3 and the 7 LB3c give 12.3 at 250, but together they
     give 51 (synergy). Sugar for comparison, at 150: all LB3c 77, LB3c minus the water cells 65, Shiu sugar 81.
   - Bitter vetoes drinking: water 250 + bitter 150 gives 1.3 Hz (water 300 + bitter gives 7.3). A full fly with
     water 250 and sugar 52 gives 67.
   - Thirst-state cells do not gate it. With water at 250: ISN at 100 gives 53.7 (vs 50.7). With water at 150, ISN
     gives 15.7 (vs 5), the wrong sign for Jourjine 2016 (ISN activity means "not thirsty"). ISN's 2-hop path to MN9
     is -13. ITP (8, the antidiuretic thirst hormone; Galikova et al. 2018) has 2 output synapses in total, so it is
     neurosecretory and cannot act here. BiT (water_PN) at 150 gives MN9 0; it projects to SMP/FB, not the SEZ.
   - 2-hop signed paths to MN9 (synapses, no direct GRN->MN9). Water 18: +597 / -261, net +336 (19 per cell), via
     CB3958 +148, CB0919 +100, CB0278 +84, CB0393 +76, CB0055 -90. Sugar 20: +1221 / -592, net +629 (31 per cell),
     via CB0573 +508, CB0393 +204, CB3958 +148, DNge031 -324. Water shares CB3958/CB0393 with sugar but not sugar's
     main relay CB0573, so it is a weaker, partly separate route.
   - Decision: drinking is wiring (Shiu water IDs -> MN9). The thirst input gain is a labelled rule, like hunger's
     sugar gain. It must go above sugar's ceiling: about 1.7x STIM_HZ at full thirst. The ISN trade-off (thirst lowers
     sugar gain) stays a labelled rule, because the ISN wiring can't carry it.
   - Build spec:
     - lab.py: add `WATER_IDS` (Shiu's 18 root IDs). sim.py's `SENSES['water']` and lab's water food drive that ID
       group instead of LB3a (add a group in FastBrain or sim's resolver). Leave sugar as all LB3c.
     - `World.thirst` 0..1 starts at 0.3, rises about 1/3 as fast as hunger and 2x in dry air (HRN_VP4 contact, if
       present), and falls by a fixed amount per sip while `eating` on water.
     - Water rate = STIM_HZ x (0.3 + 1.4 x thirst), which is 45 Hz quenched and 255 Hz parched. Sugar gain x
       (1 - 0.4 x thirst), labelled ISN rule.
     - Readouts: MN9 (existing) and a thirst meter in state/HUD. Replace "this model has no thirst" with an
       explanation line.
     - experiments/thirst.py, about 60 lines: thirst 0 / 0.5 / 1, 3 seeds x 1 s.
     - Prediction: MN9 at thirst 1 >= 20 Hz (pilot 51), at thirst 0 < 5 Hz (pilot 0), with a monotone curve, and
       thirst 1 + bitter < 20 Hz (pilot 1.3). Fails if thirst-1 MN9 < 20 Hz in 2 of 3 seeds.
     - sim.py self-check: one assert. In all, about 120 lines. Effort: 1 run.
   - Caveat for README: the water drive is one-sided (Shiu's IDs). Bilateral water is weaker (29 Hz at 400) because
     the other side's LB3a recruits inhibition.

6. **Escape style: fast looms trigger the giant-fiber jump, slow looms trigger the other escape neurons first**.
   Feasibility 55.
   - Why: real flies pick a fast short-mode takeoff (GF) for fast approaches and a slower long-mode takeoff
     (non-GF DNs) for slow approaches. The GF sums LC4's angular velocity and LPLC2's angular size. Sources:
     von Reyn et al. 2014 Nat Neurosci; von Reyn et al. 2017 Neuron (https://www.pubmed.gov/28641115/);
     Ache et al. 2019 Curr Biol.
   - Cells: LC4 104, LPLC2 210, DNp01 2, DNp02 2, DNp04 2, DNp06 2, DNp11 2. Wiring splits cleanly: LC4->DNp02 1001,
     LC4->DNp11 923, but LPLC2->DNp02 5 and LPLC2->DNp11 19. LPLC2->DNp06 1003, LC4->DNp06 163. Both feed DNp01
     (805 / 1080) and DNp04.
   - Pilot (2 seeds, 1 s), DNp01 / DNp02 / DNp04 / DNp06 / DNp11:
     - LC4 at 150: 114 / 145 / 191 / 2 / 143.
     - LPLC2 at 150: 168 / 0 / 158 / 101 / 0.
     - LC4 at 60: 60 / 85 / 131 / 1 / 89.
     - LPLC2 at 60: 125 / 0 / 98 / 5 / 0.
   - Catch: vision.py drives LC4 and LPLC2 only through T4/T5/Tm. Check that LC4 is reached at all.
   - Prediction: for a looming disc in vision.py at l/v 10 ms vs 80 ms, the first DNp01 spike leads the first DNp02 /
     DNp11 spike for the fast loom and lags it for the slow loom. Falsified if the order is the same for both.
   - Build: experiments/escape_mode.py (about 100 lines). If it passes, sim gets a second escape command (non-GF
     ensemble) and Godot gets a wings-up-then-jump takeoff vs an instant jump. Effort: 1-2 runs.

7. **Visual retreat: something looming in front makes it back away through LC16 -> MDN**. Feasibility 60.
   - Why: in the game, MDN (backward walking) fires only when the player presses "moonwalk". Real flies back away
     from frontal threats through LC16 -> MDN. Sen et al. 2017 Curr Biol 27:766
     (https://janelia.org/publication/moonwalker-descending-neurons-mediate-visually-evoked-retreat-drosophila);
     Wu et al. 2016 eLife (LC16 activation -> backward walking).
   - Cells: LC16 151, MDN 4. LC16's biggest input is Tm20 +12,655, which vision.py already drives. MDN's inputs:
     DNpe023 +351, LAL160/161 +348, CB0095 -581.
   - Pilot (2 seeds): LC16 at 150 gives MDN 37 Hz (above CMD_HZ 30), DNa02 40, DNp01 0, DNp09 0. LC16 at 60 gives
     MDN 0.
   - Prediction: a dark object expanding in the frontal field (vision.py looming disc, front) drives MDN >= 30 Hz in
     at least 2 of 3 seeds, and a receding one or a lateral loom drives MDN < 10 Hz. Falsified if vision never lifts
     LC16 enough to reach MDN; then report the gap and drive LC16 from the game's shadow, labelled.
   - Build: add MDN to the vision.py looming check (or write experiments/retreat.py, about 80 lines). Nothing new is
     needed in sim, because COMMANDS already maps MDN to 'back'. Effort: under 1 run.

Rejected today: female receptivity (song -> vpoEN). Song at 150 Hz leaves vpoEN, pC1 and oviDN at 0, even with pC1
driven at 60 Hz. vpoEN at 100 Hz drives DNp13 69 Hz, so the circuit exists downstream, but the hearing input never reaches it.

Neuroscientist, 2026-12-14 (afternoon). Wiring-only items: no flyvis anywhere. FastBrain (fix_smell, il3LN6), seeds 1-3
(survey seeds 1-2), 1 s per run from rest, Hz = the faster cell of a type unless L/R is given. Pilot scripts
(survey.py, side.py) are in the session scratchpad; nothing committed. Cell types are from neuron_annotations.tsv.

9. **Humidity: moist and dry air, felt by the real hygroreceptors, reach two descending neurons, with dry opposing
   moist at DNp44**. Feasibility 75.
   - Why: the fly lives by air moisture (it dries out in minutes) and today's thirst has no air to feel. This is a
     whole sense, from the receptor to a DN, carried by the wiring alone, and it lands on DNb05, which the game
     already reads out as "heat/humidity". Knecht et al. 2017 eLife (https://elifesciences.org/articles/26654): Ir40a
     dry cells (VP4) and Ir68a moist cells (VP5) together set humidity preference. Marin et al. 2020 Curr Biol
     (https://pmc.ncbi.nlm.nih.gov/articles/PMC7443704): VP4 dry PNs make a large share of DNp44's input, two synapses
     from the hygroreceptors.
   - Cells: HRN_VP4 29 (dry, 15 L / 14 R), HRN_VP5 16 (moist), TRN_VP1m 13 and HRN_VP1d 16 (tentative humid /
     evaporative cooling, not used), DNp44 2, DNb05 2. DNp44's inputs: VP4+_vPN -276 and VP4_vPN -253 (GABA vPNs, so
     dry INHIBITS it in this model; Marin did not give a sign), VP5+Z_adPN +166. DNb05's biggest inputs are visual
     (LPLC4 +3,863), so it is a multisensory DN, not a humidity cell.
   - Pilot. Moist VP5 at 50 / 100 / 150 / 250 Hz: DNb05 38 / 72 / 90 / 118, DNp44 0 / 2 / 7 / 20 (seeds 20/18/21 at
     250). One side, VP5 at 250: left gives DNb05 L114/R0, DNp44 L20/R0; right gives DNb05 L9/R117, DNp44 L0/R8. Dry
     VP4 at 150: DNb05 23, DNp44 0. Opponent: VP5 250 + VP4 150 gives DNp44 0/0/0 (vs 20), while DNb05 stays ~130.
     VP1d at 150 gives DNb05 73, VP1m 29, VP1l 0.
   - Rejected part: dry air does NOT reach thirst. VP4 at 50-250 Hz leaves MN9, ISN and BiT at 0 Hz, so "dry air
     makes it thirstier" stays a labelled rule (the item-3 spec already planned it).
   - Prediction (experiments/humidity.py, 3 seeds): moist air on one antenna (VP5 that side at 250 Hz) gives
     ipsilateral DNb05 >= 60 Hz and contralateral < 20 Hz, and DNp44 >= 10 Hz in at least 2 of 3 seeds; adding dry
     air (VP4 at 150) brings DNp44 under 3 Hz. Falsified if moist+dry DNp44 is at least half of moist alone, or if
     DNb05 is not ipsilateral on both sides.
   - Build:
     - lab.py: `HUMID_TYPES = {'moist': ['HRN_VP5'], 'dry': ['HRN_VP4']}` added to SENSOR_TYPES. Water dishes give off
       moisture that falls off like smell (reuse the SMELL_RANGE fall-off and the per-antenna ANTENNA offset), and
       the room has an ambient dryness. Moist Hz = 250 x moisture per side, dry Hz = 150 x dryness (rule, like wind's
       JO rule). Thirst rises 2x faster while dryness > moisture (labelled rule).
     - sim.py: SENSES 'moist'/'dry'; COMMANDS gets ('humid', 'DNp44', 'moist air (DNp44)'); the DNb05 Mind line
       (sim.py ~649) names moisture as well as heat.
     - Godot: no new animation; the new command shows in the Mind/chart rows by name. Optional humidity meter.
     - experiments/humidity.py about 70 lines, sim.py self-check one assert. About 140 lines in all. Effort: 1 run.
   - Caveat for README: DNp44 is weak (~20 Hz at 250 Hz input). No humidity steering: DNa02 stays 0-4 Hz, so
     moving toward or away from damp air would be a rule.

10. **Ocelli: a darkened lateral ocellus drives its own DNp28, a horizon/righting signal that bypasses flyvis**.
    Feasibility 60.
   - Why: the three ocelli tell a flying fly where the bright sky is, for righting the head and body. This is a
     second, wiring-only route from light to a DN, and FlyWire has it complete. Dorkenwald et al. 2024 Nature
     (https://www.nature.com/articles/s41586-024-07558-y, ocellar circuit section): 273 ocellar photoreceptors,
     each ocellus in its own part of the ocellar ganglion, and "twelve OCG01 interneurons and two descending neurons
     (DNp28, one per lateral ocellus)" form the main pathway; DNp28 projects to the neck, wing and haltere tectula.
   - Cells: ocellar photoreceptors have no cell_type; take `cell_sub_class == 'ocellar'` (273: 100 left, 97 right,
     76 centre = median ocellus). OCG01a-f 12, OCG02a-c 8, OCC01a/b, DNp28 2. DNp28 inputs: photoreceptors +567
     direct, OCC01a +279, OCC01b +72.
   - Pilot. Left ocellus at 30 / 60 / 100 / 150 Hz: DNp28 L 29 / 61 / 86 / 107, R 0 (seeds 26/32/28 at 30). Right
     ocellus at 150: DNp28 R 126, L 0. Median ocellus at 150: DNp28 0/0 but DNb06, DNp18, DNpe017 ~90 and DNp20 76.
     L150 + R75: DNp28 108 / 87, so it is graded but compresses near the top. No game DN moves (DNp15, DNa02,
     DNp01 0).
   - Catch, the sign: real ocellar photoreceptors are histaminergic (inhibitory); FlyWire predicts serotonin for 223,
     and the model makes 262 of 273 excitatory. Real ocellar L-cells and DNs fire for DIMMING. So the input must be
     a labelled transduction rule: photoreceptor Hz = k x darkening of that ocellus (not brightness). Say so in the
     README.
   - Prediction (experiments/ocelli.py, 3 seeds): darkening one lateral ocellus (60 Hz) gives that side's DNp28
     >= 30 Hz and the other < 5 Hz, mirrored for the other side within 25%; DNp28 rises monotonically with dose;
     median-only gives DNp28 < 5 Hz. Falsified if either side fails or the two sides differ by more than 25%.
   - Build:
     - godot: sample three upward brightness values (left, right, median ocellus) from the existing head cameras,
       3 bytes added to the eye packet (or a cheap sky-dot product in main.gd). The scare shadow already passes
       overhead, so it would dim them.
     - sim.py: an `OCELLI` group (the 273 IDs by side), darkening -> Hz rule, COMMANDS gets DNp28 left/right; the
       head rolls a few degrees by DNp28 R - L (like head_yaw from DNp15), and a Mind line "its left ocellus darkened".
     - experiments/ocelli.py about 70 lines. About 130 lines in all. Effort: 1-2 runs (Godot side untestable here).

11. **Bitter recoil: bitter taste drives its own descending neurons (DNp42, DNge067, DNpe007) that sugar never
    touches**. Feasibility 45.
   - Why: in the game bitter only vetoes MN9; the fly never "feels" anything move. Dhanasekar & Devineni 2023 eLife
     (https://elifesciences.org/articles/84856) [CORRECTED 14:47: that paper is Deere et al. 2023; "Dhanasekar" does not
     exist. See Walker, Pena-Garcia & Devineni 2025 Sci Rep for cross-modal inhibition]. The DNs here have no published function, which is why this scores low.
   - Cells: LB1a-d (game's BITTER, 42 cells), DNp42 2, DNge067 2, DNpe007 2, DNpe049 2.
   - Pilot. Bitter at 50 / 100 / 150 / 250 Hz: DNp42 0 / 11 / 30 / 54 (seeds 30/30/30 at 150), DNge067 0 / 24 /
     43 / 67, DNpe007 9 / 40 / 61 / 86. Sugar (LB3c 150) alone: all three 0, MN9 74. Sugar + bitter: DNp42 31, MN9 0.
     One side: left bitter gives DNp42 L11/R0, right gives L0/R11. MDN, DNp09, DNa02 stay 0, so no wiring-made retreat.
   - Prediction: DNp42 >= 20 Hz for bitter at 150 Hz in 3 of 3 seeds, < 2 Hz for sugar, salt or water alone, and not
     reduced by adding sugar. Falsified if any non-bitter taste drives it above 5 Hz.
   - Build: sim.py COMMANDS gets ('bitter_dn', 'DNp42', 'bitter alarm (DNp42)') and a Mind line; Godot could add a
     proboscis flinch on it (labelled: the DN's real output is unknown). About 40 lines. Effort: under 1 run. Do it
     only after 9 and 10.

Neuroscientist, 2026-12-14 (evening). FastBrain (fix_smell, il3LN6), seeds 1-3, 1 s from rest, MN9 = faster MN9 cell,
other Hz = faster cell unless "mean" is given. Every citation below was opened (eLife/PMC page or Europe PMC record).
Pilot scripts (survey.py, p1-p13.py) are in the session scratchpad; nothing committed.

12. **Salt both ways: low salt attracts through LB3b, high salt is vetoed through LB1e (Ppk23-glut) and bitter cells**.
    Feasibility 75.
   - Why: in the game "salt" drives LB3d, which v783 labels `high_salt/heavy_metal`, yet it is the strongest MN9 driver
     of all (84 Hz at 150; Shiu's 20 sugar IDs include 5 LB3d), so the fly loves any amount of salt. Real flies like
     low salt and avoid high salt. Jaeger, Stanley, Weiss, Musso, Chan, Zhang, Feldman-Kiss & Gordon 2018 eLife 7:e37167
     (https://pmc.ncbi.nlm.nih.gov/articles/PMC6181562/): low salt excites Gr64f sweet GRNs (and weakly IR94e); high salt
     excites Gr66a bitter GRNs and Ppk23-glut GRNs, the only VGlut+ GRN class, whose activation is aversive.
   - Cells (v783 cell_sub_class): LB3b 25 `sugar/low_salt`, LB1e 23 (sub_class `glutamate`, the only glutamatergic
     GRN class = our Ppk23-glut candidate), LB1a-d 42 bitter, LB3d 29 `high_salt/heavy_metal`. No direct GRN->MN9
     synapses (LB3b->MN9 0, LB1e->MN9 0); LB1e's top targets CB0159 +1,548, CB0016 +1,139, CB0638 +470.
   - Pilot (MN9, seeds 1-3): low salt LB3b 150 -> 32/46/46 (60 Hz -> 8, 2 seeds). LB1e alone (150 or 300) -> 0.
     High salt LB3b 150 + LB1e 150 -> 0/0/0; + bitter 75 too -> 0/0/0. Sugar LB3c 150 -> 72/73/78; + LB1e 75 ->
     58/54/62; + LB1e 150 -> 31/42/40; LB3c 100 + LB1e 150 -> 6/4/2: LB1e suppresses sugar dose-dependently, as Ppk23-glut
     should. LB3b 150 + LB1e 30 -> 6/10/7, LB1e 60 -> 0/0/1. Caveat: bitter even at 20 Hz silences LB3b's MN9 drive
     (1/2/0), so Jaeger's salt-deprivation state (it removes only Ppk23-glut's effect) can't be shown if high salt also
     drives bitter cells: not proposed.
   - Prediction (experiments/salt.py, 3 seeds): low salt (LB3b at STIM_HZ) MN9 >= 20 Hz in 3/3; high salt (LB3b
     STIM_HZ + LB1e STIM_HZ) MN9 < 5 Hz in 3/3; sugar + LB1e 150 below sugar alone by >= 30% (pilot -47%). Falsified if
     low salt < 20 Hz in 2 of 3 seeds or high salt >= 10 Hz in any seed.
   - Why it matters: one taste, two meanings set by dose, is the classic proof that taste is a valence code, not a
     chemical label. The player sees the same white pile eaten when weak and refused when strong, and the Mind tab can
     say which cells said no (LB1e, "the salt-alarm cells"), not a rule.
   - Build: lab.py FOOD gets 'salt' (weak, LB3b) and 'brine' (LB3b + LB1e; optionally LB1 at a low rate, labelled);
     drop LB3d from salt and leave it unused, with a comment that its label and its wiring disagree. sim.py SENSES
     'salt' -> LB3b, new 'salt alarm' -> LB1e; Mind line when LB1e fires. lab.py's teaching rule (line ~408) treats
     salt as reward; brine must count as punish. Godot: one more food icon. experiments/salt.py about 70 lines, sim.py
     self-check one assert. About 110 lines. Effort: 1 run.

13. **Yeast and protein hunger: taste-peg GRNs keep feeding going once sugar cells start it**. Feasibility 55.
   - Why: the fly has a sugar hunger but no protein appetite, and real flies (mated females most of all) seek yeast.
     Steck, Walker, Itskov, Baltazar, Moreira & Ribeiro 2018 eLife 7:e31625
     (https://pmc.ncbi.nlm.nih.gov/articles/PMC5812714): taste-peg GRNs respond to yeast, are needed to SUSTAIN yeast
     feeding bursts (sensillar GRNs initiate them), and amino-acid deprivation raises the gain of yeast GRNs, not of
     sweet GRNs.
   - Cells: claw_tpGRN 60 (31 L / 29 R) and dorsal_tpGRN 11, sub_class `taste peg`; CB4146 2 (taste-peg mechano,
     drives nothing at 150). tpGRN -> CB0011 +929, CB0499 +645, CB0137 +456 (2-hop to MN9; no direct synapse).
   - Pilot (MN9, seeds 1-3). Taste pegs alone, dose 30/45/60/90/120 Hz: 0,0,0 / 0,2,1 / 25,16,16 / 14,11,8 / 1,3,1:
     an inverted U (DNg48 and DNge023 rise monotonically to 58 and 55 Hz). The synergy is the finding: sugar LB3c 60
     -> 22/12/21, sugar 60 + pegs 60 -> 47/54/53; sugar 90 -> 56/46/45, + pegs 60 -> 57/64/58, + pegs 120 -> 57/68/62
     (no inverted U on top of sugar). Pegs 60 + bitter 150 -> 0/0/0.
   - Prediction (experiments/yeast.py, 3 seeds): weak sugar + pegs drives MN9 at least 1.8x weak sugar alone (pilot
     2.6x) in 3/3, and pegs alone at 120 Hz stay < FEED_HZ (cannot initiate, as in Steck). Falsified if the ratio is
     < 1.3 in 2 of 3 seeds.
   - Why it matters: a second, independent appetite gives the fly a real choice between needs, and the proboscis would
     stay down longer on yeast when protein-starved: an inner state the player can read from behaviour.
   - Build: lab.py FOOD 'yeast' = LB3c at a low rate (initiation via sensillar GRNs; a rule, since yeast's sensillar
     receptors are not labelled in v783) + claw/dorsal_tpGRN at 40 + 40 x protein_hunger Hz (gain = labelled rule from
     Steck). World.protein_hunger 0..1 rises slowly, falls per yeast bite. sim.py SENSES 'yeast', HUD meter. Caution:
     keep the peg rate <= 80 Hz, past the inverted U the pegs alone stop helping. experiments/yeast.py about 70 lines.
     About 130 lines. Effort: 1-2 runs.

14. **Clock gates the ring: DN1pB clock neurons inhibit TuBu01, halving its input to ER4m ring neurons**. Feasibility 30.
   - Why: sleep and the clock are rules in the game (MORNING/EVENING rate bumps, pressure -> ER5); this is the one
     clock -> ellipsoid-body path the wiring carries. Lamaze, Krätschmer, Chen, Lowe & Jepson 2018 Curr Biol
     28:3098 (doi 10.1016/j.cub.2018.07.024, PMID 30270186; abstract read via Europe PMC): DN1p neurons projecting to
     the AOTU inhibit sleep-promoting TuBu neurons, which synapse onto EB R neurons. Guo, Holla, Díaz & Rosbash 2018
     Neuron 100:624 (doi 10.1016/j.neuron.2018.09.002) report anterior-projecting DN1s -> TuBu -> sleep-centric ring
     neurons, but call the path sleep-promoting: the sign of the behavioural effect is disputed, the inhibition is not.
   - Cells: DN1pB 4 (glutamate; known_nt glutamate, CNMa, Dh31), TuBu01a/b, ER4m, ExR1, MeTu2a. DN1pB -> TuBu01a -150,
     TuBu01b -309, TuBu07 -69. TuBu01 -> ER4m +2,684, ExR1 +711, ER5 +37. APDN3 -> TuBu 0. TuBu01's driver MeTu2a
     (+778 / +1,316) gets R7 +417 and DmDRA1 -2,759 (sky/polarisation medulla).
   - Pilot (population means, seeds 1-3; TuBu needs MeTu2a drive, it is silent at rest). MeTu2a 60: TuBu01a 35/35/32,
     TuBu01b 34/35/33, ER4m 14/14/14; + DN1pB 150: 17/16/16, 9/9/10, 7/7/8. MeTu2a 30: TuBu01b 8/8/7 -> 0.7/0.1/0.7,
     ER4m 5.5 -> 1.2. DN1pA has no effect. Odd: ExR1 rises 1.8 -> 10 with DN1pB at MeTu2a 30 (another path; check).
   - Catch: in the game nothing drives MeTu2a (R7 and DmDRA1 are not among vision.py's driven types), so TuBu01 and
     ER4m stay silent and the gate is invisible unless an R7 drive is added (flyvis has R7) or MeTu2a gets a labelled
     ambient-light rule. DN1pB's daily timing must be a rule too (no clock reaches it: its inputs are SLP064 -300,
     SLP364 -256, SMP523/524 +170).
   - Prediction (experiments/clock_ring.py, 3 seeds, MeTu2a 60 Hz): DN1pB at 150 cuts mean TuBu01 by >= 40% (pilot
     -63%) and ER4m by >= 30% (pilot -48%) in 3/3. Falsified if either cut is < 15%.
   - Why it matters: it is the wiring's own route by which time of day changes what reaches the fly's internal
     compass/sleep ring, a first step toward clock -> sleep that is not a rule.
   - Build: experiments/clock_ring.py first (about 70 lines). Only if the game can drive MeTu2a: DN1pB in a clock
     group (peak time a labelled rule), TuBu01/ER4m lit on the brain map, a Mind line. Effort: 1 run test, 2 for game.

Neuroscientist, 2026-12-14 (late). FastBrain (fix_smell, il3LN6), seeds 1-3, 1 s from rest, Hz = faster cell per side
(L/R). Citations opened (PMC / Europe PMC full-text XML). Pilot scripts (survey.py, smell.py, heat.py, heat2.py) in the
session scratchpad; nothing committed. Only one item survived: the rest are rejections below.

15. **Heat avoidance: a heat lamp on one side drives the OPPOSITE side's steering neuron DNa01, so the fly turns away
    from heat through the wiring**. Feasibility 55.
   - Why: real flies compare the two antennae and turn away from the warmer side; 0.1-0.2 C between the aristae
     predicts turn direction, one antenna removed biases turns toward the lesioned side, and the hot cells with
     Gr28B.d are needed. Simões, Levy, Zaharieva, Vinson, Zhao, Alpert, Kath, Para & Gallio 2021 Nat Commun 12:2044
     (https://pmc.ncbi.nlm.nih.gov/articles/PMC8024383). DNa01 and DNa02 both rise before ipsilateral steering, with
     DNa01 linked to sustained low-gain steering: Rayshubskiy, Holtz, Bates, Vanderbeck, Serratosa Capdevila, Rockwell &
     Wilson 2025 eLife 13:RP102230 (https://elifesciences.org/articles/102230, full text read via Europe PMC
     PMC12279373). Caveat: only DNa02 was activated unilaterally there; DNa01's causal role is called unclear by a reviewer.
   - Today in the game a heat lamp is only FELT (DNb05 ipsilateral, Mind line); nothing makes the fly leave it, and
     sim.py/lab.py never read DNa01 (steering = DNa02 L-R, TURN_HZ 60).
   - Cells: TRN_VP2 7 (3 L / 4 R; heat), TRN_VP3a/b (cold), HRN_VP5 (moist), DNa01 2, DNa02 2, DNb05 2. No direct
     TRN_VP2 -> DNa01/DNa02 synapses. Signed 2-hop, VP2 right: to DNa01 L +60 (via SAD085 R), DNa01 R +581 (via
     DNae007 R), DNa02 L +1,200 (SAD085), DNa02 R +742 (DNae007). So the contralateral DNa01 drive is NOT the 2-hop
     path (the ipsilateral DNa01 gets more 2-hop drive and stays silent): developer must trace 3-hop / inhibition onto
     the ipsilateral DNa01 and report it.
   - Pilot (DNa01 L/R per seed 1/2/3). Right heat 60 Hz: 5/0, 1/0, 1/0. 90: 6/0, 10/0, 5/0. 117 (= the game's lamp one
     cell beside it: STIM_HZ x exp(-1/4) x ~1): 10/0, 13/0, 10/0. 150: 14/0, 13/0, 15/0. 200: 19/0, 18/0, 16/0.
     Left heat 150: 0/8, 0/8, 1/6 (the left lamp gives ~half: VP2 3 L vs 4 R cells). DNa02 goes the same way, weaker:
     right heat 117 -> L 8-9 / R 0-1. Both antennae warm 75: DNa01 5-7 / 1-2 (small, near-symmetric). Right 117 +
     left 40: DNa01 8-11 / 0.
   - Specificity controls (same side, same or higher rate, same ipsilateral DNb05 drive): cold right 200 -> DNa01 0/0
     x3 (DNb05 109-113), moist right 200 -> DNa01 0-1/0 (DNb05 105-106), dry 150 -> 0-5 mixed, smells (fruity, vinegar,
     DM1, DP1m, cVA left 150) all drive the SAME-side DNa02 (37-53 Hz), i.e. toward. So "any extra one-sided
     excitation" turns it toward; only heat turns it away. Rate dependence is monotone from 60 to 200 Hz; below ~60 Hz
     (a lamp 2+ cells away) the effect is lost in noise.
   - Prediction (experiments/heat_turn.py, fresh seeds 4-6, 1 s): right heat at 117 Hz gives DNa01 L >= 6 Hz and
     DNa01 L - R >= 5 Hz in 3/3 seeds, mirrored for left heat at 117 Hz (DNa01 R - L >= 3 Hz in 2/3, since left VP2 has
     3 cells); moist and cold at 200 Hz on one side give |DNa01 L - R| < 2 Hz in 3/3. Falsified if the heat-side sign
     is wrong in any seed, if L - R < 3 Hz in 2 of 3 seeds, or if moist/cold give >= half the heat asymmetry.
   - Why it matters: the first wiring-made AVOIDANCE in the model (every smell, CO2 included, steers toward), and the
     fly would visibly walk away from a lamp the player puts beside it, with the Mind tab naming the hot cells and the
     far-side DNa01 rather than a rule.
   - Build: sim.py COMMANDS gets ('dna01_l', 'DNa01@left', 'fine steer left (DNa01 L)') and right; lab.react's turn adds
     a DNa01 term: turn = DNa02 L-R + k x DNa01 L-R with a separate threshold (DNA01_HZ ~5, k ~ TURN_HZ/10), labelled a
     rule for DNa01's gain (Rayshubskiy: low-gain, sustained), and it must not change optomotor/smell turning (check
     README's numbers: DNa01 is 0 in wind and has the wrong sign for a leftward drum, so print optomotor DNa01 too).
     Mind line "it turns away from the warm side (left DNa01, fed by the right hot cells)". sim.py self-check: lamp
     beside -> DNa01 far side > near side. experiments/heat_turn.py about 70 lines. About 110 lines in all. Effort: 1 run.
   - Caveat for README: weak (10-15 Hz at a lamp's side), left/right unequal (3 vs 4 VP2 cells), and DNa01's causal
     effect is not established in the literature; the game's DNa01 gain is a rule.

Neuroscientist, 2026-12-14 (16:30). FastBrain (fix_smell, il3LN6), seeds 1-3 (controls seeds 1-2), 1 s from rest, Hz =
faster cell per side (L/R per seed). Citations fetched (Europe PMC full text / PubMed abstract). Scripts survey.py,
loom.py, ctrl.py in the session scratchpad; nothing committed.

16. **Escape direction: a shadow on one side drives the FAR side's steering neurons (DNa02, DNa01), so the fly jumps
    or turns away from it, while an object-tracking input (LC10) turns it toward**. Feasibility 60.
   - Why: "Flies orient their escape takeoff away from the direction of a looming stimulus" (quoted in Dombrovski,
     Peek, Park, Vaccari, Sumathipala, Morrow, Breads, Zhao, Kurmangaliyev, Sanfilippo, Rehan, Polsky, Alghailani,
     Tenshaw, Namiki, Zipursky & Card 2023 Nature 613:534, https://pmc.ncbi.nlm.nih.gov/articles/PMC9849133, citing
     Card & Dickinson 2008 Curr Biol 18:1300); their Discussion speculates that left and right DNs of one type, driven
     unequally by a side loom, could vote for lateral moves (they tested only A-P: DNp02 back, DNp11 forward; DNp04
     omnidirectional, no azimuth tuning). Control from the literature: unilateral LC10 activation "recapitulates the
     orienting" toward a female (Ribeiro, Drews, Bahl, Machacek, Borst & Dickson 2018 Cell 174:607,
     https://pubmed.ncbi.nlm.nih.gov/30033367; shown in males, v783 is female: caveat).
   - Today the shadow drives LPLC2 on both sides (lab.py senses: rates['LPLC2'] = STIM_HZ x loom, no direction) and the
     escape is a GF jump with no direction; README/item 7 note "the shadow has no direction".
   - Cells: LPLC2 210, LC4 104, LC6 125, LC17 276, LC10a 234, LC10d 188, DNa02 2, DNa01 2, DNp01 2, PVLP141.
     LPLC2 L -> DNa02 / DNa01 direct 0 synapses both sides; LPLC2 L -> DNp01 L +458 / R 0, -> DNp04 L +607. Top signed
     2-hop LPLC2 L -> DNa02 R is through PVLP141 L (w1 x w2 / 100 = +78; next SAD013 L -10). PVLP141 is also the heat
     path of item 15: developer should print PVLP141 L/R and silence it as the mechanism check.
   - Pilot, LPLC2 left only (DNa02 L/R, DNa01 L/R, seeds 1/2/3): 19 Hz 0/0 all, DNa01 0/0-1 (GF 32-34/24-28 already);
     40 Hz DNa02 0/2, 0/3, 0/6, DNa01 0/7, 0/5, 0/10; 75 Hz DNa02 0/33, 0/31, 0/34, DNa01 0/29 x3; 150 Hz DNa02 0/36,
     0/29, 0/26, DNa01 0/34, 0/36, 0/33. Right 150 mirrors: DNa02 45/0, 43/0, 44/0, DNa01 32/0, 29/0, 30/0. Both sides
     75: DNa02 2/8, 4/8, 4/7, DNa01 ~0 (near-symmetric). GF 98-137 Hz throughout; MDN 0, DNp09 0-7.
   - Specificity controls (left only, 75 Hz, seeds 1-2, DNa02 L/R): toward = LC10a 82/0, LC10d 86/0 (object/courtship
     VPNs steer to the SAME side, as in Ribeiro), LPLC4 71/14; away = LPLC2 0/32, LC6 0/35, LC17 0/48, LC4 0/12 (DNa01
     0/24), LC18 14/38, LPLC1 0/20; none = LC12 0/3, LC13, LC21, LC25, LC26, LC16 0/6. Earlier controls: every smell
     and CO2 steer toward (item 15 list), heat L 150 DNa02 0-4/0-4. So "any one-sided excitation" does not give
     away-steering; the looming family does, the object family gives the opposite sign.
   - Rate check: the game's loom ramps LPLC2 19 -> 150 Hz over 8 chunks (400 ms). The away signal needs >= ~40 Hz and is
     ~30 Hz from 75 Hz up, BELOW TURN_HZ 60, while the GF (CMD_HZ 30) already fires at 19 Hz. So in the game the jump
     will come before the direction exists unless the direction is read as a vote over the loom. Developer must
     measure GF vs DNa02-contra onset in 50 ms chunks first (risk; this is why feasibility is 60, not 80). Vision path
     (flyvis LPLC2 ~32 Hz for a frontal loom) is not part of this item.
   - Prediction (experiments/loom_side.py, fresh seeds 4-6, 1 s): LPLC2 left 75 Hz gives DNa02 R >= 20 Hz and DNa02 L
     <= 5 Hz in 3/3, mirrored for right; LPLC2 both 75 gives |DNa02 L - R| < 10 Hz in 3/3; LC10a left 75 gives DNa02
     L - R >= +30 in 3/3 (opposite sign). Falsified if the away sign is wrong in any seed, if contra - ipsi < 10 Hz in
     2 of 3 seeds, or if LC10a does not steer the opposite way.
   - Why it matters: the shadow is the game's main threat, and today the fly's escape ignores where it comes from. A
     jump/turn AWAY from the shadow's side, made by the wiring, is the first visible avoidance in the model (heat and
     every smell failed), and the LC10 control lets the README say "looming cells push it away, object cells pull it
     toward" with numbers.
   - Build: lab.py: the shadow gets a side (bearing of the hand/shadow vs heading; near eye 1.0, far eye ~0.3, a rule,
     like smell/heat sides), rates['LPLC2@left'/'@right']; World keeps a running vote of DNa02+DNa01 L - R while the
     shadow is up; on the GF jump (or a sub-jump flinch) the fly moves away from the vote's sign (labelled rule: the
     jump's direction gain). sim.py COMMANDS: DNa01 L/R readouts (not there yet; item 15 left them out), Mind line "it
     jumped right, away from the shadow: its left looming cells (LPLC2) drive the right DNa02/DNa01 through PVLP141".
     sim.py self-check: shadow on the left -> right DNa02 > left. experiments/loom_side.py ~80 lines (incl. PVLP141
     silencing and the LC10a control). About 130 lines in all. Effort: 1 run.
   - Caveat for README: left/right only, no A-P (DNp02/DNp11 stay at 0 from LPLC2; LC4 drives them), weak relative to
     the GF, and the left/right vote is the paper's speculation, not a tested result.

Rejected after pilot, one line each:
- CO2 avoidance (ORN_V 34 L / 33 R): left CO2 at 150 drives DNa02 L 27 Hz, right CO2 gives 0-2 Hz everywhere, so it is
  lopsided and turns toward, not away.
- Pheromones: Or47b (ORN_VA1v) at 150 reaches only DNb05 (40 Hz); ORN_DL3 reaches no DN; ppk23 cells are on the legs,
  not in the brain dataset.
- Eye/proboscis grooming: BM_InOm (1,112) drives 10+ DNg types at 100-210 Hz (1.3% of the brain), BM_Taste similar;
  no published grooming DN to check against (the same problem that dropped antennal grooming).
- Leg and wing-margin bitter: those taste cells live in the VNC, not in v783.
- Dry air -> thirst: see item 9 (MN9, ISN, BiT 0 Hz).
- Light arousal via the H-B eyelet (HBeyelet 6 -> l-LNv 8): only 12 synapses (-12, HBeyelet is glutamate here, ACh/
  histamine in known_nt); HBeyelet 150 Hz leaves l-LNv, s-LNv, DN1 at 0, and l-LNv at 150 Hz drives nothing (0.00%).
- Geosmin (ORN_DA2 39): DA2_lPN 80 Hz, lateral horn only; no DN above 6 Hz (DNg30). An alarm smell with no exit.
- Polarised skylight (DRA R7 77 / R8 79 -> DmDRA -> MeTu): one side's DRA R7+R8 at 150 Hz leaves DmDRA1/2, MeTu1 and
  ER4m at 0 Hz (R7DRA -> DmDRA1 688 synapses spread over 77 cells).
- Pharyngeal taste (PhG1-16, 50): drives MN9 27 and MN10 111 Hz, but PhG types carry no modality label and MN10's job
  is unannotated, so nothing can be predicted.
- Vinegar both ways (Semmelhack & Wang 2009 Nature 459:218, PMID 19396157: a higher vinegar dose recruits an extra
  glomerulus that switches attraction to aversion; the abstract does not name it, DM5/Or85a is from the body, not
  re-checked): ORN_DM5 (42) at 150 Hz one side drives no DN >= 8 Hz, and fruity + DM5 vs fruity leaves DNa02 48 vs 44
  Hz same side; DM5 ORN -> DM5_lPN only +1,122 synapses (DM1 +6,199). Every smell tested (fruity, DM1, DP1m, DC4,
  vinegar, cVA) spills into the same SEZ DN set (DNge053, DNg35, DNg84, DNbe007); musty -> DNp32/DNp10 only, no function known.
- VS cells -> DNp20 (DNOVS1-like; VS1-8 -> DNp20 +264, DNb06 +202): not piloted; the game's fly never rolls or
  pitches and the eyes are off in flight, so it would be experiment-only.
- One-sided loom -> ipsilateral DNp04 (LPLC2 L 150: DNp04 158/0, LC4 L 192/0): clean, but Dombrovski et al. 2023 find
  DNp04 "without significant azimuth tuning" and its activation gives omnidirectional takeoffs, so no direction to show.
- Song -> GF and DNb05: JO-A/B 150 both sides drive DNp01 30-44 Hz (already the game's "serenade"), and DNb05 63/15 Hz
  (the game's 'heat/humidity' bar lights during song); not new, only a README/label nit (DNb05 is multimodal).
- Head-bristle touch BM_Hau (L 150) drives the bitter DN DNge067 98/62 Hz and ~15 SEZ DNs: grooming-like spill with no
  published DN to test against (same reason as antennal/eye grooming).
- Rebuild valence.py's pleasure set for LB3b/yeast (item 12 follow-up): not needed. FastBrain probe, 150 Hz, 3 runs,
  pleasure level vs its LB3c ref: sugar 0.99, LB3b 0.25, LB3d 0.64, pegs 0.30, yeast (LB3c+pegs) 1.04, brine 0.10 (LB1e
  pulls LB3b's 0.25 down), water 0.23, bitter 0.00, LPLC2 0.00, none 0.00. Only 50/420 cells are LB3d-only (unused,
  harmless). A rebuild with LB3b (FastBrain, <1 s, no Brian2) gives 391 cells, Jaccard 0.81, and the same readouts
  (LB3b 0.28, yeast 1.16, brine 0.09). Yeast does register. Nit only: valence.py docstring/SENSORY still say LB3d is salt,
  and at game rates the meter stays low (60 Hz: sugar 0.16, pegs 0.17; 40 Hz: 0.07/0.06) because the ref is 150 Hz sugar.

Neuroscientist, 2026-12-19. Two items, both piloted this session with FastBrain (fix_smell, il3LN6, DN1a bias 10 Hz as
sim.py), 1 s from rest, per-seed max Hz over a type's cells. Citations fetched this session. Pilot scripts (apl.py,
apl2.py, aln.py, p3.py, lc10.py) are in the session scratchpad; nothing committed, no code touched.

21. **APL: the one GABA cell that keeps her sense of smell sparse, and so keeps two smells apart**. Feasibility 90.
   - Why: sparse Kenyon-cell coding is what gives a fly separately addressable odour memories. Lin, Bygrave,
     de Calignon, Lee & Miesenbock 2014 Nat Neurosci 17:559 (doi:10.1038/nn.3660, PMID 24561998, PMC4000970):
     Kenyon cells excite the GABAergic APL neuron and APL inhibits them back; breaking that loop "decreases the
     sparseness of Kenyon cell odor responses, increases inter-odor correlations, and prevents flies from learning to
     discriminate similar, but not dissimilar, odors". The README credits the model's 3-6% KC sparseness to the smell
     fix (54 re-signed AL neurons) and never names APL; `grep APL` finds it in no file in the repo.
   - Cells (v783, verified): APL 2 (one per side, top_nt gaba), the 11 KC types 5,177 cells. Synapses KC -> APL
     +116,878 (KCg-m 45,437, KCab 37,155, KCapbp-m 10,276 ...), APL -> KC -98,654, nothing else near it. This is the
     largest reciprocal loop in the model after the optic lobe.
   - Pilot, KC share firing in 1 s (seeds 1-3), APL alive -> APL silenced: fruity 7.15/7.24/7.61% -> 24.71/24.74/24.72
     (3.4x), musty 3.01/3.36/2.94 -> 10.24/10.10/9.99 (3.3x), vinegar 5.41/5.35/5.47 -> 10.10/10.04/9.74 (1.8x). APL
     itself reaches 169-173 Hz on fruity, 110-113 musty, 62-74 vinegar, i.e. it tracks total KC drive. Decorrelation:
     the fruity/musty KC Jaccard goes 0.004 -> 0.046 (12x).
   - Pilot, dose (seeds 1-2, ORN rate -> KC%): APL on 20 Hz 0.44/0.50, 50 3.01/2.57, 100 5.33/5.16, 150 7.15/7.24,
     250 9.08/8.63, 400 10.16/10.57; APL off 0.71/0.42, 7.77/7.20, 19.39/19.61, 24.71/24.74, 28.84/28.76, 31.18/31.20.
     So APL holds the fly's whole odour range inside the published 5-10%, and without it a third of the mushroom body
     answers one smell. It is not true concentration invariance (3.4x over 50-400 Hz with APL, 4.0x without) - do not
     claim that.
   - Pilot, the behavioural half, which is the point: punish fruity for 20 chunks at STIM_HZ, then read
     `odor_values()`. APL alive {fruity -0.94, vinegar -0.14, cva -0.06, musty -0.004}; APL silenced {fruity -0.94,
     vinegar -0.48, cva -0.18, musty -0.06}. The memory spills onto the SIMILAR odour (vinegar, KC Jaccard with fruity
     0.051) 3.4x harder and barely onto the dissimilar one (musty, Jaccard 0.000) - Lin et al.'s result, reproduced,
     and it is the mechanism behind item 20 step 2's "the specificity is the sparse KC gate, not the dopamine term".
     Note the `enable_learning` templates themselves hardly move (fruity 208 -> 225 KCs, vinegar 187 -> 198): the
     spill comes from the live KC spiking during the trial, not from the measured templates. Say so.
   - Prediction (experiments/apl_sparse.py, fresh seeds 7-9, 1 s): (a) silencing APL raises the fruity KC share by
     >= 2.5x and takes it above 20% in 3/3, and APL itself fires >= 100 Hz on fruity with the loop intact in 3/3;
     (b) the fruity/musty KC Jaccard at least triples; (c) after the same 20 punish chunks, |vinegar| rises >= 2x with
     APL silenced while |musty| stays <= 0.15. Falsified if (a) is under 1.5x in any seed, or if (c) moves vinegar and
     musty by the same factor (that would make it a global gain change, not a similarity effect).
   - Why it matters for her experience: this is the cell that decides how much of her brain any one smell is allowed
     to occupy, and the pilot shows it also decides whether a bad memory of one smell poisons the next one. It is pure
     fast GABA, so unlike sleep, persistence and the compass it is fully inside this model's reach - no slow state
     needed. Expect a POSITIVE; the honest negative here is only the weak concentration invariance.
   - Build: a Mind/Chart row for APL Hz and the live KC share (sim.py already computes the KC share in
     experiments/dan_odour.py - lift it), an "APL" toggle alongside the existing drug/wiring switches so the player can
     break the loop and watch the smell flood the mushroom body, one explain() line, experiments/apl_sparse.py
     (~90 lines), a README bullet under "Smell fix" naming APL as the cell behind the sparseness the README already
     claims. ~150 lines. Effort: 1 run. Regression risk: the learning self-checks and the odor_values figures in
     Readme - re-run them, and seed the block (the lesson from 2026-12-15/16).

22. **Object fixation: a small moving object turns her TOWARD it through LC10d -> AOTU025 -> DNa02, the first sense in
    this model that crosses TURN_HZ on its own**. Feasibility 80.
   - Why: every steering attempt so far has failed at the threshold - smell 0-2.5 Hz at a real antenna spacing, wind 0,
     heat 0-4, and the looming "away" vote 26-36 Hz against TURN_HZ 60. LC10 is the exception. Ribeiro, Drews, Bahl,
     Machacek, Borst & Dickson 2018 Cell 174:607 (doi:10.1016/j.cell.2018.06.020): LC10 neurons respond preferentially
     to small moving objects, silencing them leaves the fly unable to orient toward or stay near the target, and
     unilateral activation "recapitulates the orienting" to that side. Item 16 used LC10a only as a sign control and
     never built it; `grep LC10` finds it in no file in the repo.
   - Cells (v783): LC10a 234 (L 115 / R 119), LC10d 188 (93/95), LC10b 84, LC10c-1 102, LC10c-2 101, LC10e 103,
     LC10f 4; DNa02 2, DNa01 2; LPLC2 210 for the contrast. LC10d -> DNa02 is 0 direct synapses both sides; the 2-hop
     signed route is ipsilateral and dominated by AOTU025 (w1 x w2 / 100 = 1,251), then AOTU015a 432, AOTUv3B_P02 271,
     LAL027 263 - the anterior optic tubercle, which is where Ribeiro et al. put LC10's output. The contralateral route
     is near zero (CB3127 113). Developer: print and silence AOTU025 as the mechanism check.
   - Pilot (probe, 1 s, DNa02 left/right Hz). **LC10d is the symmetric channel, LC10a is not.** LC10d left 40 Hz:
     51/0, 44/1, 50/0 (seeds 4-6); LC10d right 40: 0/44, 0/43, 0/44. LC10d left 75: 92/0, 90/0, 88/0; right 75:
     0/55, 0/66, 0/63. LC10a left 40: 71/0, 82/0 but right 40 only 0/25, 0/19, 0/19 - the same left-DNa02 bias that
     spoiled smell steering. LC10a+LC10d together: left 40 96/0, 97/0, 98/0 and 75 132/0, 130/0, 128/0; right 75
     0/92, 0/94, 0/87 (but right 40 collapses to 0/14-26, so the pair is only mirrored at 75+). Both sides at once
     (object straight ahead), LC10d 40: 43/28, 39/29, 36/32 - small residual left bias, honest. Opposite sign, as in
     item 16: LPLC2 left 75 gives DNa02 0/33, 0/26 (contralateral, and below TURN_HZ) while DNp01 reaches 90-103.
     DNa01 follows LC10d weakly and ipsilaterally (25/0 at 75); MDN and DNp09 stay 0 throughout.
   - Prediction (experiments/fixation.py, fresh seeds 7-9, 1 s): (a) LC10d on one side at 75 Hz gives ipsilateral
     DNa02 >= 50 Hz and contralateral <= 5 Hz in 3/3, for BOTH sides; (b) at 40 Hz ipsilateral >= 35 Hz and the
     left/right asymmetry stays under 25% (measured 44-51 vs 43-44); (c) LPLC2 on the same side gives the opposite
     sign in 3/3 (contralateral DNa02 > ipsilateral), so "object pulls, looming pushes" is a real double dissociation;
     (d) silencing AOTU025 drops the LC10d-driven DNa02 by >= 70% in 3/3. Falsified if (a) fails on the right side -
     that would mean this is the DNa02 left bias again and not the wiring - or if (d) leaves it above 50%.
   - Why it matters: the player would, for the first time, see her turn toward something because her brain turned her,
     not because the script did. With the looming contrast in the same scene (item 16), one visual channel pulls her
     in and another pushes her away, from the same eye, and the Mind tab can say which is winning. Fast synapses only;
     expect a POSITIVE.
   - Build: lab.py gets a small moving object (a mote, or the existing hand at small angular size) with a bearing, and
     drives rates['LC10d@left'/'@right'] like the shadow drives LPLC2 (a labelled rule for the bearing -> rate curve,
     near eye 1.0, far eye ~0.3, as item 16 specifies for LPLC2); FastBrain needs per-side LC10d groups (one line,
     the pattern OCELLI already uses). sim.py: DNa02 L/R are already read for steering - add an LC10d row, an
     explain() line and a self-check (object on the left -> left DNa02 > right). experiments/fixation.py ~90 lines
     including the AOTU025 silencing and the LPLC2 sign control. ~160 lines. Effort: 1 run.
   - Caveats for the README, all up front: Ribeiro et al. tested MALES and courtship, v783 is female - the claim here
     is only that the female connectome carries the same LC10 -> AOTU -> DNa02 route and that it steers in the model,
     not that she is courting; LC10a is lopsided and should NOT be the channel the game drives; the bearing -> rate
     curve is a rule, not vision (whether the flyvis path can drive LC10 at all is untested - vision.py feeds T4/T5,
     Tm, T2/T3 and LPLC2 only, and that experiment should be its own follow-up, not part of this item); the bilateral
     case keeps a small left bias.

Rejected after pilot this round, one line each:
- Song -> her receptivity (Wang et al. 2021 Nature 589:577; vpoEN 4 cells, vpoDN = DNp37 2): the wiring step exists
  (vpoEN -> DNp37 +169, pC1a -> DNp37 +382) but the song never gets there. JO-A+JO-B at 75/150/250 Hz leave vpoEN,
  DNp37 and every pC1 at 0 Hz in 2/2 seeds while DNp01 reaches 40/66/101 and DNb05 31/62/87. JO-A -> vpoEN is ONE
  synapse; vpoEN's inputs are AVLP cells (CB1484 +704, CB2633 +278, AN_AVLP_12 +126). Her acceptance stays rule-driven,
  as item 18 built it.
- Antennal-lobe gain control (Olsen & Wilson 2008 Nature 452:956, doi:10.1038/nature06864): the model's AL has almost
  no lateral inhibition. Silencing all 429 ALLN cells and driving fruity, DM1_lPN goes 57 -> 82 Hz at 20 Hz ORN drive
  (+44%) but 312 -> 320 at 400 Hz (+2.6%) - the opposite of divisive gain control, which should bite hardest at high
  concentration. The compression that is there (20x ORN drive -> 5.5x PN) is LIF saturation at an unphysiological
  250-310 Hz, not inhibition. Mixture suppression is 7%: fruity 150 gives DM1_lPN 243 Hz, fruity+musty 226, and with
  the ALLNs silenced 258 vs 255. Worth one honest README line ("her smells barely mask each other, where a real fly's
  do"), not a feature.

## Run 2026-12-14 10:10 (branch auto/2026-12-14, worktree C:\Users\Niloy\flybrain-auto\wt-2026-12-14)
Note: backlog items 1 (cold/DN1a) and 2 (head gaze/DNp15) were already built overnight on unmerged branches
feature/cold-sleep and feature/head-gaze (interactive session). Skipped here; they await the user's merge.
godot/main.gd and the .py files are LF in git (CRLF only in the working tree via autocrlf): edit scripts must
normalise \r\n either way.

### Item 3: Thirst — DONE (code 90, sim 86)
- Commits: e56d79c (WATER_IDS = Shiu's 18 water GRNs, World.thirst, water gain 0.3+1.4*thirst, sugar x(1-0.4*thirst)),
  d618423 (Godot thirst meter + feelings trace), 14cac55 (experiments/thirst.py), 557828a (README), 15226ae (review fixes).
- experiments/thirst.py (seeds 1-3, MN9 Hz): thirst0 0/0/0, thirst0.5 5/6/3, thirst1 64/46/49, thirst1+bitter 8/6/12. PASS.
  Simulator: 8 seeds at thirst 1 all >= 46 Hz. 11 LB3a alone 0.1 Hz, 7 LB3c alone 13, all 18 = 52: water's MN9 drive
  goes through the LB3c members (documented in README).
- Rules, labelled: thirst gain, hunger/thirst trade-off (ISN wiring can't carry it). Not built: dry air (no humidity in
  the world; HRN_VP4 unused).
- Open nits: "~190 Hz" crossover is interpolated, not measured; experiments/thirst.py needs PYTHONPATH=. (as other
  experiments); sugar+water touching at once double-drives the 7 shared LB3c cells (ponytail comment in lab.py).
- Godot HUD not run (no Godot binary in the agent env): user should eyeball the thirst meter and the feelings chart.

### Item 7: Visual retreat LC16 -> MDN — NEGATIVE FINDING, documented (code 88, sim 86)
- Commits: 0edff91 (experiments/retreat.py; facet_dirs moved into vision.py, verified byte-identical for optomotor),
  f4b26ba (README limits paragraph), 77c535f (review nits).
- retreat.py, 3 seeds: front loom / recede / side loom -> LC16 0 Hz (0% active), Tm20 0, MDN 0/0/0. Control LC16 @150 Hz
  -> MDN 34.4/33.5/34.6 (and DNa02 ~41). Wiring is there; the eye isn't: flyvis Tm20 peaks +0.12 (ceiling ~0.14 for
  any contrast, light adaptation) vs calibration spike threshold 0.257. LC16's other inputs (Tm37, Tm21, Tm5f, Tm36)
  are not in flyvis; Tm16 has no column in ol_columns.csv. optomotor.py re-run by simulator (6 seeds): matches README.
- Not done (decision): no shadow->LC16 rule; the shadow has no direction, so it would make every scare a backward walk.
- Possible follow-up (needs the user's call, it changes calibration): a per-type Tm20 threshold set from a looming
  calibration instead of drifting texture. LC16 self-excitation (+1762) might amplify any start.

### Item 6: Escape style (GF vs LC4->DNp02/DNp11) — UNTESTED/INCONCLUSIVE, documented (code 80, sim 85)
- Commits: cbd89bd (experiments/escape_mode.py), 39c382f (README), e333926 (must-fixes: silent DNs score untested,
  raw FlyWire synapse counts, README no longer claims the wiring splits the modes). Fix commit checked by the
  orchestrator (diff read), not by a fresh reviewer run.
- Through the eyes: LC4 ~0 Hz (1-3% of 104 cells ever spike), DNp02/DNp11 silent for l/v 10 and 80 ms, DNp01 fires
  (fast +65 ms, slow -80 ms re contact; loom-driven, grey alone = 0). Control LC4 @150 Hz -> DNp02 ~140, DNp11 ~115,
  and DNp01 ~110 Hz/cell too. LC4 inputs (raw syn): T2 22,193, TmY3 19,480 (not in ol_columns -> undriven), Tm4 14,215,
  Tm2 12,407, Tm3 6,516. T2/Tm3 never spike during looms.
- Same root cause as item 7: every non-motion type spikes only above the 99.85th pct of its drifting-texture response.

### Backlog item 8 (added by orchestrator from simulator's recommendation): looming-aware calibration
- Simulator's honest protocol: ONE global rule for all non-motion types, fitted on a mixed stimulus set (texture,
  flashes, looms, recedes) chosen before seeing DN output, frozen before re-running retreat.py / escape_mode.py.
  Must keep: vision.py loom>recede>sweep for LPLC2 and DNp01; optomotor numbers within seed noise; grey -> 0 spikes.
  Held-out check: LC4 rate rises with angular velocity across l/v values not used in fitting (Ache et al. 2019).
  Ceiling: TmY3 (~15% of LC4 input) and LC16's Tm37/Tm21/Tm5f/Tm36 stay unmapped.

### Backlog item 8: looming-aware calibration — NEGATIVE, reverted
- Commits: 7daa2f9 (frozen rule), 143cc70 (MISNAMED "Revert...": actually escape_mode.py held-out LC4 l/v 10/20/80 +
  grey-alone checks; a failed `git revert -q` let --amend rename it, already pushed, no force-push), 13ca7b4 (the real
  revert of 7daa2f9), then README/escape_mode docstring commit.
- Frozen rule: non-motion types spike above the 99th pct of responses pooled over texture (1/2 of frames), dim 0.1 /
  bright 0.9 full-field steps (1/4), one loom + one recede at l/v 40 ms on each eye centre (1/4); T4/T5 texture-only.
  99 = a-priori 1% sparse target. Thresholds: Tm20 0.257->0.173, T2 1.75->2.00 (flashes own its tail), Tm3 0.74->0.645, Tm4 -> 0.034.
- Before -> after: vision.py PASS both (DNp01 10.2/0.2/0.2 -> 8.8/0.1/0.0; LPLC2 32.0/25.1/10.0 -> 32.5/25.0/10.4;
  optic firing ~1% both). Optomotor 4 seeds: HS/H2/DNp15 within noise; DNa02 cw L-R -11.2+-0.6 -> -7.3+-0.4 (README -10, sd~2),
  ccw +58.9 -> +58.6; eye swap left eye +0.004 -> +0.000. Retreat: MDN 0/0/0 both, Tm20 peak 0.12 < 0.173. Escape: LC4 ~0
  both, INCONCLUSIVE both; held-out LC4 l/v 10/20/80 = 0.02/0.03/0.01 Hz both (FAIL). Grey: all 0 both.
  Eye-only probe after: T2/Tm3 0% of cells even at l/v 40 ms; Tm4 28-44% of cells (0.57 Hz), Tm2 8-14%.
- Conclusion: a global percentile can't fix it: flashes dominate T2/Tm3 tails, Tm20's loom ceiling (0.12-0.14) is below
  any sparse percentile. Next step would be per-type or loom-only thresholds (curve-fitting risk; user's call).
- Review: code 88, sim 85. Simulator's corrected diagnosis (eye-only flyvis probe): T2/Tm3 respond to BRIGHTENING
  (bright step T2 2.91, Tm3 0.94; dark loom 0.44/0.12), and for every type a dark loom's peak equals a full-field dim
  step at every l/v, so NO threshold or current-injection scheme can give LC4 the angular-velocity tuning of Ache 2019.
  Tm2/Tm1 already cross threshold in >80% of cells for a loom, yet LC4 stays 0. Real T2/T3 are ON-OFF (Keles 2020): a
  flyvis limitation. Fixes 6581637, 4c9899a (README/docstring give this reason). CLOSED. Only remaining pre-check if
  ever reopened: does LC4's synapse-weighted flyvis input rank l/v 10>20>80 and loom>dim? If not, stay closed.

## Run 2026-12-14 11:49 (session 25a44c) — stood down, collided with the 10:10 run
- The lock (10:10) was over 70 min old, but the 10:10 session [c085a4] was still busy in wt-2026-12-14, working on
  item 4 (arousal: bdc14e2, 8327f6c pushed, with an uncommitted low-contrast rewrite of experiments/arousal.py).
- This run committed and pushed d1228ab, which moves set_arousal/OA_* out of vision.py into experiments/arousal.py
  (finishing the 10:10 run's staged vision.py change).
- Item 4 review: code 85, sim 80. Open must-fixes:
  - The README's "falsified" needs a saturation caveat, or a low-contrast rerun.
  - The 0.05 low-contrast rows are all zero both ways, and the script prints nan/inf. Use amp 0.15-0.2.
  - README line ~416 says "its `set_arousal`".
  - Soften "most faithful" to "one a-priori version, single dose".
  - Print P/N (the README quotes the null as 4->14 Hz).
  - OA-AL2b2 also hits Mi4.
  - OA-VUMa1 doesn't reach the optic lobe.
  All of this was sent to [c085a4], which owns the fix.
- Lock rewritten at the time of this entry to keep the next hourly run out while [c085a4] is active.
- Gate lesson: the lock alone isn't enough. Also check ListAgents for a busy "flybrain: autonomous" peer session.

### Item 4: Octopamine arousal — NEGATIVE where testable, high speed untested (code 85, sim 78 -> last must-fix applied)
(session c085a4, resumed after the 11:49 peer note; all of that peer's must-fixes are done)
- Commits: bdc14e2, 8327f6c, d1228ab (peer: hook out of vision.py; vision.py == e333926), 121e7ec (saturation readouts +
  low-contrast amp 0.2 drum), 912147a, 12f66c8, 108c112 (README/docstring honesty fixes).
- Mechanism: flyvis Mi1/Tm3/Mi4 output synapses x1.5, a-priori single dose (kinetics impossible: tau 19.7-19.9 ms
  is clamped to the 20 ms step). HS P-N off->on, 3 seeds: low contrast 30 deg/s 86->123 (+43%; but T4/T5 are 96% silent
  when off, so this is threshold crossing at the slow end), 60 deg/s 154->148 (-4%); full contrast +4/-7/-5% at 30/60/150,
  DSI down to 0.86; null-direction rate rises via Mi1+Tm3 through the fixed T4/T5 thresholds; HS saturates at ~220 Hz at 150 deg/s.
- Wind (lab's JO-C/E rule) spreads to the right OA-AL2b2 at ~6 Hz (feeds Mi1 21k, Tm3 9.5k, Mi4 6.3k syn) and OA-VUMa1 at ~6 Hz
  (no optic output). Not wired into the game (and the eyes are shut out in flight).
- Possible next step: a graded HS readout (or one below saturation at high speed) would be needed to test Suver's high-speed boost.
- Lock lesson taken: this session now rewrites lock.txt after each item.

### Item 9: Humidity -> DNb05 / DNp44 — BUILT, partial (code 85, sim 88) [12:31]
- Commits: fb6486e (moist/dry patches like heat lamps, HRN_VP5/VP4 per antenna, DNp44 readout, Mind line, Godot
  moist/dry buttons, thirst x2 where dry > moist = labelled rule), 73dccdb (experiments/humidity.py), 3de7393 (README),
  70e8f29 (moist at STIM_HZ like heat; experiment takes input from World), 01a11bc (Mind line honest; real self-check;
  sim.command ignores malformed place commands instead of crashing the server), 32c20a1, 4715638 (README).
- Game rates (3 seeds): damp patch beside -> ipsilateral DNb05 73-81 Hz vs 0 (PASS); standing on it ~55 both.
  DNp44 0-5 Hz at game rates (prediction FAIL, documented); at pilot dose VP5 250 Hz L 18-21 / R 9-10 (wiring asym.),
  dry silences it. DNb05 is not humidity-specific (top input LPLC4 visual; heat drives it 88-95 Hz): confound stated.
  Dry air doesn't reach thirst cells (MN9/ISN/BiT 0). Godot buttons not run (no binary).

### Item 10: Ocelli -> DNp28 — BUILT, PASS (code 88, sim 85) [~13:05]
- Commits: 156a8a9 (ocellar receptor groups L100/R97/median76 from FlyWire side; sim.Ocelli rule from dorsal facets;
  DNp28 L/R readouts; Mind line; self-check), fb6702a (experiments/ocelli.py), 818820a (README), fd32fe3/71117aa/1a4dfe6/
  ce93ff1 (fixes: steady-black drive bug -> (mean-light)/(mean+0.1), command chart rows fit (rh=min(26,(by-30)/n)),
  malformed facet packets ignored not crash, synapse counts), plus a README wording commit.
- Numbers (3 seeds): left dorsal shadow DNp28 L 74-76 / R 0; right R 90 / L 0; all dim 75-78/91-92; adapted dark 0;
  black 5 s L0/R1-3; grey 0. Asymmetry in wiring (245 vs 338 receptor synapses). DNp28 drives nothing behavioural
  (its targets are in the VNC). DNp28 R is inhibitory in the published model though known_nt says ACh (only the 'all'
  correction flips it).
- Sign: real receptors depolarise to light + histamine -> L-neurons fire at light-off; the model's excitatory receptors
  driven by dimming = deliberate double inversion, right sign at DNp28 (documented).
- Nits open: a 'p' descender may touch the REGIONS FIRING title (by-40 would clear); a malformed packet uses up the
  one-time warning. Godot not run.

## Run 2026-12-14 14:11 (session bc4fe6) — resumed after stale lock (12:53; peer c085a4 idle, files untouched since 12:59)
### Item 5: Compass revisited — NEGATIVE, documented (code 92, sim 88) [14:25]
- Commits: 503fa45 (fastbrain set_bias/tonic_mv), 0dea834 (experiments/compass.py), cffcc1c (README/mind, committed by
  this run from the stale run's working tree), d52eef9 (EPG refractory restored after _drive — was silently 0; 8 equal
  arcs at widest gap; set_bias rejects non-finite; prints synapse/NT checks), 47238c2 (README/mind requote),
  f58525d, 02776e1 (nits: docstring, fast-synapse/Delta7 caveat).
- Numbers (3 seeds; kicked arc 3/6/1): baseline bump 0/0/0 ms, PEN_a 0 Hz, ExR6 122-150 Hz, inh/exc onto PEN_a 2.5-2.8x;
  ExR6+GLNO silenced 20/0/0 ms, PEN_a 88-99 Hz, whole ring runs away 1000 ms; bias 5 mV 60/20/40 ms; bias+silence 20/0/20.
  PEN_b->EPG +4,282 (topographic, +-1 wedge, both PEN types), fires 83-100 Hz in kicked arc at baseline yet bump dies.
  ExR6 glutamate (inhibitory by model rule), GLNO unannotated. First-review scores were code 82 / sim 80.
- Open nits (optional): print PEN_b rate after the kick (is it PEN_b stopping or ExR6->EPG winning?); add PEN->EPG
  loop-closure counts to README; seed and kicked wedge are confounded.

### Item 11: Bitter recoil -> DNp42 — BUILT, PASS at 150 Hz, FAIL at game rate (code 93, sim 88) [14:48]
- Commits: 3e32898 (sim.py COMMANDS row 'bitter DN (DNp42)', Mind line, self-check), 497a218 (experiments/bitter_dn.py),
  0eb8f11 (README), c8cb12d (fixes: fake citation "Dhanasekar & Devineni 2023" replaced by Deere 2023 eLife / Walker 2025
  Sci Rep; "never drive"; seeded 3-step self-check; dnp42_ago hold on the Mind line; CB0070->AVLP445 wiring printed),
  plus a README nit commit. First-review scores: code 85, sim 70 (the fake citation).
- Numbers (3 seeds, 1 s): bitter 150 Hz DNp42 L 23-25 / R 30, DNge067 41-44, DNpe007 34-36/59-62; sugar/salt/water 0;
  sugar+bitter 150 -> 26-32 (not reduced); one side drives only its side. Game rate (150x(1-0.5 hunger), 98 Hz at 0.7):
  DNp42 1-6 (FAIL), sugar+bitter 0-1 (FAIL; distributed 3+ hop suppression, partly sugar->CB0070-|AVLP445, bitter's
  main relay). MDN/DNp09 0, no wiring-made retreat. Godot flinch not built (veto already hides proboscis; output unknown).
- Lesson: the neuroscientist's citations must be checked (fetched) before building; this one was invented.
- Open nits: Mind line reads "0 Hz now" while held; 2-hop check not printed by the experiment.

### Item 12: Salt both ways — BUILT, PASS (code 86, sim 84) [15:17]
- Neuroscientist (15:00) added items 12-14 (citations fetched this time) + rejections (eyelet->l-LNv, geosmin, DRA, PhG).
- Commits: e83ef6e (lab.py salt=LB3b, brine=LB3b+LB1e punish, LB3d dropped; experiments/salt.py; bitter_dn salt control
  -> LB3b), 4d23e32 (sim.py 'salt alarm' LB1e sense, brine action, Mind line, self-check), 7b5789b (Godot brine button +
  pile mesh; not run, no Godot binary), 6ef5280, 9326aa3 (README), a47b50a (must-fixes: README bullet split repaired;
  Mind line "silence" only when MN9 < 2 Hz). Fix commit checked by the orchestrator (diff read, sim.py self-check OK).
- Numbers (3 seeds): low salt MN9 32/46/46; brine 0/0/0; LB1e alone 0; sugar 72-78 -> 31-42 with LB1e 150 (-49%);
  old LB3d 81-84. Game: same; sugar beside brine 11-12 Hz (< FEED_HZ 20). LB1e: sub_class 'glutamate' but predicted NT
  ACh 22/23 -> excitatory in model, veto is downstream. Pleasure meter: salt ~25% (was ~70% with LB3d), brine 11% + pain 13%.
- Open nits: fastbrain.py:545 Brian2 comparison still labels LB3d 'salt' and LB3b 'low salt (runaway)' (no runaway in
  game brain); valence.py still built with LB3d as salt (disclosed); frustration drops salt to ~60 Hz -> MN9 ~9 (frustrated
  fly stops eating salt, undocumented); LB2a-c/LB4a-b unidentified taste classes could be mentioned; lab.py terminal hints lack brine.

### Item 13: Yeast + protein hunger — BUILT, PASS but not peg-specific (code 90 -> 91, sim 68 -> 84) [15:34]
- Commits: 24fd4c8 (lab.py yeast = LB3c 30 + claw/dorsal_tpGRN 40+40*protein_hunger; World.protein_hunger; reward;
  experiments/yeast.py), 18ec29e (sim.py 'taste pegs' sense, yeast action, state 'protein', Mind line, self-check),
  cebbf6a (Godot yeast button/mesh, Protein meter + chart row; not run), 0c0b694 (README), cbabf0b (fixes: controls
  printed, README honest), plus a README wording commit.
- Numbers: weak sugar LB3c 60 22/12/21 -> +pegs 60 47/54/53 (2.1/4.5/2.5x, PASS) BUT +LB3b 60, sugar 75, matched water
  all pass too; TPMN/LB2 don't => MN9 sums appetitive input near threshold, not a peg "sustain" effect (1 s rate can't
  test bursts). Pegs alone 60 Hz 25/16/16 (seed 1 > FEED_HZ), 120 Hz 1/3/1; game rates 40 -> 0/0/1, 80 -> 9/10/9.
  Game yeast protein hunger 0/0.5/1: 18/13/20, 33/35/33, 40/32/45.
- Disclosed post-hoc game-rule tuning: yeast's LB3c 60 -> 30 (at 60 protein hunger made no visible difference);
  the tested prediction still uses LB3c 60. Simulator accepted it as disclosed.
- Open nits: yeast.py input printout omits bitter; "inverted U" -> "peaks near 60 Hz"; 10 meters on the bottom row may crowd.

### Item 14: Clock -> ring path (DN1pB -| TuBu01) — experiment only; PASS at 150 Hz, FALSIFIED at physiological rates (code 90 -> 92, sim 70 -> 88) [15:44]
- Commits: fed2d14 (experiments/clock_ring.py + README bullet), 8bf02b1 (fixes: DN1pB rate sweep x MeTu2a 30/60, fresh
  seeds 4-6 for the verdict, pooled TuBu01 mean, README retitled "only at unphysiological rates", GluCl sign wording).
- Numbers: fresh seeds 4-6, MeTu2a 60 + DN1pB 150: TuBu01 34.7 -> 11.4 Hz (-71/-66/-65%), ER4m 14.5 -> 6.9 (-53/-51/-53%) PASS.
  Sweep MeTu2a 60: DN1pB 10/20/30 Hz cuts TuBu01 4-10/9-13/14-19%, ER4m 0-6/5-10/8-15% (falsified by <15% rule);
  MeTu2a 30: 20-30 Hz partial (18-39% / 15-31%). Real DN1p fire a few Hz. ExR1 via 3-hop disinhibition DN1pB -| TuTuB_b
  -| TuBu06a/b -> ExR1 (rises at MeTu2a 30, falls at 60). DN1pB has only ~5-10 clock-cell synapses of ~2,180 inputs.
- Not in the game: nothing drives MeTu2a (R7/DmDRA1 not among vision.py's driven types); DN1pB timing would be a rule.
- Open nits: docstring runtime stale ("a few minutes"; ~25 s); print a sweep verdict line; README sweep omits MeTu2a 30 rows at 5/60 Hz.

### Item 15: Heat avoidance via far-side DNa01 — NEGATIVE (below prediction), tried and not used (code 85 -> 90, sim 70 -> 88) [16:05]
- Neuroscientist round 2 (15:45) proposed only item 15; rejected vinegar-both-ways (DM5 drives no DN) and VS->DNp20 (no roll in game).
- Commits: 8ef293a (experiments/heat_turn.py), 92b94f3 (README "Heat avoidance (tried and not used)"), 1dc9dc8 (fixes:
  real cause DNg74_a not 3-vs-4 cells; post-hoc left falsification clause removed -> "FAIL (below prediction)";
  Rayshubskiy 2025 wording), 3d5d41e (DNg74_a lesion test printed + README).
- Numbers (fresh seeds 4-6, DNa01 L/R): right heat 117 Hz (the lamp maximum) 10/0, 11/0, 10/0 PASS; left heat 0/4, 0/2,
  0/2 (R-L >= 3 in 1/3: below prediction); cold/moist 0/0 (heat-specific). Matched drive (left 156 / right 88) doesn't
  even it. Path: VP2_adPN -> M_l2PN3t18 -> PVLP076 -> PVLP141 -> far DNa01 (+2850), PVLP141 -> CB0677 -| near DNa01 (-4340).
  Left heat drives DNg74_a (+17/+22 via DNp35(l)) which inhibits right DNa01; right heat holds it via CB0534(r).
  DNg74_a silenced: left 117 -> 0/10, 2/12, 0/11 (gap closed). Even the good side is 10-11 Hz vs the 60 Hz turn rule.
- Game wiring (DNa01 in turning) NOT built. Possible follow-up (user's call): a DNa01 term with its own threshold
  would make only right-side lamps repel; not proposed.

### Item 16: Escape direction (one-sided LPLC2 -> far DNa02) — PASS in wiring, tried and not used (code 85 -> 92, sim 85 -> 90) [16:20]
- Neuroscientist round 3 (16:13) proposed only item 16; rejected LPLC2->DNp04 (untuned), song->GF/DNb05 (already serenade;
  DNb05 bar label nit), BM_Hau bristles (no published DN).
- Commits: 06faf6e (experiments/loom_side.py + README "Escape direction (tried and not used)"), 80b5ee9 (fixes: PASS
  checks far >= 20 / near <= 5 per side; GF max of both sides as lab.py; README: steering-DN proxy, not Dombrovski's
  LC4-driven DNs; undirected GF jump fits biology), plus a wording commit.
- Numbers (seeds 4-6): LPLC2 one eye 75 Hz -> far DNa02 25-35, near 0; both eyes |L-R| 1-6; LC10a left -> 86-96 toward.
  Needs ~40-75 Hz LPLC2. PVLP141 silenced: DNa02 0/19-24, DNa01 0/12-13. Game shadow ramp on one eye: GF >= 60 in
  chunk 1 (5/6) or 0 (1/6); far DNa02 >= 20 only in chunks 1-3; far-near vote by the jump 0 in 5/6 -> undirected.
- Not in the game (the jump comes before any steering direction; the jump clears the shadow).

### Run 2026-12-14 14:11 (session bc4fe6) — end summary [16:23]
- Branch auto/2026-12-14 (worktree wt-2026-12-14), pushed; main untouched. Items this run: 5 (compass, negative),
  11 (bitter DN), 12 (salt both ways), 13 (yeast), 14 (clock->ring, experiment only), 15 (heat turn, negative),
  16 (escape direction, not used). Scores (code/sim, final): 5 92/88, 11 93/88, 12 86/84, 13 91/84, 14 92/88, 15 90/88, 16 92/90.
- Neuroscientist round 4 (16:20): pleasure set audit -> no item (LB3b rebuild keeps 362/391 cells, readouts shift
  <= 0.12 x sugar; yeast registers 1.04). Commits 5f2d976, then a comment fix: valence.py notes its 'salt' is LB3d.
- Stopped at 16:23 rather than start a 5th research round: the last three rounds produced 1, 1, 0 items.
- No open must-fixes. Godot changes (brine/yeast buttons, meshes, Protein meter) are unrun: no Godot binary here.
- Next steps for the next run (backlog is empty):
  1. A fresh neuroscientist round; untried directions: the pleasure meter's scaling at game rates (sugar 60 Hz -> 0.16,
     so it rarely moves), mated-female state, a lateralised shadow (item 16 would then need a delayed jump: user's call).
  2. User decisions pending: per-type looming thresholds (item 8), a DNa01 heat-turn term that would only work for
     right-side lamps (item 15), rule-made escape direction (item 16).
  3. Small nits listed in items 5, 11-14 "Open nits".

## Run 2026-12-15 (session 92514d) — neuroscientist round
Neuroscientist, 2026-12-15. FastBrain (fix_smell, il3LN6, DN1a bias 10 Hz as sim.py), 1 s from rest unless chunked, Hz =
faster cell (max over the type) as sim.py's type_rate. Every citation below was fetched (FlyBase / Europe PMC / PMC full
text) this session. Pilot scripts (heat_gf.py, heat_chunks.py, heat_path.py, gfrule.py, side.py, sag.py, mated.py,
song.py) are in the session scratchpad; nothing committed, no code touched.

**The heat-lamp jump is an artefact, not biology.** Asked: does a lamp beside the fly drive DNp01 60-80 Hz and a jump
in ~1/3 of seeds through real biology? No, on both counts.
   - Biology: adult flies do jump away from NOXIOUS heat (hot plate > 45 C, or a laser on the abdomen), but "innocuous
     warmth does not trigger the jump", and the response needs painless in peripheral/thoracic neurons, not antennal
     cells (Xu, Cang, Liu, Peng, Ye, Zhao & Guo 2006 Genes Brain Behav 5:602, PMID 17081265, abstract via FlyBase
     FBrf0195065). The antennal hot cells (TRN_VP2, Gr28B.d) serve mild-heat avoidance by TURNING (Simoes et al. 2021,
     already cited in item 15). The GF circuit "has a higher activation threshold" than the parallel escape DNs (von
     Reyn et al. 2014 Nat Neurosci 17:962, PMID 24908103, abstract). Nothing published puts warmth onto the GF.
   - Model: heat only ever drives DNp01 to ~14 Hz MEAN. 1 s, seeds 1-3, DNp01 L/R: left lamp side (VP2 left 117 Hz)
     0/14, 0/14, 0/12 (bias on: 0/14, 0/16, 0/11); right 117: 1-3/0-1; right 150: 1-3/0; both 75 or 150: 0-4; cold or
     moist R 150: 0/0. So only a LEFT lamp, and only the RIGHT GF.
   - Why the game jumps: sim.py reads DNp01 as spikes in one 50 ms chunk (max of 2 cells), and ESCAPE_HZ 60 = 3 spikes
     in 50 ms; "60-80 Hz" is 3-4 spikes. A 14 Hz cell crosses that by chance: left lamp 117 Hz, 6 seeds x 3 s, 2.2% of
     chunks >= 60, first jump at 100/450/2000/250 ms in 4/6 seeds (90 Hz: 0.8%; 60 Hz: 0.8%; right lamp, both sides:
     0%). Over 5 s (8 seeds): 6/8 jump at 117 Hz, 8/8 at 150.
   - Path (rate x synapses, left heat): TRN_VP2(l) -> VP2_adPN(l) (418 syn; +123 Hz) -> PVLP151(l) (36 syn; +35 Hz;
     also from M_l2PN3t18 60, PVLP076 106) -> DNp01(r) (PVLP151 crosses: l->r 103 syn, r->l 86, ipsi 0-1; ACh) plus
     PVLP069(r) -> AVLP498 -> AVLP396 -> DNp70(r) -> DNp01(r) (322). The near (left) GF is held at 0 by CB0010(r)
     (-111 syn onto DNp01 L, driven by DNb05(l) +94 Hz) and PVLP010(l) (-113). The wiring is near-symmetric
     (PVLP151 r->l 86, DNp70 r->r 322 vs l->l 232), so right heat's silence is inhibition (not traced further).

17. **Escape readout over 100 ms, not one 50 ms chunk: stop chance jumps from tonic DNp01 firing (heat lamp), keep
    every loom jump**. Feasibility 85.
   - Why: a real fly does not take off from innocuous warmth (Xu et al. 2006), and the GF is the high-threshold escape
     path (von Reyn et al. 2014), yet in the game a lamp on its left makes it jump within seconds, and the player reads
     that as "heat scared it". The cause is the readout, not the wiring's threat code: 3 spikes in any 50 ms from a cell
     whose mean rate is 14 Hz. The fix asks for the GF's rate to be sustained for 100 ms (two chunks' mean >= ESCAPE_HZ,
     i.e. 6 spikes), which separates a burst-driven threat from Poisson flicker.
   - Cells: DNp01 2 (L/R), PVLP151 4, DNp70 2, VP2_adPN 2, TRN_VP2 7 (3 L / 4 R), LPLC2 210 (loom control), JO-A1-5 /
     JO-B* (song control). Key synapses above.
   - Pilot (gfrule.py, 8 seeds, 50 ms chunks like sim.py; "now" = any chunk >= 60, "new" = 2-chunk mean >= 60):
     heat L 117 Hz for 5 s: now 6/8 jump, new 0/8. Heat L 150: now 8/8, new 0/8. Loom ramp (LPLC2 150 x k/8, as the
     shadow): now 8/8 at 50 ms, new 8/8 at 100 ms. Half loom (75 x k/8): now 8/8 at 100 ms, new 8/8 at 100-150 ms.
     Song 150 (the 'serenade' mission): now 8/8 at 50 ms, new 8/8 at 100 ms (kept). Song 75: now 8/8 within 1 s, new
     4/8 within 5 s (a quieter male startles her less: acceptable, and say so). Rest: 0.
   - Prediction (experiments/false_escape.py, fresh seeds 4-11, 5 s per condition, the game's chunking): with the
     100 ms rule, left lamp at 117 and 150 Hz jumps in <= 1/8 seeds (now >= 6/8), and the shadow ramp and song 150 jump
     in 8/8 within 150 ms. Falsified if the lamp still jumps in >= 3/8, or any shadow run fails to jump within 200 ms.
   - Must also check (risks): (a) vision-driven escapes: `python vision.py` reports DNp01 ~10 Hz MEAN for a loom
     through the eyes, so eye-only jumps may themselves be single-chunk flicker; print chunk traces for vision.py's
     loom/recede/sweep with both rules and report (if the eye loom stops jumping, that is a finding, not a reason to
     drop the rule). (b) the walking-floor jumps in README (2.9% of 50 ms steps at slow speed, c = 0.4; from the
     form channels) should mostly vanish too; rerun `experiments/optomotor.py 8 60 walk` and quote. (c) sim.py
     self-checks 'scare', 'opto_jump' (GF stim on: sustained) and 'serenade' must still pass.
   - Why it matters: the fly's escape is its one all-or-none decision, the clearest "it noticed and was afraid" moment
     the player sees. A jump that comes from rate noise misattributes fear to heat; after the fix a lamp is felt (DNb05,
     Mind line) and its GF flickers on the brain map, but it doesn't flee, as real flies at warm-but-safe temperatures.
     The Mind/README can then say why: warmth leaks into the GF through PVLP151, below its threshold.
   - Build: lab.py react() takes a short history: World keeps `self.run_prev`; jump when (run_hz + run_prev) / 2 >=
     ESCAPE_HZ (one comment: rule, why, numbers). Same in lab.py's terminal path if it calls react directly (line
     ~1136 reads DNp01 for the flash). experiments/false_escape.py (~70 lines: conditions above, both rules, per-chunk
     traces, the PVLP151/DNp70 path printed with synapse counts, one-line verdict). README: a short "Heat and the
     escape neuron" note under the escape text with the path and the Xu 2006 line, plus the song-75 change.
     About 100 lines in all. Effort: under 1 run.
   - Caveat: the 100 ms window is a readout rule chosen by this pilot (it is not a GF property: the model has no gap
     junctions and the real GF fires one or few spikes). Escape latency grows by one chunk (50 ms).

18. **Virgin or mated: the ascending SAG neurons set her pC1 "mating status" and how hard the receptivity DN (vpoDN,
    DNp37) answers; sex peptide would switch SAG off**. Feasibility 50.
   - Why: a female fly's most important internal state after hunger is whether she has mated; it changes what she
     accepts, eats and does with her day. The circuit is in v783 and works through the wiring. Wang, Wang, Forknall,
     Patrick, Yang, Parekh, Bock & Dickson 2020 Nature 579:101 (PMC7687045, full text read): sex peptide "silences both
     SPSNs and their postsynaptic SAG ascending neurons"; "SAG neurons directly activate the female-specific pC1
     neurons" (strongest pC1a, weaker pC1b, little in c-e); pC1 excites GABAergic oviIN, which inhibits the egg-laying
     DNs (oviDN); oviEN excite oviDN; mating disinhibits oviDN. Wang, Wang, Forknall, Yang, Patrick, Parekh & Dickson
     2021 Nature 589:577 (PMID 33239786, abstract): vpoDNs (vaginal plate opening = acceptance) take excitatory input
     from song-tuned vpoENs and from pC1, which encode mating status; after mating vpoDN responses to song weaken while
     vpoEN responses don't, via pC1.
   - Cells (v783 hemibrain_type): SAG = AN_SMP_2 2 (ascending, top_nt serotonin; Wang: cholinergic; excitatory in the
     model either way), pC1a-e 2 each, vpoDN = DNp37 2 (ACh), vpoEN 4, oviIN 2 (GABA), oviDNa_a/a_b/b 2 each, SMP550 2
     (top excitatory input to oviDNa_a +163/+128 per cell; our oviEN candidate, unconfirmed). Synapses: SAG -> pC1a 387,
     pC1b 312, pC1c 166, pC1d 0, pC1e 7, oviIN 0 (Wang's SAG -> oviIN input is not in v783), DNp37 0. pC1a -> DNp37
     382, pC1c 106; vpoEN -> DNp37 169, DNp13 275; pC1d -> oviIN 33, pC1e 19, pC1a 0; oviIN -> oviDNa_a -37, a_b -47.
   - Pilot (mated.py, seeds 1-3, per-seed max Hz). SAG 30 / 50 / 100 / 200 Hz: pC1a ~26 / 42 / 69 / 101, DNp37 ~20 /
     35 / 59 / 87, oviIN 2 / 9 / 19 / 32, oviDN 0. Song-gating, with vpoEN driven directly: vpoEN 50 -> DNp37
     18/13/17 (DNp13 28-34); + SAG 30 -> 46/40/38; + SAG 50 -> 54/56/53 (3x, the virgin boost Wang 2021 describes;
     DNp13 unchanged 29-36, so it is pC1-specific to vpoDN). vpoEN 100 -> 45-47, + SAG 50 -> 69-77.
     Egg-laying half FAILS in the wiring: oviEN (SMP550) 100 -> oviDNa_a 39-58, + SAG 50 -> 46-57, + SAG 100 -> 42-52
     (no suppression: SAG barely recruits oviIN through pC1d/e, and oviEN already drives oviIN 43-59 Hz itself).
     Gap: the game's song (all JO-A/B at 150) never reaches vpoEN (0 Hz; its inputs CB1484 x6 +87..+154 syn stay
     0-3 Hz) though it drives DNp01 67 Hz. So vpoEN needs a labelled rule (song -> vpoEN rate) or the item stays
     experiment-only.
   - Prediction (experiments/mated.py, fresh seeds 4-6, 1 s): with vpoEN at 50 Hz, virgin (SAG 50) DNp37 >= 2x mated
     (SAG 0) in 3/3 (pilot 3x), DNp13 ratio within 0.8-1.25 (specificity), and pC1a >= 30 Hz virgin vs < 2 mated.
     Falsified if the DNp37 ratio < 1.3 in 2 of 3 seeds. Report the egg-laying half as a negative (oviDN not reduced by
     SAG: >= 80% of the mated rate predicted to persist; it would be a positive surprise if not).
   - Why it matters: it is the first INTERNAL state in the model that comes from the body through real ascending
     neurons into a real state-coding hub (pC1), rather than a gain rule on sensory input; the Mind tab could say
     "she is a virgin: her SAG neurons keep pC1 awake, so a male's song would open her to mating" and after mating
     "sex peptide has quieted SAG; pC1 is silent". pC1 is also the hub for female aggression and arousal in the
     literature (not checked here; do not claim it).
   - Build: lab.py: World.mated (False at start; a male's successful courtship or a "mate" action sets it, a rule) and
     SAG drive = 40 Hz virgin / 0 mated (rule: the uterine SPSNs are in the nerve cord, not in v783). If the user accepts
     it, a labelled song -> vpoEN rule (vpoEN Hz = 50 x song loudness), otherwise no vpoEN. sim.py: SENSES 'SAG'
     (AN_SMP_2), COMMANDS rows ('pC1a', 'mating status (pC1)') and ('DNp37', 'acceptance (vpoDN)'); Mind line; a
     self-check virgin pC1 > mated. Godot: one meter/row by name, maybe a wing-spread/acceptance pose only if DNp37 is
     shown to move something (it can't: VNC target), so no animation. experiments/mated.py ~80 lines. About 140 lines.
     Effort: 1 run; vpoEN rule is the user's call.
   - Caveats: SAG tonic rate in virgins is unknown (40 Hz is a choice); oviDN/egg laying is not reproduced; mated
     females' yeast preference (README limit) is not addressed here (would need its own fetched citation).

Rejected this round, one line each:
- Pleasure-meter rescaling: a normalisation choice with no new biology. At the game's real sugar rates the meter is not
  stuck (start hunger 0.7, thirst 0.3: LB3c = 150 x 0.805 x 0.88 = 106 Hz); 60 Hz is a near-sated fly, where a low meter
  is the honest reading. Cosmetic.
- Lateralised shadow: re-tested with item 17's 100 ms rule (side.py, one-eye LPLC2 ramp, seeds 1-6): the jump comes at
  chunk 2 (100-150 ms) in 6/6, while the far DNa02 first leads at chunk 3; far-minus-near vote up to the jump 0 in 5/6
  (20 in 1). Still undirected; a direction would need a rule-made delay (user's call, as item 16).
- Song -> GF (JO-A/B 150 drives DNp01 67 Hz): the 'serenade' mission depends on it and JO -> GF wiring is in the
  connectome; no fetched paper says courtship song should or shouldn't startle a female, so not proposed.
- SAG -> oviDN egg laying in the game: falsified in the pilot (above); folded into item 18 as a reported negative.

### Run 2026-12-15 10:11 (session 92514d), branch auto/2026-12-15 (worktree C:\Users\Niloy\flybrain-auto\wt-2026-12-15), PR https://github.com/NiloyBhattacharjee/flysim/pull/7
- Found: auto/2026-12-14 (76 commits) had no PR and conflicted with main, which had merged PR #6 (head gaze, cold -> DN1a, set_bias).
  Today's branch was made from main, and auto/2026-12-14 is merged into it.
#### Item A: reconcile auto/2026-12-14 with main. DONE (code 90 -> 92, sim 88 -> 86) [11:10]
- Commits: c203ae0 (merge; set_bias = main's + finite guard; vision.py = main's; COMMANDS combined; self-check
  holds the fly down for the heat/damp checks), 71df749 (experiments say "game's wiring without DN1a bias"), 8ff92e5 (heat_turn 16 seeds
  with bias: right 10.2±1.9, left 5.4±1.1, 16/16 PASS; nobias 14/16 PASS: item 15's FAIL was 3 unlucky seeds),
  f982cd1 (heat-jump doc; the simulator calls it inaccurate, fixed in item 17), f672432, 30b1d32 (chart by=240, Senses 2 columns).
- Simulator: 11 experiments match the journal and parents exactly or within noise. Godot --check-only OK; charts screenshot OK.
- Open: the heat-lamp jump wording (DNp01 ~15 Hz mean; 3 spikes in one 50 ms chunk = 60 Hz, so it's flicker). Handed to item 17.
#### Item 17: escape readout over 100 ms. DONE (code 90 -> 93, sim 84 -> 90) [~11:45]
- Commits: 3cd6fc1 (lab.World.run_prev, react(): mean of 2 chunks >= ESCAPE_HZ; experiments/false_escape.py; flight=None hold removed),
  39fcb51 (README), e1ae604 (nits), 4dc50af (run_100 to the Godot and lab RUN meters; ESCAPE_MS assert; 3-rule comparison), 7b41946 (README trade-off, von Reyn).
- Numbers (seeds 4-11), old 60/50ms | new 60/100ms | 40/100ms: lamp beside 4|0|5, under 8|0|8, shadow 8|8|8, song150 8|8|8,
  song75 8|2|8, eye loom 3|1|6 (real collision-timed burst, median 40 Hz peak), walk floor 2.9%|0%|5.6%. Kept 60/100ms.
- Open nits: README recede wording ("0 in the last ~250 ms; busiest 100 ms <= 10 Hz at onset"); optomotor.py:172 hard-codes 60;
  eyetune/lab flash text print the one-chunk rate. Future: the model under-drives the GF from the eye loom; no threshold fixes both.

#### Item 18: Virgin or mated (SAG -> pC1 -> vpoDN/DNp37). DONE (code 78 -> 84, sim 82 -> 86) [16:00]
- Built by the previous run (5988dca, e10d784, 1ffb796), reviewed and fixed by this one: bb26b45 (review/judge must-fixes),
  8958772 (the taste-spread claim).
- Numbers (experiments/mated.py, seeds 4-6, vpoEN 50 Hz standing in for song): DNp37 mated 15/15/12 Hz, virgin 45/42/43
  (2.8-3.6x, prediction >= 2x PASS); DNp13 control 0.94-1.04x (vpoEN feeds it, pC1a does not: 0 synapses) PASS;
  pC1a virgin 30/32/33 vs mated 0/0/0 (the >= 30 clause is met EXACTLY at seed 4, no margin); game figures pC1a 27 Hz,
  DNp37 22 (sim.py). Egg-laying half is the pre-registered NEGATIVE: v783 has 0 SAG -> oviIN synapses, so with oviEN
  (candidate SMP550) at 100 Hz the oviDNs keep 86-100% of their mated rate.
- Fixed this run: the spread self-check had been retargeted to the mated state so it kept passing (now runs in the
  shipped virgin default); the explain() assertion was vacuous (now positive in both states); mated.py's max(x,1e-9)
  made the verdict lie at zero and min() could raise on an empty sequence; the README's spread figures were
  unreproducible (now from a committed block in mated.py, seeds 1-7, means + ranges); SAG was being dulled by the
  sleepy multiplier (mating status is tonic); 'mated' was sent but unread (now on the Godot status line); pC1a got a
  COMMANDS row.
- The README's old "right-side taste spreads much further than left" was FALSE in the shipped virgin state
  (virgin taste_l 514 > taste_r 456; mated taste_r 797 > taste_l 467). Reworded: the claim that survives is the
  published-vs-corrected runaway on the right (424 vs 296 virgin, 774 vs 300 mated, same seed), and the left/right
  flip is mated-only. The strong assert now sits on the mated pair (> 2x, measured 2.45-2.74); the virgin default
  asserts only published > corrected, because its ratio (1.05-1.90) is the size of the seed-to-seed swing.
- Open nits (optional): mated.py's oviDN `default=1.0` would print "SAG does not hold the oviDNs down" if nothing fired;
  the pC1a >= 30 Hz clause is post-hoc (restate as >= 25); sim.py:724 recomputes pC1a that cmds['pc1a'] already holds;
  the Godot status-line change is unrun (no Godot binary here).

### Neuroscientist round 2, 2026-12-15 [16:00] — two items added to the backlog
19. **Female aggression and arousal: pC1d <-> aIPg, a reciprocal loop that holds nothing.** Feasibility 65.
   Schretter, Aso, Robie et al. 2020 eLife 9:e58942, PMID 33141021 (read via PMC7787668): "pC1d is the top pre-synaptic
   input to aIPg neurons, devoting ~13% of its output synapses to them"; "Reciprocal connectivity was observed between
   pC1d and aIPg type 1 neurons"; activated females "continued to perform these behaviors ... for tens of seconds
   post-stimulation", but they "did not observe similar persistence with pC1d".
   Cells (v783, hemibrain_type only): aIPg1 = CB2131 (7), aIPg2 = CB1127 + CB2204 (8), aIPg3 = CB2258 (4), aIPg4 =
   CB1877 (4), all ACh; pC1d 2, pC1e 2, DNa11 2, SMP555/556. Synapses: pC1d -> aIPg1 +377, aIPg2 +350, aIPg3 +83,
   aIPg4 +12; back aIPg1 -> pC1d +179; pC1d -> DNa11 +215, SMP555/6 +835. pC1d's own inputs are mostly inhibitory
   AVLP/AOTU cells, so its rate must be a labelled rule (like SAG's 40 Hz).
   Pilot: pC1d 60 Hz -> aIPg1 18/12/10, aIPg2 27/24/20, pC1d 70/60/55, DNa11 25/21/20. aIPg1 at 100 -> pC1d 47/53/49
   (reciprocity works). Mechanism: silencing pC1d takes everything aIPg1 reaches to 0 in 3/3. PERSISTENCE IS THE
   NEGATIVE: after a 500 ms pC1d drive, no aIPg or pC1d cell exceeds one spike in the first 100 ms chunk and 0 after,
   3/3 (same after a 2 s hold) — fast synapses only, as item 5's compass.
   Prediction (experiments/aggression.py, seeds 4-6): (a) pC1d 60 -> aIPg1 >= 8, aIPg2 >= 15 Hz 3/3 and aIPg1 100 ->
   pC1d >= 30 Hz 3/3; (b) specificity: SAG 40 leaves aIPg at 0 while pC1a >= 25 (measured pC1d only 3-8 Hz); (c)
   silencing pC1d drops aIPg1-driven aIPg2/DNa11 to 0 3/3; (d) pre-registered negative: nothing above 10 Hz past the
   first chunk. Falsified if (a) or (c) fails in 2 of 3 seeds.
   Build: brain.py AIPG dict (~8 lines, like OCELLI); lab.World.anger 0..1 (a rule: a provocation button, ~20-30 s
   decay, standing in for the persistence the wiring lacks) -> rates['pC1d'] = 100 * anger; sim.py rows for pC1d,
   aIPg1, DNa11 + a Mind line + one self-check; a Godot meter by name, no animation. ~150 lines, 1-2 runs.
   Caveats: no published function found for DNa11 (readout only); pC1d rate and the decay are choices; Schretter's
   persistence is aIPg-driven and explicitly NOT seen from pC1d; the game has no rival, so the provocation is scripted.
20. **The dopamine neurons already answer a smell, and differently per smell — the game's learning throws that away.**
   Feasibility 55. Cervantes-Sandoval et al. 2017 eLife 6:e23789, PMC5425253 (KC<->DAN "reciprocal synapses ... form a
   positive feedback loop required for learning"); Felsenberg et al. 2018 Cell 175(3):709, PMC6198041 ("extinction of
   aversive memories in Drosophila requires specific dopaminergic neurons", from "experiencing predictive cues without
   punishment") — i.e. the model's extinction branch is a dopaminergic event in named compartments, not a flat decay.
   Cells: PAM 307, PPL1 16, KC 5,177. DAN input is ~85% Kenyon cells (onto PAM: KCab +29,699, KCg-m +21,734, ...;
   onto PPL1: KCab +15,397, KCg-m +12,724), except PPL107, which is lateral-horn-driven (LHPV10d1 +306, SMP178 +291).
   Taste reaches no DAN: LB3c -> PAM 0 direct, +3 over two hops; bitter -> PPL1/PAM 0; OA-VUMa1 -> PAM 4.
   Pilot (game smell rate 150 Hz, seeds 1-3): fruity -> PPL107 71-77, PPL106 63-64, PPL101 18-22, PAM08 16-18, KC 7.1-7.6%;
   vinegar -> PPL107 91-100, PPL106 30-33, PAM08 20-23; musty -> PPL107 ONLY (43-64), every PAM 0; sugar and bitter at
   150 -> all 323 dopamine cells 0 in 3/3. Silencing every KC type takes PPL106 63 -> 0 and PPL101 18 -> 0 while
   PPL107 is untouched: about half the odour-driven dopamine is the reciprocal KC loop, the rest a parallel LH route.
   Prediction (experiments/dan_odour.py, seeds 4-6): (a) fruity -> PPL106 >= 40, PPL101 >= 10 Hz 3/3, and KC silencing
   drops both below 2 while PPL107 keeps >= 80%; (b) musty leaves every PAM and every PPL1 but PPL107 under 4 Hz 3/3;
   (c) sugar and bitter leave all DANs at 0 3/3, so the teaching signal CANNOT be made wiring-driven and stays a rule.
   Falsified if KC silencing does not cut PPL106 by >= 80%, or musty drives any PAM above 10 Hz.
   Build in two steps: STEP 1 (safe, ~50 lines + the experiment) exposes it — sim.py rows for PPL101/PPL106/PPL107 and
   a PAM mean, a Mind line, experiments/dan_odour.py, a README bullet, and the learning bullet stops implying the DANs
   are quiet. STEP 2 (~70 lines, needs a regression check) makes extinction compartment-specific: weight learn()'s
   no-reinforcement branch by the live DAN rates (already simulated) per MBON, label the Hz->plasticity mapping a rule,
   and re-run the odor_values self-checks before/after.
   Caveats: the strongest odour-driven DAN (PPL107) is not KC-driven, so a compartment weighting would be dominated by
   a lateral-horn cell; FlyWire's PPL1xx numbering is not matched to hemibrain compartment names here; Felsenberg's
   extinction runs through REWARD DANs while this model's odour-driven pattern is biased toward punishment DANs — do
   not overclaim; "dopamine" here is just a spike rate in a cell labelled dopaminergic.
   Rejected this round: mated-female salt/yeast appetite (Walker et al. 2015 PMID 26412135 — negative twice: SAG 40 vs 0
   leaves MN9 unchanged for salt/sugar/yeast/brine in 3/3, and MN9 saturates so a gain rule cannot rescue it);
   sleep homeostasis R5 -> helicon -> dFB (Donlea et al. 2018 PMC5779612 — candidate helicon ExR1 fails both links in
   v783: ExR1 -> FB* only -72, ExR1 -> ER2 -54 where Donlea has excitation, ER5 -> ExR1 -4,974); a wiring-made reward
   signal for learning (dead, folded into item 20 as control (c)); grooming (still no aDN in v783 to test).

#### Item 20 step 1: the dopamine neurons answer a smell. DONE (code 72 -> 76 -> 93, sim 88) [17:10]
- Commits: 909a6e7 (sim.py rows PPL101/PPL106/PPL107 + busiest PAM, idx() takes 'PREFIX*', explain() line, self-check,
  experiments/dan_odour.py, README bullet), f9a1af7 (must-fixes), bab05c2 (the spread-figure regression, by the orchestrator).
- Finding: the simulated DANs are NOT silent. Fruity 150 Hz (seeds 4-6, 1 s max Hz): PPL107 71/74/81, PPL106 64/62/63,
  PPL101 22/19/21, busiest PAM (a PAM08) 17/17/16, KC firing 7.1-7.3%. Vinegar: PPL107 91/97/96, PPL106 31/31/30,
  PPL101 13/15/12. Musty: PPL107 ONLY (48/40/56). Sugar and bitter at 150: every PPL1, all 307 PAM, and (added on the
  judge's note) PPL2*/PPM12*/PAL0* at 0 Hz in 3/3 — so the teaching signal cannot be made wiring-driven, by measurement.
  Silencing all 11 KC types: PPL106 64 -> 0, PPL101 22 -> 0/1/0, while PPL107 keeps 89-111%. Kenyon cells are 61.2% of
  the synaptic input onto PPL1+PAM (PPL106 80.2%, PPL101 67.3%, PAM 67.3%, PPL102 27.6%, PPL107 0.0%), computed and
  printed by the script. All three registered clauses PASS, neither falsifier tripped.
- Honest limits now in the README: only PPL106/PPL101 are shown to be the KC loop and only PPL107 the lateral-horn
  route; PPL102 (13-17 Hz) and the charted PAM row (17/17/16 -> 18/19/15) SURVIVE KC silencing, so the "reward
  dopamine (PAM)" row is not a Kenyon-cell readout and what feeds it is not identified here. The earlier
  "two routes / about half" framing was dropped: the arithmetic is 44% fruity, 24% vinegar.
- Caught and fixed in review: a FABRICATED "85% of DAN input is Kenyon cells" (measured 61.2%); explain() asserting
  PPL106/PPL101 "answer through the Kenyon cells" on musty, where both are 0 Hz (now assembled from the rows that
  fire, with its own self-check); four transposed per-seed triples in the README; the Godot COMMANDS chart unreadable
  at 21 rows (9.5 px/row against an 11 px font, labels overdrawing the sparkline) -> two columns like SENSES, 18.2 px
  per row, the four new labels shortened to <= 21 chars, row KEYS untouched, CRLF verified 2911/0.
- REGRESSION found by the reviewer and fixed: Readme.md's "Corrected wiring" quotes a one-seed spread from
  `python sim.py`, and every self-check inserted upstream shifted the RNG and with it those figures (424/296/774/300 ->
  671/327/766/314). random.seed(1) + _seed(1) before the spread loop (the pattern the ocelli check above already uses);
  the quoted figures are now virgin 426 / 335, mated 720 / 298 and will not drift again. Lesson for later runs:
  any README number quoted from sim.py needs a seeded check, or it decays silently.
- Open nits (optional): the sparkline is now 67.5 px for 200 samples (readable rows, flat trace); the chart geometry is
  reasoned, not rendered (no Godot binary here); dan_odour.py is LF where most of experiments/ is CRLF; explain()'s
  verb agreement in the single-row case. For step 2: PPL102 and PAM08 being KC-independent means a compartment
  weighting would inherit a lateral-horn-dominated signal — decide and state which DANs feed the rule.

### Run 2026-12-15 15:11 (session f4e81b) — end summary [17:15]
- Branch auto/2026-12-15 (worktree wt-2026-12-15), pushed; main untouched. PR https://github.com/NiloyBhattacharjee/flysim/pull/7, body updated.
- Items this run: 18 (virgin/mated — reviewed, fixed and closed: code 84, sim 86), a neuroscientist round (items 19 and
  20 added to the backlog), 20 step 1 (dopamine answers a smell: code 93, sim 88).
- Commits: bb26b45, 8958772 (item 18 fixes), 909a6e7, f9a1af7, bab05c2 (item 20 step 1).
- No open must-fixes. Both items' numbers are reproducible from a named command; the Godot changes (status line, the
  two-column COMMANDS chart) are unrun — no Godot binary on this machine, so the chart wants one screenshot.
- Next steps: (1) item 19, female aggression pC1d <-> aIPg (feasibility 65, with a pre-registered NEGATIVE: the loop
  holds nothing past 100 ms); (2) item 20 step 2, compartment-specific extinction (~70 lines, needs a learning
  regression check, and must settle the PPL102/PAM08 problem above); (3) user decisions still pending from 2026-12-14:
  per-type looming thresholds (item 8), the DNa01 heat-turn term (item 15), rule-made escape direction (item 16).

## Run 2026-12-15 16:52 (session 7a21fe) — item 19, female aggression
#### Item 19: pC1d <-> aIPg, a loop that holds nothing. Built and judged; fixes in flight [17:15]
- Branch auto/2026-12-15 (worktree wt-2026-12-15), PR #7. Main untouched. Neuroscientist skipped this run (backlog
  already held items 19, 20-step-2 and the older 1/4); continued unfinished work instead, per step 1.
- Commits: b04c476 (brain.py AIPG dict CB2131/CB1127+CB2204/CB2258/CB1877 + experiments/aggression.py),
  af7fd28 (lab.World.anger 0..1 with a 25 s decay -> rates['pC1d']=100*anger, sim.py rows + provoke action +
  explain() + self-check, godot/main.gd "Provoke her" button and anger % on the status line),
  115066d (Readme.md).
- First scores: code 86, sim 86 (both >= 80 already). Numbers reproduced to the digit by BOTH reviewers,
  independently of the developer (the simulator re-derived the synapse counts with its own CSR matrix).
- Measured (seeds 4-6, 1 s from rest, per-seed max Hz): pC1d 60 -> aIPg1 13/14/11 (>=8 PASS), aIPg2 25/19/22
  (>=15 PASS), DNa11 26/18/21, pC1d itself 64/62/55; aIPg1 100 -> pC1d back 50/47/43 (>=30 PASS, the loop closes);
  SAG 40 -> every aIPg 0/0/0 while pC1a 32/29/29 (specificity PASS; pC1d itself still reaches 7/8/6 Hz
  multi-synaptically, SAG -> pC1d is 0 synapses); silencing pC1d takes aIPg2 14/11/14 -> 0 and DNa11 6/6/6 -> 0 3/3
  (PASS; aIPg1 -> DNa11 is 0 synapses, so DNa11 is reached only back through pC1d); baseline `nothing` all 0.
- PRE-REGISTERED NEGATIVE HOLDS: after a 500 ms pC1d drive nothing exceeds one spike in the first 100 ms chunk and
  is 0 after, 3/3 — and the simulator showed it survives a 100 Hz drive (the game's rate) and a 2 s hold. Fast
  synapses only, like item 5's compass. The provocation decay is therefore a LABELLED RULE, not wiring, which is
  exactly what Schretter et al. report: persistence is aIPg-driven and explicitly NOT seen from pC1d.
- Regression caught by the developer and root-caused: the new self-check shifted the README's corrected-wiring
  spread figures again. `s.b.rest()` before the seeded block (reseeding alone left stale membranes) -> sim.py now
  prints 424/334 virgin, 720/298 mated, matching the README. The simulator's drift probe confirms the quoted four
  hold, but ('virgin','taste_l','published') still moved 477 -> 483, so item 20's "will not drift again" was too strong.
- MUST-FIXES handed back to the developer (both agents): (1) "aIPg3, aIPg4 and pC1e never fire" is FALSE by the
  script's own output (pC1e 0/3/2; aIPg3 2/2/1 at the game's 100 Hz, 22/15/17 at 220) — only aIPg4 is silent;
  (2) explain() asserts the drive while the 50 ms rows read 0 Hz for most of the 25 s decay (the musty-dopamine
  defect, repeated); (3) "pC1d's inputs are mostly inhibitory" is unsupported — 3387 excitatory vs 3418 inhibitory,
  but the top eight inputs are all inhibitory AOTU/PVLP/AVLP, so reword and print it from the script;
  (4) the falsifier misses the headline reciprocity claim; (5) clause (d) is run at 60 Hz, not the game's 100.

## Run 2026-12-16 10:11 (session 0e8f70) — branch auto/2026-12-16, PR https://github.com/NiloyBhattacharjee/flysim/pull/8
Worktree C:\Users\Niloy\flybrain-auto\wt-2026-12-16, cut from **origin/main** (local main was behind: origin/main 619cf30
already carried PR #7, local main sat at 1acc213 — check this every run). Main untouched. Lock taken 10:11, stale from
2026-12-15 16:52.
**CUT OFF at ~13:00 by the weekly token limit, mid-way through the item 20 step 2 fix round. Resumed 2026-12-18 19:14,
which is past the 17:59 gate, so that run stopped without doing work beyond this entry.**

#### Item 19: pC1d <-> aIPg — CLOSED (code 88, sim 88)
- The feature landed in PR #7; its five must-fixes were committed (3be6449) but never re-checked. Both agents re-checked
  it here, independently of the developer, and all five are real.
- Clauses (seeds 4-6, per-seed max Hz): (a) pC1d 60 -> aIPg1 13/14/11, aIPg2 25/19/22, aIPg1 100 -> pC1d back 50/47/43
  PASS; (b) SAG 40 -> every aIPg 0 while pC1a 32/29/29 PASS; (c) pC1d silenced -> aIPg2 and DNa11 0/0/0 PASS;
  (d) the pre-registered NEGATIVE holds AND now runs at the game's 100 Hz: 0 Hz in all 15 later chunks across
  60/500ms, 100/500ms, 100/2000ms. The simulator extended it to the whole brain (138,639 neurons, 400 Hz, 2 s hold):
  zero neurons above 10 Hz in any later chunk. The negative is stronger than registered.
- Independent CSR re-derivation of every synapse count matched exactly (pC1d -> aIPg1 +377, aIPg2 +350, aIPg3 +83,
  aIPg4 +12; aIPg1 -> pC1d +179; pC1d -> DNa11 +215, -> pC1e +25; aIPg1 -> DNa11 0; SAG -> pC1d 0; input split
  +3387/-3418, 50.2% inhibitory, top eight inputs all inhibitory AOTU/PVLP/AVLP). pC1d sends 15.4% of its output to
  aIPg against Schretter's ~13%. aIPg4 is 0 at every drive to 400 Hz; aIPg3 is 0 at 60, 2/2/1 at 100, 22/15/17 at 220.
- Commits: 94ffc0d (explain() names every aggression row, quiet ones as quiet — the musty-dopamine defect, 3rd
  occurrence; per-row guard), a2d47bd (trust boundary: a non-object JSON payload raised AttributeError, escaped
  serve()'s handler and killed the brain; one isinstance guard in the shared Sim.command), 79476e9 (registered
  "every aIPg" wording restored, an assert pinning aIPg4 == 0, README qualifier).

#### Item 20 step 2: dopamine-driven extinction — BUILT, FIX ROUND INCOMPLETE (code 84, sim **62**)
- Commits (all pushed): 0c23257 (prediction registered + DAN -> MBON wiring measured first), 41cc80d (the rule),
  2b18266 (README), eb05ed3 (register clause (d) before measuring it), 2f40aa9 (the three overclaims, each now a
  printed measurement).
- The rule: fastbrain.learn()'s no-reinforcement branch is no longer a flat 0.01; it is scaled by the dopamine
  arriving at each MBON this chunk, over a labelled rule constant DA_REF = 7.0. One code path, no flat fallback.
- Wiring measured (both checkers reproduced it independently from Connectivity_783.parquet): all 96 MBONs have
  PAM/PPL1 input; PPL107 is 1.34% of the dopamine onto MBONs, PPL102 0.72%, PAM08 11.52%; dopamine arriving at each
  memory's MBONs fruity 6.56 Hz/synapse, musty 0.56, sugar 0.00, bitter 0.00.
- Registered clauses (a)(b)(c) all PASS: fruity 0.49/0.52/0.48 %/chunk vs musty 0.06/0.06/0.03 (7.7/8.7/15.9x),
  DANs silenced keeps 3.8-4.1%, tastes deliver 0.00 Hz.
- **The simulator's verdict (62) is the important part: the clauses are satisfied by the rule's own arithmetic, not
  by the fly.** Three claims were measured false and are now fixed in 2f40aa9: (1) [**RETRACTED 2026-12-19 — this
  "finding" was itself a bug. `DA_REF = 1e-9` does NOT force the gain to 1: `min(1, 0/1e-9)` is 0, so it switched
  extinction OFF at every MBON with no dopamine that chunk (measured: 33.6% of fruity's eligible synapse-chunks,
  80.4% of musty's) and measured a third rule that never shipped. The TRUE flat rule reads 1.00%/chunk for BOTH
  odours, 1.01-1.02x — exactly what the sentence below indicted, which was right all along. Fixed in 56a6f2b /
  c0c2cb0.**] the "flat constant all read 1.00%/chunk" baseline was called the `extinction` parameter restated
  rather than a run, and the same code path with the gain "forced to 1" was said to give fruity 0.81, musty 0.33,
  2.4-3.1x apart, so the honest delta was called 2.6x -> 9-11x and the registered 1.5x falsifier too weak; (2) there is NO compartment specificity — with fruity on, musty's 61
  MBONs get MORE dopamine per synapse (7.45) than fruity's own 69 (6.56), the sets overlap in 60 cells, and one
  global scalar gives the same gain ratio, so the rule is odour-driven, full stop; (3) "not a lateral-horn cell in
  disguise" was argued from synapse share while the rule is rate-weighted — by arriving rate fruity is PPL106 56% /
  PPL101 26% / PPL107 11%, but **musty is PPL107 96%**, so for the odour that carries the result the dopamine IS the
  lateral-horn cell. Also: the "Kenyon-cell-independent rows" label was false for two of three (KC -> PPL102 1,356
  synapses, KC -> PAM08 10,649; only PPL107's 3 qualifies), and DA_REF sits at the knee of the clause it validates
  (gain forced to 1 FAILS clause (a) in 2 of 3 seeds at 2.4/2.5/3.1x; DA_REF 1.0 barely passes at 3.7-5.7x). Clauses
  (b) and (c) are genuinely DA_REF-independent; (c) is an identity and is now labelled a control.
- **NEW FINDING, registered before it was run (eb05ed3) and FALSIFIED in the interesting direction:** clause (d) asked
  whether presenting fruity unlearns a musty memory, i.e. whether the model has any cue specificity. It predicted it
  would NOT. It does — the wrong odour leaves the memory at the `recovery` floor — but through the **sparse Kenyon-cell
  gate, not the dopamine term, which is odour-global**. That is now stated in fastbrain.learn()'s docstring.
- The reviewer separately confirmed: no over-recovery (the convex step is bounded, measured max(|w|-|w0|) = 0),
  muted_mask interacts correctly (silenced DANs -> gain 0 -> `recovery` only, measured 2e-4 exactly), no dead code
  from the deleted flat branch, godot/main.gd 2912 CRLF / 0 bare LF, and the regression is clean: sim.py exit 0,
  `sim OK: missions [...] score 2400 state keys 72` unchanged, learned values {'fruity': 0.188, 'musty': 0.084,
  'vinegar': 1.0, 'cva': 0.0}, spread figures still virgin 424/334, mated 720/298, lab.py OK, vision.py OK,
  fastbrain.py "fast brain matches the Brian2 model".

#### OPEN MUST-FIXES — the next run starts here
**There are UNCOMMITTED changes in wt-2026-12-16 (fastbrain.py, sim.py), written by the developer just before the
token limit hit and NOT yet verified by a run.** They look complete and coherent: fastbrain.learn()'s docstring and
DA_REF comment rewritten around the measured numbers (S2/S5, "not compartment-specific" stated outright, the KC gate
named as the real specificity), and sim.py's explain() fixed for R2 — the dopamine sentence is no longer gated on a
row firing (so the quiet case, the one worth saying out loud, is finally reachable), the sentence/guard boundary
agrees at `>= 0.05`, and ODOR_NAME replaces the dead `.get(o, 0.0)` default. **First action next run: `python sim.py`
(85 s) to verify them, then commit and push.**
Then the two fixes it never reached:
- **S6**: correct the record. Commit 2b18266 says "two sim.py figures the change moved" — false. Re-running
  sim.self_check() with the gain forced to 1 still prints pC1a 36 / DNp37 31 / pC1d 160 / aIPg1 37 / DNa11 50, so
  those figures were stale BEFORE this item, from an earlier drift. Likewise the 10 Hz pC1d/DNa11 background that
  forced the aggression assert from `quiet == 0` to `quiet <= 20` is present on the flat path too and in a
  never-provoked control, so the relaxation papers over a pre-existing background, not this change. Add a correcting
  commit (a one-line comment where the assert lives, and the README if it says otherwise); do not rewrite history.
- **R3**: Readme.md:599's aIPg3 "22/15/17 Hz at 220 Hz" has no committed source (aggression.py probes 60/100 only) —
  the exact drift mode this project keeps hitting. Add 220 to the script's drive list and fix the self-contradicting
  "only trickles at the drives probed ... but 22/15/17 at 220 Hz". Also drop the magnitude bound from the relaxed
  aggression assert and keep only the loop-specific invariant `aipg == 0`: the reviewer's never-provoked control hit
  DNa11 30 Hz on background, so `quiet <= 20` will fail spuriously on another trajectory.
- Then **re-score with both agents** (sim must clear 80; it was 62 against the old framing, and 2f40aa9 plus the
  uncommitted work answers most of it) and **update PR #8's body** — it currently describes item 19 only.
- Cheap, still open: `experiments/smell_steer.py` also calls enable_learning and its measurement trials run the
  extinction branch, so its README table (Readme.md:143-145, naive/good/bad) may have moved and was NOT re-run
  (~11 min) — run it and re-quote or confirm. Readme.md:210 "DN1a fire ~12 Hz at 25 C ... ~54 in a 35 C room" prints
  11 and 56 on a fresh run (pre-existing drift). sim.py:763 says "floor rate" but names `recovery`.
  experiments/dan_extinction.py:70 recomputes an `isin` over every synapse inside the per-seed loop.

#### Next steps after that
1. Finish item 20 step 2 as above (verify the uncommitted work, S6, R3, re-score, update PR #8).
2. Backlog: a neuroscientist round is due — the backlog's remaining items are the older 1 and 4; 19 and 20 are done
   bar the fix round.
3. Still pending the USER's decision from 2026-12-14: per-type looming thresholds (item 8), the DNa01 heat-turn term
   (item 15), rule-made escape direction (item 16).
4. Lesson this run, as CORRECTED on 2026-12-19: a baseline must be run — AND the harness that fakes the old rule
   must itself be checked, because a plausible-looking knob is not the old rule. `DA_REF = 1e-9` looks like "gain 1"
   and is "gain 0 wherever no dopamine arrived". The 2-3x that was written up as the honest delta WAS the bug; the
   flat rule gives 1.0x. Two reviewers (the 2026-12-16 simulator and the 2026-12-19 one) read the expression
   `min(1, da/DA_REF)` and both accepted 1e-9 as flat; the code reviewer caught it by running a `gain = 1` path
   side by side. A baseline now has to agree with the parameter it claims to be (1.00%/chunk == `extinction` 0.01),
   and both paths are printed by experiments/dan_extinction.py so this cannot drift back.

## Run 2026-12-19 10:13 (session daf276) — branch auto/2026-12-16 continued, PR https://github.com/NiloyBhattacharjee/flysim/pull/8
Lock taken 10:13 (none present). Worktree wt-2026-12-16 reused and the day's work stayed on **auto/2026-12-16**,
deliberately, instead of cutting auto/2026-12-19: the whole run was the unfinished item 20 step 2 fix round that
PR #8 already describes, and splitting it across two PRs would have hidden the correction from the item it corrects.
A new branch is the right call for the next NEW item. Main untouched.

#### Item 20 step 2: dopamine-driven extinction — CLOSED (code 86, sim 88, was 84/62)
- Commits (all pushed): 73056a3 (the uncommitted work from the cut-off run, verified by `python sim.py` exit 0
  before committing), 8c22b42 (README extinction bullet + aIPg3/DN1a), 63737f3 (smell_steer re-run), 56a6f2b
  (**the flat-baseline bug**), c0c2cb0 (second fix round + the command boundary).
- **THE FINDING OF THIS RUN, and it is a retraction of a previous run's finding.** The code reviewer re-derived the
  "flat baseline" with a literal `gain = 1` and got 1.00%/chunk for both odours (1.01-1.02x), not the 2.4-3.1x the
  2026-12-16 simulator reported and this journal recorded as overclaim (1). Cause: `da_ref=1e-9` does not force the
  gain to 1 — `min(1, 0/1e-9)` is **0**, so it switched extinction off at every MBON that received no dopamine that
  chunk. Measured and now printed by the experiment: that is 33.6% of fruity's 387,159 eligible synapse-chunks and
  80.4% of musty's 154,150. So the flat path never separated the odours at all, the registered 1.5x falsifier was
  adequate, the README sentence 8c22b42 deleted ("all three read 1.00%/chunk") had been correct, and the headline
  delta is 1x -> 7.7-15.9x. `fastbrain.learn` now takes `DA_REF <= 0` as the real flat rule; both paths are printed,
  the 1e-9 one labelled "NOT flat"; the retraction is written into the script header, the docstring, the code comment
  and the README, and the inverted entry and lesson above in this journal are struck through rather than deleted.
  Corroboration nobody had checked: a flat rule MUST read 1.00%/chunk because that is `enable_learning(extinction=
  0.01)`, and `odor_values()` averages over the same KC-gated set the depression hits, so pattern size cancels.
- Clauses on the fixed code (seeds 4-6): (a) fruity 6.56 Hz vs musty 0.56 at their MBONs, 0.49/0.52/0.48 %/chunk vs
  0.06/0.06/0.03, **7.71/8.72/15.86x against flat 1.01/1.02/1.02x** PASS; (b) and (c) now LABELLED IDENTITIES in the
  script, the README and the verdict line (the gain is built over exactly the cells `silence()` mutes, so 0 by
  construction, residual = `recovery`); (d) FALSIFIED as registered — the wrong odour leaves a memory at 0.02%/chunk,
  the recovery floor, so the model IS cue-specific, through the sparse KC gate and not the odour-global dopamine.
  Direction now stated: the gain is capped at 1, so the shipped rule is strictly SLOWER than flat for both odours;
  the split is musty damped 16-fold, not fruity sped up.
- Boundary bugs fixed this run (the reviewer found both): `{"cmd":"lesion","i":9e9}` raised IndexError inside
  `silence_idx`, past `serve()`'s handler, killing the brain, and `i: -1` wrapped to the last neuron -> one guarded
  `Sim._neuron` for pin/inspect/lesion. Then, one exception up, `{"cmd":"pin","i":1e400}` still killed it:
  `json.loads` gives inf and `int(inf)` raises OverflowError, which `serve()` did not catch -> non-finite is a
  ValueError in `_neuron` (self-checked with inf and nan) and `serve()` also catches ArithmeticError, covering
  `move`'s `int(dx)`. `stim` now builds its note before mutating, so an unknown mode cannot stick.
- README drift fixed: smell_steer's table was quoted from an N=30 run while the script's default is 20 — re-run
  (exit 0), DNa02 one-antenna +27/+27/+28 vinegar and +28/+23/+27 fruity, and at real antenna spacing 0-2.5 Hz at
  z < 1.5, i.e. **not significant for either odour now**, which is a slightly stronger version of the same negative.
  aIPg3's 220 Hz figure re-measured (0/0/0 at 60, 2/2/1 at 100, 22/15/17 at 220) and the self-contradicting sentence
  rewritten; pC1e is 3/5/5 at 220 (0/3/2 at the game's drive); DN1a reads 11 and 56, not 12 and 54. S6 (the
  "two sim.py figures the change moved" claim) is corrected in `sim.py`'s self-check comment: those figures were
  already stale before item 20, the flat path prints the same ones.
- Reviewer's remaining nits, deliberately NOT fixed (both agents agreed they are not worth code): the `da` bincount
  outside the `on.any()` guard, "Hz per synapse" phrasing, `isin` inside dan_extinction's per-seed loop,
  `eyes.flow = None` written from the serve thread (pre-existing, one worker). One STILL OPEN and mildly wanted:
  no `.gitattributes`, so `godot/main.gd` is CRLF only because this machine has `core.autocrlf=true` (the blob is
  LF); `*.gd text eol=crlf` would pin it but churns the tree, so it is a separate change.

#### Backlog: two new items from the neuroscientist (21, 22), both piloted before proposal
- **Item 21, APL keeps her smell sparse** (Lin et al. 2014, Nat Neurosci 17:559). APL 2 cells, GABA, KC->APL +116,878
  / APL->KC -98,654 — the biggest reciprocal loop outside the optic lobe, and it appears in NO file in the repo.
  Pilot: fruity KC share 7.2% -> 24.7% with APL silenced, fruity/musty KC Jaccard 0.004 -> 0.046, and punishing
  fruity spills onto the SIMILAR odour 3.4x harder with APL off but barely onto the dissimilar one. This is the
  mechanism behind item 20's "the specificity is the sparse KC gate", so it should be next.
- **Item 22, object fixation LC10d -> AOTU025 -> DNa02** (Ribeiro et al. 2018, Cell 174:607). Pilot: LC10d left
  75 Hz -> DNa02 92/90/88 L and 0 R, and it MIRRORS on the right — **the first sensory input in this project that
  crosses TURN_HZ on its own** (smell managed 0-2.5 Hz, wind 0, heat 0-4). LPLC2 pushes the other way from the same
  eye. Caveat: Ribeiro tested males/courtship, v783 is female, and vision.py does not currently feed LC10 at all.
- Rejected after pilot, each one line in the journal: song -> receptivity (JO-A/B leave vpoEN and every pC1 at 0 Hz)
  and antennal-lobe gain control (silencing all 429 ALLNs RAISES DM1_lPN at low drive — the opposite of divisive
  normalisation; the compression present is LIF saturation).

#### Next steps
1. Start a NEW branch auto/YYYY-MM-DD from origin/main for item 21 (APL): it is self-contained, the pilot numbers are
   strong, and it explains a claim the README already makes.
2. PR #8's body is updated with item 20 step 2 and this run's retraction. Do not merge; the user approves merges.
3. Still pending the USER's decision from 2026-12-14: per-type looming thresholds (item 8), the DNa01 heat-turn term
   (item 15), rule-made escape direction (item 16).
4. Process lesson, stronger than the one it replaces: when a reviewer reports that the OLD rule behaves differently
   from what the code says, re-derive the old rule the dumbest possible way (a literal constant) before writing the
   delta anywhere. Two independent science reviewers accepted `1e-9` as "gain 1" from reading the expression.

### Item 21: APL keeps her smell sparse — BUILT, POSITIVE on sparseness / NEGATIVE on discrimination
### (code 88, sim 84 after round 2; round 3 applied but NOT re-scored — the 5-hour token limit killed both checkers)
Branch **auto/2026-12-19** (worktree wt-2026-12-19, cut from origin/main 619cf30), PR
https://github.com/NiloyBhattacharjee/flysim/pull/9 "APL keeps her smell sparse: a ceiling, not a discriminator".
Main untouched. Nine commits, all pushed: 9654972 (experiments/apl_sparse.py, prediction registered first),
ad915ca (sim.py chart rows + lesion toggle + explain() + self-check, godot/main.gd), 03209db (README bullet),
972298b + 88e6e40 + 8fdc3de (fix round 1), 7e9972f + 3dc5c68 + f61de37 (fix round 2).

**The result, in the shape both checkers agreed on: this model reproduces Lin et al. 2014's SPARSENESS finding and
does NOT reproduce their DISCRIMINATION finding.**
- Registered clauses (seeds 7-9, fresh; the pilot used 1-3 and replicated): (a) fruity KC share 7.26/7.17/7.51% ->
  24.61/24.72/24.59% with APL silenced (x3.39/3.45/3.27), APL itself 170/171/170 Hz — PASS and it SURVIVES every
  control; (b) fruity/musty Jaccard 0.007 -> 0.045 — PASS as registered, **SUPERSEDED**; (c) after 20 punish chunks
  |vinegar| 0.15 -> 0.45 while |musty| stays <= 0.07 — PASS as registered, **SUPERSEDED**.
- **What killed (b) and (c): a dose-matched control the simulator demanded and the developer then built into the
  script.** With APL ALIVE, raising the smell's concentration: 150 Hz -> 6.79% of KCs / vinegar -0.15; 400 -> 9.29%
  / -0.21; 800 -> 12.08% / -0.25; 1600 -> 13.66% / -0.29. With APL SILENCED at 65 Hz -> 12.74% / -0.25. At matched
  KC share (12.1% alive vs 12.7% silenced) the memory spill is IDENTICAL, -0.25 vs -0.25. The same control applied
  to (b): Jaccard alive 0.0054 -> 0.0264 over the same concentration ladder, and every row sits BELOW the chance
  overlap of independent sets of those sizes (0.25-0.47x alive, 0.31-0.60x silenced). So the spill and the
  decorrelation are functions of HOW MANY Kenyon cells fire, not of APL, and the similar/dissimilar dissociation is
  template overlap chosen in lab.py before the run (fruity 208 KCs, vinegar 187 sharing 19, musty 81 sharing **0** —
  lab.py:38's own comment says so, so clause (c)'s dissimilar arm was settled before it was measured).
- **What survives, and it is a real connectome result: APL imposes a CEILING.** No concentration reaches the silenced
  share with APL intact — 11x the drive buys 6.8% -> 13.7%, against 24.6% silenced at the ordinary 150 Hz. A gain
  change can be out-shouted by a stronger smell; a ceiling cannot.
- **The lesion is wider than the loop, and both figures are printed.** A surgical cut of APL->KC synapses only (APL
  still alive and firing 263/260/264 Hz, faster than its intact 170, as a cell relieved of its own feedback should)
  gives 20.44/20.32/20.61%, x2.8 — against x3.4 for silencing the whole cell. APL's 110,784 output synapses are 89%
  onto KCs; the rest are DPM 1,937 (and DPM->KC is +9,280 excitatory, so disinhibited DPM carries much of the
  difference), MBON05 1,084, MBON22 613, MBON06 393, MBON07 349, MB-C1 299. x2.8 is the loop figure everywhere now;
  x3.4 is labelled as what the game's toggle does.
- Connectome, re-derived independently from the parquet by the simulator: APL 2 cells (one per side), top_nt gaba,
  KC->APL +116,878, APL->KC -98,654, KC 5,177 over 11 types. KC|APL 215,532 is the biggest reciprocal pair in the
  whole connectome under both metrics (sum and min), ahead of Mi1|Pm01 179,601 and Tm1|L2 178,493 — the earlier
  "after the optic lobe" hedge was wrong in the fly's favour and is gone.
- Honest negatives recorded besides the discrimination one: this is NOT concentration invariance (50->400 Hz is
  x3.9/3.7 with APL and x4.2/3.9 without — APL moves the level, not the slope), and the dose table runs 0.56% to
  10.64%, so the old "holds the whole range inside the published 5-10%" claim is gone.
- Game: APL's rate and the live KC share are chart rows (percentage rows drawn 0-30% at both chart sites), the APL
  toggle is a **lesion** entry not a STIM entry (adding it to STIM would have put its 2 cells into live_start's
  Poisson targets and shifted the seeded RNG stream for every later self-check — the developer caught this by
  running `git show HEAD:sim.py` before blaming its own code), one explain() line quoting the GAME's own figures
  (2.8% -> 14.9%, 5.2x in a 50 ms chunk, not the experiment's 1 s figures), and a self-check asserting both.
- Regressions green every round: sim.py exit 0 with virgin 424/334, mated 720/298, score 2400; lab.py, fastbrain.py,
  vision.py exit 0; main.gd CRLF clean (2918 lines, 0 bare LF).

#### OPEN — the next run starts here
1. **Round 3 (commits 7e9972f, 3dc5c68, f61de37) was never re-scored.** Both checkers were mid-re-check when the
   5-hour token limit hit at ~12:29 on 2026-12-19 and both died. The scores on record (code 88, sim 84) are from
   BEFORE those three commits, and both were already over the bar then; round 3 only applied the must-fixes they
   had just listed. **First action next run: re-check round 3 with a fresh reviewer and simulator** — specifically
   that the per-clause verdict token ("PASS (a) / PASS-SUPERSEDED (b) / PASS-SUPERSEDED (c)") matches what the
   script prints, that the chance-normalised Jaccard block is honest, that the saturation claim ("the whole effect
   at a matched share, 47% at the reachable maximum") is computed rather than hardcoded, and the CRLF count.
2. PR #9's body was rewritten by the developer to lead with the corrected finding; re-read it after the re-check and
   correct it if the re-check moves anything. Do not merge: the user approves merges.
3. (superseded this run) Backlog: item 22 (object fixation LC10d -> AOTU025 -> DNa02) is next and is the strongest item on the list —
   the pilot has DNa02 at 92/90/88 Hz ipsilateral and 0 contralateral, MIRRORED on both sides, which would be the
   first sense in this project to cross TURN_HZ on its own. Caveats already logged: Ribeiro tested males/courtship
   and v783 is female, and vision.py does not currently feed LC10 at all.
4. Still pending the USER's decision from 2026-12-14: per-type looming thresholds (item 8), the DNa01 heat-turn term
   (item 15), rule-made escape direction (item 16).
5. Process note worth keeping, from this item: the checker's "matched-share control" is the move that turned a clean
   PASS into an honest half-negative, and it generalises — whenever a lesion changes HOW MUCH of something fires,
   ask whether a plain intensity change with the lesion absent reproduces the effect. Three of this item's four
   headline claims failed that test; the fourth (the ceiling) is the one worth keeping.

## Run 2026-12-25 10:42 (session 77eb0d) — item 21 CLOSED on auto/2026-12-19, item 22 built on auto/2026-12-25
Lock taken 10:42 (none present). Main untouched. Two branches live this run, deliberately: the item 21 fix rounds
stayed on **auto/2026-12-19** (PR #9) because they correct what that PR describes, and item 22 got a fresh
**auto/2026-12-25** cut from origin/main 619cf30 (worktree wt-2026-12-25, PR #10).

### Item 21: APL — CLOSED, code 90 / sim 90 (was 88/84 unscored, then 86/86, then 87/80, then 90/90)
Commits this run, all pushed: 2eb907d, f57fc55, c17e1da (round 4: R1-R4 + the fruity/vinegar control), cf26f21,
26dad44 (round 5: the matched-both-shares fix and the downgrade), 364d821 (round 6: the rate-search assert and the
alive 1 s share). PR #9 retitled "APL keeps her smell sparse: a lower plateau, not a discriminator" and its body
rewritten to the final result. NOT merged.
- **The round-4 trap and how it was caught, the lesson of this item.** Round 4 fixed the reviewer's "the musty pair
  is settled by construction" by switching the chance-normalised control to the SIMILAR pair fruity/vinegar, and it
  looked like a new positive: 2.16x chance alive vs 2.93x silenced at a matched fruity share, which the script's own
  20% bar called an APL-specific decorrelation. The simulator killed it with the SAME move that killed clauses (b)
  and (c) two rounds earlier, applied one level down: only FRUITY's share was matched. Vinegar fired 4.49% of KCs
  in the silenced row against 7.92% alive, and the chance ratio falls as set size grows, so the smaller vinegar set
  was making the silenced row look more correlated. With vinegar driven at its own rate (bisection finds 106 Hz,
  7.78% vs 7.92%) the gap is 2.16x vs 2.39x — **10%, under the script's own bar** — and the script now prints that
  no APL-specific decorrelation is shown. It is also still confounded with drive (800 Hz alive vs 65/106 silenced),
  which no share-matching can separate, and the README says so.
- Final standing: SPARSENESS reproduced (x3.39/3.45/3.27 silencing the cell, x2.8 cutting APL->KC only, APL 170 Hz
  intact and 263 relieved of its own feedback); a LOWER PLATEAU, 2.7x at the tested maximum of 1600 Hz, worded as
  tested and not as a proven asymptote, with ORN drive >~300 Hz flagged as unphysiological; DISCRIMINATION not
  reproduced (matched-share spill -0.25 alive vs -0.25 silenced, 47% of the gap closed by concentration alone,
  55% for the overlap); at most a small sub-threshold residual decorrelation. (b)'s supersession now rests on the
  MEASURED matched fruity/musty ratio (0.39x alive vs 0.34x silenced) and not on the template overlap, because the
  live firing sets do overlap (up to 0.77x chance) even though the templates share 0 cells by construction.
- Boundary/robustness fixes: the verdict and the saturation paragraph are computed and print after the control
  (they used to be fixed strings printed before it, and survived a FAIL); b.forget() before the matched Jaccard
  (learned weights were contaminating it, 0.0054 -> 0.0067); the vinegar rate search asserts it hit the target
  instead of silently settling on an end of its range; the next()-picked MATCHED rows are guarded; "the other 11%"
  is computed. The post-hoc 20% tolerances are disclosed in the README.

### Item 22: object fixation LC10d -> AOTU025 -> DNa02 — BUILT, 3 clauses PASS / clause (d) FALSIFIED
Branch auto/2026-12-25, PR https://github.com/NiloyBhattacharjee/flysim/pull/10. Commits, all pushed: bbc1205
(the prediction registered BEFORE any measurement, script header only), d582976 (measurements + game + README),
f1d4209 (server crash), 1f39b70 (measured-drive ranking, AOTU041, off-target panel, held-out seeds), 224bb84
(README rewrite + lab.py). Scores after the first round: code 82 / sim 82; the fix round is being re-checked.
- (a) PASS: LC10d 75 Hz one side -> ipsilateral DNa02 87/92/95 (left) and 58/50/55 (right), contralateral 0 in 6/6.
  It mirrors, so this is the wiring and not the known DNa02 left bias — **the first sense in this project to cross
  TURN_HZ on its own** (smell 0-2.5 Hz, wind 0, heat 0-4). Margin noted honestly: over 15 held-out seeds the right
  side reads 49-66 Hz, 14/15 at or above the clause's 50, median 57. It passes by one spike.
- (b) PASS: 40 Hz ipsi 48/49/48 left and 41/40/36 right, asymmetry 19% (the clause asked for under 25%; the first
  README draft said 15%, a figure no script printed).
- (c) PASS: LPLC2 on the same side flips the sign in 12/12 across two doses (spike-matched and flat), ipsi exactly 0
  and contra 25-39. "Object pulls, looming pushes" is a real double dissociation in this connectome.
- **(d) FALSIFIED, and the falsification is the item's finding.** Silencing AOTU025 — the top relay by the 2-hop
  synapse product w1*w2 — drops the LC10d-driven DNa02 by **1%**. Cause, measured: LC10d -> AOTU041 is +4689/+5966
  synapses, AOTU041 (2 cells) fires 203/215 Hz and delivers -190/-297 onto AOTU025, holding it at **0-3 Hz**.
  Silence AOTU041 and AOTU025 jumps to 93/82 Hz and DNa02 to 112/79. Dose-independent (0% contribution at 20/40/75
  Hz and with 25 or 50 LC10d cells driven), so it is not a saturation artifact. Flagged in the README as a
  MODEL-vs-BIOLOGY discrepancy: the literature's LC10 -> AOTU025 -> DNa02 line is functional in the real fly, so
  either AOTU041's sign/strength or the absence of modulatory gating is wrong here.
- **The route that DOES carry it, found by ranking relays by measured drive (presyn rate x synapses onto DNa02)
  instead of w1*w2.** Left: PS013 +18%, AOTU015a +14%, DNae005 +13%, LAL018 +12%, PS230/PLP242 +10%, AOTU015b +6%,
  opposed by PS059 -14% and LAL046 -6%; progressive silencing 19 -> 41 -> 53 -> 62 -> 69 -> 82 -> 92% (11 cells).
  Right: PS013 +23%, AOTU015a +15%, DNae005 +11%, PS230/PLP242 +9%, opposed by PS059 -31% and PS049 -29% (most of
  why the right side is weaker); 37 -> 73 -> 89 -> 90 -> 94 -> 98% (8 cells). AOTU015a is the only strong 2-hop
  relay (+887/+1060 from LC10d, 88/89 Hz); PS013, DNae005, LAL018, PS230/PLP242 and LAL081 take **ZERO** direct
  LC10d synapses — they are 3-hop, which is exactly why the 2-hop product ranking missed them.
- **Specificity panel (the item 21 lesson, at the simulator's demand).** Ten populations at 75 Hz: only LC10d, LC10a
  and LC9 push DNa02 ipsilaterally (LC9 right-eye-only, 3 left / 42 right); LC12, LC17, LC18, LC11, LPLC1, LPLC2
  push contralaterally or nothing, JO-FV and Tm5b 0/0. So the ipsi push is specific to LC10 — but **not to LC10d**:
  LC10a reproduces it. The scope is stated that way.
- **A false claim found and retracted, having been shipped twice.** README and lab.py both said "LC10a at 75 Hz on
  EITHER side drives the LEFT DNa02 to 86-96 Hz and the right to 0", cited to experiments/loom_side.py — which only
  ever drove LC10a LEFT. Measured both ways: LC10a is ipsilateral from either eye (96 left / 31 right, contra 0),
  asymmetric in MAGNITUDE 3.1x against LC10d's 1.7x. The game's choice of LC10d stands, on the magnitude argument,
  and an explicit Correction paragraph is in the README.
- Server boundary: `{"cmd":"mote","bearing":<401-digit integer>}` parsed to a Python int, passed
  isinstance(d,(int,float)), and math.isfinite raised OverflowError — an ArithmeticError, so it escaped serve() AND
  main()'s except, killing the whole server. Fixed at the root in server.py's except tuple, which also covers the
  pre-existing siblings sim.py:361 float(c['c']) and the wind handler.
- Honest scope in the README, up front: Ribeiro et al. tested MALES and courtship while v783 is female; the
  bearing->rate curve is a labelled rule, not vision; the mote is a server command with NO Godot UI; the bilateral
  case keeps a +48 Hz residual left bias (not "small", as an earlier draft had it).

### Backlog: items 23-25 from the neuroscientist, each piloted before proposal
- **Item 23, her memory is readable in her spikes** (Hige, Aso, Modi, Rubin & Turner 2015, Neuron 88:985,
  doi:10.1016/j.neuron.2015.11.003; their recorded cell MBON-g1pedc>a/b IS FlyWire MBON11). Feasibility 85, the
  strongest of the three. The game already learns, but odor_values() reads synaptic WEIGHTS: the memory exists
  nowhere in her live activity. Pilot after 20 punish chunks of fruity: MBON14 85/87/88 -> 7/5/9 Hz (-92%), MBON11
  31/34/38 -> 0/0/0, while the comparably KC-rich MBON02 (9.9k KC synapses) and MBON07 (22.8k) do not move at all;
  a spike valence index goes +0.044 -> +0.63 in 3/3. Dose-matched control PASSES: untrained fruity at 30-150 Hz is
  flat (-0.02 to +0.10) at every level, and at the concentration matched to the trained population total MBON14 is
  still the top MBON. Vinegar (J=0.08 with fruity) spills partially, -25%, matching Hige's "slightly but
  significantly" — musty (J=0.004, chosen in lab.py) is NOT an honest control and must be reported as pre-settled.
  Gotcha found the hard way and worth keeping: **FastBrain.probe() swaps self.w for w0, so it is blind to
  learning** — the first pilot read zero effect. Measure through run() chunks.
- **Item 24, a state that outlives the provocation: pC1d <-> aIPg1** (Deutsch et al. 2020, eLife 9:e59502,
  doi:10.7554/eLife.59502). Feasibility 70. pC1d->aIPg1 +377 / aIPg1->pC1d +179 is the one reciprocal edge (aIPg2's
  return is +10). With a slow bias current the loop lifts aIPg1 16.5 -> 53.0 Hz (3.2x) and pC1d 12.4 -> 52.5 (4.2x),
  and **DNa11 goes 0 -> 16 Hz only when the loop is whole**. Central caveat, measured: there is NO bistable window —
  capped at 0.98xV_TH the state dies within 150 ms for every gain 0.05-0.8; at 1.02xV_TH it holds indefinitely. So
  the persistence is a RULE and only the 3.2x gain is the connectome's. Also fully deterministic without Poisson
  input, so the experiment must add a background to be a fair test.
- **Item 25, the complexity number can be bought with regularity** (Casali et al. 2013 Sci Transl Med 5:198ra105,
  the PCI this repo implements; Schaffer et al. 2023 Nat Commun 14:5572 for the never-silent real brain).
  Feasibility 90, and it guards the Mind tab's headline figure. Pilot: a TONIC bias on 10% of central cells at 5 Hz,
  with no input at all, takes complexity 0.149 -> **0.863, 5.8x the silent brain and 2.8x the awake reference of
  0.31**, at one sixteenth the awake arousal. The decisive control: the SAME cells at the SAME rate but POISSON
  gives 0.172. So the number was bought with REGULARITY — a regular pacemaker has near-zero trial-to-trial variance,
  so PCI's |mean| > 4*SE reliability test passes for free. 1,000 tonic cells already read 0.636 / 47.8% broadcast.
  **Latent, not active, in the shipped game**: DN1a's 4 cells leave it at 0.149, and the isoflurane result was
  measured with no tonic cells, so that is not retracted. But items 1, 5 and 24 all add tonic cells, so catching it
  now is much cheaper than later. Build is a variance floor or a shuffled-surrogate null in mind.py's perturb(),
  after which REF/REF_DELTA must be RE-MEASURED, not edited.
- Piloted and REJECTED this round, one line each: **flyvis cannot drive any object-detecting LC** — a 4-32 deg dark
  dot, a 22 deg bar and a grating through the real eye model leave LC11, LC10a, LC10d, LC17, LC18 all at 0 Hz and
  LC4 at 0-1, only LPLC2 (4-11) and DNa02 respond, and recalibrating the non-motion channel buys noise (3.1% of
  optic cells fire on plain grey); **LC10d cannot be driven by the eyes even in principle** — only 4.6% of its
  43,889 excitatory input synapses come from the types vision.DRIVE feeds, its real drivers TmY31/Tm7/Tm8a/TmY4 are
  not in the pipeline, which CLOSES item 22's stated follow-up with a measurement and means the mote must stay a
  rule; **MBON27 as a learned-turn channel** — cleanly mirrored into DNa02 (left 75 -> R 23-31 / L 0-3, right ->
  L 31-41 / R 0-1) but every odour leaves it at 0 Hz, held shut by -526 from AOTUv1A_T01 and -193 from MBON30.

### Item 22: object fixation — CLOSED (code 93, sim 91). The AOTU025 line is alive; it belongs to LC10a.
Final round, commit 7ae9158 (pushed). The simulator caught the one unexamined positive in the script's OWN output:
the off-target panel had been printing AOTU025 at 122/132/122 Hz under LC10a left and 78/94/93 under LC10a right.
AOTU025 is not broken in this model at all. Measured follow-up, now in the script:
  LC10d left 75 Hz:  AOTU025   2.7 Hz, DNa02  91.3 ->  90.7 silenced ( 1% drop)
  LC10a left 75 Hz:  AOTU025 125.3 Hz, DNa02  96.0 ->  48.3 silenced (50% drop)
  LC10d right 75 Hz: AOTU025   0.7 Hz, DNa02  54.3 ->  54.7 silenced (-1% drop)
  LC10a right 75 Hz: AOTU025  88.3 Hz, DNa02  31.3 ->   3.3 silenced (89% drop)
The cause is a SYNAPSE RATIO, not a wiring error: LC10a->AOTU025 : LC10a->AOTU041 is 1368:2200 and 1373:2834
(0.62 / 0.48), while LC10d's is 749:4689 and 878:5966 (0.16 / 0.15). LC10d recruits the inhibitor ~4x harder
relative to the relay, so its own AOTU025 line is vetoed; LC10a's is not (AOTU041 still fires 155-167 Hz under
LC10a — outweighed, not absent). So the "MODEL-vs-BIOLOGY discrepancy" framing is GONE: clause (d) was falsified
because the registered prediction attached AOTU025 to LC10d on the strength of a 2-hop synapse product, and that
is the item's real methodological finding.
**Citation correction, caught by the developer and worth keeping.** The orchestrator passed it "Hindmarsh Sten,
Shirangi et al. 2021, Nature 594:549, AOTU019/AOTU025 is the LC10a->DNa02 relay". Two errors: the paper is
**Hindmarsh Sten, Li, Otopalik & Ruta 2021, Nature 595:549** (doi:10.1038/s41586-021-03714-w), volume 595, and
Shirangi is NOT an author. More importantly it does NOT name AOTU019/AOTU025 — it describes LC10a's outputs only
as richly innervating the LAL, targeted by multiple descending neurons implicated in steering. So the README cites
it for what it shows and states plainly that the AOTU025 result is THIS MODEL'S OWN, consistent with that division
of labour rather than a reproduction of a published labelled line. The lesson: the orchestrator's summary of a
paper is not a citation, and the developer was right to check it before it went in the README.
Also in that commit: "specific to small-object cells, cleanly so only for LC10" (LC9 is one-sided); "zero direct
LC10d synapses, LAL018 a negligible +3 on the right"; the right-side ladder quoted as "8 cells reach 98%"; and a
code comment recording that AOTU041-off DNa02 = 112/79 is the 3-SEED MEAN while the simulator's 123/51 was a
single seed, so it does not get "fixed" later.

### Item 23: her memory is readable in her spikes — CLOSED (code 90, sim 84; sim was 58 before the fix round)
Commits, all pushed: 1a5198a (prediction registered BEFORE measuring), 866cfff (measurements + game + README),
da46e65 (clause (e) + index variants), d158ff8 (sim.py MBON06 row + corrected player text), 8f5c911 (README
rewrite), 7eabcae (main.gd stale comment 21 -> 32 rows), 385b35f (the inflated share).
**The core finding, which survived everything: the memory is now visible in LIVE SPIKING, and a concentration
change cannot imitate it.** Seeds 10-12, 20 punish chunks of fruity: MBON14 70/73/71 -> 1/2/3 Hz, MBON11
30/28/22 -> 0, spike valence index -0.03 -> +0.64/+0.69/+0.70. Dose ladder untrained 30-150 Hz is FLAT at every
level (totals 29-269, index -0.23..+0.02) and at the matched total (90 Hz) the index is -0.01/-0.03/+0.02 with
MBON14 still the top MBON. Vinegar (J=0.051 with fruity) spills partially, -21/-20/-26%, matching Hige's "slightly
but significantly". Before this, odor_values() read synaptic WEIGHTS and the memory existed nowhere in her activity.
**What was retracted, and it took the simulator's score from 58 to force it: the depression is NOT confined to a
compartment, it PROPAGATES.** Clause (a) FAILED as registered (MBON07 fell 18-21%, outside +/-15%), and the first
README draft explained that away as a leak. Both checkers independently traced it: MBON14 -> MBON06 +111,
-> MBON07 +80, -> MBON02 +17, -> MBON11 only +3. **Silencing MBON14 on the UNTRAINED brain, with zero learning,
reproduces most of the trained pattern**: cosine(trained delta, silenced delta) over the eight other types
+0.962/+0.977/+0.858, and on the pun_gain<0.05 subset (MBON02/06/07/10, i.e. the cells learning never touches)
+0.992/+0.999/+0.885 — MORE aligned, which is the cleaner claim. The share of the trained drop it accounts for is
**85/71/61%** — and that figure was itself corrected from 93/87/85% because the totals had included MBON14, whose
collapse is identical in the silenced condition BY DEFINITION (it is the cell being silenced). It is non-uniform:
on seed 12 MBON07 reads 32 silenced vs 28 trained, i.e. MBON14's drive explains NONE of its drop there, which is
where the 0.858 comes from. This is now clause (e), printed as "CONFIRMED but NON-UNIFORM", with the explicit note
that it is the control that SHOULD have been registered.
Also forced out of the README by the simulator: MBON06 (12,216 KC synapses, sign +1, pun_gain 0.03) collapses
12/11/8 -> 2/0/2, MBON10 -25%, MBON31 -55%, MBON33 -45%, and the MBON population total more than halves
(257/261/245 -> 119/114/120) — "comparably KC-rich MBONs are left alone" was selection, and "not a global gain
change" needed the total beside it. The VALENCE INDEX is a composition measure dominated by the sign=-1 group
going silent: equal-weight-per-type it shifts only -0.03 -> +0.34/+0.44/+0.48, and FREEZING the sign=+1 MBONs at
baseline gives +0.70/+0.74/+0.73, i.e. the +1 group falling DRAGS THE HEADLINE DOWN. Partly built in, too:
enable_learning sets sign=-1 iff pun_gain > rew_gain and learn() cuts in proportion to pun_gain. The non-trivial
content is that any of it reaches spiking at all, and the size of it.
**Two traps worth carrying forward.** (1) `FastBrain.probe()` swaps self.w for w0, so it is BLIND to learning — a
first pilot using it read zero effect. Measure through run() chunks. Documented at the call site. (2) `b.odor_kc`
is drawn ONCE at module scope under FastBrain(seed=1) and `forget()` resets only `w`, so **seeds 10-12 are three
Poisson-noise replicates of ONE brain, ONE wiring, ONE KC map** — the giveaway is Jaccard 0.051 printing
identically on all three. Training does use live kc_spiked, so 3/3 is real as "robust to the brain's noise" but
NOT as "robust across KC maps". A second KC map is the real replicate and is left undone, said so in the README.
Also: adding a read inside the per-seed loop SHIFTS THE RNG STREAM and silently invalidates every published
number — it happened once this item (the whole README bullet was re-transcribed), so any future read must be
followed by a full re-transcription, or `_seed(s)` moved inside `read()`.
Open and named in the repo, not fixed: the registered falsifier was scoped to MBON02/MBON07 only, so it cannot be
met while MBON06 collapses — left as registered with the narrowness stated in the docstring rather than quietly
rescoped (that IS the correct handling); and the whole item depends on the model's own mbon_sign/pun_gain
labelling rule, which is untested against Hige's compartment map (FlyWire's MBON numbering is not matched to
hemibrain compartment names here, except MBON11 = MBON-gamma1pedc>alpha/beta).

### Item 25: the complexity number can be bought with regularity — CLOSED (code 85, sim 88)
Commits, all pushed: 2a05de5 (prediction registered BEFORE measuring), 35f05d4 (the result + the rejected fix +
re-measured constants), 572bba8 (journal), b05618f (the fair test and the idle), 9575d69 (the IDLE_HZ sweep).
**NOTE, the same trap as 2026-12-19: 9575d69 applied both checkers' last must-fixes and was NOT re-scored** — the
scores on record are from before it, and both were already over the bar then. It moved several figures (see below),
so the next run should re-check it before relying on the numbers.
**The artefact is REAL.** A tonic bias on 1,000 central cells at 5 Hz, with NO input at all, takes PCI from 0.149
to 0.425 — above the AWAKE brain's 0.293 — at 0.24 Hz arousal, a fraction of awake's 1.37. Root cause, verified
directly by the simulator on the raw 12 x groups x bins tensor: with no Poisson drive the 12 trials are
BIT-IDENTICAL, SE is exactly 0, and 100% of surviving bins pass PCI's `|mean| > 4*SE` reliability test for free.
**And the test is near-vacuous in the shipped conditions too**: 66% of awake's and 98% of isoflurane's selected
bins also have SE=0, and the median |mean| in a selected bin is exactly 1.00 spike in EVERY condition. So the
statistic is effectively "how many group x bin cells does the zap change at all" — bin count, not reliability.
**It does NOT threaten the headline, and the artefact runs the SAFE way.** Measured row the repo had been missing:
the shipped game brain idling, DN1a's 4 tonic cells on, no stimulus = PCI 0.148, broadcast 4.7%, arousal 0.044 Hz,
against silent 0.149 — latent is now MEASURED, not asserted. Awake > isoflurane survives every rule tested
(shipped, floor, min-effect, sign-flip, idle), and because isoflurane's bins are MORE SE=0-contaminated than
awake's, the true drop is if anything larger. The isoflurane result is not retracted.
**Five candidate fixes, five failures, and two of them are impossible by construction.** SE_FLOOR: leaves the
baselines 44% apart and still ranks the clockwork brain above the awake one — ships OFF, kept as documentation
with its numbers. Sign-flip / shuffled-surrogate null: 0.425 -> 0.425, UNCHANGED — with bit-identical trials the
difference is reproducible under every sign pattern, so no resampling null can ever rescue it. Minimum effect
size: tonic stays ~1.3x awake at every threshold. Giving the brain an IDLE (a weak independent Poisson background
on all 44,076 central cells) is the best of the five and the only one that improves the signal/artefact ratio.
**The conclusion, and it is stronger than "halved, not fixed": IDLE_HZ is a smooth DIAL, with no sweet spot.**
Sweep (seed 4, draw 25), tonic/awake and awake/iso: 0.000 -> 1.38 / 2.13; 0.020 -> 1.34 / 1.92; **0.069 (ships)
-> 1.28 / 1.79**; 0.200 -> 1.17 / 1.62; 0.500 -> 1.20 / 1.29; 1.500 -> 1.11 / 1.17. Both ratios fall together and
the ANAESTHESIA SIGNAL FALLS FASTER, so the artefact can only be bought down by spending the very effect the
measure exists to show. (The simulator's own sweep had the artefact reaching zero at ~1.5 Hz; the developer's
re-run after the setdiff1d fix bottoms at 1.11, one seed and one draw — the disagreement is recorded, not hidden.)
IDLE_HZ = 0.069 is stated everywhere as calibrated against an INDEPENDENT target, arousal ~0.07 Hz on a silent
brain, NOT on the gap — which matters because the sweep proves a "FIX WORKS" verdict was purchasable at ~1.5 Hz
and was not taken.
**Why the idle ships ON anyway, and the reason is biological, not a leaderboard.** Real brains are never silent
(Schaffer et al. 2023, Nat Commun 14:5572, doi:10.1038/s41467-023-41261-2, already cited in this backlog), so a
model with zero spontaneous activity is WRONG independently of what PCI does with it. SE_FLOOR changed the
statistic to compensate for a model defect; the idle fixes the defect. The better ratio is corroboration.
Cost, stated as a duty cycle and not a per-measurement number: a measurement is 4.7x slower, which at the old
PCI_EVERY = 60 steps (3 s) left the background thread PERMANENTLY SATURATED (`python sim.py` 69 s -> 149 s on
identical asserts). PCI_EVERY raised 60 -> 120; the thread is now busy about two thirds of the time, the Mind tab
refreshes every ~12 s and its 20-reading history fills in ~4 min. All three are in the code, the README and here.
**Clauses as finally scored**: (a) PASS 9/9 (tonic/silent 2.2-3.8x across five cell draws, 0.333-0.574 — the
weakest draw clears the registered 2x bar by 10%, so that bar was conservative, not unfalsifiable); (b) **FAIL
5/9** — the matched irregular control gains 18% on average and 43% on the hottest draw, outside the +/-25%
tolerance, though the registered falsifier (>=2x) peaked at 1.53x and did NOT fire; (c) PASS 9/9 (broadcast
75/79% against awake's 40%, so broadcast is a liveness test, not a workspace test); (d) FAIL for all five rules.
**Why (b)'s failure does not damage the claim, in a number.** Decomposing the tonic rise into ACTIVITY (silent ->
rate-matched Poisson) and REGULARITY (Poisson -> tonic): pooled 0.027 vs 0.249 = **90% regularity**, and by draw
85/89/101%, 83% under the idle rule. So 81-101% of the rise is regularity and at most ~15% is "more cells firing"
— and on the hottest draw, the one that broke (b), it is still 85%. (b) failed a tolerance on a 0.027 absolute
base, not a direction test. The comparison is conservative too: the Poisson control is the MORE active brain on
broadcast (79% vs 75%) at the same arousal.
**Figures that moved, all re-measured from seeded runs, never hand-edited**: REF complexity 0.31 -> 0.27, arousal
1.5 -> 1.31, broadcast 0.41 -> 0.38; REF_DELTA 0.17 -> 0.13, 1.3 -> 1.12, 0.32 -> 0.30; README "lowers complexity
by more than half (0.31 to 0.14)" -> "roughly halves (0.27 to 0.14)" — a downgrade of the project's own headline
to the exact printed ratio.
**The pilot discrepancy is reconciled**: the pilot's 1,000-cell PCI 0.636 sits at the top of the across-draw range
(0.333-0.574 over five draws), i.e. CELL-SAMPLE CHOICE and not an implementation error, and the pilot's other
condition (10% of central tonic, 0.863) reproduces at 0.918-0.933. Its 47.8% broadcast is reproduced by NO sample
or warm-up (69.7-79.3%) and is named in the README as unexplained.
**A methodological trap caught here and worth carrying**: baseline.py originally reused ONE cell sample for all
three seeds, and with no Poisson drive the seed is INERT — the silent and tonic rows were byte-identical across
seeds, so "(a) PASS 3/3" was one measurement printed three times. The script now varies the draw per seed and
prints "3 draws x 3 seeds, of which 3 are independent for the silent and tonic rows".

#### Next steps
1. Items 21, 22, 23 and 25 are all CLOSED and re-checked this run; PR #9 (item 21) and PR #10 (items 22 + 23) are
   open with their bodies up to date. Do NOT merge: the user approves merges.
2. **FIRST ACTION NEXT RUN: re-check item 25's commit 9575d69** (the IDLE_HZ sweep round). Both checkers' scores
   on record (code 85, sim 88) predate it, it moved REF/REF_DELTA and several README figures, and it raised
   PCI_EVERY — exactly the unscored-last-round situation that bit this project on 2026-12-19.
3. Backlog: **item 24** (pC1d <-> aIPg persistence, feasibility 70) is the only one of the neuroscientist's three
   left. Its persistence is admittedly a RULE — there is no bistable window, measured — and only the 3.2x loop
   gain is the connectome's. Worth doing with that stated up front, or worth passing over for a fresh proposal.
4. Still pending the USER's decision from 2026-12-14: per-type looming thresholds (item 8), the DNa01 heat-turn
   term (item 15), rule-made escape direction (item 16). Four runs have now deferred these; they may be dead.
5. Process lesson, a sharper version of item 21's: the matched-control move has to be applied to EVERY quantity the
   comparison depends on, not just the headline one. Matching fruity's KC share while leaving vinegar's unmatched
   manufactured a brand-new positive finding out of a fixed artefact, and it got as far as the README before the
   second checker caught it. Corollary from item 22: rank a route by MEASURED drive (presynaptic rate x synapses
   onto the target), never by the 2-hop synapse product — the top-ranked relay was silent, gated shut.
6. Process lesson from item 25, the most general of the day: when a measure can be raised by something that is
   obviously not what it claims to measure, SWEEP the knob that would fix it before reporting either "fixed" or
   "unfixable". The sweep was the item's real result — it showed there is no sweet spot, only a trade against the
   very signal the measure exists to show — and it is also what proves the shipped value was not tuned, because
   it makes visible that a PASS verdict was purchasable and was declined.

## Run 2026-12-25 16:44 (session 8aa56e) — item 25 re-check, branch auto/2026-12-25, PR https://github.com/NiloyBhattacharjee/flysim/pull/10
Started 16:44, so only the journal's "first action" fitted: re-check commit 9575d69 (the unscored last round).
### Item 25 re-check — CLOSED at code 85 / sim 86 (re-check of 9575d69 scored code 72, sim 82)
Commits, all pushed: 83f3130 (fix round), 77d3021 (last two wording must-fixes, text only, not re-scored —
trivial: README game-idle 0.149 -> 0.157 at two lines, and the 1.5 Hz sentence downgraded from "PASSING").
**What the re-check caught.** (1) `fastbrain._seed` is a numba-jitted np.random.seed, and `sweep_at` calls
`m.trials`, which reseeds — so the isoflurane warm-up (after the awake sweep) and the Poisson bisection (after
the tonic sweep) depended on what was in SWEEP_HZ. Fixed by reseeding before each (`_seed(seed*100+k)` before
the bisection, `_seed(1000+i)` per game label). (2) The published sweep table did not reproduce, even its
IDLE_HZ=0 row — the docs were a mix of runs. (3) The busy fraction was hard-coded, and "permanently saturated"
was impossible (a slot is skipped while a job runs).
**Every figure re-transcribed from ONE run** (seeds 4-6, 421 s; seed-4 re-run gives a byte-identical sweep).
Moved: awake 0.288 -> 0.268 (shipped), 0.240 -> 0.250 (idle); isoflurane 0.129 -> 0.128 / 0.126; game idle
0.149 -> 0.157, broadcast 4.7 -> 5.2%; Poisson 6.27 -> 6.28 Hz, 0.176 -> 0.168; regularity 90 -> 93% (97/90/88
by draw, 85% idle); clause (b) 5/9 -> 7/9 on a 0.018 base; tonic/awake 1.47 -> 1.30 became 1.59 -> 1.25;
awake/iso 1.9x -> 2.0x; floor/mineffect tonic/awake 1.26/1.24, floor iso 64%; cost 4.8x, busy 96% at 6 s refresh.
**The sweep conclusion got sharper, and one claim was withdrawn.** Now 0 -> 1.5 Hz: tonic/awake 1.38 -> 0.96,
awake/iso 2.06 -> 1.38 — both fall ~30%, so "the signal falls FASTER" was wrong and is gone. At 1.5 Hz tonic
drops below awake, but isoflurane is then 72% of awake, so (d) still fails: it is NOT a purchasable PASS, and
the text now says so (the simulator caught the first rewrite overselling it). `mineffect` ties `idle` on
tonic/awake (1.24 vs 1.25); idle is preferred for keeping the isoflurane signal (50% vs 59%) and for biology.
Open nits (not must-fix): the script's printed VERDICT line still names mineffect "best" by tonic/awake alone;
the README's "69.7-79.3%" broadcast range predates this run (this run tops at 78.6%).
Process lesson: a measurement helper that reseeds a GLOBAL RNG is a side effect on everything after it. Any
added diagnostic (a sweep, a probe) must be followed by a reseed, or it silently moves the published numbers —
the same trap as item 23's "a read inside the seed loop shifts the RNG stream".
#### Next steps
1. Items 21, 22, 23, 25 CLOSED; PR #9 (item 21) and PR #10 (items 22, 23, 25) open, bodies current. Do NOT merge.
2. Backlog: item 24 (pC1d <-> aIPg persistence; the persistence is a RULE, only the 3.2x loop gain is the
   connectome's) or a fresh neuroscientist round. Start a new day branch from main for new items.
3. Still pending the user's decision since 2026-12-14: items 8, 15, 16.

### Backlog: items 26-27 from the neuroscientist, 2026-12-25 [18:05] — each piloted before proposal
- **Item 26, a goal she can hold: PFL3 is a real, SYMMETRIC steering command** (Westeinde, Kellogg, Dawson, Lu,
  Hamburg, Midler, Druckmann & Wilson 2024, Nature 626(8000):819, doi:10.1038/s41586-024-07039-2). Feasibility 80.
  v783: PFL3 24 (12 L / 12 R), DNa02 2, EPG 47, Delta7 42, FC2A/B/C 17/28/40, hDeltaA 12, hDeltaI 17, PFNp 244.
  Pilot (seeds 4-11, 1 s): the wiring is exactly crossed — PFL3 L -> DNa02 R +258, PFL3 R -> DNa02 L +238, both
  ipsilateral edges 0. PFL3@left 75 Hz -> DNa02 R 90+/-3, L 0; PFL3@right -> L 102+/-3, R 0. **Symmetry 0.88**,
  against LC10d's 1.7x and LC10a's 3.1x and this project's standing left bias — it would be the FIRST channel here
  that steers both ways evenly. Graded from 20 Hz (contra 49 -> 92 Hz over 20-60 Hz), so TURN_HZ 60 is crossed near
  30 Hz. Specific: DNp01/DNp09/MDN all 0, DNa01 contra 16-21. **And it overrides the existing biases**: fruity 150
  alone gives DNa02 L 40 / R 0, +PFL3@left 75 gives L 0 / R 74; the mote (LC10d@right) R 57 becomes L 73 / R 1.
  Prediction: with the goal heading as a rule (PFL3 side rate = f(bearing error), 20-75 Hz), DNa02 contralateral
  >= 60 Hz with ipsilateral < 5 Hz in 8/8, L/R within 25%, and a 75 Hz goal flips a conflicting smell or mote turn
  in 8/8. Falsifier: either direction below 60 Hz, asymmetry > 25%, or the smell is not flipped in >= 2 of 8.
  **CAVEAT THAT MUST SHIP UP FRONT, measured: the goal/heading input is a RULE.** EPG at 150 Hz leaves PFL3 at
  0-2 Hz (EPG->PFL3 only +671 against Delta7's -1833, and Delta7 fires 37 Hz); silencing Delta7 wakes PFL3 to
  L 14 / R 16 — awake but bilaterally EQUAL; EPG wedge subsets chosen by synapse bias give PFL3 <= 2 Hz either way.
  Only hDeltaA/hDeltaI/PFNp wake PFL3 (49/53, 35/41, 39/45 Hz), all symmetric, and their DNa02 is the old
  L 30-36 / R 0-1. So the connectome gives the crossed OUTPUT, not the goal that sets it.
- **Item 27, PFL2: facing away from the goal she turns harder and backs up** (same paper). Feasibility 70, needs 26
  first. PFL2 12 (6/6); PFL2 -> DNa02 +8 direct, PFL2 -> MDN +153. Pilot (8 seeds): PFL2 75/100/150 Hz -> DNa02
  L 45/55/70 and R 57/67/92 — BOTH sides, no direction — and MDN 8/14/29 Hz, with DNp01 and DNp09 at 0 throughout.
  Prediction: PFL2 150 Hz raises both DNa02 above TURN_HZ in 8/8 with |L-R|/max < 0.35 and leaves PFL3's direction
  intact when both run. Falsifier: PFL2 lateralises DNa02 (|L-R|/max > 0.5), i.e. it is a second direction signal
  rather than a gain. Honest extra: MDN's 29 Hz sits just UNDER the game's CMD_HZ 30, so "backs up" is marginal and
  must be reported that way, never tuned.
- Piloted and REJECTED this round, one line each: **freezing via DNp09** (Zacarias et al. 2018, Nat Commun 9:3697)
  — DNp09 is reachable (LC9 at 40/75/150 -> 12/30/65 Hz, LC31a 150 -> 123) but by nothing this model carries:
  LPLC2, LC4 and LC6 at 150 Hz each leave it at 0 while DNp01 reaches 112-169, and a real flyvis loom leaves LC9,
  LC31a and DNp09 all at 0 (DNp01 40-80), so driving LC9 from the shadow would be an invented input; but the
  README's "DNp09 starts forward walking" line should say the paper gives it running AND freezing, speed-dependently.
  **FC2 as the goal** (Mussells Pires, Zhang, Parache, Abbott & Maimon 2024, Nature 626(8000):808) — FC2B at 150 Hz
  leaves PFL3 at 0/0/0 despite +785 synapses, FC2A 1-3 Hz, FC2C 0: the published goal cells cannot set the goal here.
  **Memory sets the goal** — MBON -> FC2B / hDeltaB / PFL3 is nothing >= 20 synapses in v783, so learned valence
  cannot reach the steering stack. **Wind-guided steering** — already closed by experiments/wind_steer.py.
  README nit worth fixing: in the DN sweep, cold (TRN_VP3a/b) at 150 Hz drives DNb05 to 111 Hz, ABOVE heat's 98, so
  the shipped "heat/humidity" row is a three-way confound, not two.

## Run 2026-12-25 17:33 (session 8aa56e, continued past 17:30 at the user's request) — item 24 + PR #8 conflict
### PR #8 (auto/2026-12-16) was conflicting with main; resolved and pushed [17:56]
main had moved 128 commits ahead (the user MERGED PR #10, so items 21-25 are on main now). Merge commit 43cd7db
on auto/2026-12-16, four conflicts: AUTO_JOURNAL.md (main's copy is a strict superset, checked line by line ->
take main's); server.py (both sides widened the bad-command guard -> keep main's BAD_COMMAND tuple with this
branch's wider ArithmeticError, both comments merged); sim.py explain() (two different bullets -> keep both);
Readme.md (keep both bullet sets; DROP main's "a flat decay, not the compartment-specific dopaminergic event"
clause, because this branch replaces that flat decay with the dopamine-driven term).
**Then sim.py's self-check failed, exactly as designed**: "explain() quotes figures the game no longer makes".
The RELATIONAL asserts all still passed (MBON14 <= 20% of baseline, MBON11 <= 2 Hz, MBON06 <= 30%, MBON02 within
25%, valence +>= 30); only the quoted player-facing values moved, because this branch's extinction term is active
during the untrained reads. Re-transcribed from the merged run: MBON14 74 -> 4 becomes 69 -> 2, MBON11 28 -> 0
becomes 18 -> 0, MBON06 10 -> 2 becomes 7 -> 0, MBON07 25 -> 26 becomes 31 -> 25 (so "barely moves" is MBON02's
alone now; MBON07 loses a fifth, as mbon_valence.py already said), index -0.01 -> +0.43 unchanged.
Verified on the merged tree: fastbrain.py, mind.py, lab.py, sim.py all exit 0. PR #8 reads MERGEABLE/CLEAN again.
### Item 24: pC1d <-> aIPg1 — measured, round 1 scored code 72 / sim 87, fix round running at handover
Commits: 7956c06 (prediction registered BEFORE measuring, plus FastBrain.cut_edge with a self-check), e2756f3
(the measurement), 20ac019 (write-up), 1e30653 (untracked a stray scratch file).
**(a) PASS**: pC1d 45.0/55.5/55.5 Hz whole -> 11.0/13.5/13.5 with ONLY the aIPg1->pC1d edge cut (-76%, 3/3), and
silencing aIPg1 outright gives the same within 0.5 Hz, so the loss is that projection and not the cell. aIPg1
38.3/46.7/45.7 -> 17.7/19.3/19.6. **(b) FAIL**: DNa11 12.5/12.0/13.5 whole but 1.5/1.5/2.5 cut, not the
registered 0-1 — aIPg1->DNa11 is 0 synapses, so DNa11 hangs off pC1d (+215), which still fires on its own bias.
A 5-8x fall, not an off switch. **(c) FAIL, underpowered as written**: the aIPg2 control moves pC1d +16/-2/-18%
while the whole-loop condition itself spreads 23% across seeds, so the registered 10% threshold is below the
simulation's own noise. **(d) PASS, the pre-registered negative — and it nearly didn't.** At 0.94xV_TH the state
stayed up after the drive AND died with the edge cut, i.e. BOTH registered halves: the registered falsifier FIRED.
What kills it is an UNREGISTERED quiet control — with no provocation ever, the same bias climbs to 44/49/34 Hz
within a second. One noisy fixed point that noise finds and noise leaves, not a memory of a provocation.
**Deviation, disclosed**: the bias had to go on BOTH loop cells. pC1d at 12 Hz leaves aIPg1 at 0.0 Hz in 3/3
(independently confirmed by the simulator, as is the reverse), so there was no loop to cut otherwise — the loop
has gain only at a hand-chosen operating point.
Background check: with it off, 56.5 -> 14.0 Hz bit-identical across seeds; at 10x IDLE_HZ the gap survives on 2 of
3 seeds. Game side: nothing new for the player, the anger decay rule stays as it is, no Godot code touched.
**Simulator reproduced all ~40 published figures byte-for-byte and sim.py passes.** Open must-fixes at handover,
all dispatched to the developer: cut_edge's restore path silently no-ops on an unknown key; "IDLE_HZ on every
central cell" is false twice (setdiff1d excludes the measured cells themselves, and Mind.trials uses self.central);
the README never calls (b) a failure; "8x" is 5-8x; the summary prints "no falsifier fired" when the REGISTERED
one did; the README omits the operating-point caveat; "the specificity holds" overclaims a 3-seed mean.
### Item 24 — CLOSED, code 87 / sim 93 (round 1 was 72/87) [19:34]
Fix-round commits: 76b6334 (cut_edge restore raises KeyError), b94fab0 (the background now reaches the measured
cells), 1fbe6cc (write-up), cef59ed (the last two must-fixes, by the orchestrator).
**The fix that moved everything: the Poisson background never reached pC1d or aIPg1.** `setdiff1d(..., b.targets)`
excludes every live target, so the two cells the item measures were the quietest things in the brain while the
text claimed the opposite, twice. With them in the background every figure moved and **(d) now passes AS
REGISTERED as well**: no up-state survives below 1.00 x V_TH in 3/3, so the registered falsifier no longer fires
and the unregistered quiet control went from rescuing the clause to merely corroborating it.
Final numbers (simulator reproduced all of them digit-for-digit, and sim.py exits 0): (a) PASS, pC1d
51.0/45.5/46.0 -> 12.5/9.5/13.0 (-75/-79/-72%), silenced 14.0/9.5/13.0, aIPg1 43.4/39.0/39.3 -> 17.9/16.6/20.3;
(b) FAIL, DNa11 12.5/12.5/11.5 -> 2.0/1.0/1.5, a 6-8x fall and not an off switch (aIPg1->DNa11 is 0 synapses);
(c) FAIL/underpowered, -12/+10/+12%, mean +3.4%, against a 12% spread in the whole-loop condition; (d) PASS,
held [1.00-1.10], up [] EMPTY, climb [0.98-1.10], the cut condition itself at 14-33 Hz (peak 36). Operating point
confirmed independently: bias on pC1d alone leaves aIPg1 at 0.0/0.0/0.1 Hz.
Two late must-fixes worth remembering: **a self-check that cannot fail** — `assert (fb.w != fb.w0).sum() == n`
compared the changed count with n from the SAME call, so widening the cut raised both sides together; replaced
with a count of changes OUTSIDE the edge and VERIFIED by breaking cut_edge (it now fails, and passes again once
restored). And a stale range (14-29 Hz) left over from before 1.10 joined `held`.
Game side: nothing changed, the anger decay rule stays. PR #10 body updated with the item and both scores.
#### Next steps
1. Items 21-25 are on MAIN (the user merged PR #10 earlier today). PR #10 now also carries item 24; PR #8
   (auto/2026-12-16) is merged-up-to-date with main and CLEAN. Do NOT merge either: the user approves merges.
2. Backlog, both piloted and ready: **item 26** (PFL3 as a symmetric steering command, feasibility 80 — it would
   be the first channel here that steers both ways evenly, 0.88 symmetry, and it overrides the smell and the mote)
   and **item 27** (PFL2 as a turn-gain/back-up signal, feasibility 70, needs 26 first). Item 26's goal input must
   ship as a RULE: EPG at 150 Hz leaves PFL3 at 0-2 Hz, held shut by Delta7.
3. Smaller, cheap: the README nit that cold (TRN_VP3a/b) drives DNb05 to 111 Hz, ABOVE heat's 98, so the shipped
   "heat/humidity" row is a three-way confound; and the DNp09 line should say the paper gives it running AND
   freezing, speed-dependently.
4. Still pending the user's decision since 2026-12-14: items 8, 15, 16.

### Item 26: a goal she can hold (PFL3 -> DNa02) — BUILT, round 1 code 78 / sim 86, fix round running [20:45]
Commits: dc63253 (two README corrections), 560434c (prediction registered, no brain touched), 9b29307 (the
measurement), c7059ad (the game wiring), 6c29af4 (the README bullet). All pushed. PR #11 is the item-24 write-up;
item 26 needs its own body update or a new PR once it closes.
**All four clauses PASS, 8 seeds** (simulator reproduced every figure and sim.py exits 0): (a) contra DNa02
92/101/92/81/90/81 Hz at -135/-90/-45/+45/+90/+135 degrees, worst seed 74, **ipsilateral 0.0 Hz in 48/48**;
DNp01/DNp09/MDN 0, DNa01 17-22. (b) **symmetry 12/11/12% — the first even-handed steering channel in this
project** (against LC10d's 1.7x and LC10a's 3.1x on the same readout). (c) the goal OVERRIDES the senses: fruity
150 Hz +52.2 -> -70.5 (8/8), mote at 75 Hz -57.6 -> +71.5 (8/8), game-dose fruity +28.4 -> -81.5 (8/8) — **but the
mote at the game's own dose is NOT flipped (+127.2 -> +74.8, 0/8)**, stated plainly in README, lab.py and
explain(). (d) the pre-registered NEGATIVE holds: EPG at 150 Hz leaves PFL3 at 1.9 Hz and carries no heading,
Delta7 silenced wakes it to 28/34, hDeltaA/hDeltaI/PFNp wake it symmetrically, FC2B 0.4 Hz despite +785 synapses,
and the largest |DNa02 L-R| from any upstream cell is 44 Hz against TURN_HZ 60. So the bearing-error -> PFL3 map
is a RULE, and the caveat leads the README bullet.
Game: `{"cmd": "goal", "bearing": deg}` -> World.goal_hz -> lab.goal_sides -> PFL3 -> DNa02, the mote's own path,
two chart rows, an explain() paragraph, a self_check block, NO Godot code (main.gd renders command rows already).
**The two checkers' verdict on the disclosed side effect (driving PFL3 zeroes 24 cells' refractory period, which
moved an unrelated MBON read): the handling is RIGHT but the explanation was WRONG.** PFL3 joins live_start
unconditionally at Sim init, so it is the same brain with and without a goal — approved. But the simulator showed
that substituting ANY never-driven type (FC2C) shifts the MBON figures just as much, so it is the live_start
target array, not "24 more cells in a recurrent brain".
Open must-fixes dispatched to the developer: clause (d) is measured with Delta7/EPG/hDelta/PFNp/FC2 all in
live_start, i.e. refractory-free and firing harder than in any brain a player runs — **a pre-registered negative
measured in a setup biased toward the negative**, to be re-run with only GOAL_TYPE + SENSOR_TYPES live; the
cold-vs-heat README figures cite no script and nothing in the repo prints them; "this loop CLOSES, her turn
shrinks the bearing error" is claimed and never measured (both checkers, independently); GOAL_DEAD sits exactly
on a knife edge at 22.5/112.5 degrees; and explain() hangs "MBON07 loses about a third" on one seed.
### Item 26 — CLOSED, code 88 / sim 93 (round 1 was 78/86) [21:52]
Fix-round commits: 1f56df1 (humidity.py prints the cold panel the README quoted from nowhere), 4936e2b (GOAL_DEAD
<=, World.goal_err), d12504f (clause (d) re-run honestly), 21ce10c (the loop measured closing, MBON attribution),
0aa071d (re-transcription), f436ce2 (the last two must-fixes, by the orchestrator). PR #11 now covers items 24+26.
**The headline fix, and the lesson of the day: a pre-registered NEGATIVE was being measured in a setup that
favoured it.** goal_steer.py's first run held Delta7, EPG, hDelta*, PFNp and FC2* in live_start, which ZEROES
their refractory period, so the very cells clause (d) says cannot steer were firing harder than in any brain a
player runs. Re-run with each condition driving one type on top of the game's own live set: **the negative
SURVIVED and got slightly stronger** (largest upstream |DNa02 L-R| 44 -> 41 Hz on the mean). Then the simulator
pointed out the remaining gap — the claim was measured at the script's operating point while the document itself
says the game runs hotter — so the worst condition is now also run on a deliberately HOT live set that bounds the
game's: **44.0 Hz mean, 49 Hz worst seed, against TURN_HZ 60**. That became the panel's maximum, so 41/48 was
re-transcribed to 44/49 and the README states the margin is 10 Hz and not a comfortable one.
Clauses as finally scored: (a) PASS (contra DNa02 92/101/92/81/90/81 Hz, worst seed 74, **ipsilateral 0.0 Hz in
48/48**); (b) PASS (12/11/12% — the first even-handed steering channel here); (c) PASS with the game-dose mote
NOT flipped (0/8), stated plainly; (d) the negative holds.
**The loop closes, and it is MEASURED now**: heading free, position pinned, goal 100 deg off her 8-way grid ->
error 100 -> 55 -> 10 deg in 6 steps (300 ms), then inside 10 deg for all 18 steps after. The reviewer caught that
the first version of that check only inspected the BACK HALF of the hold window while printing "the 18 after" —
the steps right after closing, where hunting across the dead-zone edge would show, were covered by nothing.
**A self-check that hid a FAIL behind exit 0**, found while re-running: experiments/humidity.py printed FAIL for
item 9's registered DNp44 prediction (a documented negative from 2026-12-14) and exited 0, so a real regression
would have looked identical. The known negative is now named in EXPECTED_FAIL and labelled; every other check
asserts. Worth sweeping the other experiments for the same pattern.
Also closed this round: the two README corrections (cold 109.1 +-3.8 > heat 99.1 +-4.7 > moist 91.0 > dry 18.1,
VP3a alone 105.4 so not a cell-count artefact — the "heat/humidity" chart row is a THREE-WAY confound; and DNp09
does running AND freezing, speed-dependently), and the MBON drift re-attributed to the live_start target array
(any never-driven type shifts it the same, so it is not "24 more cells in a recurrent brain").
#### Next steps
1. PR #11 carries items 24 and 26 with both scores each; PR #8 is merged-up-to-date and CLEAN. Do NOT merge.
2. Backlog: **item 27** (PFL2 as a turn-gain/back-up signal, feasibility 70) is now unblocked — item 26 shipped the
   goal path it needs. Its honest wrinkle is already known: MDN tops out at 29 Hz, just UNDER the game's CMD_HZ 30.
3. Carry forward: sweep the other experiments/*.py for the humidity.py pattern (a printed FAIL with exit 0), and
   remember that live_start's target array is load-bearing — adding ANY type reorders the Poisson draws and moves
   unrelated figures, and zeroing a type's refractory period can bias a negative toward passing.
4. Still pending the user's decision since 2026-12-14: items 8, 15, 16.

### Item 27: PFL2 as a turning gain — BUILT, round 1 code 62 / sim 62, fix round running [22:55]
Commits: 2572e86 (prediction registered, nothing driven), a4b63cf (measurement), c745482 (game wiring), 9cffab7
(write-up). The EXPERIMENT side is strong and honestly registered; **the shipped GAME-side claims are not
supported**, which is why both scores are 62.
Measured, 8 seeds, and the simulator reproduced every figure: (a) PASS, PFL2 at 150 Hz -> DNa02 68.2+/-4.3 and
91.5+/-4.9, both over TURN_HZ 60 in 8/8 (45/57 at 75, 54/66 at 100). (b) PASS, 20/17/25% apart on the mean, worst
seed 33%, against a registered 35% and a 50% falsifier — a gain, not a second direction. (c) PASS on what it
tested, FAIL as written: the contralateral side wins 8/8 and rises at all six errors (92->133, 101->126, 92->100,
81->88, 90->116, 81->125), but the clause also asked the IPSILATERAL side to rise and it is already 0.0 Hz at four
of six — a registration miss, disclosed. (d) she does NOT back up: MDN 25.4 cold / 27.7 hot against CMD_HZ 30.
(e) an unregistered POSITIVE: the facing-exactly-away degeneracy item 26 left open goes +55.1 Hz / 0-of-8 seeds to
+78.0 / 8-of-8.
**What both checkers caught, independently, and it is the lesson of the item: the PFL2-silenced control was
CONFOUNDED.** sim.py measured the OFF arm after `scene roam` had rebuilt World.items — wiping the fruity patch the
ON arm had, worth about +26 Hz of leftward DNa02 by itself — without re-seeding and ~24-40 steps later. The
confound is about 3x the +8 Hz effect it claimed. Measured properly (fresh Sim, both arms adjacent, two orders x
seeds 1/3/7) **PFL2-silenced reads +60 to +68 Hz, at or over TURN_HZ in 7 of 8 runs: she already turns without
PFL2**, and the "+8 Hz" ranges +18 to +56 with order and seed. The shipped sentence is false and is being retracted.
Also open and dispatched: (d)'s PASS rests on a post-hoc operating point (registered at 150 Hz, evaluated on the
hot set where 32.4 > 30 is a FAIL); the README's "3.5 Hz in the game" margin is really 28.0-31.0, i.e. it CROSSES
CMD_HZ on at least one seed; (e)'s stated mechanism is wrong for its headline case (at 180 deg the ipsilateral
DNa02 goes 0.0 -> 25.9, so it is a threshold nonlinearity, not rectification, and the simulator judges the whole
rescue to be THIS MODEL'S FLOOR — real DNa02 has a spontaneous rate — with no rescue at all in a fresh game where
the baseline already clears TURN_HZ); sim.py:824 still quotes the PRE-PFL2 MBON figures to the player; the MBON06
relational threshold was LOOSENED 70% -> 65% and now sits 6% from failing, fitted to this build; commit a4b63cf
re-added the DNp09 scratch dump that 1e30653 had untracked; and several item-26 figures are stale again.
Carry-forward finding (checked this run): the "prints FAIL, exits 0" pattern is NOT widespread — the house style
is a graded PASS/FAIL/FALSIFIED verdict on a registered clause, where a FAIL is a recorded outcome. humidity.py
was the one real case, because its summary line claimed an overall FAIL while exiting 0.
### Item 27 — CLOSED, code 91 / sim 80 (rounds: 62/62, then 74/80, then 91) [00:50, 2026-12-26]
Fix-round commits: b20c850 (DNp09 untracked + gitignored), 47a5375 (THE PAIRED CONTROL, and the retraction),
09a67be, defbf4c (write-ups), 3d96048 + 0ec1718 + a6d8f82 (the last must-fixes and nits, by the orchestrator).
PR #11 now carries items 24, 26 and 27 and is retitled.
**The item's real result is a RETRACTION, and the process is what produced it.** The paired control:
**+64 Hz of turn with PFL2 SILENCED (+60 to +68), at or over TURN_HZ in 8 of 8, against +104 released (+86 to
+122).** PFL2 raises a turn she already makes by about 60% — a gain on her turning, exactly what the paper says
it is — and it is NOT what carries her over the threshold. The old sentence is retracted in the README, lab.py and
the player-facing explain(), and the retraction is ASSERTED so it cannot come back.
Clauses: (a) PASS (68.2/91.5 Hz, both over TURN_HZ 8/8); (b) PASS (25% apart at the registered 150 Hz, worst seed
33%, falsifier 50%); (c) PASS on what it tested, FAIL as written (the ipsilateral side cannot rise — it is already
0.0 at four of six errors); (d) HELD marginally, MDN 27.4 Hz in a fresh game (26.5-30.5, OVER CMD_HZ on one seed
in eight) and 32.4 at the operating point it was REGISTERED at, so it fails there and both verdicts print.
(e), unregistered POSITIVE: PFL2 carries item 26's facing-exactly-away degeneracy past TURN_HZ in the EXPERIMENT
(+55.1 Hz, 0/8 -> +78.0 Hz, 8/8) — but it is THIS MODEL'S FLOOR, not the fly's wiring (it needs an ipsilateral
DNa02 pinned at 0.0, true in 48/48 here; a real DNa02 has a spontaneous rate), and it does not transfer.
**Four process lessons, each paid for in this item.**
1. A CONTROL IS NOT A CONTROL UNLESS BOTH ARMS SIT IN THE SAME WORLD. The first one compared PFL2-on mid-self-check
   with a fruity patch in the air against PFL2-off ~30 steps later after `scene roam` had wiped it, different RNG —
   a confound about 3x the effect. Both checkers found it independently, and the simulator re-measured it.
2. A MECHANISM CAN BE WRONG TWICE. First rectification (right for +/-45 and +/-90, wrong at 180, where the quiet
   side leaves zero too and the firing side simply gains more). Then the reason it fails to transfer, stated
   BACKWARDS: not that the game raises the floor (silence PFL2 there and the quiet side reads 0.0 too) but that the
   driving side is already past the threshold. The replacement claim is now asserted, not just written down.
3. DON'T LOOSEN A RELATIONAL THRESHOLD TO KEEP A SELF-CHECK GREEN. MBON06's guard was moved 70% -> 65% and ended up
   6% from failing, fitted to one build. Replaced with a scale-free form: MBON06's own ratio against MBON02's, the
   row the teaching rule never touches.
4. A SLACK ASSERT IS HOW A STALE FIGURE SURVIVES. The retraction's assert accepted 4 of 8 seeds while every
   published figure said 8 of 8, and a stale "7 of 8" lived through a whole re-transcription in lab.py because of
   it. Pin what you publish.
#### Next steps
1. PR #11 carries items 24 (87/93), 26 (88/93) and 27 (91/80), each with its scores and self-check results; PR #8
   is merged-up-to-date with main and CLEAN. Do NOT merge either: the user approves merges.
2. The backlog is EMPTY. Next run should start with a neuroscientist round (the last one gave items 26-27, both now
   closed, plus four useful rejections).
3. Open, cheap, and already measured: (e)'s +/-135 rises (+44/+53%) are left unattributed between the two
   mechanisms; sim.py's loop-closing step count (5) is pinned only by a wide 3-8 band, and it has already moved
   twice when blocks were inserted above it.
4. Still pending the user's decision since 2026-12-14: items 8, 15, 16.

### Backlog: items 28-30 from the neuroscientist, 2026-12-26 [10:50] — each piloted before proposal
All pilots: `FastBrain(fix_smell=True, wiring='il3LN6')`, the game's brain, seeds 1-3 as Poisson replicates (three
noise replicates of ONE brain, as in item 23), 1 s per condition from rest.
- **Item 28, fear unplugs her mouth — and the game's "Fear beats food" line can never fire.** Feasibility 85.
  Gibson, Gonzalez, Fernandez, Ramasamy, Tabachnik, Du, Felsen, Maire, Perona & Anderson 2015, Curr Biol 25:1401,
  doi:10.1016/j.cub.2015.03.058 (a repeated overhead shadow disperses feeding flies and they are slow to return).
  v783: LPLC2 210 (108 L / 102 R) -> DNp01 +1080. MN9 2; its biggest excitatory input is CB0553 (2, +900) against
  CB0465 -851, CB0862 -810, DNge051 -587, DNg108 -114. LPLC2 -> CB0553 is 0 and LPLC2 -> DNg108 is 0, so the veto
  is NOT a direct line. CB0565 (2) -> CB0553 -251.
  Pilot. Dose ladder, sugar LB3c 150 Hz, MN9 per seed: no loom 72/73/78 -> LPLC2 40 Hz 64/66/67 -> 60 Hz 46/42/47
  -> 100 Hz 17/6/12 -> 150 Hz 0/0/0, with DNp01 0 -> 101-109 -> 118-126 -> 146-150 -> 165-175. Monotone and graded.
  Specificity (same meal + 150 Hz of something else): touch 55/59/61 (-20%), CO2 65/71/70, musty 69/78/72, fruity
  68/75/72, bitter 0/0/0 — not "any loud input". Mechanism by MEASURED drive: sugar alone CB0553 69.0 Hz, DNge059
  85.0, CB0824 28.7, CB0565 0.0, MN9 74.3; sugar+loom CB0565 69.3, DNge059 0, CB0824 0, CB0553 0.0, MN9 0.0. The
  loom's direct inhibition onto MN9 is tiny (DNg108 -114 at 38.7 Hz) — the collapse is upstream. No persistence:
  500 ms loom+sugar then sugar alone, MN9 is 0 for exactly one 50 ms chunk after and back to 60-120 Hz by chunk 11
  (3/3), so Gibson's decaying state is NOT in this wiring. **The ordering problem, and it breaks a shipped claim:**
  with the game's own ramp (lab.py:346, level (n+1)/8 x 150 Hz) on a fly already eating, DNp01's 100 ms mean crosses
  ESCAPE_HZ 60 at chunk 1 in 3/3 while MN9 first falls below FEED_HZ 20 at chunk 5/7/6 — she jumps 200-300 ms
  BEFORE the meal stops, and jump() clears w.shadow, so lab.py:1254's "Fear beats food: the threat shuts down the
  urge to eat" can essentially never be displayed.
  Prediction: LB3c 150 + LPLC2 150 gives MN9 0 Hz in 3/3 and CB0553 0 Hz in 3/3, LPLC2 40 leaves MN9 >= 55 Hz, and
  silencing CB0565 alone restores MN9 to >= 30 Hz under sugar+loom 150. Falsifier: MN9 > 10 Hz at LPLC2 150 in any
  seed, or CB0565 silencing leaves MN9 below 10 Hz (the mechanism claim would be wrong).
  CAVEAT THAT MUST SHIP: the shadow is a LABELLED RULE (lab.py LPLC2 = STIM_HZ x level); only what follows LPLC2 is
  wiring. The veto needs >= 60 Hz on LPLC2, far above what the real eye model delivers (a flyvis loom's busiest
  100 ms is ~40 Hz on DNp01, journal 2026-12-14) — **with real eyes there is no feeding veto**. Any persistence
  would be a second rule: the wiring recovers in one 50 ms chunk.
  Build: experiments/threat_meal.py (~90 lines), one CHART_ONLY COMMANDS row ('go_cell', 'CB0553'), fix or delete
  the unreachable lab.py:1254 scene line, one README bullet. 2 runs.
- **Item 29, an innate smell line the mushroom body cannot touch (DNp32).** Feasibility 80.
  Dolan, Frechter, Bates, Dan, Huoviala, Roberts, Schlegel, Dhawan, Tabano, Dionne, Christoforou, Close, Sutcliffe,
  Giuliani, Li, Costa, Ihrke, Meissner, Bock, Aso, Rubin, Costa & Jefferis 2019, eLife 8:e43079,
  doi:10.7554/eLife.43079 (the LH as the innate-valence arm; ~30% of LH projections converge with MB outputs).
  v783: musty ORNs 209 (DL5 42 / DC1 39 / VM7d 33 / VM7v 26 / DL1 69), ORN_V (CO2) 67 (34 L / 33 R). DNp32 2 cells,
  6,602 excitatory / -3,064 inhibitory syn-equiv in. LH* -> DNp32 +499 over 212 edges (LHAV2p1 +419 of it);
  KC* -> DNp32 +3 over 3 edges; MBON* -> DNp32 +6 over 13 — the whole MB is 0.1% of its input. Convergence overall:
  LH* (1,227) reaches 90 DNs at >= 20 syn, MBON* (96) reaches 39, 8 DN cells shared (DNb05, DNg104, DNp42, DNp62,
  DNp71) = 9%, well under Dolan's 30% neuropil-level figure.
  Pilot, DNp32 L/R as the mean of 3 seeds. Tuning at 150 Hz: musty L74/R35, CO2 L40/R10, vinegar L14/R0, fruity
  L3/R3, cVA 0/0, geosmin 0/0; at 90 Hz musty L61/R30, CO2 L32/R5, fruity 0/0. **Not the mushroom body**: all 5,177
  KCs silenced -> L74/R35 (change 0); all 96 MBONs silenced -> L74/R35 (change 0). Partly the LH, and only on one
  side: all 1,227 LH cells silenced -> L65/R2, so the right cell loses 94% and the left 12% (measured drive under
  musty 150: LHAV2p1 +15,407, M_adPNm3 +9,514, VM7d_adPN +5,243, ORN_VM7d +4,123, against lLN2F_b -4,199; by family
  LH +17,016 / MB -3 / other +17,766). Learning moves her memory and not this line: 20 x 50 ms musty 150 with
  punish=1.0, read live through run(), musty's odor_value 0.00 -> -0.89 while DNp32 goes 72/74/75 -> 71/71/76 Hz.
  CO2's split: at 150 Hz it lights 153 of 1,227 LH cells (LHPD5c1 171 Hz, LHPV6k2 141) and 17 of 5,177 KCs, against
  fruity@90's 139 LH / 249 KC — an odour she literally cannot form a memory about.
  Prediction: musty 150 gives DNp32 >= 60 Hz on the left in 3/3 and fruity 150 leaves it <= 10 Hz in 3/3; silencing
  all KCs and all MBONs changes it by < 3 Hz in 3/3; 20 punish pairings leave DNp32 within +-5 Hz while musty's
  odor_value falls below -0.5. Falsifier: fruity above 20 Hz, or the KC/MBON lesion moving it more than 5 Hz.
  CAVEAT THAT MUST SHIP: **what DNp32 does to the body is unknown** — no synonym in v783 and the VNC is not in this
  dataset, so the readout is "an innate odour line", NEVER "avoidance". The receptor rates are a LABELLED RULE.
  DNp32 carries no direction: musty on the left antenna gives L54/R29, on the right L62/R26 — the same left bias
  either way. "LH-driven" holds for the right cell only; silencing all LH cells removes LH inhibition too, so the
  -12% on the left is a net figure.
- **Item 30, overshadowing: with two smells in the air she only learns the louder one.** Feasibility 85.
  Lin, Bygrave, de Calignon, Lee & Miesenbock 2014, Nat Neurosci 17:559, doi:10.1038/nn.3660 (KC->APL->KC feedback
  enforces sparseness; breaking it costs discrimination). Overshadowing itself is NOT established in adult
  Drosophila — the one larval mixture study points the other way — so this is a MODEL PREDICTION, not a replication.
  v783: APL 2 (1 L / 1 R), KC -> APL +116,878, APL -> KC -98,654 over 5,194 edges, KC 5,177. Fruity ORNs 290
  (DM1 68 / DM2 54 / DM3 61 / VA2 67 / DM4 40), musty 209, ALPN 685.
  Pilot (a KC counts as on if it fires in >= 2 of 3 seeds; reads go through run(), which cannot teach). Masking
  ladder, musty KCs surviving a fruity background: musty 30 alone 23 KCs -> +fruity 90: 1 of 23 (4%) -> +fruity 150:
  1 (4%); musty 90 alone 109 -> +fruity 90: 55 (50%) -> +fruity 150: 34 (31%); musty 150 + fruity 90: 103 of 156
  (66%). Graded, and it runs on the RATIO. **It is APL**: with both APL cells silenced, musty 30 + fruity 90 keeps
  22 of 34 (65%) instead of 4%, musty 90 + fruity 90 keeps 292 of 294 (99%) instead of 50% (mixture KCs blow out to
  1,086 and 1,611 — APL off is also item 21's sparseness loss). **It blocks learning** (rate 0.15, 20 x 50 ms,
  punish=1.0, odor_values() per seed): musty 90 trained alone -0.87/-0.86/-0.88, in a fruity 90 background musty
  -0.39/-0.39/-0.39 while fruity takes -0.69/-0.68/-0.67; musty 30 alone -0.13/-0.14/-0.09, in the background
  -0.01/-0.01/-0.01 (93% of the little it could learn, gone) while fruity gets -0.82/-0.84/-0.84. Upstream the
  mixture barely compresses: the ALPN population sum reaches 90-96% of the sum of the parts (fruity+musty 5,766 vs
  6,382) and LH 76% — Olsen et al. 2010's divisive normalization is NOT in this model, the winner is picked at the
  KC layer.
  Prediction: training musty 30 with punish=1.0 in a fruity 90 background leaves |musty odor_value| <= 0.05 in 3/3
  while fruity reaches <= -0.6 in 3/3; musty 30 alone gives |musty| >= 0.08 in 3/3; with both APL cells silenced
  musty in the mixture recovers to at least half its trained-alone value in 2/3. Falsifier: musty in the mixture
  learns within 25% of musty alone, or APL silencing does not recover it.
  CAVEAT THAT MUST SHIP: odor_values() scores each odour against a FIXED KC set measured once by probe() at 80 Hz,
  so "musty learned -0.01" means "the KCs that define musty were not depressed" — the claim, but not a behavioural
  preference, and it must not be charted as one. Overshadowing is a PREDICTION of this model.
- Piloted this round and REJECTED, one line each with the number that killed it. **Habituation of escape to a
  repeated loom** — 8 shadows (200 ms on / 600 ms off), DNp01's peak 100 ms is flat at every dose (LPLC2 150 Hz:
  180 177 177 183 180 180 167 177; 15 Hz: 73 77 73 67 83 63 77 77), 8/8 jumps throughout; fatigue_mv 0.3-1.0 lowers
  the gain uniformly but never accumulates (tau 200 ms decays inside the 600 ms gap), so only a 1-2 s constant could
  do it and that is a pure parameter rule. **Colour / UV vision** — R7 (1,336) at 150 Hz lights 1,372 cells and
  **0 central, 0 DNs**; R8 (1,314) reaches 5 central; even R1-6 (7,932) at 150 Hz lights 11,086 and 0 central.
  Photoreceptor drive never leaves the optic lobe in this model. **Geosmin as an innate alarm** — ORN_DA2 at 150 Hz:
  87 cells fire brain-wide, 13 LH, 0 KC, no DN above 5 Hz. **CO2 as a feeding deterrent** — sugar 150 gives MN9
  72/73/78, adding ORN_V 150 gives 65/81/65 (nothing), against bitter's 0/0/0. **CO2 as a directional alarm** —
  ORN_V@left 150 drives DNp32 L45 / DNb05 L49, ORN_V@right 150 drives DNp32 R3 / DNb05 L6 R14: the right V
  glomerulus is effectively dead in v783. **"Fear narrows her world"** — fruity 90 alone 249 KCs / 139 LH / MBON14
  62.3 Hz, fruity 90 + loom 150: 250 KCs / 136 LH / MBON14 61.7 Hz; the loom's suppression is specific to the
  feeding premotor chain and it ADDS activity everywhere else (1,595 -> 2,405 cells firing). **Interoception via the
  peptide cells** — IPC (18) makes 25 syn-equiv of output, all onto itself; Hugin-RG (4) and DH44 (6) make none, so
  they are readable inputs only. **Divisive normalization in the antennal lobe** — binary mixtures reach 90-96% of
  the sum of the parts at the ALPN population; too weak to be a feature on its own.

## Run 2026-12-26 10:16 (session 84acea) — branch auto/2026-12-26 (from origin/main, worktree
## C:\Users\Niloy\flybrain-auto\wt-2026-12-26), PR https://github.com/NiloyBhattacharjee/flysim/pull/12
Local main was 128 behind origin/main (the user merged PR #10), so the day's branch comes off origin/main. The big
data files are HARDLINKED into the worktree (`cmd //c mklink /H data\con783.npz ...`) instead of copied — 121 MB a
day was waste; they are read-only caches regenerated from the parquet.
Backlog was empty, so the run opened with a neuroscientist round: items 28-30 above, each piloted, plus eight
piloted rejections (habituation, colour/UV, geosmin, CO2 x2, fear-narrows-her-world, interoception, AL divisive
normalization).
### Item 28: a shadow over the food — CLOSED, code 86 / sim 84 (round 1 was 42 / 52) [13:10]
Commits: de2f861 (prediction registered, nothing driven), ddcf7c3 (first measurement), 8c65256 (game side),
679c55d (README); fix round 6e7b255 (the re-measurement), fedc70a (lab.threat_line + explain() pinned), a739828
(probes moved to the end of self_check), 160774a (README re-transcribed), 6c3461e, 2967fef; ee90150 (the last
must-fixes, by the orchestrator). All pushed.
**Clauses as finally scored**: (a) PASS — pilot meal 150, LPLC2 0/40/60/100/150 -> MN9 72-78 / 64-67 / 42-47 /
6-17 / 0; the GAME's meal is 106 Hz (hunger 0.7), where the ramp's rungs give 59-62 / 49-54 / 27-41 / 5-14 / 0-2
and the mouth crosses FEED_HZ at 48 Hz of LPLC2, not the 85 of the pilot's meal. (b) FAIL as registered (CB0565
silenced gives back 51%, MN9 48/37/28 against the registered >= 30) but the MECHANISM is better than the clause:
**silencing CB0553 with no loom anywhere gives MN9 3/4/2, 96% of the loom's whole effect** — the loom UNPLUGS MN9
rather than inhibiting it; CB0565's larger target is DNge059 (-320 syn, drive -21,749), not CB0553 (-251,
-17,037). (c) FALSIFIED once the doses are matched (touch at 409 Hz gives 17-20; musty at 150 is already matched,
209 vs 210 cells, and gives 69-78 against the loom's 0 — the mechanism is loom-specific, the readout is not).
(d) PASS, back above FEED_HZ in 1 chunk: Gibson's decaying state is not in this wiring. (e) FALSIFIED as
registered (the falsifier counted ties and the game's meal ties on one seed); on a matched 100 ms window DNp01 is
first 12/12 at both meals. (f)+(g) added, labelled NOT REGISTERED.
**The headline, and it is the honest one: with her real eyes there is no feeding veto from anything the game
draws.** vision.Eyes at the game's gains lights at most 34 of 210 LPLC2 cells, never gets CB0565 off 0, and leaves
MN9 below FEED_HZ in 1 of 78 chunks — the floor's own 1 of 78. The rule lights 112-147 at its lowest rung and
209-210 at its top. Only a full-field max-contrast strobe (never rendered) reaches 124 cells and 20 of 78.
**The game: the "Fear beats food" line is DELETED, and the first reason given for it was wrong.** Round 1 claimed
"0 of 56 chunks"; both checkers independently showed that run had NO VALID TRIALS (`keep_scaring` set before the
loop while next_scare was 0, and walking off, so sugar was under her in 0 of 56). Re-measured from the shipped
scene: it fires in 8 of 65 showings, and one *Scare it once* on a SATED fly fires it 3/3. What condemns it is the
paired counterfactual: all 8 at <= 18.8 Hz of LPLC2 (two with NO drive at all), 3 of 8 equally quiet with the
shadow removed, and MN9 reads 0 in 7.2% of chunks anyway — **it fired on Poisson zeros, not on a veto**.
**Five process lessons, each paid for in this item.**
1. AN EMPTY DENOMINATOR LOOKS EXACTLY LIKE A STRONG RESULT. "0 of 56" was the most quotable number in the item and
   it meant the precondition was never satisfied. Before publishing a count, print the count of OPPORTUNITIES.
2. A UNITS BUG IN PLAYER-FACING TEXT SURVIVES EVERY GREEN SUITE. threat_line printed hist['shadow'][-1] (measured
   max over 210 cells) against MOUTH_STOPS_HZ (a drive rung) and contradicted itself on screen in 27 of 65
   showings. Halving the threshold from 100 to 50 made it right on one scale and worse on the other.
3. A TEST CAN BLESS AN ERROR. lab.check() asserted the exact words "one spike" in a sentence that could only ever
   print 0 Hz — MN9 is 2 cells over 50 ms, so `eat < FEED_HZ` means `eat == 0` and one spike would read 20.
4. THE SAME RNG TRAP AS ITEM 25, FROM THE OTHER END: two probes INSERTED mid-suite moved a published README figure
   (complexity 0.27 -> 0.24) while every relational assert stayed green. sim.py's own comment warns about it.
5. RANK BY SYNAPSES AND BY DRIVE AND SAY WHICH. "CB0553 is MN9's biggest excitatory input" is false (DNge062
   +1209 > +900); "biggest excitatory DRIVE on a meal" is true, more interesting, and the game's own inspector
   prints the contradiction in the same run.
Open nits, not blocking: `from vision import Eyes` in threat_meal.py is unguarded, so a machine without flyvis
loses the (a)-(e) verdict and all the pins (the repo's own pattern for this is false_escape.py's sys.argv gate);
clause (c)'s one-line verdict says FALSIFIED on a dose the registration did not name (the detail line prints
both); panel (g) applies eye_w but pins eye_gain at 1, the game's maximum; some dead keys left from the rewrite
(`fired` reassigned, 5 orphan `eye[<label>]` keys, unread `run`/`run100`); the exact-equality pins will break on a
numpy/numba bump.

## Run 2026-12-26 15:17 (session da2583) — branch auto/2026-12-26 continued, PR
## https://github.com/NiloyBhattacharjee/flysim/pull/12
Lock was 5 hours stale (10:16, the 10:16 run never deleted it), so this run retook it. The branch already held five
item-30 commits (0990b48..b95161d) that the 10:16 run built and pushed but NEVER had reviewed or judged — the
journal stopped at item 28. This run's whole job was to close item 30 properly.

### Item 30: overshadowing — CLOSED, code 86 / sim 91 (round 1 was 72 / 78)
Fix commits: a15ec91 (the floor + arousal, lab.py/sim.py), d9fb0c5 (the arms the claims needed), ee29828 (README
re-transcribed), b39183f (clause (b)'s raw seeds), 65c6018 (round 2, the four claims the measurements do not
reach). All pushed. PR #12 body now carries items 28 and 30.
**Clauses as finally scored, every figure from one run of experiments/overshadow.py (~3 min, byte-identical
across runs, registration tuple still byte-identical to 0990b48 — verified by the orchestrator, not just claimed):**
(a) PASS — musty 30 + fruity 90, punished: musty -0.01/-0.01/-0.01, fruity -0.82/-0.84/-0.84; keeps 1 of its own
23 Kenyon cells, 2/2/2 of its 81-cell probe set spike against 20/24/18 alone. (b) PASS and it is the whole margin
— musty 30 alone -0.132/-0.135/-0.086 against the registered 0.08, tightest seed clears by 0.006, and the
simulator showed a 0.01% change in the input RATE moves that seed by exactly 0.006. (c) PASS as registered and
THE PASS IS NEARLY EMPTY — APL off gives musty -0.24/-0.24/-0.20 (>= half the APL-on alone in 3/3), but vinegar,
in the air in NO arm, is taught 1.6-1.9x MORE strongly than the "recovered" musty, and the mixture goes 264 ->
1,086 cells: APL is necessary for the masking, and the clause cannot tell recovery from global disinhibition.
(d) PASS — 4% / 50% / 66% at ratio 0.33 / 1.00 / 1.67, and only 65 -> 50 -> 45% over a 5x level change at fixed
ratio.
Matched-dose control (not registered, the pilot never ran it): the same 32,370 cells x Hz delivered as a LOUDER
MUSTY (154.9 Hz) costs musty 30 none of its cells, 23 of 23, against 1 of 23 under fruity — and lights fewer
cells in total (166 vs 264). It is about two smells, not the Kenyon-cell budget.
The measure that actually locates the winner: musty's OWN ALPN channel, 32 of 33 cells still on in the mixture at
89.3% of their alone rate (the registered pilot argued it from a population SUM, which is preserved even if one
channel were crushed and the other boosted).
**The game side is a NEGATIVE and ships as one:** 7 of 8 scenes can never put two smells on her antennae (incl.
'learn', whose piles are 25 cells apart against a reach of 8.4); only 'feast' can — 1,059 of 7,200 chunks, 524
lopsided, 453 with teaching on, and in ALL 453 the quiet smell is 5.8-22.9 Hz, below the floor. The masking branch
fires 0 of 453. To see the prediction a player must hand-place poison 3 cells from sugar ('Drowned out').
**What round 1 (72/78) caught, all four worth remembering:**
1. THE CLAUSE (c) VERDICT PRINTED THE COMPLEMENT OF ITS OWN NUMBER. cost_on was the RETAINED fraction and the
   sentence called it the cost: "costs musty 8% ... and 105% with APL off - no cost at all", self-contradictory
   in one sentence, against a docstring and README that said 92%/nothing.
2. THE PLAYER-FACING BRANCH WAS UNREACHABLE AT EVERY PLACEMENT — item 28's lesson, repeated. 3 cells failed the
   ratio gate (0.377 > 0.35), 4 cells sat below the 20 Hz floor: 0 placements, and the 'overshadow' mission could
   not complete. Fixed by ratio 0.40 + floor 30, where the prediction holds with margin.
3. THE PRINTED Hz WAS NOT THE Hz THE RECEPTORS GOT. senses() scales every rate by arousal; smell_pair did not, so
   the masking branch could fire claiming "it does have Kenyon cells of its own" at a real 7.1 Hz on a sleeping
   fly. Extracted World.arousal() and applied it in both. Exactly item 28's units trap, in a new place.
4. THE FLOOR WAS JUSTIFIED BY A CELL COUNT AND NOT BY A MEMORY. 20 Hz was picked because musty lights 8 cells
   there; measured as a memory it trains to -0.025/-0.023/-0.023, under clause (b)'s own bar in 3/3. The floor
   that shipped (30 Hz) reaches -0.177/-0.181/-0.165 alone, -0.027/-0.024/-0.018 mixed.
Also: a published "499" the code never produced (it printed 497; now 524 after the gate change, and pinned).
**What round 2 (86/91) caught — four claims the measurements do not reach, all fixed in 65c6018:**
- Raising the floor OPENED A BAND THE FILE NEVER MEASURED. The threshold branch fires below 30 Hz and quoted only
  the 10 and 20 Hz rungs; nine placements land in 20-30 Hz, where musty has ~20 cells of its own. It now carries
  both ladders (musty 0/8/17 at 10/20/25, fruity 2/25/59), the 20 Hz trained value, and says outright that
  between 20 and 30 Hz the memory the louder smell would take is NOT measured. lab.check() pins that hedge.
- "A quarter or less either way" is 27.1% on the fruity arm's third seed: now 6-14% musty / 22-27% fruity.
- "THE ONLY PLACEMENT" CAME FROM AN AXIS-ONLY SWEEP, which cannot show uniqueness. The full 288-offset lattice
  gives a RING OF 12 at Euclidean 3.00-3.16 and 31.6-33.9 Hz. "3 cells" is right for a player; "only placement"
  was wrong. (place()/smell_pair() consume no RNG, so inserting the sweep moved nothing — checked, because items
  25 and 28 were both bitten by exactly that.)
- THE CITATION'S CONCLUSION WAS OURS, NOT THE PAPER'S. Chen, Mishra, Glaess & Gerber 2017 (Front. Psychol. 8:1923)
  never says overshadowing and frames its result as elemental vs configural; the anti-overshadowing reading is
  this repo's inference and now says so. Plus a hand-written README "1.6-2.0x" against the program's computed
  1.6-1.9x — the same mechanism that produced the 499.
**One registered pilot figure still does not reproduce, flown as an open negative:** the ALPN population sum is
82% here against the pilot's 90-96%, and leaving WEDPN in moves it at most a point, so that exclusion is not the
explanation. The conclusion was moved onto the per-channel measure instead of being massaged.
Open nits, not blocking: fl_m_hit and v_hit assigned and unused; channel() takes a mask over pn_all (WEDPN
included) and labels the result "ALPN cells"; several new arms are pinned only as bands or not at all
(-0.132/-0.135/-0.086 to 2 dp, the channel fractions, N_V/V_HZ); the vinegar control drives 54 ORNs at 483.3 Hz,
5.4x the model's own source rate, dose-matched but out of regime; with arousal now in smell_pair the masking
branch is unreachable below ~0.854 arousal, so a sleep-deprived fly (the 'deprive' mission pushes pressure to
>= 1.2) cannot complete 'Drowned out' and the mission text does not hint at it; sim.py's note still collapses
three odours to two when a player places a third.

#### Next steps — the next run starts here
1. Backlog: ITEM 29 is the only one left (DNp32, an innate smell line the mushroom body cannot touch — the
   neuroscientist's pilot and prediction are in the 2026-12-26 10:50 backlog block above, fully piloted). Items 28
   and 30 are closed. After 29 the backlog is EMPTY and the next run should open with a neuroscientist round.
2. PR #12 (auto/2026-12-26 -> main) is OPEN with items 28 and 30 written up. The user approves merges; do not
   merge. PR #8 (auto/2026-12-16) and the other auto/* PRs are still open and awaiting the user too.
3. Cheap and already measured, if a run wants a small win: the 20-30 Hz band's trained-alone value (one
   taught(25.0, 0.0) arm closes the hedge item 30 now ships); the 'deprive'-vs-'Drowned out' interaction above
   (a sleep-deprived fly cannot complete the mission and is not told why).
4. Still pending the user's decision since 2026-12-14: items 8, 15, 16.

### Item 29: DNp32, an innate smell line the MB cannot touch — BUILT, round 1 code 74 / sim 88, fix round running
Build commits (all pushed): 5dc1863 (registration ONLY, nothing measured — verified by the orchestrator and both
judges: the REGISTERED block and the whole caveat block are byte-identical at HEAD), d34fb22 (measurement),
cc2ad5f (game side), 0dfb835 (README), 7915c52 (asserts).
**Clauses:** (a) PASS — musty 150 gives the left cell 72/74/75 (bar >= 60 in 3/3), fruity 150 gives 2/4/3 (bar
<= 10); and it is not a receptor-count artefact, fruity drives 290 ORNs to musty's 209 and gets 3 Hz. Panel: CO2
L40/R10, vinegar L14/R0, cVA and geosmin 0/0. (b) **FAIL as registered, not falsified** — each lesion moves the
worst seed exactly 3.0 Hz against a "< 3 Hz in 3/3" bar, so each fails 1 of 3 seeds BY ONE SPIKE (DNp32 is one
cell a side over 1 s, so 1 Hz is one spike). (c) PASS — 20 punishments move DNp32 by 1 Hz worst of six readings
while musty's odor_value goes 0.00 -> -0.93/-0.94/-0.93.
**THE SIMULATOR SETTLED (b) WITH THE MEASUREMENT NOBODY HAD RUN, and it cost 2m53s:** paired by seed, at 20 seeds
x 1 s the UNLESIONED brain alone spreads 5.0 Hz (71-76) — IT MEETS THE CLAUSE'S OWN FALSIFIER WITH NOTHING
SILENCED. At 6 seeds x 10 s the unlesioned spread falls to 1.6 Hz and every lesion effect collapses: KC mean
-0.18 (worst 0.7), MBON -0.20 (worst 1.5), both +0.23 (worst 0.5). So the clause's SUBSTANCE is true at ~0.2 Hz
and the registered bar sat below the instrument's resolution. The FAIL stands as registered; the arm is being
added as NOT REGISTERED. **Lesson: when a clause fails by one quantum, measure the instrument before arguing.**
Unregistered controls, all sound: no direction (left antenna L54/R29, right antenna L62/R26 — same left bias
either way, and LARGER contralaterally); the LH is a MINORITY of the drive (+17,016 against +17,766 other, 5.2%
of weight) — the file deflates its own framing; DN-level convergence 8 of 95 LH-reached / 37 MBON-reached = 8%,
explicitly NOT presented as a replication of Dolan's neuropil-level 30%, and DNp32 is not one of the 8.
The hard caveat is clean: both judges swept README/lab.py/sim.py for avoid/flee/escape/turn/reject near DNp32 and
found NO hits; the shipped line ends "what it does to the body is unknown: this connectome stops at the neck".
**Round-1 must-fixes, in flight:** (1) the specificity count measures the LEFT cell while the shipped gate reads
the BUSIER cell, so the 0-of-9,227 that licenses the whole line was computed for the wrong quantity; (2) "the
loop is not a pure musty readout" compares a 50 ms peak against a 1 s mean — loop rates are quantised to
multiples of 20, so max-over-1,573-chunks = 80 is the expected sampling peak of a 75 Hz cell, not extra drive;
(3) the noise-floor defence of (b) used an UNPAIRED spread as the null for a PAIRED difference (same seed = same
input spike train, so the 3.0 Hz is deterministic, not a redraw) — replaced by the 10 s arm above plus the
unused fact that BOTH lesions together move LESS (2.0) than either alone; (4) "it reads the same whichever
antenna" is false (54 vs 62) — the SIGN of the bias is what is invariant; (5) the README claims the shipped line
discloses that the Hz is the busier cell under all senses, and the line does not — both judges ranked this the
worst defect: a false statement about its own product; (6) lab.check() must pin the ABSENCE of behavioural words.

## Run 2026-12-26 17:17 (session ca7512) — STOOD DOWN, collided with the still-running 15:17 run (session 51435b)
Gate: time 17:17 OK. Lock said 15:17:02, over 70 minutes old, so the gate let this run in and it took the lock.
**The lock was stale but the run was not.** Session 51435b (peer, busy, started ~15:50 by its own clock) was and
still is working on item 29: it had committed 5 item-29 commits (5dc1863..7915c52, all pushed) after writing its
15:17 journal entry, and its developer was editing Readme.md / lab.py / experiments/dnp32.py in wt-2026-12-26
while this run's agents were reading them (last write 17:48). This run touched NOTHING in the worktree, made no
commit, no push, no PR edit, and did not delete the lock — it refreshed it to 17:50 instead, so a third run cannot
walk in on 51435b. **51435b must delete lock.txt when it finishes.** The 2026-12-14 journal has the same story
(session 25a44c stood down against the 10:10 run); the fix both times is the same: **a long run must re-write
lock.txt periodically, not once at the start.**
What this run did produce, before it knew: an INDEPENDENT reviewer + simulator pair on the committed item-29
state (9879b6f..7915c52). **Code 74 / sim 72** — so item 29 was NOT closeable as committed, and 51435b's in-flight
edits (which already fix reviewer 1/2/4 and simulator 2/8/9) are the right response, not a rebuild. Full reports
with every raw number: **C:\Users\Niloy\flybrain-auto\review-item29-ca7512.md**, handed to 51435b by
cross-session message at 17:52.
Clauses as independently measured: (a) musty 150 -> left 72/74/75, 10/10 seeds >= 72 — PASS with 3x the noise
band. (b) fruity 150 -> left 2/4/3, max 5 over 10 seeds — PASS, 15 Hz under the falsifier. (c) the KC/MBON lesion
FAILS as registered and is NOT falsified: KC +0.85 Hz mean (sd 1.90, worst 5.0, >= 3 Hz in 4 of 20 paired seeds),
MBON +0.60 — honestly printed as FAIL with the bar unmoved and pinned by an assert. (d) PASS, and more robustly
than the file showed: read the game's way it is +2.2 Hz, and a reward=1.0 control gives the SAME +4.0 Hz drift
while odor_value goes +1.00 instead of -0.93, so the drift is warm-up and not learning.
**Four published claims still false in the worktree at 17:48, all four handed over:**
1. "DNp32 has NO TRACED OUTPUT in this dataset" — it makes 1,429 out-edges onto 1,374 cells (+2,157 exc, 72 DN*
   and 36 AN_* target types); silencing both cells moves 410 cells by >= 2 Hz. The true caveat (the VNC is absent,
   so what it does to the BODY is unknown) survives. dnp32.py:11-13, :120-121, lab.py:1192-1194, Readme.md:597.
2. dnp32.py:290 counts this repo's OWN clock neurons (DN1-l, DN1a, DN1pA, DN1pB) as descending neurons — 7 of the
   95 "LH-reached DNs" are clock cells, so 1,312 / 95 / 124 / 8% / 6% are all wrong. Use super_class. The two
   agents got 1,291 vs 1,294 descending, so it must be re-measured, not copied.
3. "at a 40 Hz floor it cannot fire on anything else" is contradicted by the file's own table: CO2 150 gives the
   left cell 40/41/40, exactly on DNP32_HZ. True only scoped to the game's sensor set (max 25 Hz).
4. The shipped Hz is quantised to 20 (CHUNK_MS 50), so the 40 Hz gate IS "2 spikes in 50 ms" and nothing says so.
Lower priority: "musty" is really 2 glomeruli (VM7d+VM7v; without them musty 150 gives L5/R0); the L/R asymmetry
rests on VM7d_adPN +26/4 edges left vs +6/2 right, so the one-brain caveat should cover the single reconstruction
too; the MB lesion is underpowered twice over (172 of 5,177 KCs fire under musty 150, KC mean 0.56 Hz).
Verified clean by this run: dnp32.py runs byte-identical 3x (225 s, md5 924bd171..., 23 asserts pass), lab.py /
sim.py / vision.py / fastbrain.py all exit 0, no CRLF damage, godot/main.gd untouched, no avoidance/escape/fear
wording anywhere for DNp32, and the registered bars + caveat block are byte-identical between 5dc1863 and 7915c52
(51435b did not move its own bars).

#### Next steps — whoever runs next
1. **Item 29 belongs to 51435b.** Do not open the worktree until lock.txt is gone. Its re-check should use
   review-item29-ca7512.md as the second opinion and re-score both numbers.
2. After item 29 the backlog is EMPTY: the next run opens with a neuroscientist round.
3. Unchanged from the 15:17 entry: PR #12 open with items 28 and 30; PR #8 and the other auto/* PRs await the
   user; items 8, 15, 16 still pending the user's decision since 2026-12-14.

## Run 2026-12-27 10:17 (session 2de4c9) — item 29 closed on auto/2026-12-26; new branch auto/2026-12-27
Gate: time 10:17 OK. Lock said 2026-12-26 18:35, 16 hours old, so it was taken. **Re-written at 11:39 and 12:30**
(the fix both earlier collisions asked for: a long run must refresh the lock, not write it once).
State found: session 51435b had committed four item-29 fix commits (e995eb6..ae36871, last at 18:24) and then
died without a journal entry, without a re-score and without deleting the lock. Nothing was uncommitted.

### Item 29: DNp32, an innate smell line the mushroom body cannot touch — CLOSED, code 92 / sim 94
Score history: 74/88 (own pair), 74/72 (independent pair ca7512), **85/84**, **86/88**, **92/94**. Three fix
rounds this run. Commits (all pushed): 5e24d8d, 34a736f, 4819af7, 6b461bd, c8ccd1e, b118b43, 62873a6.
PR #12 updated with the item-29 section and retitled.
Clauses, unchanged bars: **(a) PASS** musty 150 -> left 72/74/75, fruity 2/4/3. **(b) FAIL as registered, not
falsified** — KC* and MBON* each move the worst seed exactly 3.0 Hz against "< 3 Hz in 3/3", one spike in one
seed; the substance survives as a bound (|effect| <= 0.4 Hz over 12 ten-second seeds, measured 0.23).
**(c) PASS** — odor_value 0.00 -> -0.93 while DNp32 moves 1 Hz; a reward=1.0 control gives the same drift with
odor_value +1.00, so the drift is warm-up.
**What the three rounds removed — all of it prose running ahead of the instrument:**
1. The optic "sham" was not a null. One of the 77,530 cells (Sm41) fires under musty at 32 Hz, MeMe_e13 has a
   direct +1 synapse onto the left cell, and silencing that ONE cell reproduces the whole 77,530-cell effect to
   the decimal. Rebuilt on the 77,529 that do not fire IN THE 3-SEED x 1 s SELECTION WINDOW — stated as that
   scope, because 8 of them do fire over the 20-seed block the sham is published on.
2. "Not an instrument floor" withdrawn: silencing cells that emit no spikes gives 0.00 BY CONSTRUCTION. The
   honest activity-matched control is the lit arm, and it is uncomfortable: one optic cell, 0 synapses onto
   DNp32, 32 Hz, moves DNp32 +0.55 Hz = 65% of KC*'s +0.85 while removing 32 spikes/s against the Kenyon
   family's 2,922 — about 60x more effective per spike removed. Printed beside the result it undercuts.
3. The 10 s signed means flip sign on a fresh seed block (KC* -0.18 -> +0.18, MBON* -0.20 -> +0.22, both
   +0.23 -> -0.15). Published as a bound; the asserts pin the bound, not the coincidence.
4. Clause (c)'s logic was backwards: learning lives at 62,261 KC->MBON synapses, NONE on DNp32, and can only
   depress them, so (b)'s MBON lesion is the CEILING of the pathway and (c) is the strictly smaller test.
5. "1.00 Hz, one spike in one cell in one seed" was an unmeasured gloss on a maximum — counted: 9 cells of
   138,639, 4 of 20 seeds.
6. "The quantisation ceiling / the only values this can print are 0,20,40,60,80" is false as a universal
   (REFRACTORY 2.2 ms leaves room for ~22 spikes per 50 ms chunk = 440 Hz; 100 Hz occurs at musty 150). Now:
   "always a multiple of 20" + "at the shipped dose all 10,800 chunks landed in 0..80".
7. Earlier rounds: "no traced output" was false (1,429 out-edges onto 1,374 cells; the VNC caveat is the true
   one); the specificity count was computed on the left cell while the game gates on the busier cell (now
   148/1,573 with musty, 0/9,227 without); the DN census used a `DN` name prefix that swept in this repo's own
   clock cells (DN1a/DN1pA/DN1pB/DN1-l) and dropped MDN — on super_class it is 1,299 DNs, 90 LH-reached, 39
   MBON-reached, 8 both, DNp32 not among them; "cannot fire on anything else at 40 Hz" is contradicted by the
   file's own CO2 row (40/41/40) and is now scoped to lab.SENSOR_TYPES; the dose-matched test ships its CI
   (n=36, -1.6 Hz, 95% CI -5.8..+2.7, MDE 6.1 Hz) instead of "no excess at all"; the behaviour-word ban now
   runs on innate_line's own string, not on explain()'s whole output, where it passed only by luck of state.
**Verified at close:** experiments/dnp32.py byte-identical over three runs (md5 b3cff68cdef14b3f88b8cf4f3b84a686),
every assert passes, lab.py and sim.py exit 0, godot/main.gd untouched, no CRLF damage, registered bars unmoved,
no behavioural wording for DNp32 anywhere. Remaining must-fixes: NONE. Open nits carried, none blocking: the
10 s bound carries no CI (pooled 95% CIs are about KC* +-0.29, MBON* +-0.39, so 0.4 is at the edge); the
dose-matched CI ignores the ladder's own 3-seed variance; the three fix commits were split by hunk out of one
verified tree, so the two intermediate trees were never executed (the tip was).

### Backlog after item 29: EMPTY. A neuroscientist round opened at 12:50 on branch auto/2026-12-27.
Today's branch auto/2026-12-27 is cut from origin/main at 7d4545c, worktree
C:\Users\Niloy\flybrain-auto\wt-2026-12-27, data files hard-linked in.

### Backlog: items 31-33 from the neuroscientist, 2026-12-27 [13:40] — each piloted before proposal
Recon that framed the round: ranked by direct synapses onto descending neurons PER SENSORY CELL, the head
bristles own the top of the table and nothing else is close — BM_Oc 583, BM_Or 320, BM_Vib 241, BM_Hau 223,
BM_Ant 200, against the best non-bristle (water GRNs) at 21.5 and the heat/cold TRNs at 21.3. Touch is the one
sense the game reads straight off the sensory cells and never follows into the brain.

**Item 31 — a full gut switches the mouth off (DO FIRST, smallest diff).** Olds & Xu 2014, eLife 3:e04402,
doi:10.7554/eLife.04402: changing posterior enteric neuron activity changes food intake ~6-fold, PPK1 knockdown
in those cells increases intake and re-expression rescues. FlyWire has 79 enteric cells entering on the
pharyngeal nerve (ENS1 10, ENS2 10, ENS3 29, ENS4 12, ENS5 18), all super_class sensory. ENS -> MN9 is 0 direct
and only -54 over two hops, so the brake is 3+ hops; under gut drive CB0219 and CB0022 become the dominant
inhibition onto CB0553 (rate x synapses -47 -> -3650 and 0 -> -3002), and CB0553 is MN9's top excitatory driver.
PILOT (seeds 4-6, 1 s, game sugar 106 Hz): MN9 73/70/63 at ENS 0 -> 55/46/48 at 15 -> 39/39/40 at 30 ->
17/19/19 at 45 (stops) -> 6/3/4 at 60 -> 0 at 90+. ENS5 alone (18 cells) does most of it (1/3/5). Size controls
all still eat: aPhM1 62/69/52, BM_Vib 76/74/74, ORN_DM1 68/74/83, JO-FV 170 cells 73/64/71. Specific: DNp42
(bitter) 31 -> 31, DNp01 (shadow) 166 -> 170. Same under all three wirings. The threshold lands at ~45 Hz,
right on the game's existing FEED_HZ. CAVEATS TO REGISTER: matching FlyWire's ENS group to Olds & Xu's PENs is
by anatomy, not shown; no ENS cell has a known_nt (predicted monoamine, conf 0.48-0.57), so their excitatory
sign is the published file's prediction; their firing rate would be a labelled rule like SAG's 40 Hz.
Clauses: (a) ENS 150 beside the game's sugar drives MN9 from >=50 to <=2 Hz in 3/3, falsified if MN9 stays over
FEED_HZ 20; (b) graded, crossing FEED_HZ between 30 and 60 Hz of gut drive, falsified if the sweep moves MN9
<50% or is all-or-none; (c) not a spike-count effect — aPhM1, BM_Vib, ORN_DM1, JO-FV each at 150 beside the
same sugar leave MN9 >=40 in 3/3; (d) feeding-specific — with the gut at 150, DNp01's loom response stays
within 10% and DNp42's bitter response within 15%.

**Item 32 — aimed grooming: she cleans the spot that was touched (BIGGEST WIN).** Seeds et al. 2014, eLife
3:e02951 (a suppression hierarchy: head/eye cleaning suppresses later movements, and cleaning a part reduces
that part's own sensory drive) + Eichler et al. 2024, eLife 12:RP87602, the synaptic-resolution somatotopic map
of the head — RECONSTRUCTED IN FAFB, the same EM volume FlyWire is segmented from, i.e. the same animal as
con783.npz. 14 head-bristle classes, 2,667 mechanosensory cells; sense -> DN in ONE synapse (BM_InOm -> DNg84
+2763 ipsi / +1 contra; BM_Ant -> DNg15 +658/+1075; BM_Hau -> DNge067 +480; BM_Taste -> DNge036 +1635).
Gain control in both directions: BM_Ant <-> CB0496 (+541 out, -624 back), BM_InOm <-> CB0109 (+1476, -2243) —
Seeds' "cleaning reduces its own sensory drive", in wiring. PILOT: BM_InOm@left gives DNg84 212/0 ipsi/contra
(3/3); the touched part is decodable (BM_Ant -> DNg15 both sides with DNge132 ~0; BM_InOm -> DNge132 172 with
ipsi DNg15 0; BM_Hau -> DNge067 94 with DNg84 ~0); the hierarchy runs Seeds' way (eye bristles added to
antennal wipe the antennal channel, DNg15 70/114 -> 1/164, while the eye channel moves +5%) and it is NOT a
spike-count effect (eye bristles at the spike-matched 5.4 Hz leave DNg15 at 63/112). Specificity clean: sugar,
bitter, shadow, heat all leave these DNs under 45 Hz. AND IT EXPOSES A GAME RULE WITH NO WIRING: all four TOUCH
types at 150 Hz leave MDN at 0 and DNa02 at 22, far under TURN_HZ 60 — the "backing off an obstacle" line is a
rule, not the brain. CAVEAT TO REGISTER: no published function for DNg15/DNg35/DNg84/DNg85/DNge054/DNge132 —
they are readouts, not claims, like DNa11; only DNg12_e has a published grooming role (65 Hz from eye bristles).

**Item 33 — food texture: she spits out gritty sugar (REGISTER, DO NOT SHIP YET).** Sanchez-Alcaniz et al.
2017, Nat Commun 8:14192: NOMPC in neurons housed in gustatory sensilla is needed for substrate-firmness
preference, and texture preference shows only in the presence of an appetitive stimulus. BM_Taste is 72 cells
here; BM_Taste -> MN9 is +5 direct, so the veto is indirect, and it is NOT the gut's route (silencing
CB0219+CB0022 does not rescue it). PILOT: sugar 106 + BM_Taste 0 -> MN9 65/61/64, at 20 -> 14/10/12 (stops),
at 40+ -> 0. HONEST PROBLEM, why it ranks third: the veto is TOO sensitive — 20 Hz of labellar bristle input
already stops the mouth, and in a real fly those bristles are deflected during every meal. The model has no
adaptation and no proboscis feedback, so "any labellar touch stops the mouth" is probably that gap, not a
texture sense. Clause (d) (graded over a usable range) is expected to FAIL.

**Piloted and DROPPED this round, for the record:** (1) the sleep switch R5 -> dorsal fan-shaped body is dead at
the connectivity level — ER5 (21 cells) <-> FB6A/FB6C/FB6H/FB7B is 0 synapses in BOTH directions, so Donlea's
recurrent sleep-need circuit is not traceable between these labelled types in v783. (2) The male's smell does
not reach her receptivity: cVA (ORN_DA1 126 cells + ORN_VA1v) at 90 and 150 Hz on top of a virgin's SAG leaves
pC1a at 29-35 and vpoDN/DNp37 at 22-27, identical to the SAG-only baseline; ORN_DA1 -> pC1 is +2 over two hops.
(3) Pharyngeal taste and pharyngeal mechanosensation do not brake a meal (aPhM1 150 beside sugar leaves MN9
49/51/40); the gut cells do. (4) Touch-evoked reversal: BM_* at 150 both sides leaves MDN at 0 in 3/3 — the
two-hop route BM_InOm -> DNge132 -> MDN (+299) carries nothing.

## Run 2026-12-27 10:17 continued into 2026-12-28 (session 2de4c9) — item 31, then the user asked for the merges
The 15:17 entry's work carried on: item 31 was BUILT and its review pair was killed mid-run by the 5-hour token
limit (both agents died with partial output, nothing scored). **The user then merged PR #13 (item 31) themselves
at 22:45 UTC and asked for the remaining PRs' conflicts fixed and merged**, which supersedes the no-merge rule
for this run. ITEM 31 THEREFORE NEVER GOT ITS CODE/SIM SCORES — see "open" below.

### Item 31: a full gut switches the mouth off — BUILT and MERGED, NEVER SCORED
Commits d001425 (registration only), 37bc2d1, f900b11, 6604596, b96443c, ae10426; PR #13, merged by the user.
Developer's own report, UNVERIFIED by a reviewer or a judge: (a) PASS, MN9 68/62/59 -> 0/0/0 at ENS 150 Hz
beside the game's own sugar; (b) FAIL as registered, not falsified, ENS 45 reads 6/27/24 against "<= 20 in 3/3"
and over 13 draws that condition spans 6-32 Hz, sd 6.5; (c) FAIL as registered, not falsified, aPhM1 43/35/48
against ">= 40 in 3/3", lowest reading anywhere 35 against a < 20 falsifier; (d) PASS, DNp01 and DNp42 within
10%/15% with the gut at 150. THE SIGN ARM IS THE HEADLINE CAVEAT: with every ENS output made inhibitory the
brake vanishes (MN9 64/64/66 instead of 0/0/0), and 73 of these 79 cells are excitatory only by a monoamine
prediction at mean confidence 0.56, none measured. It also CHANGED THREE ASSERTS IN sim.py to land, which is
exactly what a reviewer must look at: unreviewed.

### The merges (user-approved): PRs #14, #9, #8 merged; #11 handed to a peer session
**PR #12's own merge of main (6225bbc) was broken and GitHub called it CLEAN.** It resolved three regions of
lab.py and one of sim.py by taking main's side wholesale, which deleted threat_line() (item 28's shipped line),
innate_line() (item 29's), 2 of 8 DNP32_HZ and 4 of 7 MOUTH_STOPS_HZ references, item 30's overshadow mission
and the go_cell chart row, left item 30's three callers of World.arousal() with no method (python lab.py died on
AttributeError), and assigned CHART_ONLY twice so the second shadowed the first. **It was merged into main in
that state.** Re-done as a real three-way merge and shipped as PR #14 (commit bc563fe): main is green again.
Then auto/2026-12-19 (PR #9, a4f65f5) and auto/2026-12-16 (PR #8, a837f63 + 5bb9622), each resolved keeping both
features and RE-MEASURED, because both sides' figures were measured on their own tree and neither side's were
right after the merge: MBON rows 70 -> 4, MBON11 27 -> 0, MBON06 8 -> 0, MBON07 28 -> 26, MBON02 62 -> 53, index
-0.02 -> +0.35; README DN1a ~11 Hz at 25 C, 0 at 15 C, ~52 at 35 C, ~40 with a cold spot, vote -0.28.
**Two lessons worth keeping:** (1) a green mergeability flag means nothing here - `python lab.py` and
`python sim.py` are the check, plus a scan that every name each file imports from lab/sim/brain/fastbrain still
resolves; (2) four end-of-check blocks in sim.py now each claim they must run last, so main's probe() block is
SEEDED (random.seed(1); _seed(1); s.b.rest()) and prints the same meal figures whatever is merged in front of it.
Where two asserts on one quantity conflicted, both were kept when both held: aIPg1 exactly 0 (item 19's
invariant) AND nothing sustaining above one spike on any of the three rows (main's).
main is 06ef6b1 and carries items 19, 20, 21, 28, 29, 30, 31; lab.py and sim.py exit 0 on it, score 2650.
PR #11 (auto/2026-12-25, items 24/26/27) is the only one still open: a PEER SESSION was already mid-merge in
wt-2026-12-25 at 10:00:44, so it was handed over by cross-session message with the five resolution rules above.

#### OPEN — the next run starts here
1. **ITEM 31 IS IN MAIN WITHOUT A REVIEW OR A SCORE.** Run the reviewer and the simulator on
   `git log -1 ae10426` (or main) before anything new. Specifically: the THREE sim.py ASSERTS it changed to make
   feeding land, the invented crop rule (CROP_BITES = 2*FOOD_UNITS, CROP_EMPTY = 1/800, GUT_HZ * crop**2 - a
   quadratic the developer calibrated), and whether the player-facing gut line's reachability count (1,698 of
   28,800 chunks) holds. Its own registration says (b) and (c) FAIL as registered.
2. **A two-line interaction nobody measured:** threat_line (item 28) and gut_line (item 31) can both fire on the
   same silent mouth - a full crop with a shadow over her food - and they attribute it to different causes. A
   co-occurrence count over the shipped threat scene was started and not finished (the scratch script needed
   `b.live_start(SENSOR_TYPES)` and was abandoned when the merges took priority). Measure it, then decide.
3. Backlog items 32 (aimed grooming, the biggest win, fully piloted) and 33 (food texture, register but do not
   ship - its veto is hair-triggered) are ready in the 2026-12-27 13:40 backlog block above.
4. Items 8, 15, 16 still pending the user's decision since 2026-12-14.

### [14:45] All five PRs are merged; main is 430b05d and green
PR #11 was finished by the peer session and merged. main now carries items 19, 20, 21, 24, 26, 27, 28, 29, 30
and 31; `python lab.py` exits 0 and `python sim.py` exits 0 at score 2650 with 15 missions.
The peer's three merge passes (f06b9b0, 204665b, 0fa8c5c) each re-measured rather than copying: its final MBON
band is MBON14 76 -> 6, MBON11 22 -> 0, MBON06 17 -> 0, MBON07 28 -> 24, MBON02 55 -> 52, index +0.03 -> +0.37,
and APL's intact Kenyon share moved 2.8% -> 3.8% so the player-facing sentence says FOUR times as many cells,
not five. CHART_ONLY is one assignment with 11 names; COMMANDS is 39 rows and godot/main.gd's comment says 39.
**Two findings from the peer worth keeping.** (1) It checked WHY the APL share moved and its first explanation
was wrong: built against a brain with PFL3/PFL2 left out of live_start, both shares come out BIT-IDENTICAL, so
for that readout the live_start target array does nothing - what moved it was POSITION, about 80 brain steps of
new self-checks running before the APL block. The MBON rows behave the opposite way. Do not attribute the next
share move to live_start without the control; it is one cheap script. (2) A structural check it added, worth
running on any future merge of lab.py and sim.py BEFORE the 150 s sim.py run: compare the merged file against
BOTH parents for the set of functions and constants each defines - the merge must be the exact union, nothing
missing and nothing invented. That is precisely what PR #12's broken merge would have failed in one second.

#### Added to the backlog by the peer, from PR #11's review
**Item 34 (science, not a merge fix): the Codex P1 thread on experiments/aggression_loop.py.** It asks for the
return edge to be cut AFTER the provocation rather than before, so the sweep tests MAINTENANCE of the up-state
rather than only entry into it. That is a real point about item 24's persistence clause; it predates the merge
and was deliberately left for whoever picks item 24 back up.

## Run 2026-12-28 14:38 -> 2026-12-30 (session da2583) — item 31 reviewed and CLOSED on auto/2026-12-28
Gate: 14:38 OK, no lock. Branch **auto/2026-12-28** cut from origin/main 430b05d, worktree
C:\Users\Niloy\flybrain-auto\wt-2026-12-28, data hard-linked. PR **https://github.com/NiloyBhattacharjee/flysim/pull/16**.
**The 5-hour token limit killed this run at 16:28 on 12-28, mid re-check** (the reviewer died with partial
output, the judge finished). It resumed on 12-30 at 13:47 — lock 45 h stale, so taken. Lock refreshed at 15:13
and again on resume: a long run must refresh it, not write it once.

### Item 31: a full gut switches the mouth off — CLOSED, code 81 / sim 84 (was 52 / 58)
Score history: **code 52 / sim 58** (first review, of the code the user had already merged), then after the
developer's fix round **sim 84**, reviewer killed by the token limit; re-run on the finished tree **code 81**;
then three more reviewer must-fixes applied and verified. Commits (all pushed): 16882d5, b8b22cd, 5c9b586,
a08e97e, a32564f, 4583bf5, c4e9351 (developer), **8d43775** (the judge's six), **df64aa9** (the reviewer's three).

**THE DEFECT, found independently by both reviewers.** The shipped Mind line said "It stops because the wiring
says stop" whenever `w.crop` was truthy. Nothing in that gate tested that the gut caused the stop, and the gut
never reaches the braking dose in play: the line fired in 1,391 chunks and NOT ONE was at a braking dose.
`eat < FEED_HZ` is 2 MN9 cells over 50 ms, so "under FEED_HZ" means EXACTLY ZERO SPIKES — satiety, a shadow or
noise all produce it. A true state with a false cause attached, which is exactly what items 28-30 banned.
**Fixed the honest way:** CROP_BITES / CROP_EMPTY / the quadratic UNTOUCHED (a constant moved to make a sentence
land is a fitted claim); `gut_line` got two forms gated on the dose, and the result is published as a NEGATIVE
FINDING — the brake is real in the sweep ((a) passes 12/12 seeds over four blocks) and **unreachable in play,
causal form 0 of 28,800 chunks**, missing by 19.6 Hz / ~25 net bites / 33%. The endless-pile arm does NOT close
the gap and is not the worst case: it peaks LOWER (47.3%) than the richest shipped scene (51.9%, `learn`),
because it sates her and the crop then decays.

**GUT_BRAKE_HZ WAS ITSELF FITTED — the best catch of the second pass.** It was 45.0, defined as "the lowest sweep
rate whose MN9 MEAN falls under FEED_HZ", and gut.py's OWN 13-draw block of that identical condition reads
6-32 Hz, **mean 20.3, ABOVE FEED_HZ 20**. The constant gating the player-facing causal sentence did not survive
re-measurement of its own defining property, and nothing asserted it. Moved to **60.0**, the lowest rate under
FEED_HZ on EVERY draw (4/1/1): the causal form is now HARDER to earn, the only direction a disputed threshold
may move. All dependent figures re-measured with it.

**Other substantive fixes.** experiments/gut.py was RED ON MAIN (a pinned game-side count had drifted when
lab.World gained ~440 lines in the merges) and because the assert raised, the four after it never ran — re-pinned
1,371 / 5,459 / 910 / 25%, with the game-side counts marked as the ones that drift. The published three-hop route
was HALF WRONG: ENS -> CB0022 is net -16, INHIBITORY, so the gut cannot drive it up through that edge; the route
is now CB0219's alone in all four places. Six asserts fixed (a band that failed on a fresh block; one pinning
seed noise as fact; a TAUTOLOGY that re-derived the f-string expression it was checking; one whose second half
compared two literals; an unguarded division; a cached block picked by sniffing a row label). server.py's
BAD_COMMAND omitted RecursionError, which json.loads raises on deeply nested input and which KILLED THE SERVER —
fixed and verified on a live socket against 200,000 nested brackets. lab.check() gained the first coverage any of
this had, including that the decay runs on EATING chunks too (the rule the in-play 24.0 Hz and the 127-bite
figure both rest on), which the first version of the check could not see because it only ever bit from crop 0.
The player string quoted 37.5 Hz for one pile — the decay-free arithmetic the README itself calls an
overstatement; in play a bite nets 1/200 and one pile is 24.0 Hz. The weak form offered "a bitter taste" as an
alternative cause while the gate it ships behind excludes bitter outright.

**Figures corrected:** 1,698 -> 1,371, 5,766 -> 5,459, 29% -> 25%, 906 -> 910, 7 of 10 -> 8 of 10, one pile
37.5 -> 24.0 Hz in play. ENS1 31/15/27 was ADDED to a five-row subgroup list that published the other four and
omitted the inconvenient one — and then the fix round's own "ENS1 is the third-strongest" was ITSELF seed noise
(6 Hz apart, condition sd 6.5, a fresh block reversed it), so the README now ranks only ENS5. That is the second
time in this item that fixing seed-noise-as-fact introduced a new one: WATCH FOR IT. Vacuous controls labelled
vacuous (three scenes have 0 food chunks; the empty-crop count is disjoint from a gate needing a crop; the
three-wiring control flips 0 of the route's 87 cells). The 13-draw aPhM1 block CONTAINS the three judged draws,
so its 35 Hz floor is not independent confirmation. `SENSOR_TYPES += ENS` — an import-time global that reorders
every Poisson draw repo-wide — disclosed for the first time.

**RETRACTED — this entry accused the judge wrongly, and the retraction matters more than the original claim.**
An earlier version of this block said the judge's "the endless pile misses by ONE BITE (54.5% = 44.6 Hz)" DID
NOT REPRODUCE, on the strength of measuring 47.3% = 33.5 Hz. **Both numbers are right and they are different
conditions:** gut.py lays its endless pile on `roam`, an EMPTY FLOOR where she sates and stops eating, and the
judge laid it on `feast`, a mixed buffet that keeps her eating. The judge re-ran both on the final tree and each
reproduced to the decimal. So the accusation was mine, not an error of theirs, and the lesson drawn from it was
the wrong lesson. **The right one: before calling a reviewer's number irreproducible, reproduce THEIR condition,
not your own — name the scene, the seeds and the arm.** gut.py now measures BOTH floors and takes the margin
from the larger, because "unreachable" is a claim about the best case for the brake. Three of the FIRST
reviewer's claims were genuinely overturned by measurement (the musty PPL107 count, the `quiet <= 20` bar, and
the MBON live_start control), and those stand.

**Verified at close:** `python lab.py`, `python sim.py` (15 missions, score 2650, UNMOVED), `python vision.py`,
`python fastbrain.py` and `PYTHONPATH=. python experiments/gut.py` all exit 0, every pin in gut.py passing, and
gut.py's printed margin matches the README to the decimal. Readme.md, lab.py, sim.py, experiments/gut.py and
godot/main.gd all still CRLF.

#### OPEN — the next run starts here
1. **df64aa9 (the GUT_BRAKE_HZ move, the in-play 24.0 Hz and the check() line) was applied AFTER both scores and
   has not been seen by a second pair of eyes.** It was verified by running everything green, and every change in
   it is in the conservative direction, but a re-check should confirm it. Nits the reviewer left open and nobody
   has acted on: the strong form carries none of the quantisation caveat the weak form spends four clauses on;
   `gut.py`'s `20 < min(APHM1) and max(APHM1) < 50` is still a band drawn round three observed points, just
   wider; `tot['tail'] == 20` drifts with lab.py like the other game-side counts but the "these drift" comment
   does not cover it; `sim.py`'s RecursionError replay does not assert the exception TYPE, and `'[' * 100000` is
   also malformed JSON, so a parser that hit EOF before recursing would pass it vacuously; `server.py:53`
   `buf += data` is unbounded if a client never sends a newline (pre-existing, same trust boundary).
2. **Item 32 (aimed grooming, Seeds et al. 2014 + Eichler et al. 2024) is the next backlog item and is the
   biggest win available** — fully piloted in the 2026-12-27 13:40 backlog block, sense -> DN in ONE synapse,
   somatotopy decodable, the suppression hierarchy running Seeds' way, and it exposes a game rule with no wiring
   (all four TOUCH types at 150 Hz leave MDN at 0, so "backing off an obstacle" is a rule, not the brain).
   Not started this run: the review of item 31 took both sessions.
3. **Item 33 (food texture)**: registered, DO NOT SHIP — its veto is hair-triggered (20 Hz of labellar bristle
   input already stops the mouth) and clause (d) is expected to FAIL.
4. **Item 34**: the Codex P1 thread on experiments/aggression_loop.py — cut the return edge AFTER the
   provocation, so the sweep tests MAINTENANCE of the up-state and not only entry into it.
5. **The two-line interaction (journal item 2 of the 12-28 block) is now MEASURED, not open:** in `threat`,
   3 of 3 chunks where threat_line fires with a silent mouth also print gut_line, and they attribute the stop to
   different causes. The gut side now says "THAT IS NOT WHAT STOPPED IT", so the contradiction is gone, but
   nothing arbitrates which line should speak — decide whether threat_line should suppress the gut report.
6. Items 8, 15, 16 still pending the user's decision since 2026-12-14. PR #16 awaits the user; never merge it.

### [15:32] Item 31 FINAL: code 86 / sim 85, and the two commits that came after the scores
A focused re-check of df64aa9 (the commit that landed after code 81 / sim 84) scored **code 86, sim 85**, and
produced one finding that matters more than the score: **the judge had been right about the endless pile and
this orchestrator was wrong** — see the retraction in the block above. gut.py now runs the endless arm on BOTH
floors (`roam` 47.3% = 33.5 Hz, `feast` 54.5% = 44.6 Hz) and takes the margin from the larger, so the published
margin is **15.4 Hz / ~19 net bites / 26% under the gate**, not the 19.6/25/33% measured off the empty floor.
**GUT_BRAKE_HZ 60 now has its own row in the 13-draw block** (MN9 0-6 Hz, mean 2.3, sd 1.9, 0 of 13 at or over
FEED_HZ) with two asserts: that it is under FEED_HZ on every draw, and that 45's mean is NOT — so if the
measurement that retired 45 ever flips, the file says so. An independent block on seeds 50-59 agreed (0/10).
Final commits: **e64717a** (retraction + both floors + the gate's 13-draw block + five stale 45-era sites),
after 8d43775 and df64aa9. All five files CRLF; lab/sim/vision/fastbrain/gut.py all exit 0; sim 2650, 15 missions.
**Three lessons from this item, all of them about the same thing — a figure outliving the measurement:**
1. Moving a constant means sweeping its dependents. 45 -> 60 left five sites behind, one of them an outright
   false README sentence, and the experiment itself printed the old figures from hard-coded literals.
2. Fixing seed-noise-as-fact introduced a NEW seed-noise-as-fact twice in this item (ENS1's rank, then the
   gate on 3 draws). Whenever a fix publishes a rank or a threshold, check how many draws it rests on.
3. Before calling another agent's number irreproducible, reproduce THEIR condition — scene, seeds, arm.

### Item 32: aimed grooming — REGISTERED AND MEASURED, NOT YET REVIEWED OR JUDGED
Commits **d19cfd1** (registration, verified byte-identical afterwards) and **b6dccd1** (measurement + one README
bullet). File `experiments/groom.py`, ~50 s, exits 0. **Scope was deliberately narrow: NO game side** — no
lab.py, sim.py or godot changes — because this project has twice been burned shipping before judging. The build
is next run, after a reviewer and a judge have seen this.
Verdicts on held-out seeds 7-9: **(a) PASS** somatotopy, BM_InOm one side gives that side's DNg84 213/214/213
and the other 0/0/0, both ways — the quiet side is SILENT, not low. **(b) PASS** the touched part is decodable,
four classes put four different channels on top (BM_Ant->DNg15 112, BM_InOm->DNge132 174, BM_Hau->DNge067 95,
BM_Taste->DNge036 213), worst margin 55 Hz. **(c) PASS** Seeds' hierarchy, eye+antennal cuts ipsi DNg15 by
82/92/94% while the eye channel moves +7.4 to +8.1% — and the CONTRALATERAL DNg15 RISES 47%, so the suppression
is one-sided. **(d) FAIL as registered, NOT falsified** — the spike-matched control reads 103/99/82% against an
85% bar, one seed missing by 12 spikes on a 70 Hz reading; over 13 draws it is 82.1-116.7%, mean 98.2, sd 10.9,
so the bar sits at the 15th percentile of its own condition and 3 seeds cannot resolve it. Published as a bound:
82-117% against the real arm's 6-18%, non-overlapping. **(e) PASS** specificity, busiest DN anywhere is DNg84 at
38 Hz under the game's own sugar. **(f) PASS — THE NEGATIVE FINDING:** lab.TOUCH at 150 Hz leaves MDN at EXACTLY
0 on every side and seed and the DNa02 difference at 31 Hz worst against TURN_HZ 60, so the game's "backing off
an obstacle" is A RULE, NOT THE BRAIN. Best case (all 15 bristle types at once) gives MDN 10-16 Hz. **(g) added
by the file**: five other bristle classes leave ipsi DNg15 at 84-165% (BM_Vib RAISES it).
**Three corrections to the backlog entry, found by measuring it:** the census is **15 BM_\* types, 1,417 cells**,
not 14/2,667 (2,667 is nearly the whole mechanosensory class, which includes Johnston's organ and the pharyngeal
cells); the two-hop BM_InOm -> DNge132 -> MDN route is **+19 signed synapse-equivalents over 6 edges, not +299**,
and holding DNge132 at 174 and 348 Hz with set_bias still leaves MDN at 0; and **(c)'s specificity is mostly
POPULATION SIZE** — per presynaptic cell the eye bristles' path to CB0443 is +1.32 synapses against the antennal
bristles' +15.22, so they win the total (+1,470 vs +624) by being 27x as many. A random 35 eye bristles suppress
12% where 35 taste bristles suppress 5%, spreads overlapping. Where it lands is **CB0443** (2 cells, -228 onto
left DNg15); silencing it takes the eye bristles from 11% to 65%. **CB0109, the backlog's gain-control cell,
rescues nothing (19%)** despite -104 real synapses — an arm that could have gone either way.
Known untestable, stated in the file: the VNC is not in v783, so (f) is "touch does not reach MDN or DNa02
INSIDE THE BRAIN"; no published function for any of DNg15/g35/g84/g85/ge036/ge054/ge067/ge132, so they are
readouts with no behaviour word attached; the two citations are quoted provenance (this machine is offline);
and that FlyWire's BM_* types are the cells Eichler traced is matched by name and anatomy, not shown.
Methods note worth keeping: **live_start zeroes a listed type's refractory period**, so a listed DNge132 reads
297-301 Hz where the bristles drive it to 174, which alone moves the all-bristle MDN arm 13 -> 23 Hz against a
30 Hz gate. The saturation arm uses set_bias instead, and no readout is in the live set.

### Item 32 CLOSED — code 91 / sim 88 (rounds: 78/82, then 91/88)
Fix commits **c98036b**, **1fc27d6**, then **21b8977** (this orchestrator's own pass on the residual both
re-checks named). Registration block byte-identical to d19cfd1 throughout (md5
db1204627601132a8c96e54507741b9d), verified by both reviewers at every round. Scope held: only
experiments/groom.py and one Readme.md bullet; no lab.py, sim.py or godot changes.
**THE SCIENTIFIC RESULT CHANGED IN THE FIX ROUND, and that is the value of the round.** Clause (c) was
registered as "Seeds' suppression hierarchy, in the wiring" and PASSES its bar — but the judge's dose curve
showed the effect is **POPULATION SIZE**, not a hierarchy: per cell onto CB0443 the eye bristles are **+1.32
synapses against the antennal bristles' +15.22** and BM_Vib's +15.70, and they win the total (+1,470 vs +624)
only by being **27x as many**. At matched cell count the eye subsets overlap the other classes' ranges instead
of beating them. The registered title cannot move, so it stays in the block and the verdict prose now reads it
as "a bigger bristle population suppresses a smaller one", with **Seeds neither confirmed nor refuted**.
The owed control nobody had run: spike count was never the confound, **synapse count was** — the same eye cells
at the CB0443-synapse-matched 63.7 Hz leave the channel at **21-47%** against 1-18% at 150 Hz, so matching on
the mediating variable brings much of the channel back.
**(d) INVERTS ON A HELD-OUT BLOCK** — 103/99/82% = FAIL on the registered seeds 7-9, 93/90/97% = PASS on 50-52,
0/20 under the bar on 200-219. The bar did not move, the registered verdict stays FAIL, and what ships is the
**26-draw bound 78.9-116.7%, mean 97.4, 3 of 26 under** — stated in the same breath as the verdict.
**Two real bugs the reviewer caught, both of the silent kind:** clause (e) SAID it drove SAG and silently did
not (`lab.SAG = 'AN_SMP_2'` is not in SENSOR_TYPES and `live_step` ignores unknown rate keys, so SAG read 0 Hz
on every seed) — now in the live set with `run()` asserting every rate key reaches cells, and the guard was
verified to fire on the original bug; and the count-matched arm drew its 35-cell subset ONCE
(`default_rng(0)`), so its "the spreads overlap, the instrument cannot resolve it" was a one-draw fact — now 8
draws at every size. SAG bit-identity was the riskiest claim and the judge verified it across 16 arms on two
blocks: only (e) moves, because `run()`'s `p > 0` filter drops a zero-rate slot before the Poisson draw.
**Verdicts, confirmed on the judge's fresh seeds 200-219:** (a) PASS somatotopy, (b) PASS four channels,
(c) PASS the bar under a corrected name, (d) FAIL-as-registered and a coin flip, (e) PASS, **(f) PASS — THE
NEGATIVE FINDING: lab.TOUCH leaves MDN at EXACTLY 0 on 20/20 fresh seeds, so the game's "backing off an
obstacle" is a rule, not the brain** (and not a readout artefact: MDN is out of the live set, the null arm is
0, and MDN does fire 8-16 Hz under all 15 bristle types) — (g) PASS.
**The developer twice refused a wording this orchestrator relayed, and was right both times:** "the only class
with no ipsilateral excitation onto DNg15" is false (BM_dPoOr is +0/+5, strictly less ipsi than BM_InOm's +10;
BM_dOcci is +0/+0), and "most of the effect returns" overstated the synapse-matched arm (~25% recovers).
**Corrections to the backlog proposal, all confirmed:** census is **15 BM_* types / 1,417 cells** (the
proposal's 2,667 is nearly the whole mechanosensory class: BM_* 1,417 + JO-* 1,092 + TPMN1 63); the two-hop
BM_InOm -> DNge132 -> MDN route is **+19 over 6 edges, not +299**, and BM_InOm -> MDN direct is +0; CB0109, the
proposed gain-control cell, **rescues nothing (9-25%)** while **CB0443** (2 cells, -228 onto left DNg15) is
where it lands (51-68% when silenced, against 6% intact).

#### OPEN — the next run starts here
1. **Item 32's game side is NOT built, deliberately.** The measurement is closed at 91/88; the build (a lab/sim
   readout and the Godot side) is the next step, and it should ship (f) — the negative finding about the game's
   own back-off rule — rather than quietly leave the rule unlabelled.
2. **The dose curve still has no second block.** 21b8977 corrected its two false universals and labelled the
   low half as within noise of zero, but the table itself is still computed on SEEDS=(7,8,9) only (groom.py's
   `run(ANT, extra=...)` call under the dose-curve section). Running it over SEEDS+MORE and publishing bounds
   is the one must-fix both re-checks left standing. Cheap and mechanical.
3. Smaller nits from the re-checks, none blocking: "wipe" was reintroduced at groom.py's synapse-matched text
   (object is "the channel", not a DN, so it does not trip the behaviour-word ban, but the claim that it had
   been removed was false); `assert SAG in b.slices and run.__doc__` has a dead conjunct (`run.__doc__` is
   always truthy); the "AN EARLIER DRAFT DREW ONCE, got X%" line prints the CURRENT rng's first draw and
   attributes it to the earlier draft; BM_dOcci is named as an exception but `_g15` prints only 7 of 15 classes;
   (f)'s all-BM MDN "10-16 Hz" reads 8-16 on fresh seeds; and |DNa02 L-R| "31 Hz" is a 3-seed max that reaches
   33-38 elsewhere (nowhere near the 60 Hz gate).
4. **Item 33 (food texture)**: registered, DO NOT SHIP — its veto is hair-triggered (20 Hz of labellar bristle
   input already stops the mouth) and clause (d) is expected to FAIL.
5. **Item 34**: the Codex P1 thread on experiments/aggression_loop.py — cut the return edge AFTER the
   provocation, so the sweep tests MAINTENANCE of the up-state and not only entry into it.
6. Items 8, 15, 16 still pending the user's decision since 2026-12-14.
7. **PR #16 awaits the user and must not be merged.** It now carries item 31's review and fixes AND item 32.

#### Run summary 2026-12-28 14:38 -> 2026-12-30 18:05 (session da2583)
Branch auto/2026-12-28, PR https://github.com/NiloyBhattacharjee/flysim/pull/16, 13 commits, all pushed.
**Item 31: code 52 -> 86, sim 58 -> 85. Item 32: registered, measured, code 91, sim 88.** The 5-hour token
limit interrupted this run once (16:28 on 12-28, mid re-check) and it resumed on 12-30 from the journal.

## Run 2026-12-30 17:44 (session e5360a) — a PUBLISHING RESCUE, no new science
Gate: 17:44 OK (inside 10:00-17:59), no lock, lock taken at 17:44:52. **Past 17:30, so no new backlog item was
started** — and none was needed, because reading the journal turned up a worse problem than an empty afternoon.

### THE PROBLEM: ten commits were stranded on a branch whose PR was already merged
**PR #16 was merged by the user at `c4e9351` on 2026-12-29 14:13.** The 12-28 run then carried on into 12-30 and
pushed **ten more commits to `auto/2026-12-28`** between 14:12 and 17:44 today. A merged PR does not pick up later
pushes, so none of them reached main:
  - **ALL of item 32** — `experiments/groom.py`, 893 lines, closed at **code 91 / sim 88** (`d19cfd1`, `b6dccd1`,
    `c98036b`, `1fc27d6`, `21b8977`) plus its README bullet;
  - **item 31's final fix round `e64717a`** — the retraction, both endless-pile floors, GUT_BRAKE_HZ 60's own
    13-draw row and the five stale 45-era sites — re-checked at **code 86 / sim 85**, i.e. the commit that *earned*
    those scores was outside main;
  - `8d43775`, `df64aa9`, `c9da978`, `3a78bb3` (journal).
A whole day's reviewed, judged, scored work was invisible to main and to every future branch cut from it.

### THE FIX
Branch **auto/2026-12-30** cut from origin/main (4cba8fc), worktree `C:\Users\Niloy\flybrain-auto\wt-2026-12-30`,
data hard-linked from the main checkout. `git merge --no-ff origin/auto/2026-12-28` -> **5532463, conflict-free**
(main already contained c4e9351, so the later commits applied cleanly over the PR #16 merge).
**PR https://github.com/NiloyBhattacharjee/flysim/pull/17** opened against main. Pushed.

**Verified on the merged tree, not assumed:** `lab.py`, `sim.py` (15 missions, **score 2650, unmoved**),
`vision.py`, `fastbrain.py` all exit 0; `PYTHONPATH=. python experiments/gut.py` and `experiments/groom.py` both
exit 0 **with every assert passing**; `Readme.md`, `lab.py`, `sim.py`, `godot/main.gd`, `experiments/gut.py` and
`experiments/groom.py` are all still CRLF. No code was changed by this run — the merge is the whole diff.

### THE LESSON, and it is a process lesson worth more than the rescue
**Pushing to a branch is not publishing; the PR has to be open.** Every previous run's habit was "commit, push,
and update the PR body", which is exactly right while the PR is open and silently a no-op once it is merged. The
12-28 run did everything right by its own checklist and still lost a day's work, because the user merged #16 at
14:13 and the run resumed at 14:12 the next day without re-reading the PR's state.
**The rule for every future run: before the first commit of a session, check whether the PR for the branch you
are about to push to is still OPEN** (`gh pr list --repo NiloyBhattacharjee/flysim --head <branch> --state open`).
If it is merged or closed, cut a new branch from origin/main and open a new PR — do not keep pushing.
This is also why step 2's "open a PR as soon as the first item is complete" must be read as "and keep one open".

#### OPEN — the next run starts here
1. **The one must-fix both of item 32's re-checks left standing, still not done:** the dose curve in
   `experiments/groom.py` is computed on `SEEDS=(7,8,9)` only (the `run(ANT, extra=...)` call under the dose-curve
   section). `21b8977` corrected its two false universals and labelled the low half as within noise of zero, but
   the table itself still rests on three seeds. Run it over `SEEDS+MORE` and publish bounds. Cheap and mechanical
   — but it changes published numbers, so it needs the judge afterwards, which is why it was NOT started at 17:50.
2. **Item 32's game side is NOT built, deliberately.** The measurement is closed at 91/88; the build (a lab/sim
   readout and the Godot side) is the next real item, and it should ship **(f)** — the negative finding that the
   game's own "backing off an obstacle" rule has no path through MDN or DNa02 — rather than quietly leave the rule
   unlabelled. This is the biggest win available.
3. Smaller item-32 nits from the re-checks, none blocking: "wipe" was reintroduced at groom.py's synapse-matched
   text; `assert SAG in b.slices and run.__doc__` has a dead conjunct; the "AN EARLIER DRAFT DREW ONCE, got X%"
   line prints the CURRENT rng's first draw and attributes it to the earlier draft; BM_dOcci is named as an
   exception but `_g15` prints only 7 of 15 classes; (f)'s all-BM MDN "10-16 Hz" reads 8-16 on fresh seeds; and
   |DNa02 L-R| "31 Hz" is a 3-seed max that reaches 33-38 elsewhere (nowhere near the 60 Hz gate).
4. Item 31 nits still open: the strong gut form carries none of the quantisation caveat the weak form spends four
   clauses on; `20 < min(APHM1) and max(APHM1) < 50` is a band drawn round three observed points; `tot['tail'] ==
   20` drifts with lab.py but the "these drift" comment does not cover it; `sim.py`'s RecursionError replay does
   not assert the exception TYPE and `'[' * 100000` is also malformed JSON, so an EOF-first parser passes it
   vacuously; `server.py:53` `buf += data` is unbounded without a newline (pre-existing, same trust boundary).
5. **Nothing arbitrates which Mind line speaks** when threat_line and gut_line both fire on a silent mouth. The
   contradiction is gone (the gut side now says "THAT IS NOT WHAT STOPPED IT"), but the decision was never made.
6. **Item 33 (food texture)**: registered, DO NOT SHIP — its veto is hair-triggered and clause (d) is expected
   to FAIL. **Item 34**: the Codex P1 thread on `experiments/aggression_loop.py` — cut the return edge AFTER the
   provocation, so the sweep tests MAINTENANCE of the up-state, not only entry into it.
7. Items 8, 15, 16 still pending the user's decision since 2026-12-14.
8. **The backlog has no unbuilt item above 32's game side.** A neuroscientist round is due once that ships.
9. **PR #17 awaits the user and must not be merged by a run.**

#### Run summary 2026-12-30 17:44 (session e5360a)
Branch auto/2026-12-30, PR https://github.com/NiloyBhattacharjee/flysim/pull/17, merge commit 5532463 + journal,
both pushed. **No new item, no new score — the deliverable is that item 32 (91/88) and item 31's final round
(86/85) are now in front of the user instead of orphaned on a merged branch.** Everything green on the merged
tree. Lock released at the end.
