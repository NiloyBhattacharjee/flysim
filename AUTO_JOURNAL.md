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
