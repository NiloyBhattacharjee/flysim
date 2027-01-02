<div align="center">

# Fly Brain Lab

**A real fruit fly brain, running live, that you can poke, starve, drug, lesion and train.**

138,639 neurons and ~15 million synapses, wired exactly as in the FlyWire connectome of an adult
*Drosophila*, simulated spike by spike in real time and connected to a fly you can watch.

![The whole brain firing as its sugar, bitter and looming-threat neurons are switched on in turn](docs/brain-firing.gif)

*The live brain as its sugar neurons, then its bitter neurons, then its looming-threat detectors
are switched on (real time). Every dot is a real neuron at its real position. Dim cells are
tinted by brain region; firing cells glow in their circuit's colour (pink = pleasure, red = pain,
orange = senses, green = memory, yellow = decisions) and fade, like calcium imaging.*

</div>

---

There are two ways to use it, both running the same brain:

- **The 3D game** (Godot): a fly in an arena, the live brain beside it, a brain mode for
  optogenetics, drugs, lesions and electrodes, and a checklist of experiments.
- **The terminal lab** (Textual): the same fly on a floor you draw on, with a map of the whole
  brain, in black and white. Lighter, and it runs in any terminal.

## The 3D game

```bash
.venv\Scripts\python play3d.py      # starts the brain server, then the game
```

### The arena

![The 3D arena: the fly eating sugar between a heat lamp and a cold spot](docs/arena.png)

The fly walks on its own. Use the buttons on the left to give it sugar, salt, brine (strong salt), yeast,
water or bitter poison, scare it with a shadow, cover its mouth, put glass in front of food, or bring in a
courting male. Scenes set up the floor for you (obstacle course, pain zone, glass maze, learning
test). With the left mouse button you place rocks, food, drops of vinegar, heat lamps, cold spots and moist or dry patches.

The bottom bar shows what the brain is doing right now: its feeding neuron (EAT), its escape
neuron (RUN), pleasure, pain, frustration, hunger, thirst, protein and sleep need, followed by a plain-language
sentence about why. On the right are the live brain, the firing rates of the command neurons that
drive its body, and the missions.

### The fly's body

![Close-up: the fly walks to sugar on six jointed legs in a tripod gait and reaches out its proboscis to feed](docs/fly-walking.gif)

Each leg has a coxa, femur, tibia and tarsus. Its feet plant on the floor and step in an
alternating tripod (front and hind legs of one side with the middle leg of the other), the gait
real flies use, with longer, faster steps at speed. Its wings fold flat over its back and beat
when it jumps. The male stretches one wing out to sing.
It reaches out its proboscis to feed, and when it stands still for a while it grooms,
rubbing its front legs together.

### Its eyes (I)

![Brain mode with its eyes open: the panel shows each eye's 721 facets as its brain gets them, and both optic lobes fire](docs/fly-eyes.png)

The fly sees the room through its compound eyes. Six cameras on its head render the whole sphere around
it, and each of the 721 facets of each eye takes one blurred sample of it, 5.8 degrees from the next. Each
sample is weighted like its photoreceptors, which see blue-green and barely see red. Each eye's centre looks
75 degrees out to the side, so at eye level an eye sees from straight ahead to 150 degrees round
(up to 160 above and below). This happens once every 50 ms of brain time. An eye model
([flyvis](https://github.com/TuragaLab/flyvis), Lappalainen et al. 2024) built on the optic lobe
connectome turns the facets into the activity of every optic lobe cell type. Its output cells (Tm,
T2/T3 and the T4/T5 motion detectors, 26,000 of them) then drive the matching FlyWire neurons, column
by column. From there, the whole-brain model carries the signal on. Press **V** to see all round its head (**X** cycles: its facets in grey, as its motion vision gets them; in its own colours, shifted into ours, its green
shown red, blue shown green and ultraviolet shown blue, with red, which it barely sees, dark; and the clear panorama as we
would see it. The game renders no ultraviolet, so that channel is a guess), or **I** to see
each eye's facets exactly as its brain gets them, orange where its motion detectors fire,
and B to watch the optic lobes light up when something moves. **Close its eyes** in that panel to stop
it: the eye model takes ~35-55 ms per 50 ms on two CPU threads, beside the brain (with them open, the
game kept real time on the test laptop).

### Brain mode (B)

![Brain mode: drugs and lesions on the left, a sensory neuron inspected and recorded on the right](docs/brain-mode.png)

Press **B** and the brain fills the screen. From here you can:

- **Stimulate** real neuron groups (taste, smell, touch, hearing, wind, light, temperature,
  dopamine, and the command neurons for eating, escaping, walking backward, walking forward and
  steering), or silence them. This is optogenetics.
- **Inspect** any neuron by clicking it: its type, side, transmitter, firing rate and strongest
  inputs and outputs. You can silence that one cell. Neurons whose excitatory or inhibitory sign
  disagrees with their published transmitter are flagged.
- **Correct the wiring**: published signs, il3LN6 fixed (the default), or every neuron with a known
  transmitter given the matching sign. The *Left vs right* mission shows why.
- **Flip the feeding latch**: CB0216 is a pair of neurons that excite each other. CB4149 switches it on,
  and it keeps MN9 (eat) firing with nothing driving it, until DNg98 switches it off.
- **Record** from up to six neurons with electrodes: live traces, a raster of that cell type, and
  CSV export. A silenced cell reads "silenced", not 0 Hz.
- **Drug** the brain: picrotoxin (low or seizure dose), alcohol, octopamine, isoflurane.
- **Lesion** it: the mushroom bodies (no more learning), all dopamine neurons, the central complex,
  or either optic lobe. Then see which missions stop working.

### Its mind

The **Mind** tab, and the Mind meter in the bottom bar, show signatures that track conscious state
in animals, measured on its live central brain:

- **Arousal**: mean firing rate. Context only: it tracks arousal, not awareness.
- **Broadcast**: share of its ~420 brain areas (hemilineage x side) active together, the global workspace idea.
- **Complexity (PCI)**: copies of the live brain are zapped (300 fixed central neurons) and run next to
  unzapped copies with the same noise, 12 times with new noise each time. Where the zap reliably changes
  activity (far beyond trial-to-trial noise) is compressed, after the perturbational complexity index used
  to tell awake from anaesthetised people (Casali et al. 2013). The repeats matter: the network is chaotic,
  so a single extra spike changes later activity in about half its brain areas, in random directions.
- **Signature index**: broadcast and complexity as a share of the awake reference, with a plain label.

**Complexity can be bought with regularity — the game now measures against an idle.** The game's own numbers
barely move (its only pacemaker cells are DN1a's 4: its idle reads 0.157 against a dead brain's 0.145), but the
measure itself is gameable and three backlog items would add tonic cells. `experiments/baseline.py` (3 cell
draws x 3 seeds) holds 1,000 central cells at a regular 5 Hz with a bias current and no sensory input at all:
complexity reads **0.425 against the silent brain's 0.149 — and against the awake brain's 0.268** — at an
arousal of 0.24 Hz. Across five draws of those cells it is 0.333 to 0.574, so it needs no lucky draw. Against
the rate-matched control (the same cells at 6.28 Hz Poisson rather than 6.13 Hz tonic, reading 0.168),
**93% of the rise is regularity and 7% is the extra activity**. The cause is that this simulation's 12
perturbation trials come out bit-identical when nothing Poisson drives it, so the standard error is 0 and the
"far beyond trial-to-trial noise" test passes for free — and that is not a corner case: before the idle, 100%
of the tonic brain's surviving bins had a zero standard error, and so did 67% of the awake brain's and 97% of
isoflurane's, at a median effect of exactly one spike everywhere. What carries the awake-vs-anaesthetised
ordering is the *number* of bins, not their reliability.

**Why the idle ships, and it is not because it scores best.** Real brains are never silent (Schaffer et al.
2023, *Nat Commun* 14:5572); a model whose neurons sit at exactly rest until something pokes them is wrong
about the biology whatever the statistic then does, so the fix belongs in the model and not in the test.
`mind.RULE = 'idle'` gives every central neuron a faint Poisson background for the length of a measurement.
That it also helps the number is corroboration: tonic 0.425 → 0.312 against awake 0.268 → 0.250 (tonic/awake
1.59 → 1.25), awake still 2.0x isoflurane, for 4.8x the compute. **It does not remove the artefact** — the
clockwork brain still outranks the awake one. The four rules we rejected are kept in the code with their
numbers, and one of them fails in a way worth knowing: a permutation null (`signflip`) cannot work *by
construction*, since bit-identical trials are reproducible under every sign pattern (0.425 → 0.425).

**There is no sweet spot, and that is the real finding.** `IDLE_HZ` is the one free parameter, and it was
calibrated against an independent target — the background that leaves a silent brain at arousal ~0.07 Hz —
never against the gap it is being judged on. Swept (seed 4, draw 25), tonic/awake and awake/isoflurane fall
*together*, by about 30% each:

| IDLE_HZ | 0.0 | 0.02 | **0.069** (ships) | 0.2 | 0.5 | 1.5 |
|---|---|---|---|---|---|---|
| tonic / awake (artefact, want 1.0) | 1.38 | 1.33 | **1.20** | 1.09 | 1.09 | 0.96 |
| awake / isoflurane (signal, want high) | 2.06 | 2.02 | **1.96** | 1.82 | 1.53 | 1.38 |

So the artefact can be bought down, but only by spending the effect the measure exists to show. A
headline-looking fix was available — at 1.5 Hz the clockwork brain drops below the awake one (0.96) — and was
not taken: isoflurane rises to 72% of awake there, so (d) would still fail, and it costs a third of the
anaesthesia signal (one seed, one draw).

Two things follow. **Broadcast is closer to a liveness test than a workspace test**: it reads 75% and 79% in
those two baselines against 42% awake. And the **isoflurane result stands** — it was measured with no tonic
cells at all, the artefact runs the safe way for it (isoflurane's bins are the most contaminated, so the true
drop is if anything larger), and awake beats isoflurane under all five rules.

Every number carries a **confidence score**: 100 x grounding^0.35 x reliability^0.30 x validation^0.35,
that is, how directly it comes from the wiring, how steady it is against the effect it should detect,
and how well the measure tracks conscious state in real animals. The index is an interpretation, so its
confidence stays below about 40% by construction.

What it shows: isoflurane, modelled after Hines et al. 2024 as weaker excitatory release (the strength,
x0.4, is our choice), roughly halves complexity (0.27 to 0.14, `python sim.py`; 0.250 to 0.126 over
experiments/baseline.py's draws and seeds), as anaesthesia lowers it in animals. What it can't
show: none of these measures consciousness, none is validated in insects, and with an earlier, coarser
version of the measure the game's sleep left complexity unchanged (it only dims the senses) while a seizure
dose of picrotoxin roughly doubled it (the echo floods the disinhibited brain), where in people seizures
lower it. On Android, complexity isn't
measured (no background thread there) and the index uses broadcast only.

Experiments that came out negative, so they aren't in the game: driving its putative sleep neurons
(dorsal fan-shaped body, ER5, helicon cells) doesn't make its brain state more sleep-like, since real sleep
works through neuromodulation the model lacks; and stimuli recruit its brain gradually, not in the
all-or-none "ignition" that global workspace theory links to noticing something. A third: its compass
(the central-complex ring attractor that holds a real fly's sense of heading) never fires from anything it
senses here, and a bump driven into it vanishes within 60 ms, so the game shows no heading (see *Compass* below).

**Smell steering** (tried and not used). Each antenna smells at its own spot, 0.15 mm either side of the
midline, and drives its own side's receptor neurons (FlyWire labels them by antenna; their ~30-40% stronger
ipsilateral output, Gaudry et al. 2013, is in the wiring). Following a learned smell is still scripted: the
mushroom body says whether, the map says where. Its brain doesn't steer by itself
(`experiments/smell_steer.py`, its default 20 trials of 400 ms per side; numbers are left-minus-right firing
with the source on the left, minus the same with it on the right, re-run 2026-12-19):

| | one antenna only | real spacing (~5% more on the near side) |
|---|---|---|
| vinegar projection neurons, naive / good / bad | +34.7 / +34.5 / +35.1 Hz (z 59-77) | -0.9 / +0.8 / +1.1 Hz (z -1.4 to +1.4) |
| DNa02, vinegar naive / good / bad | +27 / +27 / +28 Hz (z 15-18) | +0.4 / +2.0 / +1.1 Hz (z 0.2-1.2) |
| DNa02, fruity naive / good / bad | +28 / +23 / +27 Hz (z 13-14) | +2.5 / +0.6 / -0.1 Hz (z -0.1 to 1.3) |

The right sign with one antenna, but: any smell drives the left DNa02 (18-46 Hz) while the right stays near
silent, so it would always turn left; learning a smell as bad doesn't flip the difference, so it couldn't turn
away; and at a real antenna spacing the difference falls to 0-2.5 Hz at z < 1.5 — on this run not significant
for either odour — far below the 60 Hz it takes to turn. (The figures moved from the earlier draft's
+26/+26/+23 and +2.7/+2.8/+1.8 because this table was quoted from an N=30 run and the script's default is 20;
the conclusion is unchanged and, with the realistic spacing now inside the noise, slightly stronger.)

**Wind** (felt, not followed). The brain server takes wind from any direction (`{"cmd": "wind", "dir": degrees,
"speed": 0..1}`, off by default; no button in the game yet). Each antenna's Johnston's organ wind cells sense how far its arista is bent:
JO-C when it is pushed forward, JO-E when pushed back (Yorozu et al. 2009). How wind bends each antenna is our model:
backward push = speed x cos(wind angle - 45 degrees toward its own side), since each antenna moves most for wind from
its own front quarter (Suver et al. 2019). Wind from the left pushes the left arista back and the right one forward.
Real flies turn upwind when they smell food. Tested with wind alone (no odour, standing), this one doesn't, by brain or by script
(`experiments/wind_steer.py`, 20 trials of 400 ms each; left/right firing, Hz):

| | front | from left | from right | from behind | left minus right, wind left vs right |
|---|---|---|---|---|---|
| JO-E (driven) | 105 / 105 | 105 / 0 | 0 / 105 | 0 / 0 | +209 |
| JO-C (driven) | 0 / 0 | 0 / 105 | 105 / 0 | 105 / 105 | -210 |
| CB1231b, AMMC028, CB0478 (top JO targets) | 69 / 47, 53 / 70, 43 / 108 | 69 / 2, 52 / 23, 45 / 0 | 0 / 47, 0 / 71, 7 / 108 | ~0, 0 / 24, 0 | +115, +100, +145 (z > 80) |
| all wedge (WED) cells | 0.3 / 0.4 | 0.2 / 0.2 | 0.2 / 0.3 | 0.1 / 0.1 | +0.2 |
| DNb05 | 6 / 0 | 8 / 0 | 0 / 0 | 0 / 0 | +8 (z 10) |
| DNa02, DNa01 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 |

The antennal mechanosensory centre gets a clean left/right map of wind direction (driven by JO-E: JO-C, and so wind
from behind, reaches almost nothing), but it stops there. The wedge barely fires, DNa02 stays silent even with every
JO-C/E cell of one antenna at 150 Hz, and only the ipsilateral DNb05 picks up a few Hz. FlyWire names no APN2, APN3 or
WPN (Suver et al. 2019), so the top JO targets stand in for them. In real flies wind direction is passed on through the
wedge (Suver et al. 2019); here that relay stays silent, so there is nothing to steer with.

**Cold mornings** (DN1a's tonic firing is a bias current, its answer to temperature is wiring, its effect on sleep
is a labelled rule). In real flies the clock neurons DN1a fire tonically, ~12 Hz early in the day and ~6 Hz late at
night; cold-sensing projection neurons make GABA synapses onto them and cold alone nearly silences them, which goes with
more sleep in the morning (Alpert et al. 2020 Curr Biol). Heat raises DN1a calcium (Li et al. 2024 Nat Commun 15:2834);
Alpert saw only a brief burst to heat, so the sustained heat drive below is the wiring's prediction. FlyWire has the
wiring: VP2+_adPN (+266 synapses) and VP2_adPN (+142) onto DN1a, and the GABA cold PN VP3+_vPN (-202).

The model has no molecular clock, so DN1a would sit at 0 Hz and cold could not quiet them. They get a steady bias
current instead (`FastBrain.set_bias`, a constant input current, off for every other neuron) set for 10 Hz: a stand-in
for their clock-driven pacemaking, constant through the day (the real day/night change isn't modelled). In the morning
the game's dawn drive to the s-LNv/l-LNv adds ~2 Hz. The room has a temperature (*Room warmer / Room colder* on the Act
page, `{"cmd": "room", "c": degrees}`, 10-35 C, shown by the clock). 25 C drives no temperature receptors; warmer
drives both antennae's heat receptors (TRN_VP2), colder their cold receptors (TRN_VP3a/b), at full strength 10 degrees
away. Measured (`experiments/cold_sleep.py`, 8 seeds, 1 s each, Hz, sd across seeds under 5; the wake vote is what each
rate would give at 08:00):

| | 25 C | 15 C room | 35 C room | heat + cold, both full | 35 C + cold spot under it |
|---|---|---|---|---|---|
| DN1a left / right | 10 / 10 | 0 / 0 | 59 / 48 | 28 / 18 | 45 / 32 |
| VP3+_vPN (cold PN) | 0 | 89 | 0 | 75 | 41 |
| morning wake vote | -0.05 | -0.30 | +0.30 | +0.27 | +0.30 |

Cold alone silences DN1a, as in Alpert et al. Against warmth it cuts them by 57% (heat + cold) and 28% (the cold spot,
at half strength), short of the >80% the plan predicted but clear of the <30% that would falsify it: the bias holds
DN1a above threshold and full heat drives the heat PNs at ~144 Hz, so the cold PN has to cancel both. The right side
fires less under heat because one right DN1a (root 720575940624155416) gets 13 synapses from VP2_adPN against 38-48 for
the other three, while the PNs fire equally on both sides: 42 Hz against 54-60.

DN1a's real outputs are largely peptides, not in the connectome, so the step to sleep is a rule and a simplification:
from 06:00 to 12:00, DN1a's smoothed firing (over ~1 s) above or below its usual morning rate at 25 C (11 Hz, give or take 15%, since it drifts from ~13 to ~10 Hz as dawn passes)
outweighs, or adds, up to 30% of sleep need. It's full at 0 Hz or 24 Hz. A cold morning puts a calm fly to sleep sooner
and keeps it asleep longer, and a warm one keeps it up. A cold spot lowers DN1a in a warm room, but at 35 C they stay above 24 Hz, where the vote is already full, so the
fly stays just as awake. Outside the
morning DN1a does nothing here: Alpert et al. found that their evening role is not simply "less DN1a, more sleep". In the
game (`python sim.py`), DN1a fire ~11 Hz at 25 C in the morning, 0 in a 15 C room, ~52 in a 35 C room and ~40 with a cold
spot under the fly. At 85% sleep need a calm fly stays awake at 25 C (vote ~0) and falls asleep at 15 C (vote -0.28).
Asleep, its senses reach the brain at 30%, so warmth lifts DN1a less and wakes it only weakly.

### Chart mode (C)

![Chart mode, live: the fly is given sugar, scared, then courted by a male, while every chart updates](docs/chart-mode.gif)

*13 seconds of chart mode: the fly eats sugar (eat, pleasure and the sugar and fruity senses rise), is scared by a shadow (an escape spike), then a male arrives (his cVA smell shows under senses).*

Press **C** to track everything at once while you watch the fly act. On the left are a live camera
on the fly and its live brain. On the right:

- **Commands to its body**: the eat, escape, backward, forward, steering, heat/humidity, moist-air, ocellus
  (DNp28 L/R), bitter DN (DNp42) and head (DNp15 L/R) command neurons, and the clock neurons DN1a, last 10 s.
  Charted with them, though it commands nothing: the mouth go-cell CB0553, the last cell before MN9 and the one a
  shadow switches off (*Fear over the food* below).
- **Feelings**: pleasure, pain, frustration, hunger, thirst, protein hunger and sleep need, last 60 s.
- **Regions firing**: the share of each brain region's cells firing right now.
- **Senses**: its taste, touch, shadow, smell and temperature receptors, last 10 s.
- **Whole brain**: a raster of all 138,639 neurons grouped by region, last 10 s.

### Also in the game

| | |
|---|---|
| **Day, night and sleep** | A 4-minute day. A calm fly falls asleep (sooner at night), senses less while asleep, and wakes when disturbed. Keep it awake and it gets sluggish, then sleeps longer to recover. A cold room makes it sleep more in the morning through its clock neurons DN1a, and a warm one keeps it up (see *Cold mornings*). |
| **A courting male** | He follows her and sings. His song reaches her hearing organ and his cVA pheromone her antenna; in this model the song startles her into jumping away. |
| **Virgin or mated** | *Mate her / virgin again* toggles it (she starts a virgin). A virgin's SAG neurons drive her mating-status neurons pC1 and her acceptance neuron DNp37 (vpoDN) through the wiring; mated, they fall silent. |
| **Provoke her** | Sets her aggressive arousal to 1; it decays over 25 s. While it lasts her pC1d fire, and through the wiring they drive her aIPg aggression neurons and DNa11. The loop holds nothing on its own, so the lasting part is the decay rule, not the wiring (see *Aggression*). |
| **Learning** | Pair a smell with reward or punishment. Its mushroom body learns, and later it steers toward or away from that smell. It can learn four smells: fruity (sugar), musty (poison), vinegar (drops you place) and the male's cVA (teach her to avoid him). CO2 and mould (geosmin) aren't tracked by memory: in this wiring they barely activate its Kenyon cells, and in real flies they are hard-wired alarms. |
| **Hunger** | A starved fly's sugar neurons respond more and its bitter neurons less. A full fly stops eating. |
| **Laced food** | Put poison next to sugar in reach of its feet and the game stops aiming its bite at the safe pile: what goes in its mouth follows its feeding neuron. The poison brakes that mouth **gradedly** rather than closing it, so a starving fly takes the bite and a fed one mostly does not, **graded down to at least hunger 0.30 and never gated off** (below that, no bite in the runs tried - a bound, not a refusal). Three things the game adds and says so on screen: which pile goes in its mouth is a rule (the poison, deliberately - the old rule picked the safe pile, and neither is the brain's), a poison bite feeds it exactly as a sugar bite does, and the brake rests on a sign no experiment has measured - make the bitter cells inhibitory instead and it vanishes (see *Hungry enough to eat the poison*). |
| **Thirst** | Thirst rises slowly (a third as fast as hunger) and falls as it drinks. A thirsty fly on water drinks; a quenched one ignores it. Bitter in the water stops a barely-thirsty fly (its mouth is near silent on water either way at `THIRST_START`). A PARCHED one is different: it bites the poison in 15 of 16 seeded runs and loses most of its sips to it, because the poison-first rule puts the poison in its mouth. |
| **Missions** | A checklist of experiments, from "Feed the fly" to "Implant a memory" and "Puppet steering". |

### Controls

| Key / mouse | Action |
|---|---|
| **F R V G B C** | The views, also tabs in the top bar: Fly (follow it), Room (the whole bedroom), Eyes (all round its head, facet by facet, as its compound eyes see it), Free camera (WASD, Q/E, Shift), Brain mode, Chart mode. The key of the view you're in goes back to the fly. |
| **H** | Hide the panels to see the 3D scene whole |
| **I** | Each eye's 721 facets as its brain gets them, orange where its motion detectors fire (and close or open its eyes) |
| **X** | In the Eyes view: its facets in grey, its facets in its own colours, or the clear panorama they sample |
| Right-drag | Turn the camera (or the brain, in Brain mode) |
| Wheel | Zoom |
| Left-click | Place the selected tool, or inspect a neuron in Brain mode |
| Space | Pause |
| Arrows | Move the fly by hand |

## The terminal lab

```bash
.venv\Scripts\python fly.py         # best in Windows Terminal
```

<div align="center">

![The terminal lab's start screen](docs/terminal-start.png)

</div>

![The terminal lab: the fly is eating sugar, its pleasure circuits are lit and it is learning that the fruity smell means food](docs/terminal-eating.png)

The same experiments with buttons: give it things, pick a scene, or draw rocks, glass and food
on the floor. The right side shows what it senses (in Hz), how it feels, what it decides, what
its mushroom body has learned, and a map of the whole brain where each block is a patch of
neurons that brightens when they fire. In the shot above the fly has reached the sugar: its
feeding neuron fires at 80 Hz, pleasure is at 71%, and reward dopamine is teaching it that the
fruity smell means food.

## Install (Windows)

```bash
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install brian2 "numpy<2.3" pandas pyarrow joblib rich textual numba
winget install GodotEngine.GodotEngine          # once, for the 3D game
.venv\Scripts\python -m pip install flyvis       # optional, its eyes (pulls in PyTorch)
.venv\Scripts\flyvis download-pretrained
```

Without flyvis the game runs as before, with the fly blind. Environment knobs:

| Variable | Default | What it does |
|---|---|---|
| `FLYBRAIN_EYES=0` | on | turns the eyes off |
| `FLY_EYE_GAIN` | 0.3 | how strongly its brightness and form channels (Tm, T2/T3) drive the brain; higher makes it jumpier |
| `FLY_MOTION_GAIN` | 1.0 | the same for its motion detectors (T4/T5); below ~0.6 looming stops standing out |
| `FLYBRAIN_PORT` | 47800 | the brain server's port (the game takes `-- port=N`), to run a second copy |

Loading the connectome takes about a minute. Brian2 2.9 breaks with NumPy 2.4, hence the pin.

<details>
<summary>Android</summary>

The whole brain runs on the phone: the brain server runs in the app on Python (Chaquopy), and the
step loop is `fastcore.c`, because numba doesn't run on Android. You need Android Studio (its SDK
and its bundled JDK 21), Python 3.13, and Godot's 4.7.2 export templates with Android.

```bash
.venv\Scripts\python -c "import fastbrain; fastbrain.save_npz()"   # once: the connectome as numpy (data/con783.npz)
# once: unzip libs/ from %APPDATA%\Godot\export_templates\4.7.2.stable\android_source.zip into godot\android\build\
Godot_v4.7.2-stable_win64_console.exe --headless --path godot --export-debug Android ../build/flybrain.apk
adb install -r build\flybrain.apk
```

The APK is about 310 MB, 64-bit ARM and x86_64 only. The brain takes about 20 s to load and uses
about 900 MB of RAM. Tapping works, but the keyboard shortcuts and right-drag don't.

</details>

<details>
<summary>Retaking the screenshots</summary>

The game has a test mode that plays itself and saves screenshots
(`python play3d.py -- test brainmode shot=a.png shot=b.png shot=brain.png`; other modes:
`heatlamp`, `male`, `charts`, `freecam`, `head`). `-- test brainclip shot=FOLDER` saves 10 frames a second
of the brain alone, which is how the GIF above was made; `-- test chartclip shot=FOLDER` does the same for chart mode.

For the eyes: `eyes` opens the facet panel, `eyesbrain` is Brain mode with the panel open (the
screenshot above), `pov` the Eyes view (add `nopanels` to hide the panels and `clear` for the clear
panorama), and `eyetune` leaves the fly alone in the bedroom for 40 s and prints its escape command,
for tuning `FLY_EYE_GAIN`: a still view shouldn't make it jump.

</details>

## How it works

```
 FlyWire v783 connectome ──> fastbrain.py ──> sim.py ──> server.py ══ TCP/JSON ══> godot/main.gd
 (who connects to whom)      LIF neurons      world,      50 ms of brain          3D arena, fly,
                              in numba         feelings,   time per message         brain, UI
                                   ▲           missions                                  │
                                   └── vision.py: flyvis eye model <── 721 facets per eye ┘
```

- **The neuron model** is the leaky integrate-and-fire model of
  [Shiu et al. 2024](https://www.nature.com/articles/s41586-024-07763-9): every neuron, every synapse,
  0.1 ms time steps, 1.8 ms synaptic delay, Poisson input for stimulated cells.
- **`fastbrain.py`** reproduces the Brian2 reference model spike for spike, but only steps neurons that
  could still reach threshold. Quiet neurons sleep and are fast-forwarded exactly when input arrives.
  That makes it 50-100x faster than Brian2 for everyday stimuli, fast enough for real time.
  `python fastbrain.py` checks it against Brian2, including one silencing case. Silencing means the same
  in both: the cell's outputs carry nothing and it is held at rest, so it never fires. (The original
  `model.py` only cuts its outputs, so the cell itself can still fire; see philshiu/Drosophila_brain_model#10.)
  One addition the published model doesn't have: a steady bias current per neuron (`set_bias`). It is zero by
  default, which is bit for bit the same as before, and in the game it is used only for DN1a's tonic firing (see
  *Cold mornings*); `experiments/compass.py` also tries it on the compass neurons (*Compass* below).
- **`vision.py`** is the eyes. The spiking model can't compute vision on its own: eye neurons signal with
  graded voltages, and much of the optic lobe works by releasing cells from inhibition, which a model
  where silent cells stay silent can't do. So light on its photoreceptors stops at the first relay layer.
  flyvis computes the optic lobe with graded neurons trained to see motion, and its output cells drive the
  FlyWire ones. FlyWire's column map ([Matsliah et al. 2024](https://www.nature.com/articles/s41586-024-07981-1))
  places each right optic lobe cell on the eye. Left cells take the column of their mirror-image twin.
  Godot does the optics: `godot/eye_facets.gdshader` samples the six head cameras once per facet, in
  flyvis's own hex order, and sends 2 x 721 brightness bytes every 50 ms. Each cell type is calibrated
  on a texture drifting in four directions: most types fire only their strongest responses, while the
  motion detectors (T4/T5) fire a dense code, because the looming detectors need many at once.
  `python vision.py` tests it: a looming disc must drive the looming detectors and the escape neuron
  harder than the same disc receding or a bar sweeping past.
- **The body is animated, not simulated.** The connectome is the brain only, so walking, eating and
  jumping are triggered by the brain's real command neurons: MN9 (eat), the giant fiber DNp01
  (escape, when its rate over 100 ms reaches 60 Hz: a readout rule, see *Heat avoidance*), MDN (backward), DNp09 (forward) and DNa02 (steer). DNp09 is read here as forward
  walking only, which is half of what the paper reports: Zacarias, Namiki, Card, Vasconcelos & Moita 2018 (Nat
  Commun 9:3697, doi:10.1038/s41467-018-05875-1) give DNp09 running AND freezing, speed-dependently. The legs and wings are animation on
  top of that (inverse kinematics and a tripod gait), not a physics model of the fly's body.

## The science, and its limits

What comes straight from the wiring:
sugar driving the feeding neuron, water driving it too once thirst (an added rule) pushes its input above ~190 Hz, bitter braking both - graded for sugar down to at least hunger 0.30 (`experiments/laced.py`), and the water path braked too but never measured as a curve - looming shadows driving escape, the spread of
activity after any stimulus, and every partner list in the inspector.

What is added on top, and labelled as such in the game:

- **Smell fix.** 54 antennal-lobe neurons with low-confidence transmitter predictions are treated as
  inhibitory. Without that, any odor floods the brain; with it, 3.0% (musty) to 7.5% (fruity) of Kenyon cells
  respond to a smell at the game's 150 Hz, which is about the few per cent a real fly shows
  (`set PYTHONPATH=. && .venv\Scripts\python experiments\apl_sparse.py`, seeds 7-9, 1 s).
- **APL keeps it sparse** (in the wiring, not added — this is the cell behind the sparseness above). The Kenyon
  cells excite one GABA neuron per side, APL, and APL inhibits them straight back: KC -> APL +116,878 synapses,
  APL -> KC -98,654, over 5,177 Kenyon cells and 2 APL cells. Pooling the 11 Kenyon-cell types, that is the biggest
  reciprocal pair in the whole model — 215,532 synapses both ways against Mi1|Pm01's 179,601 and Tm1|L2's 178,493
  (the script prints the ranking). Lin et al. 2014 (Nat Neurosci 17:559) break that loop in real flies and lose both
  the sparseness and the fly's ability to tell similar odours apart. Here, 1 s from rest at the game's 150 Hz, seeds
  7-9 (`set PYTHONPATH=. && .venv\Scripts\python experiments\apl_sparse.py`, about a minute): APL fires
  170/171/170 Hz on fruity, 113/109/107 musty, 71/73/66 vinegar — it tracks the total Kenyon-cell drive. Silence it
  and one smell floods the mushroom body: the fruity share of Kenyon cells goes 7.26/7.17/7.51% ->
  24.61/24.72/24.59% (x3.39/3.45/3.27), musty 3.0/3.5/3.4% -> 10.0/10.1/9.9%, vinegar 5.3/5.1/5.3% ->
  10.1/10.0/9.7%, and the fruity/musty overlap (Jaccard over the Kenyon cells that fired) 0.007 -> 0.045, about 7x
  — though that last figure does not mean what it looks like, and the next bullet shows why: musty was picked to
  share no Kenyon cells with fruity, and concentration alone, with APL never touched, walks the overlap about half
  of the way there (150 -> 1600 Hz takes it 0.0067 -> 0.0279, 55% of the gap to the lesion's 0.0453).
  **Silencing APL is not the same as breaking the loop.** 89% of APL's 110,784 output synapses are onto Kenyon
  cells, and the other 11% reach DPM (1,937), MBON05 (1,084), MBON22, MBON06, MBON07, MB-C1. Cutting the APL -> KC
  synapses alone, with the cell otherwise intact, gives 20.44/20.32/20.61% (x2.8) — that is the honest loop figure,
  and the x3.4 above is what the game's "APL" lesion does, because it silences the whole cell. APL then fires
  263/260/264 Hz instead of 170/171/170, which is a cell relieved of the feedback it drives, not a silenced one.
- **What the sparseness does for memory, and what it does not.** After the same 20 punish chunks on fruity, with
  APL alive the learned values are fruity -0.94, vinegar -0.15, musty -0.00; with APL silenced fruity -0.94,
  vinegar -0.45, musty -0.07. It is tempting to read that as Lin et al.'s result — the memory spilling onto the
  *similar* smell and not the dissimilar one — and the first version of this bullet did. A dose-matched control says
  otherwise. Drive fruity harder with **APL fully intact** and the spill grows with the share of Kenyon cells
  firing, not with APL: 150 Hz -> 6.8% of Kenyon cells, vinegar -0.15; 400 Hz -> 9.3%, -0.21; 800 Hz -> 12.1%,
  -0.25; 1600 Hz -> 13.7%, -0.29. APL silenced at 65 Hz gives 12.7% and -0.25 — the same spill as the intact brain
  at 800 Hz, a matched share. **So the spill tracks how many Kenyon cells fire, and at a matched share concentration
  with APL untouched reproduces the spill.** The overlap needs the right pair and both shares matched.
  Fruity/musty is the wrong pair (musty was chosen to share no template Kenyon cells with fruity; the live sets
  overlap at 0.29x-0.77x chance, and at the matched fruity share 0.39x alive vs 0.34x silenced — APL alive is not
  less correlated). Lin et al.'s claim is about *similar* odours, so the test is fruity/vinegar, on unlearned
  weights, against the chance overlap of two independent sets of the measured sizes, pq/(p+q-pq). Matching
  fruity's share is not enough: vinegar at the silenced row's 65 Hz fires 4.49% of Kenyon cells against 7.92% at
  the alive row's 800 Hz, and a smaller set inflates the chance-normalised figure (that version read 2.16x vs 2.93x
  and looked like a decorrelation). With vinegar driven at its own rate so both shares match (APL silenced: fruity
  65 Hz, 13.55%, vinegar 106 Hz, 7.78%; APL alive: both at 800 Hz, fruity 12.71%, vinegar 7.92%; all 1 s shares), fruity/vinegar is **2.16x chance
  with APL alive against 2.39x silenced — 10% lower**. That is consistent in direction but a small residual, under
  the 20% bar, and confounded: the matched rows use very different ORN drive (800 vs 65/106 Hz), and no amount of
  share-matching separates drive from APL. The 20% tolerances (spill "matched" within 20%, decorrelation "shown" at
  >= 20% lower overlap) were chosen after the first run, not registered. The overlap residual also
  does not reach the learned values: the spill is -0.25 in both matched rows. The intact brain also cannot reach the
  lesion's own operating point at any tested drive: 150 Hz -> 6.8% and 1600 Hz -> 13.7%, an 11x rise in
  concentration for 6.9 points, while silencing gives 24.6% at the ordinary 150 Hz. At that tested maximum
  concentration reproduces 47% of the spill, not all of it. The similar-vs-dissimilar part is template
  overlap, not APL: the learned value of each odour is read against a Kenyon-cell template measured once at
  start-up with APL intact and held fixed (deliberately — holding the ruler still is the control, and it makes the
  vinegar result a live-spiking effect rather than a redrawn template), and those templates are fruity 208 cells,
  vinegar 187 sharing 19 with fruity, musty 81 sharing **none**. `lab.MUSTY` was chosen for exactly that (its
  comment says "a different set: no Kenyon-cell overlap"), so a fruity memory could never reach musty however APL
  was wired. The dose (fruity ORN Hz -> % of Kenyon cells firing, seeds 7-8):

  | ORN Hz | 20 | 50 | 100 | 150 | 250 | 400 |
  |---|---|---|---|---|---|---|
  | APL alive | 0.56 / 0.48 | 2.76 / 2.88 | 5.33 / 5.29 | 7.26 / 7.17 | 8.81 / 8.62 | 10.64 / 10.60 |
  | APL silenced | 0.50 / 0.95 | 7.44 / 7.94 | 19.51 / 19.82 | 24.61 / 24.72 | 28.78 / 28.70 | 31.29 / 31.23 |

  APL keeps the middle of that range near the few per cent a real fly shows, and without it a third of the mushroom
  body answers one smell — but it does not hold the range anywhere: the table itself runs 0.56% to 10.64% with APL
  in place. **This is not concentration invariance** and the model does not show it: over 50-400 Hz the share still
  rises 3.9x/3.7x with APL and 4.2x/3.9x without.

  **What survives all of that is a lower plateau, and it is the real result.** No tested concentration reaches the
  silenced share with APL intact: 11x the drive buys 6.8% -> 13.7%, against 24.6% silenced at the ordinary 150 Hz
  and 20.4% with the loop alone cut, and at the same 1600 Hz the silenced brain reaches 36.3% — 2.7x the intact
  share. The intact curve is still creeping at 1600 Hz and ORN drive above ~300 Hz is not physiological, so this is
  APL lowering the saturation plateau, not a ceiling proven against any gain. **So this model reproduces Lin et
  al.'s sparseness finding, shows at most a small, sub-threshold residual decorrelation of a similar pair at matched
  shares, and does not reproduce their discrimination finding in what the fly learns.** The script computes that verdict line from the
  matched rows. In the game,
  APL's rate and the live Kenyon-cell share are two chart rows, and "APL" in the lesion list silences the cell.
- **Corrected wiring.** il3LN6, a GABA antennal-lobe neuron, is excitatory in the published connectome
  file, and both its cells are on the right, so right-side taste runs away there
  (philshiu/Drosophila_brain_model#11): 424 neurons vs 334 with il3LN6 fixed (`python sim.py`, one seed, and she is a
  virgin there, as the game ships), and 720 vs 298 on the same seed once mated. How far it runs swings with the seed
  and with her mating status: over seeds 1-7 (`set PYTHONPATH=. && .venv\Scripts\python experiments\mated.py`, last block) the
  right-side spread averages 456 published / 349 corrected in a virgin (ranges 359-696 / 299-381) and 797 / 304 mated
  (742-840 / 296-313) — her tonic SAG input shrinks the published runaway, a path not traced. The left-vs-right
  asymmetry only shows up once she has mated: left-side taste barely notices the sign (the same protocol run with
  `taste_l`: virgin 514 published / 524 corrected, mated 467 / 472), so in the shipped virgin state the left side
  still spreads further than the right (514 vs 456) and only a mated female is lopsided (797 right vs 467 left).
  The game flips both il3LN6 cells by default. The full correction gives about
  2,900 neurons the sign of their known transmitter (`known_nt`, Schlegel et al. 2024; GABA and
  glutamate inhibitory, acetylcholine excitatory). Sugar to MN9, the bitter brake and escape behave the
  same under all three settings (`python sim.py` checks them).
- **The feeding latch** is straight from the wiring (philshiu/Drosophila_brain_model#12): CB0216's two
  cells excite each other through about 455 synapses each way, and nothing in the model tires them, so
  once on it stays on. Only CB4149 switches it on: eating sugar alone never does (CB0216 stays at 0 Hz), so a feeding fly
  stops when it is full or the dish is empty. Real neurons adapt. With spike-frequency adaptation (`FastBrain(fatigue_mv=...)`)
  the latch still holds for 5 s at up to 1 mV per spike, and can't be set at all from 1.5 mV. The game
  runs without adaptation, as in the published model.
- **Learning.** Dopamine-gated depression at Kenyon cell to output neuron synapses. The teaching signal is
  delivered directly (sugar and salt reward; bitter and brine punish), because no taste reaches a dopamine cell in
  this model: sugar (LB3c) and bitter make 0 synapses onto any of the 307 PAM or 16 PPL1 cells, and at the game's
  150 Hz they leave every one of them at 0 Hz (3/3 seeds). A smell is different, and does drive them (next bullet);
  the labelled rule is there for the taste half, not because the dopamine cells are quiet. Memories fade
  over time, and meeting a smell with nothing following weakens the memory (extinction).
- **Extinction is driven by the dopamine the model is already computing** — odour by odour, *not* compartment by
  compartment — instead of by a flat constant (`experiments/dan_extinction.py`, seeds 4-6). With no reward or
  punishment, each KC->output synapse now relaxes in proportion to the dopamine arriving at its own output neuron in
  that same 50 ms. All 96 output neurons get PAM/PPL1 input, and *by synapse count* that input is spread over the
  types (PAM06 12.0%, PAM08 11.5%, PAM11 10.4%, PAM05 9.5%, PPL103 9.4%) — but the gain is rate-weighted, so that
  split is not the one the rule sees (point (2) below). Measured as arriving rate at the output neurons that hold
  each memory, 1 s from rest: fruity 6.56 Hz per synapse, musty 0.56; a taste 0.00 (sugar and bitter hold no memory,
  so that figure is over all 96). In the running game, where a scene is noisier than a clean 1 s stimulus, `sim.py`
  reads 0.75 Hz for musty — still under the registered 1 Hz, with 0.25 Hz to spare. After the same 20 chunks of
  smell + punishment, 40 chunks of the smell alone give fruity's memory back at 0.48-0.52% per chunk and musty's at
  0.03-0.06% (7.7-15.9x, prediction >= 3x: PASS). Clause (b) — with every PAM and PPL1 cell silenced fruity keeps
  only 3.8-4.1% of its rate — reads as a PASS but is an **identity, not evidence**: the gain is built over exactly
  the cells that get silenced, so it is 0 by construction and the residual is the slow `recovery` alone. It catches
  a second dopamine path sneaking in; it cannot come out any other way.
  **Three things this does not claim, each measured rather than argued, and each one a claim an earlier draft of this
  bullet made and got wrong.** (1) *It is not compartment-specific.* With fruity presented, musty's 61 output neurons
  get MORE dopamine per synapse (7.45 Hz) than fruity's own 69 (6.56); the two sets overlap in 60 cells; and replacing
  the per-neuron weighting with one global scalar gives a comparable ratio (5.2x vs 4.3x — the absolute gains differ
  2.6x, 0.900 vs 0.343, but the odour split survives without any per-neuron weighting). The term is odour-driven, full
  stop. The specificity the model does have comes from the sparse Kenyon-cell gate — only synapses of KCs that just
  spiked are eligible — which is why presenting the *wrong* odour leaves a memory at the recovery floor (clause (d), registered
  predicting *no* specificity and falsified: a fruity memory under musty relaxes at 0.04-0.05x its own rate — a
  20-25x gap, and the leg the claim rests on; the musty-under-fruity leg reads 0.38-0.76x but is weak support either
  way, because musty's own extinction, 0.03-0.06%/chunk, is already close to the recovery floor that a
  DAN-silenced run reads, 0.02%/chunk).
  (2) *For musty, the dopamine IS a lateral-horn cell.* By synapse count PPL107 is only 1.34% of the dopamine onto
  output neurons (PPL102 0.72%), but the gain is rate-weighted, and by arriving rate fruity is PPL106 56% / PPL101
  26% / PPL107 11% while musty — the odour that carries the whole result — is PPL107 96%. Nor are those rows
  Kenyon-cell-independent: KC->PPL102 is 1,356 synapses and KC->PAM08 10,649; only PPL107's 3 qualifies.
  (3) *The size of the effect is set by the rule constant.* The old flat path is measured, not quoted from the
  `extinction` parameter: run as the same code path with the gain 1 everywhere it gives 1.00%/chunk for *both*
  odours (~1.0x), so the odour split really is the new rule's, 1x -> 7.7-15.9x. But the ratio tracks
  `fastbrain.DA_REF` rather than being independent of it (DA_REF 1 3.7-5.7x, 3 4.9-10.2x, the shipped 7 7.7-15.9x,
  14 11.1-20.7x), and 7.0 is just fruity's own 6.56 rounded up. (A draft of this bullet claimed the flat rule
  already separated the odours 2.4-3.1x; that baseline was measured with DA_REF forced to 1e-9, where
  `min(1, 0/1e-9)` is 0, not 1, so it switched extinction off wherever no dopamine arrived and measured a third
  rule that never shipped. Both baselines are printed by the experiment now.)
  What is not claimed: Felsenberg et al. 2018
  (Cell 175(3):709) run extinction through *reward* dopamine cells, while this model's odour-driven pattern leans on
  punishment cells; "dopamine" here is only the spike rate of a cell labelled dopaminergic, with no neuromodulation;
  and FlyWire's PPL1xx numbering is not matched to hemibrain compartment names, so no compartment is named. A taste
  drives no dopamine cell at all, so a taste-held memory can never be unlearned this way — it only decays at the floor.
- **Dopamine answers a smell**, and a different set of cells per smell, through the wiring alone, with no teaching
  button pressed (`experiments/dan_odour.py`, seeds 4-6, 1 s, the game's 150 Hz on the receptors; per-seed max Hz,
  while the in-game chart reads one 50 ms chunk and so peaks higher, PPL106 around 80 Hz).
  Fruity drives PPL107 71/74/81, PPL106 64/62/63, PPL101 22/19/21 Hz and the busiest PAM cell (a PAM08) 17/17/16 Hz,
  with 7.1-7.3% of the Kenyon cells firing; vinegar shifts the pattern (PPL107 91/97/96, PPL106 31/31/30,
  PPL101 13/15/12); musty drives PPL107 alone (48/40/56), leaving every PAM and every other PPL1 type under 2 Hz.
  One route is pinned down: silencing all 11 Kenyon cell types takes PPL106 to 0/0/0 and PPL101 to 0/1/0 while PPL107
  keeps 89-111% of its rate (79/79/72 Hz), which is what the counts say — KCab makes +7,089 synapses onto PPL106 and
  +5,433 onto PPL101 and none onto PPL107, which is fed from the lateral horn instead (LHPV10d1 +306, SMP178 +291);
  Kenyon cells are 61.2% of the synaptic input onto the PPL1 and PAM cells (PPL106 80.2%, PPL101 67.3%, PPL107 0.0%).
  Only PPL106 and PPL101 are shown to be the reciprocal Kenyon cell loop (Cervantes-Sandoval et al. 2017), and only
  PPL107 the parallel lateral-horn route. PPL102 (13-17 Hz) and the charted busiest PAM cell (17/17/16 → 18/19/15)
  survive KC silencing unchanged, so the chart's PAM row is not a Kenyon-cell readout; what feeds those two is not
  identified here. The game charts PPL101, PPL106, PPL107
  and the busiest PAM cell, but **nothing reads them**: learning still uses the labelled rule. Caveats: FlyWire's
  PPL1xx numbering is not matched to hemibrain compartment names here, so no compartment is claimed; and "dopamine"
  here is only a spike rate in a cell the connectome labels dopaminergic.
- **Her memory reaches her spikes, and then propagates through the MBON network.** `odor_values()` reads the
  Kenyon-cell-to-MBON WEIGHTS, so until now the memory existed nowhere in her live activity. It does now
  (`experiments/mbon_valence.py`, seeds 10-12, the game's brain and its learning rate, 20 x 50 ms of fruity with
  punishment, then 1 s reads with the learned weights live). Fruity's MBON14 falls 70/73/71 -> 1/2/3 Hz and
  MBON11 30/28/22 -> 0/0/0; MBON11 is MBON-gamma1pedc>alpha/beta, the cell Hige, Aso, Modi, Rubin & Turner 2015
  (Neuron 88:985) recorded, where pairing an odour with its compartment's dopamine neuron cut spiking by ~80%.
  **It does not stay there, and the first version of this bullet was wrong to say it did.** The whole MBON
  population more than halves, 257/261/245 -> 119/114/120, and the fall is spread unevenly over cells the
  teaching rule never touches: MBON06 (12,216 KC synapses, sign +1, pun_gain 0.03) 12/11/8 -> 2/0/2 Hz,
  MBON07 -18/-21/-12%, MBON10 27/27/26 -> 21/20/21 Hz, MBON31 10/10/10 -> 5/4/3, MBON33 20/20/18 -> 12/10/10;
  only MBON02 holds (-7/-8/-4%). The cause is in the wiring, and it is measured, not guessed: MBON14 drives the others
  (+111 synapse-equivalents onto MBON06, +80 onto MBON07, +17 onto MBON02), and silencing MBON14 alone on the
  **untrained** brain, with no learning anywhere, reproduces much of the trained pattern -- but non-uniformly, and
  the size depends on which measure you take. Over the eight other MBON types (MBON14 itself excluded from every
  total, since it is the cell being silenced and is near zero in both conditions), the cosine between the trained
  and the silenced change is +0.962/+0.977/+0.858, while sum|silenced|/sum|trained| is only 0.85/0.71/0.61 --
  "most" only just, on seed 12. On the four types the teaching rule barely touches (pun_gain < 0.05, so any change
  there can only be propagation) the two changes line up better still, cosine +0.992/+0.999/+0.885. The
  non-uniformity is real and visible per type: on seed 12 MBON07 reads 32 Hz silenced against 28 Hz trained, so
  MBON14's drive explains none of its drop on that seed, which is where the lower 0.858 cosine comes from. Even
  MBON11 falls 30/28/22 -> 12.0/13.0/15.5 Hz from losing MBON14 -- indirectly, through the cells MBON14 does
  drive, since MBON14 makes only +3 synapses onto MBON11 itself. That control (clause (e)) was added after
  measuring and was not registered; it is the one that should have been.
  So the honest claim is that the depression reaches the spikes and then spreads downstream, not that it is
  confined to a compartment.
- **What the valence index does and does not show.** The game charts a spike valence index (each MBON type's mean
  rate times its sign, over the total) beside the MBON14/MBON11/MBON06/MBON07/MBON02 rows; it goes
  -0.03/-0.03/-0.02 -> +0.64/+0.69/+0.70. It is a composition measure, dominated by the loud sign=-1 group going
  silent, and part of its rise is built in by construction: `enable_learning` sets sign=-1 exactly when
  pun_gain > rew_gain while `learn()` cuts each synapse in proportion to pun_gain, so punishment depresses the
  sign=-1 group by definition. Two printed variants show the rest: counting every type equally (each rate over its
  own baseline, so MBON14's 70 Hz cannot dominate) it shifts only -0.03 -> +0.34/+0.44/+0.48, and freezing the
  sign=+1 types at baseline gives +0.70/+0.74/+0.73 -- higher, i.e. the sign=+1 group falling *drags the headline
  index down*. The non-trivial content is that any of it reaches spiking at all, and the size of it. A plain
  concentration change cannot imitate it: on the untrained brain a 30-150 Hz dose ladder gives population totals
  29-269 with an index between -0.23 and +0.02 at every level, and at the dose matched to the trained total
  (90 Hz, within +-15% in 3/3) the index is -0.01/-0.03/+0.02 with MBON14 still the top MBON. That dose control
  rules out concentration and nothing else -- it does **not** rule out MBON14's own downstream drive, which gives
  index +0.56/+0.52/+0.53 untrained against the trained +0.64/+0.69/+0.70. The spill onto an untrained smell is
  partial, as Hige et al. also found: vinegar's MBON14 falls 21/20/26%. Caveats, and they matter. **Which** MBONs
  the rule depresses is this model's own (`mbon_sign` / `pun_gain`, from each MBON's PAM-vs-PPL1 input share:
  MBON14 pun_gain 1.00, MBON11 0.94, MBON06 0.03, MBON02 0.00, MBON07 0.00), **not** Hige's compartment map:
  FlyWire's MBON numbering is not matched to hemibrain compartment names anywhere in this repo, the one exception
  being MBON11. "Seeds 10-12" are three Poisson-noise replicates of ONE brain, not three brains: `enable_learning`
  runs once, and `forget()` resets only the weights, so the wiring and each odour's Kenyon-cell map are identical
  in all three (the fruity/vinegar Jaccard prints 0.051 on every seed). Which synapses get depressed does vary
  with the noise, so 3/3 means "robust to the brain's noise", not "robust across Kenyon-cell maps"; a second KC
  map would be the real replicate and is left undone. And musty settles nothing here: its near-zero Kenyon-cell
  overlap with fruity is CHOSEN (`lab.py:38` picks those receptors for exactly that), so musty is a pre-settled
  case and vinegar is the control that counts. One trap for anyone extending this: `FastBrain.probe()` swaps the
  learned weights for `w0`, so it is blind to learning -- the first pilot read a zero effect that way.
- **With two smells in the air she only learns the louder one -- a PREDICTION OF THIS MODEL, not a replication,
  and you cannot see it in the shipped scenes.** Read the caveats before the numbers. **Overshadowing is not
  established in adult *Drosophila***, and the one larval mixture study points the other way: Chen, Mishra,
  Gläss & Gerber 2017 (Frontiers in Psychology 8:1923, doi:10.3389/fpsyg.2017.01923) trained larvae on binary
  mixtures and found the *minor* component weighted more than linearly. That reading is ours, not theirs: the
  paper never uses the word overshadowing and frames its result as elemental rather than configural processing,
  but a minor component that counts for more than its share is the opposite of one being drowned out. So this is
  a falsifiable prediction of this wiring plus this teaching rule, not a result about flies. **`odor_values()`
  scores each odour against a FIXED Kenyon-cell set, measured once by `probe()` at 80 Hz**, so "musty learned
  -0.01" means *the Kenyon cells that define musty were not depressed*. That is the whole claim; it is not a
  behavioural preference, nothing here gave a fly a choice between two smells, and it is not charted as one. The
  receptor rates (`lab.SMELL_HZ`, 90 Hz at a source) and the teaching signal are **labelled rules**: no taste
  reaches a dopamine cell in this model, so the punishment is handed straight to the plasticity. Seeds are
  Poisson replicates of ONE brain (`enable_learning` runs once, `forget()` resets only the weights), so 3/3 means
  "robust to the brain's noise". What *is* replicated is the mechanism: Lin, Bygrave, de Calignon, Lee &
  Miesenboeck 2014 (Nature Neuroscience 17:559) show the giant APL neuron takes input from the whole Kenyon-cell
  population and inhibits it back, keeping odour codes sparse and decorrelated. v783 has that loop -- APL is 2
  cells, KC->APL +116,878 synapse-equivalents, APL->KC -98,654 over 5,194 edges onto 5,177 Kenyon cells -- and
  what it does to a *mixture* is the new part. Four clauses were registered with falsifiers before anything was
  measured (commit 0990b48); all four PASS. Everything below is from one run of `experiments/overshadow.py`.
  **The result.** Musty 30 Hz alone lights **23** Kenyon cells, and a fruity 90 Hz background leaves **1 of the
  23**. Punished 20 x 50 ms, musty alone reaches -0.13/-0.14/-0.09 and in that mixture **-0.01/-0.01/-0.01 while
  fruity takes -0.82/-0.84/-0.84**. The bridge is countable: of musty's fixed 81-cell probe set, 20/24/18 cells
  spike during training alone and **2/2/2** in the mixture. Clause (b), the control that says there was something
  to lose, is the tight one -- the raw values are -0.132/-0.135/-0.086, so the tightest seed clears its
  registered 0.08 bar by **0.006**, and that margin is the whole of it.
  **Graded, and mostly on the ratio.** Against fruity 90 Hz musty keeps 4% of its own Kenyon cells at musty 30
  (ratio 0.33), 50% at 90 (1.00) and 66% at 150 (1.67); against fruity 150, 4% at musty 30 and 31% at musty 90.
  *Mostly*, not entirely: held at ratio 1.00 the fraction still slides 65% -> 50% -> 45% as the pair goes
  30+30 -> 90+90 -> 150+150 Hz, 20 points over a 5x change in level.
  **It is APL, and silencing APL is not a clean rescue -- that half matters.** With both APL cells silenced the
  mixture gives musty -0.24/-0.24/-0.20, and matched within each condition the fruity background costs musty 92%
  of what it learns alone with APL on and **nothing** with APL off (against an APL-off alone value of
  -0.22/-0.23/-0.20; 33/34/28 of musty's probe cells spike in training against 35/38/29 alone). But silencing APL
  does not hand musty back its own code, it un-sparsens everything: the mixture goes from 264 Kenyon cells on to
  **1,086**, and **vinegar and cva, which are not in the air in any arm, fall to -0.39 and -0.23** (against -0.09
  and -0.06 with APL on). The ordering is what guts the clause: **vinegar, which is in the air in no arm, is
  taught 1.6-1.9x more strongly than the "recovered" musty that is in the air**, and cva about as strongly. So
  APL is *necessary* for the masking, and clause (c) cannot tell a recovery of musty's own code from global
  disinhibition. It passes as registered and the pass is nearly empty.
  **The control the pilot did not run, and the claim survives it.** The masking has to be specific to a *mixture*
  and not to "a second loud input takes the Kenyon-cell budget". The mixture puts 209 x 30 + 290 x 90 = 32,370
  cells x Hz on the receptors; the same total delivered as **more musty** is 154.9 Hz, and at 154.9 Hz **23 of
  musty 30's 23 Kenyon cells survive**, against 1 of 23 under the fruity background -- while lighting *fewer*
  cells overall (166 against the mixture's 264).
  **Where the winner is picked, measured on the channel and not on the population.** A projection-neuron
  population *sum* survives musty's channel being crushed and fruity's boosted by as much, so it cannot locate
  anything; each odour's **own** channel can. Of the ALPN cells musty 30 alone drives in >= 2 of 3 seeds, **32 of
  33 are still on in the mixture (97%), carrying 89.3% of their alone rate**; musty 90, 37 of 40 (92%) at 102.2%;
  fruity 90's own channel 50 of 53 (94%) at 102.0%. Each odour reaches the mushroom body nearly intact while 96%
  of musty's own Kenyon cells go, so the winner is picked at the Kenyon-cell layer. The population sum is printed
  too and **does not reproduce the registered pilot's 90-96%**: it reads 82% (musty 30 + fruity 90) and 90%
  (90 + 90), and leaving the WEDPN auditory family in moves it by at most a point (82% / 89%), so that exclusion
  is not the explanation -- the musty-30 arm is simply below the pilot's range, and no conclusion rests on it.
  **The pair is chosen, and here is the control for that.** `lab.py:38` picks the musty receptors for near-zero
  Kenyon-cell overlap with fruity, so every figure above is for one hand-picked pair -- the same caveat the Hige
  bullet carries. Run the same masking against vinegar, which was *not* chosen for it, at 483.3 Hz on its 54
  receptor cells (the same cells x Hz as the fruity background): musty 30 keeps **2 of its 23** Kenyon cells, so
  the masking generalises past the pair. The learned value does not -- it reads -0.062 rather than -0.009,
  because vinegar's own cells sit inside musty's fixed 81-cell probe set.
  **And in the shipped scenes you cannot see it.** Measured before the screen line shipped: seven of the eight
  scenes can never put two smells on her antennae at once. *Learning test* is one of those seven -- it holds
  both a musty poison and a fruity sugar and still cannot, because the piles are 25 cells apart against a
  `SMELL_RANGE` of 3.0, so **not one of the 1,248 cells she could stand on smells both**. The eighth, *Mixed
  buffet*, is the one that can: over 6 seeds x 1200 chunks of the shipped loop, two smells reach her in 1,059
  chunks of 7,200, lopsided in 524, with the teaching signal on in 453 -- which is when the line shows, 6.3% of
  that scene. **In all 453 the quiet smell is 5.8-22.9 Hz** (median 10, computed over those 453 and not over the
  524), and at 10 Hz musty lights **0** Kenyon cells on its own and trains to +0.00 whether the loud smell is
  there or not. At game distances the quiet smell is not overshadowed, it is down at the Kenyon-cell threshold,
  so the line says which of the two it is showing and only claims the prediction above `OVERSHADOW_MIN_HZ`.
  **That floor is justified by a memory, not by a cell count.** Musty 20 Hz alone lights 8 Kenyon cells, so a
  cell ladder (0 at 10, 1 at 15, 8 at 20, 23 at 30) would have allowed a 20 Hz floor -- but trained alone at
  20 Hz musty reaches only **-0.025/-0.023/-0.023**, under clause (b)'s own 0.08 bar in 3/3, so there is no
  memory there to take. The shipped floor is 30 Hz, and the closest placement a player can make that clears it
  is **poison exactly 3 cells from sugar under her feet** (musty 33.1 Hz against fruity 87.8, ratio 0.377 --
  which is why `OVERSHADOW_RATIO` is 0.40: at 0.35 no integer placement reaches the masking branch at all, and a
  branch that can never fire is the item-28 mistake). There musty alone trains to -0.177/-0.181/-0.165 and in
  the mixture to -0.027/-0.024/-0.018 while fruity takes -0.81/-0.82/-0.82, keeping 3 of the 25 Kenyon cells it
  lights alone. That placement is what the *Drowned out* mission asks for.
  The two odours do **not** share one threshold -- fruity has 290 receptor cells to musty's 209 and lights
  0 / 2 / 7 / 25 Kenyon cells alone at 5 / 10 / 15 / 20 Hz against musty's 0 / 0 / 1 / 8 -- so the quiet branch
  says "down at her threshold" with both ladders in it rather than "none", which would be false whenever fruity
  is the quiet one. Both directions are measured, because the line fires for either odour as the quiet one while
  every `keeps()` denominator is a musty-alone set. At the median shipped pair (10 Hz against 64) the quiet
  smell trains to +0.00 either way while the loud one takes -0.66/-0.64/-0.65 (fruity loud) or -0.76/-0.73/-0.72
  (musty loud); **at the floor** (30 Hz quiet, 90 Hz background) musty keeps 1 of its own 23 cells and trains to
  -0.008/-0.008/-0.012 against -0.132/-0.135/-0.086 alone, and **fruity keeps 10 of its own 82** and trains to
  -0.053/-0.052/-0.055 against -0.222/-0.234/-0.203 alone.
- **An innate smell line the mushroom body cannot touch (DNp32) -- and what it does to her body is UNKNOWN.**
  Read the caveats before the numbers. **What DNp32 does to the body is unknown here**: the ventral nerve cord
  is not in v783, so nothing below the neck can be traced. An earlier version of this bullet said the cell had
  *no traced output*, which was false -- inside the brain its two cells make **1,429 output edges onto 1,374
  distinct cells** of 1,043 types, +2,157 excitatory synapse-equivalents, including 72 `DN*` and 36 `AN_*`
  target types. That changes nothing about the guard rail, because 1,374 targets inside the brain still say
  nothing about behaviour without the cord: everything below is about *an innate odour line* and never about
  avoidance, escape, a turn or any other behaviour. It also **carries no direction** -- musty on the left
  antenna gives L54/R29 and on the right L62/R26, so the bias **leans the same way either way** -- and is 39%
  larger for a smell on the *far* antenna. The rates themselves are not the same (the busier cell reads 54 Hz
  one way and 62 the other, a change a player can make by moving the source); what never reverses is the lean,
  so nothing here says which side a smell came from. The receptor rates are a **labelled rule** (`lab.SMELL_HZ` and the receptor lists in
  lab.py); the wiring is everything downstream of the ORNs. Seeds are Poisson replicates of **one brain**, so
  3/3 means "robust to the brain's noise". And Dolan, Frechter, Bates, Dan, Huoviala, Roberts, Schlegel et al.
  2019 (eLife 8:e43079, doi:10.7554/eLife.43079), the paper this follows for the lateral horn as the
  innate-valence arm, reports ~30% convergence between LH projections and mushroom-body output **at the level
  of neuropils**; what is counted below is single descending neurons, a different question with a different
  denominator, and the two must not be read as one. Three clauses were registered with falsifiers before
  anything was measured (commit 5dc1863); (a) and (c) pass and **(b) fails its own bar**. Everything below is
  from one run of `experiments/dnp32.py`.
  **The wiring.** DNp32 is 2 cells with 6,602 excitatory and -3,064 inhibitory synapse-equivalents in over
  2,653 edges. `LH* -> DNp32` is **+499 over 212 edges**, while `KC* -> DNp32` is **+3 over 3 edges** and
  `MBON* -> DNp32` **+6 over 13**, from families of 5,177 and 96 cells: **the whole mushroom body is 0.1% of
  the synaptic weight on this cell**.
  **The tuning.** 1 s from rest, musty 150 Hz gives the left cell **72/74/75 Hz** and fruity 150 Hz **2/4/3**;
  CO2 L40/41/40, vinegar L14/14/15, cVA and geosmin 0/0/0 on both sides. The receptor counts are the
  opportunity and do not explain the order -- fruity drives 290 ORNs to musty's 209 and gets 3 Hz.
  **"Musty" is really two glomeruli.** Each musty receptor alone at 150 Hz: ORN_VM7d **L52/51/50 R0/0/0**,
  ORN_VM7v L33/34/33 R36/36/35, ORN_DL1 L5/5/5, and ORN_DL5 and ORN_DC1 nothing at all. Drop VM7d and VM7v and
  musty 150 gives **L5/5/2 R0/0/0**, so (a)'s musty-vs-fruity contrast is a 2-glomerulus contrast and the "209
  ORNs" denominator flatters it. The left/right asymmetry hangs on a handful of synapses in **one
  reconstruction**: `VM7d_adPN` makes +26 over 4 edges onto the left cell and +6 over 2 onto the right, while
  the *right* cell takes more excitation overall (+3,750 against +2,852) and still fires less. "One brain"
  means one reconstruction as well as one Poisson draw.
  **(b) fails, and the bar was registered below its instrument's resolution.** Silencing all 5,177 Kenyon cells
  moves the **left** cell by **3.0 Hz** in its worst seed (>= 3 Hz in 1 of 3 seeds) and all 96 MBONs by 3.0 Hz
  (1 of 3); the right cell moves at most 1.0 Hz. Against a registered "< 3 Hz in 3/3" each fails by one spike in
  one seed. **The comparison is paired** -- same seed, same input spike train -- so that 3 Hz is not a redraw,
  and an earlier version of this page argued it away with the spread over six *different* seeds, which is the
  wrong null. KC* and MBON* silenced *together* move the cell **less** (2.0 Hz) than either alone, but that is
  sub-additivity and says nothing on its own: it is routine in a saturating spiking network, and this page's own
  caveat, that a null can hide two cancelling effects, applies to it too. What does say what the 3 Hz is, is the
  paired arm with enough samples (not registered, and labelled so in the file): over **20 seeds x 1 s** the means are
  KC* **+0.85 Hz** (sd 1.95, worst 5.0, >= 3 Hz in 4/20), MBON* +0.60 (4/20) and both +0.20 (2/20) -- while
  **the unlesioned brain alone spans 5.0 Hz (71-76)** over those same seeds, which is the number the clause's
  own falsifier calls "more than".
  **The sham had to be rebuilt, and rebuilt it makes the 1 s effect deterministic.** This page used to call a
  lesion of all **77,530** cells FlyWire labels "optic" a sham "which have no path to DNp32 under a smell".
  That was false twice over, and both halves are now measured in the file: one of those cells (`Sm41`)
  **fires** under musty 150 Hz, at 32 Hz, and an optic type (`MeMe_e13`) has a **direct +1 synapse** onto the
  left DNp32. The old "null" was therefore a small real lesion -- and silencing that **one firing cell alone
  reproduces its whole effect to the decimal** (+0.55 Hz over 20 x 1 s, -0.37 over 6 x 10 s). The sham is now
  the **77,529 optic cells that do not fire in the selection window** -- the 3 seeds x 1 s of the baseline
  read, and nothing wider. **That window is the whole scope of the "1":** over the 20 seeds x 1 s the sham is
  published on, **8** of those 77,529 do fire, and 8 again in each 10 s block. The set is still built
  correctly and DNp32 is still unmoved -- **exactly 0.00 Hz in all 20 paired seeds**, the biggest change
  anywhere in the brain 1.00 Hz, which is **one spike in each of 9 cells of 138,639, in 4 of the 20 seeds** --
  but "optic cells that do not fire under musty" is a claim about that window and nowhere else.
  **What the sham shows is determinism, and that is half of what this page used to claim from it.** Silencing
  cells that emit no spikes gives 0.00 *by construction*, so it cannot reveal an instrument floor either way;
  "not an instrument floor" is withdrawn. The activity-matched control is the `lit` arm, and it is the
  uncomfortable one: **one optic cell with 0 synapses onto DNp32, firing at 32 Hz, moves DNp32 +0.55 Hz --
  65% of KC*'s +0.85 -- while removing 32 spikes/s against the Kenyon family's 2,922.** Per spike removed the
  irrelevant cell is about **60x more effective** than the whole mushroom body. It is reported separately, as
  the small real lesion it is.
  **At 10 s the figures are a bound and not signed estimates.** Over 6 seeds x 10 s the unlesioned span falls
  to 1.6 Hz and the effects collapse with it -- KC* -0.18 Hz (sd 0.35), MBON* -0.20, both +0.23 -- but on a
  **fresh block, seeds 7-12 x 10 s, every sign flips**: KC* +0.18, MBON* +0.22, both -0.15. The null drifts at
  this read length too -- **0.13 Hz as a block mean, 0.8 Hz in its worst single seed** -- because the dark set
  was chosen on 3 seeds x 1 s and 8 of it fire outside that window. So what is published at 10 s is a **bound
  over the pooled 12 seeds -- |effect| <= 0.4 Hz, measured 0.23, with the null inside it** -- and never a
  signed number. The clause's *substance* survives as
  that bound; its *bar* did not survive its own instrument, and the verdict stays FAIL as registered.
  **And the lesion was underpowered twice over.** Under musty 150 only **172 of the 5,177 Kenyon cells fire at
  all** (population mean 0.56 Hz, MBONs 0.89), so there was little to take away; and silencing a family removes
  its *inhibition* onto DNp32 too, so a null can hide two cancelling effects. The machinery does work -- the
  positive controls gut the cell as they should: the 209 musty ORNs silenced gives L0/0/0, the 17 uniglomerular
  musty ALPNs L0/0/0, `M_adPNm3` alone L28/24/26, `LHAV2p1` alone R13/13/13. The 0.1% of synaptic weight above
  is **anatomy**, not the functional test -- a tiny synapse count can still matter functionally.
  **And clause (c) does not settle that either; this page used to say it did, with the logic backwards.**
  Learning in this model lives at the **62,261 KC->MBON synapses**, and **none of them land on DNp32** (both
  measured in the file). Training can reach this cell only *through* the MBONs, and it can only depress those
  synapses, to a floor of 10% of w0 -- so removing MBON drive outright, which is the (b) lesion, is the
  **ceiling of that whole pathway**: +0.60 Hz at 1 s, within 0.22 Hz at 10 s. (c) is a strictly *smaller*
  perturbation of the same pathway, so its passing adds no evidence that (b)'s 13 MBON edges do not matter;
  (b)'s own bound is what says how little they can do.
  **Learning moves her memory and not this line.** 20 x 50 ms of musty with punish=1.0 takes musty's
  `odor_value` from 0.00 to **-0.93/-0.94/-0.93** while DNp32 goes 72/74/75 -> 72/74/76 on the left and
  36/35/35 -> 35/34/35 on the right: **1 Hz** in the worst of six readings. The control the clause needed: the
  same 20 pairings with **reward=1.0** give DNp32 left 75/73/75 while the `odor_value` goes to **+1.00** -- the
  same small drift with the opposite memory, so what drift there is is warm-up, not learning.
  **"LH-driven" is one-sided, and net.** Silencing all 1,227 LH cells leaves L65/65/66 R0/4/2 -- the right cell
  loses **94%** of its rate and the left **11%** -- but that lesion takes away LH *inhibition* onto DNp32 along
  with LH excitation, so neither figure measures how hard the LH pushes. Ranked by measured drive under musty
  150 the two cells disagree: the right is LHAV2p1 (+9,893), the left is **M_adPNm3 (+6,655)** with LHAV2p1
  second and the musty ORNs themselves fourth; ranked by *synapses* the left cell's top input is SLPpm3_P02
  (+178), not LHAV2p1 (+139). Over both cells: **LH +17,016, mushroom body -3, everything else +17,766** --
  the lateral horn is **48.9% of the drive**, nearly half of it against every other family combined, which is
  why the file no longer calls it "a minority".
  **Convergence at DN level is 8 of 90, and that is not Dolan's 30%.** Of the **1,299** cells whose FlyWire
  `super_class` is "descending", 90 take >= 20 synapses from LH* and 39 from MBON*; **8 take both** -- 9% of the
  LH-reached DNs, 7% of the 121 reached by either -- and DNp32 is not one of the 8. An earlier version of this
  bullet said 1,312 / 95 / 37 / 8% / 6%, selecting descending neurons by a **`DN` name prefix**, which adds 25
  cells of 8 types -- including `DN1a`, `DN1pA`, `DN1pB` and `DN1-l`, *the circadian clock cells this repo
  models sleep with* -- and drops 12 of 5, including `MDN`, the moonwalk descending neuron this repo has a
  mission about. On the right set the figures are the pilot's original 90 / 39 / 9%. Both sets are re-measured
  in the same run now, because only the 1,312 used to be.
  **The game side ships a line, measured reachable before it shipped.** *As shipped*, five of the eight scenes
  have no musty source at all, so the line cannot show in them -- but the poison brush (`lab.TOOLS`) paints
  bitter and `lab.ODOR_OF` makes bitter smell musty, so a player can put a musty source, and this line, into
  any scene. In the other three (*Pain zone*, *Mixed buffet*, *Learning test*), over 3 seeds x 1,200 chunks of
  the shipped loop each, DNp32's busier cell -- the quantity the shipped gate actually reads -- reaches 40 Hz
  (`lab.DNP32_HZ`) in **148 of the 1,573 chunks with musty on her antennae and in 0 of the 9,227 with none**;
  that zero is what lets a line about musty be true at this floor -- *within the sensor set the game
  drives*. An earlier version said the floor meant it "cannot fire on anything else", which the
  tuning table above contradicts: **CO2 at 150 Hz gives the left cell 40/41/40**, exactly on the floor.
  `lab.SENSOR_TYPES` never drives CO2, geosmin or cVA, and inside it every non-musty type at 150 Hz *at once*
  reaches only 25 Hz (fruity+vinegar 28). The shipped Hz is also **quantised to 20** -- it comes off one 50 ms
  step, so every value it can print is a multiple of 20, the 40 Hz gate is literally *2 spikes*, and the line
  now prints that spike count beside the rate. At the shipped dose all 10,800 loop chunks land in 0..80; the
  multiple of 20 is the readout, the 0..80 is the dose. The line also tells the player that the Hz is **its
  busier cell under everything reaching it that instant, not musty alone**, and that is in the string on
  screen, not only in a docstring. That caveat is **anatomy** -- 2,653 edges reach the
  cell and most are not olfactory -- and *not* a measured excess. Dose-matched, the 36 chunks at musty 55-66 Hz
  average **51.1 Hz against the ladder's 52.7 Hz** for musty 60 Hz alone from rest, -1.6 Hz. **That is a weak
  test, and it is not "none":** n = 36, sd 13.0 Hz, 95% CI -5.8..+2.7 Hz, so the smallest excess it could have
  found is about **6.1 Hz**. It rules out a large excess and nothing smaller. An earlier version of this page
  inferred an excess from the loop's 80 Hz peak instead, which is 4 spikes in a 50 ms chunk and simply **the
  most seen** in those 10,800 chunks, reached in 3 of the 1,573 with musty on her -- and that inference is
  withdrawn. It is **not a ceiling of the readout**: fastbrain's refractory period is 2.2 ms, so a 50 ms chunk
  has room for about 22 spikes, which would print 440 Hz. ("The quantisation ceiling" is the second
  unjustified word in that sentence's history; "the expected sampling peak" was the first.)
- **Hunger.** Starved flies' sugar neurons respond more and their bitter neurons less
  (Inagaki et al. 2012, 2014). Modelled as input gain.
- **Hungry enough to eat the poison: the wiring grades it, all the way down - and one unmeasured sign removes
  the whole thing. The game change was about WHICH PILE she bites, not whether.** Inagaki, Panse & Anderson
  2014 (Neuron 84:806-820, doi:10.1016/j.neuron.2014.09.032) report that starvation recruits two
  neuromodulatory pathways at different hunger levels, "such that low-risk changes (higher sugar sensitivity)
  precede high-risk changes (lower sensitivity to potentially toxic resources)". The INPUT half of that is the
  rule in the bullet above, which this repo has shipped for a long time; what had never been measured is the
  half DOWNSTREAM of it. `experiments/laced.py` registered four clauses and their falsifiers before measuring
  anything (commit `dde86d4`), then measured (`56cdd29`); `experiments/laced_loop.py` then counted the shipped
  loop.
  **FIRST, WHAT THE GAME CHANGE WAS AND WAS NOT, because this README described it wrongly at first.**
  `lab.py`'s `food_here` comprehension carried `and self.items[p][0] != 'bitter'`, and that was published here
  as a veto that stopped her eating before her brain was consulted. **It was not.** That comprehension is
  built AFTER the brain has run, and `senses()` depends on `contact()`, which the filter never entered, so it
  could not move MN9 even in principle - and `laced_loop.py` measured it rather than arguing it. With the
  filter restored, same seeds, same everything (all bites a run | fraction of laced chunks with MN9 over
  `FEED_HZ`):

  | hunger | 1.00 | 1.00 (block 2) | 0.85 | 0.85 (block 2) | 0.70 | 0.50 | 0.50 (block 2) | 0.20 |
  |---|---|---|---|---|---|---|---|---|
  | **old filter** | 39.5 \| 40.1% | 17.8 \| 47.5% | 13.6 \| 15.3% | 19.9 \| 16.9% | 8.4 \| 4.8% | 3.2 \| 0.0% | 0.1 \| 3.6% | 0.5 \| 0.0% |
  | **shipped** | 40.9 \| 39.2% | 18.4 \| 47.5% | 13.7 \| 15.3% | 21.1 \| 16.4% | 8.4 \| 4.8% | 3.2 \| 0.0% | 0.1 \| 3.6% | 0.5 \| 0.0% |

  **She ate at the same rate before the change, and her mouth did the same thing** - of the sugar beside the
  poison. The filter decided WHICH PILE, and what replaced it decides which pile the other way. So the
  "she bites the poison in N of 16 runs" counts below are a RE-TARGETING and the before/after contrast in them
  is the game's rule, not the wiring's. **The one column that is the wiring's is the MN9 one**, and it is the
  only thing here a player can read as the fly's own decision. What the change buys is that the decision is
  now acted on instead of re-aimed at the safe pile.
  **EVERY BAR IS A BITE FRACTION AND NONE IS IN Hz, and that was fixed in advance rather than found later.** A
  bite is ONE MN9 SPIKE in a 50 ms chunk (2 cells over `CHUNK_MS`, so one spike reads `FEED_HZ` exactly), which
  makes the chunk the game's own unit of eating. Read as a 1 s mean the headline condition is 7-30 Hz with 7 of
  13 seeds over `FEED_HZ` - a coin flip at its own bar - and the SAME RUNS read in the game's own unit never go
  under 48%. Averaging a one-spike threshold across a second destroys the signal.
  **(a) PASS, and it is a positive result.** Driving `World.senses()`' own gain curve at hunger 0.70 / 0.85 /
  1.00, the bite fraction over 5 s on 13 held-out seeds (200-212; the pilot used 7-9) is **8.8% / 28.1% /
  60.8%** against **99.1% on clean sugar**: monotonic, and the ranges are disjoint - the worst hunger-1.00 seed
  read 48% where the best hunger-0.70 seed read 12%. **(b) PASS on both blocks:** `BM_Vib`, `aPhM1`, `ORN_DM1`,
  `JO-FV` and `LB2a-c` at the same 75 Hz beside the same 132 Hz sugar never took the bite fraction under 98%,
  nor did `BM_Vib` spike-matched at 85 Hz, where bitter itself has not once reached 70% on either block
  (a one-sided bound on purpose: the judged block reads 57-60% and the second 48-68%, so the range moves and
  only the gap to the controls does not). 32 sugar cells against 42 bitter,
  so population size cannot be the confound. Not registered and reported anyway: `BM_Vib` at 75 Hz **raises**
  MN9, here by +2 Hz (73 -> 75) against the pilot's ~+10, so it ships as a sign and not a size.
  **(d) IS HALF THE RESULT AND NOT A ROBUSTNESS CHECK.** NOT ONE of the 42 bitter GRNs has a measured
  transmitter - FlyWire predicts serotonin for 26 at mean confidence 0.50 and acetylcholine for 16 - and none of
  the 32 `LB3c` sugar cells has one either, so **both ends of this comparison rest on predicted signs**. Flip
  the bitter GRNs to inhibitory and **the brake does not weaken, IT VANISHES**: 97.1% / 99.0% / 99.6% of chunks
  carry a bite at the same three hungers, against 8.8 / 28.1 / 60.8 published. She eats the poison freely at
  every hunger. The game's own Mind line ships that sentence at the same size as the headline.
  **(c) FAILED on its low arm and the bar did not move.** It required no bite in 8 of 8 runs at hunger <= 0.5 and
  she bit in **7 of 8, and 5 of 8 on a second block**, never above 3% of chunks on either (a one-sided bound:
  block 1 reads 0-3% and block 2 0-2%, so the range moves and only the ceiling is the claim). **THE
  ARBITRATION IS GRADED DOWN TO AT LEAST HUNGER 0.30 AND NEVER GATED OFF ANYWHERE IN THAT RANGE**, where she
  still bit in 1 of 8 runs. At 0.20, 0.10 and 0.00 no run bit at all, and the loop reads 0 of 16 on both blocks
  at 0.20. **That is a bound on a handful of runs, not a refusal** - nothing here separates "never" from
  "rarer than eight runs can see", and an earlier version of this README, of the Mind line and of the `veto`
  mission's text all stated the universal ("there is no hunger at which this wiring refuses outright") one
  sentence away from its own counterexample. Every player-visible string now carries the scoped form.
  **The mechanism is reported, not predicted, so it is not judged.** Bitter makes **0 synapses onto MN9 and 0
  onto CB0553**, MN9's go-cell, so the brake is at least two hops - and it works by **switching MN9's excitatory
  drivers off rather than by inhibiting MN9**: rate-weighted drive onto the busier MN9 cell goes CB0553
  +28,579 -> +8,546, CB0493 +14,815 -> +584, DNge062 +11,787 -> +1,122, DNge080 +6,846 -> +404 while the
  INHIBITORY rows FALL TOO (DNge051 -14,280 -> -8,843, CB0465 -13,680 -> -520), which is the opposite of what a
  brake made of inhibition would do. MN9 itself reads 73 Hz on clean sugar and 14 Hz with poison beside it.
  **In the game**, the filter is gone and `eat_hz >= FEED_HZ` is the gate. `experiments/laced_loop.py` runs the
  REAL loop - `senses()` -> 50 ms of brain -> `World.react` -> `World.step`, with the walking budget, the
  smoothed pain level, `taste_pause`, `hold`, frustration, `gave_up` and `flee_bitter` all live - 16 seeded runs
  a row on two blocks held out from `laced.py`'s (600-615, 700-715). With poison under her and sugar beside it
  she bites the poison in **at least 15 of 16 runs on both blocks at hunger 1.00** (15 and 16), 7 and 9 of 16
  at 0.85, 4 and 5 of 16 at 0.70, **0 and 2 of 16 at 0.50** - the missing floor surviving into the game - and 0
  of 16 on both at 0.20. With hunger left free from 1.00 and every bite feeding back into the gain curve, 15 of
  16 runs and 3.9 poison bites a run. **The ladder is not orderable all the way down:** these two blocks give
  no overlap between any two rungs, but a review block on different seeds read 1 and 1 at hunger 0.70 against 2
  and 3 at 0.50, which swaps the two lowest, so the top against the bottom is established and that pair is not.
  **She is still mostly eating sugar** - about 20 sugar bites to 3 poison ones a run at hunger 1.00 with hunger
  free - and the poison counts are a minority of her meal, not a change of diet.
  **The retreat does not pre-empt the bite:** `if self.eating:`
  returns above the `pain >= PAIN_AVOID` test, `flee_bitter` fired in 16 of 16 runs at every hunger tried, and at
  hunger 1.00 she bit the poison anyway in 15 of 16. They interleave.
  **THE NEGATIVE, and it is half of what the game side learned: POISON ALONE IS NEVER BITTEN.** 0 of 64 seeded
  runs across two hungers and two blocks, with MN9 clearing `FEED_HZ` in **0.00%** of chunks in all of them. That
  is NOT the wiring refusing - without sugar MN9 has no excitatory drive at all, so there is nothing there for
  poison to brake - and the Mind line stays silent in that state rather than inviting the wrong reading. The
  laced state needs BOTH tastes in reach, and the Mind line's gate is `'sugar' in tastes` because **sugar is
  the only thing any of these numbers was measured in.** An earlier gate admitted salt, brine and yeast and
  printed the byte-identical string at them. Measured on 6 held-out seeds (300-305), bite fraction at hunger
  1.00 alone then with poison: sugar 99.2% -> 51.7%, salt 92.0% -> 0.0%, yeast 92.5% -> 1.3%, **brine 0.0% ->
  0.0%** - brine's `LB1e` salt-alarm cells hold MN9 down on their own, so a player on brine and poison was
  reading "that is the brake" about a silence another cell had already produced.
  **A parched fly loses her sips to the poison, and that is not a rare step.** Water beside poison at
  `THIRST_START` does nothing at all (0 of 16 runs, MN9 over the bar in 0.0% of laced chunks), which is why
  water was once excluded by hand - but at thirst 1.00 she bites the poison in **15 of 16 runs**, 4.1 bites a
  run, 43.7% of laced chunks over the bar, and takes 9.2 sips. The line speaks there because she actually bit,
  not because of the taste under her: the last bite of a pile DELETES the pile, so `contact()` cannot be asked
  afterwards. `World.react` records `self.ate` instead, and `python lab.py` pins the deleted-pile case - a
  poison bite with no line at all is the one outcome this whole item exists to prevent, and it shipped broken
  once.
  **Two rules the game cannot launder into wiring.** WHICH pile goes in her mouth is one: nothing in v783 aims a
  proboscis, so `react()` takes the **poison first** among what is in reach, because preferring the safe pile
  is what the deleted filter did. How much that rule is worth is measured, not argued - re-run with the sorted
  key taken out, leaving plain `food_here[0]`: with the poison already under her it barely matters (13 and 15
  of 16 against 15 and 16 at hunger 1.00, **identical** at 0.85 and 0.50, because the poison is the cell under
  her mouth either way), and with SUGAR under her it is nearly all of it (4 and 5 of 16 against **at least 12
  of 16 on every block tried** - 16 and 16 here, 12 and 13 on a review block). An earlier version of this
  README said that arm would read "0 of 16 by construction", **and that was false**: she walks onto the poison
  cell. At hunger 0.50 both blocks read 0 and 2 of 16 either way here, so these blocks cannot separate the
  LOOP's no-floor finding from the ordering rule; a review block did see it move, so that one is unsettled and
  is claimed neither way. `laced.py`'s floor finding in MN9 is untouched - no rule in `react()` can reach MN9.
  The second rule: **nothing here models being poisoned.** A bite of laced food runs through the same branch
  as sugar - same crop, same `HUNGER_PER_BITE`, and it counts toward the `feed` mission - so it **feeds her
  exactly as a sugar bite does**. The Mind line says that in those words.
  **No scene was added, and that is a decision.** Re-measured over **200 seeded layouts per scene** with
  `contact()` itself rather than a distance rule - `feast` scatters its items with stdlib `random`, so a scene
  is a distribution and not a layout - `feast` already puts both tastes on a standable cell in **22 of 200**
  layouts (up to 6 cells) and every other shipped scene in **0 of 200**. The pilot's "0 standable cells in all 8
  scenes, nearest gap 2 in feast" was ONE UNSEEDED DRAW, and a gap was the wrong statistic anyway: `contact()`
  reaches 1, so a cell BETWEEN two items 2 apart tastes both. The poison brush reaches the state in one click in
  any scene. The game side needed a reason to stop filtering, not a new scene.
  Three further caveats carry over. The hunger gain curve and the 150 Hz full-strength drive are **labelled
  rules**; what is wiring is everything after the two receptor rates. Seeds are **Poisson replicates of one
  brain** - one weight set, one sign assignment - so 13 of 13 means robust to this brain's noise and never
  across flies. And the ventral nerve cord is not in v783: MN9 is in the dataset, so "the mouth bites" reads a
  motor neuron, but nothing here claims a swallow, a rejection or any proboscis movement.
- **A full gut switches the mouth off in the sweep, and NEVER IN THE SHIPPED GAME.** Olds & Xu 2014
  (eLife 3:e04402, https://doi.org/10.7554/eLife.04402) changed the activity of adult flies' posterior enteric
  neurons and moved food intake about sixfold; knocking the mechanosensory channel PPK1 down in those cells raised
  intake and re-expressing wild-type PPK1 in the same cells rescued it. **Five caveats come before every number,
  and the fifth is a negative result this project shipped a false sentence over for a while.**
  (1) Matching FlyWire's enteric group to that paper's PENs is BY ANATOMY AND NOT SHOWN: ENS1-5 are the 79 enteric
  sensory cells entering on the pharyngeal nerve (ENS1 10, ENS2 10, ENS3 29, ENS4 12, ENS5 18, all super_class
  sensory, cell_class unknown_sensory, nerve PhN), while the paper's are a subset defined by a driver line.
  (2) How full the crop is is A LABELLED RULE this game invents, like `SMELL_HZ` or SAG's 40 Hz: a bite fills
  1/160 of it, it empties at 1/800 a 50 ms chunk, and it drives all 79 cells at 150 Hz x crop squared (squared
  because a stretch receptor reports distension). `CROP_BITES`, `CROP_EMPTY` and the quadratic are UNANCHORED
  CALIBRATION CHOICES - rules, not wiring - set against how a meal should feel and against nothing in the paper
  or the connectome. (3) NO ENS CELL HAS A MEASURED TRANSMITTER (`known_nt` empty for all 79); 73 of them are
  excitatory only because the published file predicts a monoamine, and the confidences the file reports, 0.34-0.84
  mean 0.56, are over all 79 cells, not over those 73 - and **with every ENS output made inhibitory instead the
  brake is GONE**: MN9 reads 64/64/66 Hz at 150 Hz of gut rather than 0/0/0, and the whole sweep is flat
  (55/72/54 at ENS 0 through 64/64/66 at 150). (4) Seeds are Poisson replicates of one brain, not three flies.
  **(5) THE BRAKE IS UNREACHABLE IN PLAY.** It is real in the sweep - clause (a) below passes 3/3 and MN9 reads
  0/0/0 at 150 Hz of gut - but the sweep needs 60 Hz of it, a crop of 0.632, and ONE PILE IS `FOOD_UNITS`
  = 80 bites against `CROP_BITES` = 2 x `FOOD_UNITS`, so a whole pile eaten straight through reaches crop 0.5,
  37.5 Hz - and only **24.0 Hz in play**, because the crop decays on eating chunks too and a bite NETS
  `1/CROP_BITES - CROP_EMPTY` = 1/200 of a crop, not 1/160. With that decay it takes about 127 continuous bites -
  more than one pile - to reach 0.63. Over all eight shipped
  scenes x 3 seeds x 1,200 chunks the fullest crop she ever gets to is 52% (40.4 Hz, the `learn` scene - and on
  only ONE of its three seeds; on the other two she never ate), so it never once reaches the dose that brakes
  and **is the cause of 0 of her stops**. HOW CLOSE IT COMES, since "unreachable" owes a margin, and WHICH FLOOR
  YOU PUT THE FOOD ON DECIDES IT: an endless pile on `feast` reaches **crop 54.5% = 44.6 Hz**, the closest
  anything gets - 15.4 Hz short, about 19 net bites, **26% under the gate**. The same endless pile on `roam`, an
  EMPTY floor, peaks LOWER at 47.3% (33.5 Hz), because she sates in ~160 chunks and the crop then decays while
  she is not biting - so the empty floor is NOT the worst case, and an earlier draft of this section published
  its 33.5 Hz as though it were. The causal form fires in 0 chunks of either. THE GAP BETWEEN 0.5 AND 0.632 IS A CONSEQUENCE OF THAT
  ARBITRARY `CROP_BITES`, NOT A FACT ABOUT FLIES, and the fix was NOT to retune it: a constant moved to make a
  sentence land is a fitted claim.
  Everything after the ENS cells is wiring. ENS makes **0 direct synapses onto MN9** (948 cells one hop out, -759
  signed synapse-equivalents onto MN9 over two hops); the route the measured drive ranking finds is three hops,
  ENS -> CB0219 (+224 synapses) -> CB0553 (-47), MN9's go-cell (+900 onto it - not its biggest excitatory input
  by synapses, DNge062's +1,209 is, but by far its biggest excitatory DRIVE on a meal). **CB0022 is NOT on
  that route** and this README used to say it was: ENS's direct synapses onto CB0022 are **net -16, INHIBITORY**,
  so the gut cannot be driving it up through that edge. It does rise, 0/0/0 -> 80/81/77 Hz, and ranked by the
  change in measured drive onto it the biggest term is CB0874 +23,411 against ENS's own -425 (ENS2) and +158
  (ENS3) - so CB0022's rise is real, it carries part of the brake, and it is NOT explained by a direct ENS edge.
  Under gut drive both become the dominant inhibitory drive onto CB0553 (-3,729 and -2,760, against DNge031
  -5,533 with the gut off). `experiments/gut.py` registered four clauses before measuring anything (commit
  `d001425`, byte-identical since) and judged them on held-out seeds 7-9, 1 s from rest, beside the game's own
  106 Hz sugar, MN9 = its busier cell. **(a) PASS:** MN9 68/62/59 Hz with the gut
  off, 0/0/0 at ENS 150 Hz, and CB0553 57/54/48 -> 0/0/0 with it. The sweep: ENS 15 Hz 58/59/47, 30 Hz 39/45/42,
  45 Hz 6/27/24, 60 Hz 4/1/1, 90 and 150 Hz 0/0/0. **(b) FAIL as registered, not falsified:** the bar was MN9
  >= 30 at ENS 30 (met) and <= 20 at ENS 45 in 3/3, and two seeds read 27 and 24. The falsifiers are nowhere near
  (the sweep moves MN9 by 100%, and ENS 45 is an intermediate point within 10 Hz of FEED_HZ), but over 13 draws
  that condition spans 6-32 Hz, sd 6.5, so a 20 Hz bar there is inside its own noise. The bar did not move.
  **(c) FAIL as registered, not falsified, on one seed of one control:** four other sensory families at the same
  150 Hz beside the same sugar give aPhM1 (25 cells) 43/35/48, BM_Vib (37) 57/52/64, ORN_DM1 (68) 48/53/50 and
  JO-FV (166, not the 170 the registration said) 59/59/66, against a >= 40 bar; the falsifier was a drop below
  FEED_HZ and no control draw in either seed block goes under it - 35 Hz is the lowest. The 13-draw aPhM1 block
  (35-54 Hz) is NOT an independent confirmation of that floor: it CONTAINS the three judged draws, so its
  minimum is the same draw. So it is not a spike count - but aPhM1, the SMALLEST control and
  a pharyngeal one, costs MN9 **24-33% of its rate depending on the seed block** (33% on seeds 7-9, 24% on seeds
  10-19, 26% pooled; this README used to publish the 33% alone), and "nothing else touches the mouth" would be
  false. **(d) PASS:** with the gut at 150 Hz a looming shadow still gives DNp01 168/172/170 -> 173/169/170 and
  poison gives the bitter DN DNp42 32/30/33 -> 31/34/32. At the game's own bitter rate (98 Hz) the same pair reads
  12/9/12 -> 10/12/10, which misses the same 15% bar by three spikes on these three seeds - **but that is seed
  noise and this README used to publish it as a fact ("would FAIL")**: on seeds 10-19 the same pair reads
  10/12/10/13/12/10/12/10/8/11 -> 11/11/10/12/12/8/11/9/10/12 and 8 of those 10 clear the bar
  (only seeds 15 and 18 miss). 15% of a 9-12 Hz
  reading is one spike.
  The judged row is the 150 Hz one because the bar was written against a 150 Hz pilot.
  Also measured, none of it registered: the brake is not spread evenly - ENS5 alone (18 cells) gives 1/0/0,
  ENS4 (12) 12/24/19 and **ENS1 (10) 31/15/27** - the row this README's five-row subgroup list left out while
  publishing the other four, and one of whose three seeds is already under FEED_HZ on its own. **This README
  does not rank ENS1 against ENS4**: their means are 24.3 and 18.3 Hz, 6 Hz apart against a condition sd of
  6.5, so which of the two brakes harder is inside the noise, and a review block run on fresh seeds put them
  the other way round. Only ENS5 is clearly the strongest of the five. ENS2 and ENS3, the two it did publish as weak, are the weak ones: they barely move MN9 at all
  (53/59/58 and 63/69/58 against a 68/62/59 baseline). Silencing CB0219 + CB0022 rescues the meal where the brake is not
  saturated (ENS 45 Hz 6/27/24 -> 32/45/40, ENS 60 Hz 4/1/1 -> 10/24/28) but not at 150 Hz, where MN9 stays at
  0/0/0 without them. **The three-wiring control is uninformative by construction and is published as such:** the
  result is identical under `published`, `il3LN6` and `all` (68/62/59 -> 0/0/0 in each), but of the 2,919 cells the
  `all` fix flips, **0 are any of the 87 cells on that route** (the 79 ENS, CB0219, CB0022, CB0553, MN9) and only
  8 of the 1,744 that synapse onto it are flipped - so it could not have come out any other way, and is not evidence. The
  gut also drives DNp65 and DNpe036 from 0 to about 100 Hz; neither has a published function and the ventral nerve
  cord is not in v783, so they are charted as readouts and nothing here says what they do.
  **In the game**, a 'gut (ENS)' chart row and a Mind line show it, and the line has TWO FORMS: over
  `GUT_BRAKE_HZ` (60 Hz, the lowest rate in the sweep that takes MN9 under FEED_HZ on EVERY draw) it may say the
  gut shut the mouth; under it, which is every chunk the shipped game can reach, it reports the crop and the rate and says
  plainly that this is NOT what stopped her. It has to: `eat < FEED_HZ` is two MN9 cells over a 50 ms chunk, so
  one spike already reads FEED_HZ and "under it" means EXACTLY ZERO SPIKES, which satiety, a shadow and noise
  all produce. A bitter taste does too, but never where this line can see it: the gate it ships behind drops out
  on poison, so the shipped string does not offer it as an alternative. The dose in the game's own units (1 s from rest, beside its 106 Hz sugar, bites
  taken BACK TO BACK with the decay ignored, so these overstate what the same bite count does in play): 20 bites
  = 2.3 Hz of gut and MN9 54/56/58, 40 bites 9.4 Hz and 57/55/60, 60 bites 21.1 Hz and 43/51/51, 80 bites (ONE
  WHOLE PILE) 37.5 Hz and 27/35/35, 100 bites 58.6 Hz and 4/4/4, 120 bites 84.4 Hz and 0/0/0. With the decay
  running during the meal, as it does in play, a bite is worth `1/CROP_BITES - CROP_EMPTY` = 1/200 of a crop, so
  the same bite counts are 20 bites 1.5 Hz, 40 bites 6.0, one whole pile 24.0, 110 bites 45.4 and **127 bites
  60.5 - the first point over `GUT_BRAKE_HZ`**, which is more than one and a half piles. **`GUT_BRAKE_HZ` was 45 Hz and a review moved it to 60**, which is worth saying
  plainly because it is the same error this section is full of corrections for. 45 was the lowest sweep rate
  whose MN9 **mean** fell under FEED_HZ (6/27/24, mean 19) - and that mean does not survive this file's own
  13-draw block of the identical condition, which reads 6-32 Hz, **mean 20.3, ABOVE FEED_HZ**. A mean that flips
  with the seed block cannot gate a per-chunk sentence. 60 Hz (4/1/1) is under FEED_HZ on every draw and nowhere
  near the bar, so the causal form is now HARDER to earn - the only direction a disputed threshold should move -
  and the negative finding never depended on the choice, because the crop reaches neither. **That ladder is also
  not monotonic** - MN9's mean reads 63/56/57/48 over the first
  four rungs - so it is a dose RANGE and not a dose-response curve; 1 Hz is one spike from two cells and the sd
  of these conditions is 6.5 Hz.
  Counted over all eight scenes x 3 seeds x 1,200 chunks of the real loop, as items 28-30 require: the line fires
  in 1,371 of 28,800 chunks, 25% of the 5,459 with food under her, **and its causal form fires in 0 of them**.
  WHICH OF THOSE CONTROLS ARE REAL: only `frustrate` - 2,768 chunks with food under her, 0 bites, 0 lines, so the
  gate is live and stays silent. `roam`, `obstacles` and `pain` have **zero** chunks with food under her at all,
  so their 0s are vacuous, and the 910 chunks with her mouth shut on food and an EMPTY crop are disjoint from the
  gate by construction (it needs a crop, they have none) - this README used to publish both as if they were
  evidence. The one that is not vacuous: 20 chunks hold a crop too thin to report (5.8% or less, the 46 chunks of
  decay at the end of a meal) where the old bare-`if w.crop` gate printed "its crop is 0% full ... 0 Hz ... it
  stops because the wiring says stop" and the new one says nothing.
  She still eats herself full: on an endless pile hunger passes under 0.25 by chunk 153-164, against 114-128 with
  the crop held at 0, and the 'Full up' mission still completes in `sim.py`.
  **One undisclosed side effect, now disclosed:** `lab.py` does `SENSOR_TYPES += ENS` at import time, and
  `live_start`'s target array decides the order of every Poisson draw, so adding a type moves per-build figures
  all over the repo. It is why `sim.py`'s MBON band was re-pinned (NOT because feeding changed: taking the ENS
  cells back out of `live_start` moves those rows 75.8 -> 68.3, 21.7 -> 16.7, 27.5 -> 34.2 on their own) and why
  mbon06's player-facing figure has read 10, then 8, then 17 across merges. No rule changed with any of it.
- **Thirst.** Water drives Shiu et al.'s 18 water taste neurons (all on one side), not FlyWire's LB3a type.
  Thirst is a rule: it sets their input at 150 Hz x (0.3 + 1.4 x thirst), 45 Hz quenched to 255 Hz parched.
  Drinking is the wiring: they reach the feeding neuron MN9 only above about 190 Hz
  (`experiments/thirst.py`, 3 seeds, 1 s: MN9 0 Hz at thirst 0, 5 at 0.5, 53 at 1 (64, 46, 49), 9 with bitter
  added). Two caveats. 7 of the 18 are LB3c, so they are also in the sugar group, and most of the drive comes
  through them: alone, the 11 LB3a give MN9 0.3 Hz and the 7 LB3c 12 Hz at 250 Hz, together 51. And driving the
  other side's water cells too halves MN9, because the other side's LB3a recruit inhibition. Thirst also dims
  sugar (x (1 - 0.4 x thirst)), after the ISN switch of Jourjine et al. 2016; that too is a rule, because in this
  wiring the ISNs reach MN9 at -13 synapses over two steps and slightly raise water's MN9 instead.
- **Humidity.** Moist and dry patches are felt per antenna like heat: moist drives the moist cells (HRN_VP5,
  Ir68a), dry the dry cells (HRN_VP4, Ir40a) (Knecht et al. 2017), both at up to 150 Hz like heat; that rate is a
  rule. The rest is wiring (`experiments/humidity.py`, 3 seeds, 1 s, input from the game's World). In the game a damp
  patch beside its left antenna (VP5 117 Hz that side) gives DNb05 L 73-77 / R 0 Hz, beside the right L 0 / R 76-81;
  standing on it (75 Hz both sides) 50-60 Hz both. Dry alone reaches DNb05 only weakly (15-35 Hz on its side). DNb05
  is not a humidity cell: its biggest input is visual (LPLC4), and heat beside it (VP2 117 Hz) drives it 88-95 Hz.
  COLD drives it harder still: at 150 Hz on both antennae the cold receptors (TRN_VP3a/b) give DNb05 109.1 +- 3.8 Hz
  against heat (TRN_VP2) 99.1 +- 4.7 and moist (HRN_VP5) 91.0 +- 2.1 (the same `experiments/humidity.py`, its last
  panel: busiest cell, 8 seeds, 1 s from rest; dry 18.1 +- 7.4). Not a cell-count artefact: VP3a alone is 7 cells,
  exactly VP2's count, and still gives 105.4 +- 3.8. So the chart's
  "heat/humidity" row is a THREE-way confound - heat, cold and damp all read out on the one cell - and vision
  reaches it too. DNp44 barely fires at game rates (0-5 Hz, left
  cell only), so the prediction that it reaches 10 Hz in play failed. Only at the pilot's dose (VP5 250 Hz both sides, not the game's) does it reach L 18-21 / R 9-10 Hz; the
  left-right difference is in the wiring (connectome counts, checked once, not printed by the script: 9 left vs 7 right
  VP5 receptors; VP5+Z_adPN makes 97 vs 69 synapses onto DNp44). At that dose, adding dry air (VP4 150 Hz) silences it (0 Hz in all 3 seeds), because the dry PNs onto DNp44 (VP4_vPN,
  VP4+_vPN) are GABAergic here (Marin et al. 2020 did not give a sign). Nothing reaches the legs: DNa02 stays under
  20 Hz (17 at most, one seed, dry beside it), below TURN_HZ, so it does not seek or avoid damp air. Dry air does not
  reach thirst either (MN9, ISN and BiT 0 Hz in every condition); thirst rising twice as fast where dry outweighs
  moist is an added rule.
- **Ocelli.** The three ocelli on top of its head (Dorkenwald et al. 2024: 273 ocellar receptors, and DNp28, one per
  lateral ocellus) have no camera of their own: each lateral ocellus is the mean of its side's compound-eye facets more
  than 30 degrees above the horizon, the median one the same of both eyes, ahead. The input is a rule, and a deliberate
  double inversion: real ocellar receptors depolarise to light and inhibit the L-neurons with histamine, so the
  L-neurons and DNp28 fire at light-off (Hu, Reichert & Stark 1978; Simmons 2002); the model makes 262 of the 273
  receptors excitatory, so here dimming drives them, and DNp28 still fires at light-off, the real sign. The drive is an
  ocellus's darkening against its own ~1 s running mean, (mean - light) / (mean + 0.1), times 150 Hz; the 0.1 dark
  floor is a calibration knob that lets a steady black view fade like any other, at a cost: in dim scenes the
  response follows contrast, not Weber's law (0.1 to 0 gives half drive). The rest is wiring
  (`experiments/ocelli.py`, 3 seeds, the game's facet bytes through `sim.Ocelli`). A shadow over its left dorsal field
  (grey 0.5 to 0.1; receptors L/R/median 81/1/36 Hz over the first second) gives DNp28 L 74-76 / R 0 Hz, over the
  right R 90 / L 0; dimming everything gives 75-78 / 91-92. The same darkness held for 5 s is adapted away (receptors
  3 Hz, DNp28 0), black held for 5 s nearly so (receptors 8 Hz, DNp28 L 0 / R 1-3), and grey gives 0. DNp28 moves
  nothing. DNp28 L makes 476 output synapses in the brain, all excitatory; DNp28 R makes 71, all inhibitory in the
  model, though FlyWire's published transmitter (known_nt) for both is acetylcholine: the published model's sign for
  DNp28 R disagrees with it, and only the "all" wiring correction flips it (the game uses il3LN6). Neither lands directly
  on DNa02, DNp01, MDN, DNp09, DNp15 or MN9 (DNp28 L gives DNb01 16 synapses); weak two-step routes exist (e.g. DNp28 L
  +2 onto CB0415, which gives DNa02 +67), but all seven of those cells stay at 0 Hz in every condition. Its real targets
  are the neck, wing and haltere motor centres in the nerve cord, which the model lacks. So the game only shows it (two
  DNp28 readouts and a Mind line). In play the ocelli see the same facet stream as the eyes, so they work only with the
  eyes open; with them closed they adapt to the last picture, so reopening gives one transient. Walking under furniture
  dims them, but the scare shadow, a disc on the floor below it, does not. Untested in Godot here. It costs ~10-20 us
  per 50 ms step.
- **Bitter recoil.** In this model's wiring, bitter taste (LB1a-d) drives three descending neurons, DNp42, DNge067
  and DNpe007, which sugar, salt and water never drive. That is the model's own finding, not a published one: real
  bitter neurons feed several second-order pathways (Deere et al. 2023, eLife), and a FlyWire taste-circuit study
  (Walker, Pena-Garcia & Devineni 2025, Sci Rep) reports broad cross-modal inhibitory connections but does not name these
  DNs. The taste rates are the game's rule (`experiments/bitter_dn.py`, 3 seeds, 1 s from rest). Bitter at 150 Hz on both sides gives DNp42 L 23-25 / R 30 Hz,
  DNge067 41-44, DNpe007 L 34-36 / R 59-62; sugar, salt (LB3b) or water alone (in-game rates or 150 Hz) give all three 0, and
  adding sugar at 150 Hz does not dim it (DNp42 26-32). One side only: left bitter gives DNp42 L 10-12 / R 0, right
  L 0 / R 7-15. In play the prediction fails: bitter is felt at 150 x (1 - 0.5 x hunger) Hz, so at the starting hunger
  (0.7, 98 Hz) DNp42 fires only 1-6 Hz (DNge067 18-24, DNpe007 up to 43), at hunger 1 (75 Hz) 0-1, and only a full fly
  (hunger 0, 150 Hz) reaches 13-24. At game rates adding sugar drops DNp42 to 0-1 Hz while DNge067 rises to 27-29.
  That suppression is spread over 3+ hops: sugar GRNs have no 1- or 2-hop inhibitory path to DNp42 (LB3c -> DNp42 0
  synapses); sugar (LB3c, 158 synapses) drives CB0070, which inhibits AVLP445 (-24), bitter's main relay to DNp42
  (bitter GRNs -> AVLP445 133, AVLP445 -> DNp42 345), but silencing CB0070 only restores DNp42 to 0-2 Hz. Bitter at
  150 Hz overrides it, in line with the cross-modal inhibition Walker et al. describe. The in-game "bitter DN (DNp42)"
  row is the mean of its 2 cells over each 50 ms step, so at hunger 0.7 it reads mostly 0 with an occasional 10 or so;
  bitter alone is also tasted only ~0.2 s before it walks off. The Mind line shows while bitter is tasted and DNp42
  fired in the last ~0.5 s. MDN, DNp09 and DNa02 stay 0 at 150 Hz (DNa02 up to 14 with bitter alone at game rates,
  33 with sugar and bitter, far below TURN_HZ 60): the wiring makes no retreat.
  What these DNs make the body do is unknown and the model has no nerve cord, so the game only shows DNp42 (a command
  row and a Mind line); there is no proboscis flinch, since bitter already keeps it folded.
- **Aimed grooming: four head-bristle classes separate into four descending channels, and inside the brain -
  which is all v783 contains - touch reaches neither MDN nor DNa02.** The ventral nerve cord is not in this
  dataset, so what any descending neuron does to the legs cannot be read here at all, and nothing below says
  it can. Seeds et al. 2014 (eLife 3:e02951) found the cleaning movements run in a fixed order because the
  earlier ones suppress the later ones; Eichler et al. 2024 (eLife 12:RP87602) mapped the head's
  mechanosensors at synaptic resolution **in FAFB, the same EM volume FlyWire segments** - that map and this
  connectome are reconstructions of the same individual animal, which is provenance this project gets almost
  nowhere else. In the wiring, four bristle classes reach a descending neuron in ONE synapse (ipsilateral /
  contralateral, signed synapse-equivalents: BM_InOm -> DNg84 +2,763/+1, BM_Ant -> DNg15 +658/+1,075, BM_Hau
  -> DNge067 +323/+157, BM_Taste -> DNge036 +1,586/+49), and at 150 Hz each class puts a different channel on
  top - DNg15, **DNge132**, DNge067, DNge036, which is not the same list, because BM_InOm's busiest channel is
  DNge132 and not the DNg84 its strongest single synapse goes to. **None of those DNs has a published
  function** - they are readouts, like DNp32 and DNa11, and nothing in the game says what they do. The side is
  kept where the wiring keeps it and NOT otherwise: eye bristles on the left give the left DNg84 213/214/213
  Hz and the right 0/0/0, but antennal bristles on the left give the *contralateral* DNg15 113/112/112 against
  68/74/67 on the near side, exactly as +658 ipsi / +1,075 contra predicts (`experiments/groom.py`, held-out
  seeds 7-9, 1 s from rest, every figure below bounded over a second block of 10 and, for the one verdict that
  inverts, a third of 13). **One registered clause failed as written and a second passed under the wrong
  name; both are reported rather than reworded.** (d), the spike-matched control, reads 103/99/82% of the
  undisturbed antennal channel against an 85% bar and **fails as registered** - but on held-out seeds 50-52
  the same arm under the same rule reads 93/90/97% and passes, so the verdict is a coin flip at the bar and
  what ships is the 26-draw bound, 79-117% (3 of 26 under it). The bar was not moved. (c) passed its bar -
  adding eye bristles to antennal drive cuts the antennal channel *on that side* by 82-99% over 13 draws -
  but **it is not Seeds' hierarchy, it is population size**, and the file's own dose curve rules the other
  reading out: 8 random eye-bristle subsets at each size, read on all 13 seeds, **the per-draw means taken
  within each seed block and every entry the bound over all of them** - cut -2..+10% of the channel at 5 cells,
  -3..+10% at 6, -1..+9% at 18, +1..+15% at 27, +4..+20% at 35, +20..+33% at 72, +29..+38% at 100, +56..+75% at
  200, +86..+95% at 400 and +89..+95% at all 555 (that last is **one draw - the whole population, read on each
  block** - not a spread over subsets; there is only one way to take all 555). **The shape is what reproduces:
  a floor, then a rise in N.** A bound over 8 draws is **not a confidence interval** - the subsets are
  independent but the readings share a seed block and a denominator, so a tight bound says "which cells you
  pick barely matters", never "the cut is real". So the five matched counts - and the two sizes the 400-vs-555
  claim rests on - are replicated on **fresh subsets, a third block of 13 seeds and their own denominator**,
  held out on all three axes at once, and that replication **retracted this README's
  own last correction.** "The sub-72 values each flip sign on a fresh block, so the whole low half is within
  noise of zero" was itself a 3-seed reading - but the fix only reaches **as far as 27**: from 27 cells up
  every bound is wholly above zero on every block and on fresh subsets, so the cut there is a **small real
  cut**, while at 18 it is -1..+9% and reaches zero as soon as the subsets are redrawn, and 5-6 is nothing.
  "400 already does what all 555 do" stays retracted the other way round, but **the published bound does not
  separate them and that is said first**: at this resolution 400 is +86..+95% and 555 is +89..+95%, which
  overlap almost completely, and 555's width is not subset variation at all - there is one way to take the
  whole population, so it is block-to-block noise on a single draw. The separation rests on **three readings
  out of four, of which two are independent** - the pooled 13 *contains* the 10-seed sub-block, so those are
  one family and not two votes - each with both sides averaged the same way: pooled over 13 seeds 400 +87..+91% against 555
  +94%, on the 10-seed sub-block +86..+90% against +95%, and on fresh subsets × seeds 50-62 +86..+91% against
  +94%. The fourth, the 3-seed sub-block, does **not** separate them (400 +89..+95% against 555's +89%), and a
  draw-mean over 3 seeds carries about twice the sampling error of one over 10 - so what the claim is kept on
  is **two independent agreements and one dissent from the smallest block**, and not on the bound. Also worth reading off the table: the **width** of these bounds is
  mostly seed block and not subset choice (at 35 cells the 3-seed draw-means give +6..+20% where the 10-seed
  ones give +4.4..+10.9%, so the top of the published +4..+20% comes from the smallest block). At each cell
  count one of the five other classes actually has, a matched eye subset **overlaps** that class's own range
  rather than beating it at the four classes that *cut* the channel - BM_Vib *raises* it by half as much
  again, so a matched eye subset is of course below it and that comparison carries nothing. Read like for
  like, against the class's own 13-seed mean, the eye draws sit above it 8 of 8 times for BM_Hau, 3 of 8 for
  BM_vOcci_vPoOr and 0 of 8 for the other three - and above means the eye subset suppresses **less**, so the
  population-size reading is strengthened either way. Drive
  the same 555 cells at 63.7 Hz - the rate at which they lay BM_Ant's own +624
  synapse-equivalents of drive onto CB0443, the inhibitory cell the suppression lands on - and the channel comes back to 21-47%
  instead of the 1-18% over 13 draws that the full 555 leave. Per cell their path to CB0443 is +1.32 synapses against the antennal bristles' +15.22;
  they win the total (+1,470 to +624) only by being 27 times as many. **Seeds' hierarchy is neither confirmed
  nor refuted here**: it motivated the clause and is not the result of it. The one-sidedness is two mechanisms
  and not one - the near DNg15 is inhibited through CB0443 while **the far one is directly excited**
  (BM_InOm -> DNg15 is +10 ipsilateral and +1,045 contralateral, the only class with a thousand synapses onto
  DNg15 and effectively none of them near-side), which is why the contralateral channel *rises* 40-50% and
  why BM_Vib (+523/+882 onto DNg15) raises it instead of cutting it. **And the negative finding: the game's
  "backing off an obstacle" is a rule, not the brain.** `lab.TOUCH` at 150 Hz, either side or both, leaves
  MDN at exactly 0 Hz and the DNa02 left-right difference at 31 Hz at worst against gates of 30 and 60; all
  15 bristle types at once reach MDN 10-16 Hz over 13 draws; and the two-hop route through DNge132 is +19
  synapses over 6 edges and carries nothing even with DNge132 held at twice the rate the bristles drive it
  to. The rule reads the bristles' *own* rate (`touch_hz >= TOUCH_HZ`), which is a real measured sensory
  rate, so what is scripted is the step from afferent to action. Again: that is touch not reaching MDN or
  DNa02 **inside the brain**, and says nothing about a real fly's cord.
- **Salt both ways.** Real flies eat low salt and refuse high salt: low salt excites sweet GRNs (Gr64f, plus weak
  IR94e), high salt also excites bitter (Gr66a) and Ppk23-glut GRNs, the VGlut+ taste cells, and switching Ppk23-glut
  on cuts feeding in salt-fed flies (Jaeger et al. 2018, eLife 7:e37167,
  https://pmc.ncbi.nlm.nih.gov/articles/PMC6181562/). The game used to drive LB3d for salt: FlyWire labels it
  `high_salt/heavy_metal`, yet through the wiring it is MN9's strongest taste driver (81-84 Hz at 150), so the fly
  loved any salt. Now 'salt' drives LB3b (25 cells, `sugar/low_salt`) and 'brine' (strong salt) adds LB1e (23 cells,
  the only GRN class FlyWire's sub-class labels `glutamate`, our Ppk23-glut candidate); LB3d is unused. Both are felt at 150 Hz, scaled
  only by frustration (no hunger rule). `experiments/salt.py` (3 seeds, 1 s from rest): low salt gives MN9 32/46/46 Hz,
  high salt 0/0/0, LB1e alone 0; sugar (LB3c 150) 72-78 drops to 54-62 with LB1e at 75 and to 31-42 with LB1e at 150
  (-49%). In the game the same numbers hold (salt 32-46, eats; brine 0, refuses), and sugar beside brine falls from
  54-66 to 11-12 Hz, below FEED_HZ 20, so it will not eat there either. None of these GRNs synapse on MN9 directly. Brine counts
  as punishment for the teaching rule, salt as reward; a 'salt alarm' (LB1e) row and a Mind line show it. Limits: LB1e
  as Ppk23-glut is a guess from that label, and FlyWire's synapse-based transmitter prediction says acetylcholine
  (22 of 23 cells), so in the model LB1e excites and its veto runs through downstream inhibition, not its own
  glutamate; brine leaves out the bitter cells (20 Hz of bitter on top of low salt already gives MN9 0-2 Hz, so they
  would hide LB1e's part); salt deprivation, which in real flies removes Ppk23-glut's
  effect, is not modelled; and valence.py's pleasure circuits were built with LB3d as salt and are not rebuilt.
- **Yeast and protein hunger.** Real flies seek yeast for protein. Steck et al. 2018 (eLife 7:e31625,
  https://pmc.ncbi.nlm.nih.gov/articles/PMC5812714): "taste peg GRNs are specifically required to sustain yeast
  feeding", while "sensillar GRNs ... mediate feeding initiation", and after amino-acid deprivation "the response of
  yeast GRNs, but not sweet GRNs, is enhanced". 'Yeast' drives LB3c at 30 Hz (its sugar part) plus the taste pegs,
  claw_tpGRN (60 cells) and dorsal_tpGRN (11), at 40 + 40 x protein hunger Hz. Protein hunger rises over about 8 minutes
  and falls with each yeast bite (Protein meter and chart row); yeast counts as reward for the teaching rule; a 'taste
  pegs' row and a Mind line show it. `experiments/yeast.py` (3 seeds, 1 s from rest, MN9): weak sugar (LB3c 60) gives
  22/12/21 Hz, with pegs 60 47/54/53 (2.1x, 4.5x, 2.5x: PASS, >= 1.8x predicted). That test is not specific to the
  pegs: MN9 sums appetitive input near threshold, so LB3b 60 (2.1/3.6/2.5x), a bit more sugar (LB3c 75 alone,
  2.1/3.1/2.1x) and spike-count-matched water (237 Hz per cell) (3.2/4.5/3.4x) pass it too, while non-appetitive TPMN1/2 60 (0.9/1.6/0.8x) and
  LB2a-c 60 (1.1/1.7/1.0x) do not. The model also measures MN9's rate over 1 s, not burst length, so it cannot test
  Steck's "sustain" role. Pegs alone: at 120 Hz 1/3/1 (PASS), but at 60 Hz 25/16/16, above FEED_HZ 20 in seed 1 (an
  inverted U); at the game's own peg rates they stay below FEED_HZ (40 Hz 0/0/1, 80 Hz 9/10/9), so in play pegs alone
  cannot start feeding. Bitter 150 silences pegs 60 (0/0/0). No peg synapses on MN9 (2 hops). In the game yeast's
  sugar part alone gives 0/0/3, so the weak sugar signal and the pegs drive MN9 together, neither alone reaches FEED_HZ (pegs 40 alone 0/0/1), and the pegs set how hard it eats:
  protein hunger 0 gives 18/13/20 (hovers at FEED_HZ 20, it mostly tastes), 0.5 gives 33/35/33, 1 gives 40/32/45
  (eats); weak sugar at hunger 0 gives 7/4/20. That is the reverse of Steck's division of labour (sensillar cells
  start, pegs sustain), and Steck found that silencing the pegs left total yeast intake unchanged (the flies made
  more bursts). LB3c 30 was picked from a sweep: at 60 the sated fly ate yeast as hard as the starved one (35-47 vs
  41-52). Limits: yeast's sugar part and the protein gain are rules (yeast's sensillar receptors aren't labelled in
  v783, and nothing in the wiring carries amino-acid state); yeast's LB3c part ignores sugar hunger (a rule); the gain
  is put on the pegs only; the mated-female state, which in real flies raises yeast eating downstream of the GRNs, is
  not modelled.
- **Pleasure and pain.** We can't ask a fly what it feels. The meters show neurons that fire only for
  good tastes, or only for bitter or a looming threat.
- **The complexity number can be bought with regularity; the idle narrows it and no setting removes it**
  (`experiments/baseline.py`, the prediction registered in its header before measuring, 3 cell draws x 3
  seeds). The measure, after Casali et al. 2013, keeps a group-and-bin when the zap's effect is "far beyond
  trial-to-trial noise". This simulation's trials are bit-identical when no Poisson input drives it, so that
  standard error is 0 and a one-spike difference is "reliable" for free. Hold 1,000 central cells (2.3% of the
  44,076) at a regular 5 Hz with a bias current, no sensory input at all, and complexity reads **0.425 against
  the silent brain's 0.149 and the awake brain's 0.268**, at an arousal of 0.24 Hz — 0.333 to 0.574 over five
  draws of those cells. Against the rate-matched Poisson control (0.168), **93% of the rise is regularity and
  7% is the extra activity** (97/90/88% by draw, 85% under the idle rule).
  Registered clauses: **(a) PASS 9/9** (weakest draw 2.2x, strongest 3.8x — the 2x bar was conservative);
  **(b) FAIL 7/9** — the irregular control is not *unchanged*, it gains on the hottest draw, but that is a
  ±25% tolerance on a 0.018 absolute base and not a direction test; the registered falsifier (≥ 2x) peaked at
  1.53x, so it did not fire. **(c) PASS 9/9** (broadcast 75% and 79% against 42% awake). **(d) FAIL for all
  five rules tested.** Nine replicates, of which three are independent for the silent and tonic rows: nothing
  Poisson drives them, so only the cell draw can change them.
  What ships is `mind.RULE = 'idle'`, and the reason is biological, not statistical: real brains are never
  silent (Schaffer et al. 2023, *Nat Commun* 14:5572), so a model that rests at exactly rest is wrong
  independently of PCI. Tonic 0.425 → 0.312, awake 0.268 → 0.250, tonic/awake 1.59 → 1.25, awake still 2.0x
  isoflurane, 4.8x the compute (`mind.PCI_EVERY` raised 3 s → 6 s; a measurement takes ~6 s on an idle machine, so the background thread is busy
  most of the time, and the Mind tab's complexity refreshes every 6-12 s depending on load).
  Sweeping the one free parameter shows why there is nothing better to reach for: tonic/awake 1.38 → 0.96 and
  awake/isoflurane 2.06 → 1.38 as `IDLE_HZ` goes 0 → 1.5 Hz, i.e. the artefact only shrinks as fast as the
  anaesthesia signal it is traded against. `IDLE_HZ = 0.069` was calibrated against an independent target
  (arousal ~0.07 Hz on a silent brain), never against those ratios.
  The other four rules are in the code with their numbers; `signflip`, a permutation null, is the instructive
  one — with bit-identical trials no resampling null can see anything (0.425 → 0.425). The test stays near
  vacuous in *every* condition even with the idle on (60% of the tonic brain's surviving bins, 60% of awake's
  and 97% of isoflurane's have SE = 0; before the idle, 100/67/97%), so the ordering rests on bin COUNT. That
  runs the safe way for the headline, and awake beats isoflurane under all five rules (0.268/0.128,
  0.106/0.067, 0.121/0.071, 0.227/0.126, 0.250/0.126).
  Latent in the shipped game: its idle, with DN1a's 4 tonic cells, reads 0.157 against a dead brain's 0.145 (idle rule).
  One loose end: the pilot's own condition reproduces at 0.933 complexity (pilot 0.863) and 96.5% broadcast —
  the pilot's 47.8% broadcast is not reproduced by any draw or warm-up we tried (69.7-79.3%) and is unexplained.

- **Sleep.** Sleep need, falling asleep, the dulled senses and the recovery sleep are rules, not wiring.
  The real sleep-drive (ER5, the R2 ring neurons) and clock neurons (s-LNv, l-LNv, LNd) are driven by
  sleep need and time of day so you can see them, but in this model they barely affect anything else.
  One link is added on purpose: the clock neurons DN1a fire tonically (a bias current standing in for the clock),
  faster with warmth and silent with cold through the wiring, and in the morning their firing counts as a wake vote
  (a rule; Alpert et al. 2020, see *Cold mornings*).
- **The male** is scripted. Only her response is the brain: his song drives her hearing organ at about
  360 Hz and, from a male beside her (150 Hz into the hearing cells), her escape neuron to ~67 Hz on average
  (`experiments/false_escape.py`), so she jumps within 100 ms. A distant male (75 Hz into the hearing cells) drives it
  to ~40 Hz: she jumped in 8 of 8 runs under the old 50 ms readout and now in 2 of 8 within 5 s. Her song-tuned vpoEN cells never respond (0 Hz); her pC1 neurons fire
  from her mating status, not from his song (below).
- **Virgin or mated.** A virgin's SAG neurons (FlyWire AN_SMP_2, 2 ascending cells) relay her uterine sex-peptide
  sensory neurons; the male's sex peptide silences both, and SAG directly excite the female pC1 neurons, most pC1a
  (Wang et al. 2020, Nature 579:101). pC1, which encode mating status, and the song-tuned vpoEN both excite vpoDN
  (DNp37), whose firing opens the vaginal plate to accept a male; after mating its response to song weakens
  (Wang et al. 2021, Nature 589:577). The sensory neurons are in the nerve cord, not in v783, so the input is a rule:
  a virgin's SAG fire at 40 Hz (the real rate is unknown), a mated female's at 0; *Mate her / virgin again* toggles it. The rest is
  wiring: SAG -> pC1a 387, pC1b 312, pC1c 166 synapses; pC1a -> DNp37 382; vpoEN -> DNp37 169. In the game a virgin's
  pC1a fire ~36 Hz and DNp37 ~31 Hz (`python sim.py`), a mated female's 0 and 0. `experiments/mated.py` (seeds 4-6,
  vpoEN driven at 50 Hz in place of song): DNp37 15/15/12 Hz mated, 45/42/43 virgin (2.8-3.6x, prediction >= 2x:
  PASS), while DNp13, which vpoEN also drives but pC1 doesn't, stays the same (0.94-1.04x). Its pC1a clause passes
  with nothing to spare: virgin pC1a 30/32/33 Hz against a >= 30 Hz prediction, i.e. seed 4 is exactly on the line. Limits: the game's song
  never reaches vpoEN, so mating status changes no response to the male here (a song -> vpoEN rule would be an
  added link, not made); DNp37 moves nothing (no nerve cord); and the egg-laying half fails in the wiring: Wang 2020
  has SAG drive the GABA oviIN, which holds back the egg-laying DNs, but v783 has 0 SAG -> oviIN synapses, and with
  oviEN (candidate SMP550) at 100 Hz the oviDNs keep 86-100% of their mated rate in a virgin. One side effect: a
  virgin's SAG input shrinks the published wiring's right-taste runaway (*Corrected wiring*).
- **Aggression: a loop that holds nothing.** pC1d is the top presynaptic input to the aIPg neurons, which drive female
  aggression, and aIPg type 1 wires back onto pC1d (Schretter, Aso, Robie et al. 2020, eLife 9:e58942). Both halves are
  in v783: pC1d -> aIPg1 +377 synapses, aIPg2 +350, aIPg3 +83, aIPg4 +12, and back aIPg1 -> pC1d +179, plus
  pC1d -> DNa11 +215. aIPg is hemibrain_type only here (aIPg1 = CB2131, aIPg2 = CB1127 + CB2204, aIPg3 = CB2258,
  aIPg4 = CB1877). pC1d's own input is an even split by synapse count (+3387 excitatory against -3418 inhibitory, 50.2%
  inhibitory), but every one of its eight strongest inputs is inhibitory (AOTU064 -146 and -125, PVLP130 -76 and -75,
  AVLP096 -76, AVLP255 -73, CL037 -71, AVLP029 -71; `experiments/aggression.py` prints them), so there is nothing in
  there to drive a provocation and *Provoke her* is a rule: it sets anger to 1, driving pC1d at 100 Hz, and anger
  decays to 0 over 25 s. Like her mating status, that drive ignores sleep. In the game it gives pC1d 160 Hz, aIPg1
  37 Hz and DNa11 50 Hz (`python sim.py`). `experiments/aggression.py` (seeds 4-6, 1 s, per-seed max Hz): pC1d at
  60 Hz drives aIPg1 13/14/11 Hz, aIPg2 25/19/22 and DNa11 26/18/21 (prediction aIPg1 >= 8, aIPg2 >= 15: PASS); at the
  game's own 100 Hz, aIPg1 28/27/25, aIPg2 44/34/35, DNa11 43/30/30; and aIPg1 at 100 Hz drives pC1d back to
  50/47/43 Hz (>= 30: PASS), so the loop closes. It is specific: her mating-status SAG input at 40 Hz leaves aIPg1 and
  aIPg2 at 0 Hz while pC1a reaches 32/29/29 Hz — SAG -> aIPg1 and SAG -> pC1d are both 0 synapses, though pC1d itself
  still reaches 7/8/6 Hz by an indirect route. And it runs through pC1d: with pC1d silenced, aIPg1 at 100 Hz leaves
  aIPg2 at 0/0/0 and DNa11 at 0/0/0 (from 14/11/14 and 6/6/6) — DNa11 has no synapse from aIPg1 at all, it is reached
  only back through pC1d.
  **The pre-registered negative is the finding**: once the drive stops, aIPg1-4, pC1d, pC1e and DNa11 together manage
  at most one spike per 100 ms chunk (10 Hz is exactly one spike) in the first chunk and nothing at all in the four
  after it, in 3/3 seeds — the same after a 500 ms drive at 60 Hz, after 500 ms at the game's 100 Hz, and after a 2 s
  hold at 100 Hz. Schretter's persistence (females kept fighting for tens of seconds after the light went off) was
  aIPg-driven and explicitly *not* seen from pC1d, and this model has only fast synapses, so there is nothing to hold
  it: **the anger that lasts in the game is the decay rule, not the wiring.** Other limits: aIPg4 never fires at any
  drive probed (0/0/0 at 60, 100 and 220 Hz); aIPg3 needs a drive the game never uses — 0/0/0 at 60 Hz, 2/2/1 Hz at
  the game's 100 Hz, 22/15/17 Hz only at 220 Hz, all three printed by `experiments/aggression.py`; and pC1e reaches at most 3/5/5 Hz (0/3/2 at the game's own drive)
  (pC1d -> pC1e is only +25 synapses), so the aIPg half the game shows is really aIPg1 and aIPg2; no published
  function was found for DNa11, so it is a readout, not a claim; DNa11 moves nothing (no nerve cord); and the game has
  no rival, so the provocation is scripted and the fighting is not simulated.
- **Aggression, part two: the loop's gain is real, and it still latches nothing.** pC1d <-> aIPg1 is the one
  genuinely reciprocal edge in the group — pC1d -> aIPg1 +377 synapses and aIPg1 -> pC1d +179, against aIPg2's +10
  return — so the negative above left a question open: while something is holding the loop up, is the recurrence
  load-bearing, and is there any setting where it latches? `experiments/aggression_loop.py` (seeds 4-6, mean Hz,
  both loop cells held at 1.02x threshold by a slow bias current, everything against a Poisson background of
  `mind.IDLE_HZ` on every central cell — aIPg1 included, and pC1d too except while it is the cell being
  provoked — so no run is deterministic).
  **That bias on BOTH cells is the whole operating point, and it is hand-chosen, not derived.** The experiment was
  registered with the bias on pC1d alone and that setting is empty: pC1d's own 12 Hz through those +377 synapses
  recruits aIPg1 not at all (0.0/0.0/0.1 Hz in 3/3, confirmed independently of the main run), pC1d then reads
  exactly what it reads with aIPg1 silenced, and every condition below would be the same measurement. The loop has
  gain only where both cells already sit near threshold; nothing here says the fly ever puts them there.
  **At that operating point the gain is the connectome's**: pC1d runs 51.0/45.5/46.0 Hz with the loop whole and
  12.5/9.5/13.0 Hz with the aIPg1 -> pC1d edge alone cut — -75/-79/-72%, 3/3 — and silencing aIPg1 outright gives
  14.0/9.5/13.0, within 1.5 Hz of cutting that one edge, so what is lost is the projection and not the cell.
  aIPg1 falls 43.4/39.0/39.3 -> 17.9/16.6/20.3 Hz. **Clause (b) FAILED**: DNa11 was registered to drop to 0-1 Hz
  with the return cut and it reads 2.0/1.0/1.5 against 12.5/12.5/11.5 whole — the direction is right and the fall
  is 6-8x (seed 5's 13x is 12.5 Hz over a 1.0 Hz denominator, i.e. two spikes), but it is not the off switch that was predicted, and
  it cannot be: aIPg1 -> DNa11 is 0 synapses, so DNa11 hangs off pC1d's +215 directly and pC1d still fires
  9.5-14 Hz on its own bias with the loop cut. With the background off the same pair reads 56.5 -> 14.0 Hz,
  bit-identical across seeds; at 10x the background the up-state itself largely collapses (23.0/6.0/6.0 whole
  against 10.0/2.5/9.0 cut), so a ~57% gap survives on two seeds and reverses on the third — how much gain you
  measure depends on how loud the background is, while its existence does not.
  **The pre-registered negative survives.** Swept 0.90 to 1.10x threshold, the provoked loop is still up in the
  last 300 ms of the half second after the drive, in 3/3 seeds, only from 1.00x up — and there the cut condition is
  itself at 14-33 Hz (peak 36), which is the bias firing the cells and not the loop, which is what the second registered
  clause is for. Below 1.00x the state does not survive in 3/3: at 0.94x and 0.98x two seeds hold 40-51 Hz while
  the third falls out of it by itself. So no setting satisfies both registered clauses. A **quiet control that was
  not registered** says why: run the same bias with **no provocation ever** and the loop climbs to the same state
  at 0.98-1.10x — every bias at which the provoked loop stays up, and one more — and a seed that has reached the
  up-state falls back out of it mid-run at six of the seven biases tested (in the provoked runs). That is one noisy fixed point, which noise
  finds and noise leaves — not two states, and nothing that remembers being provoked. A third clause, that cutting
  aIPg2's +10-synapse return should move pC1d by <= 10%, could not be tested as written: it moves it -12/+10/+12%,
  not even one-signed, while the whole-loop condition itself spreads 12% over the three seeds, so the threshold was
  below this simulation's own noise. On the 3-seed mean it is +3.4% against the aIPg1 edge's -75% — no effect
  comparable to the aIPg1 edge was seen, which is all three seeds this noisy can support; it is not a demonstration
  that the aIPg2 edge does nothing. **`lab.ANGER_SECONDS` stays a rule, and no game code changed.**
- **Frustration.** Not in the wiring at all; a game layer that builds when the brain says eat but
  the mouth is covered.

- **Its eyes** are a second model: flyvis for the optic lobe, the FlyWire spiking model after it. To keep up
  with real time on a CPU:
  - Each eye has 721 facets, the size flyvis was trained at (the real eye has ~750), on a regular grid;
    the real one is denser in front.
  - Only each cell type's strongest responses spike: its top 0.15% for a drifting texture. Calibrating on a
    mixed set instead (texture, dim and bright flashes, one loom and one recede at l/v 40 ms; every
    non-motion type's top 1%, a rule fixed before any test) was tried and reverted: LC4, LC16 and MDN stayed ~0,
    though it nudged DNa02's clockwise optomotor difference (-11 to -7 Hz). In flyvis, T2 and Tm3 answer
    brightening, and to every type a dark loom looks like a full-field dimming, the same peak at any approach
    speed. So no threshold can make LC4 follow approach speed (Ache et al. 2019), and Tm20's loom peak stays
    under any sparse cut-off.
  - It sees brightness only, not colour or polarised light.
  - It doesn't see its own legs.

  - Its motion detectors (T4/T5) fire a dense code, up to 400 Hz, standing in for graded release: the
    looming detectors (LPLC2) need hundreds of them at once (Klapoetke et al. 2017). With that, a dark
    disc approaching drives LPLC2 and the escape neuron harder than the same disc receding or a bar
    sweeping past (`python vision.py`), though LPLC2's lead over a receding disc is small. The other
    channels drive the brain at 0.3 strength, so a bright still view doesn't make it jump.

  The game's shadow still drives LPLC2 directly too, as before.

- **Turning with what it sees (optomotor), half there.** A striped drum rotating round its head
  (`experiments/optomotor.py`, 8 seeds, 3 s per run) reaches the right cells through the wiring. Clockwise, the
  right eye's HS cells fire ~220 Hz and the left ones ~5, the left H2 ~190 and the right ~0, and the head-turning
  neuron DNp15 (DNHS1) 122 Hz on the right and 0 on the left. Counter-clockwise is the mirror image. Walking
  steering is lopsided, like smell: DNa02's left-right difference has the right sign both ways, ~5 seed-sds from zero
  (sd ~2 Hz), but a drum turning left gives +57 Hz (+75 at 150 deg/s) and one turning right only -10 Hz
  (-12). The game turns at 60 Hz, so a fast leftward drum turns it left and a rightward one never turns it right.
  DNa01 has the wrong sign for a leftward drum. Nothing is added to make up the missing half. The lopsidedness is
  in the wiring data: the left HSS reaches the left DNa02 through PS013 and PS230,PLP242 with 20 and 18 synapses,
  the right HSS the right DNa02 with 8 and 4 (signed two-step drive ~+6,300 vs ~+1,400), and during a rightward
  turn the left H2 and right HSE inhibit the right DNa02. The left HSE also has about half the right one's output
  synapses, which may be incomplete tracing. (Until this test
  the eyes were mirrored front to back: front-to-back motion drove the back-to-front detectors, so a drum
  pushed it to turn against the rotation. `python vision.py` now checks the frame.)

  The same lopsidedness meets its own walking, since the eyes stay open while it walks (sim.py shuts them only in
  flight). Walking forward makes front-to-back flow on both eyes, which a symmetric brain would cancel. Here the HS
  layer is lopsided both ways (HSE/HSN fire harder on the right even standing still, ~110 vs ~15-55 Hz; HSS harder on
  the left once it walks) and DNa02 nets out leftward. `experiments/optomotor.py 8 60 walk` ray-traces a 2 mm
  checkered floor 1 mm below the eyes and a striped wall 300 mm away, 3 s, 8 seeds, and counts 45 degree turns by
  the game's own rule. Contrast c means the floor is mid-grey +-c (Michelson 2c); the game's oak grain is ~0.02-0.1
  Michelson with thin 45% seams, so c = 0.1 is an upper bound for its floor, and the plain arena floor is
  untextured (no floor flow). DNa02 L-R at slow / normal / fast (6.7 / 16.7 / 32 mm/s): c = 0.1: 0 / +7 / +10 Hz,
  no turns, no jumps. c = 0.2: +26 / +37 / +13 Hz, a left turn about every 12 s at normal speed. c = 0.4: +26 / +48
  / +25 Hz, a left turn every ~3.4 s at normal speed, and at slow speed the escape neuron passed 60 Hz in 2.9% of
  50 ms steps (jumps under the old one-chunk readout; 0% over the 100 ms now used, so it no longer jumps); standing still: 0. The veer comes from the motion channels alone (with them off: L-R ~0),
  the jumps from the brightness/form channels alone (with those off: none). Lowering MOTION_GAIN to 0.6, the lowest
  tested that still lets a loom beat a receding disc, leaves +29 Hz. The head (DNp15, below) leans ~+8 deg right in
  this scene whether it walks or stands (right DNp15 ~60 Hz, left ~0; open loop); in `python vision.py`'s still room,
  eyes on the head, it parks at ~+7 (grey: 0). Nothing is added to hide the veer: shutting the eyes while walking would also blind its looming
  escape, and the efference copy real flies use cancels the view of their own turns (HS/VS in flight saccades, Kim
  et al. 2015, 2017; in flight, Fenk et al. 2021), not of walking straight ahead. Walking raises HS gain (Chiappe
  et al. 2010) and adds a signal of the fly's own turning (Fujiwara et al. 2017); neither cancels straight-ahead
  flow, so nothing real would remove this veer: it is a model artefact of lopsided wiring.

  **The head does follow the drum.** DNp15 takes its own side's HS input to the neck motor centre (Suver et al. 2016),
  and switching on one side's HS cells turns the head toward that side (Haikala et al. 2013), so the head turns
  toward the DNp15 that fires harder: with the drum. sim.py integrates the right-minus-left difference into head yaw
  (0.15 deg/s per Hz, a 1 s leak back to centre, clamped at +-15 deg). The gain and the 1 s leak are game choices:
  real heads settle in tens to hundreds of ms. The game's eye cameras ride the head, so the loop is closed as in a
  real fly. In `python vision.py` (a 60 deg/s drum) the head reaches the +15 deg clamp about 1 s into a clockwise
  turn and then stops reducing slip; real flies saturate too, then saccade back, which this head doesn't. Turning
  counter-clockwise it starts from +15 and reaches -14 deg at 2 s. It can't ring because of the clamp and the leak,
  not because the test shows it: the loop gain is ~0.3-0.45, under 1. A still scene should leave the head centred,
  but HS to DNp15 is lopsided like DNa02: standing still in the walk scene (a checker floor 1 mm below, striped
  wall; any floor contrast 0.1-0.4) fires the right DNp15 ~40-60 Hz and the left 0 (the right HSE fires harder too), driven
  by the motion channels, and the head parks at about +7 to +9 deg (vision.py, eyes on the head; ~+8 open loop in
  `experiments/optomotor.py walk`). A still drum is not silent either: DNp15 ~10 Hz left and ~5 right (`experiments/optomotor.py`). Nothing is subtracted to hide it.
  `-- test head` in Godot switches each DNp15 on in turn. The proboscis stays on the body.

- **Arousal (octopamine sharpening motion vision), not there.** In real flies, HS cells answer motion more
  strongly in flight, most at high speed, and octopamine cells are necessary and sufficient for it (Suver et al. 2012).
  Octopamine acts on Mi1, Tm3 and Mi4, T4's inputs (Strother et al. 2018, who reported larger responses and did not
  test kinetics). `experiments/arousal.py` tests one a-priori version (uniform x1.5, single dose; its `arousal()`):
  Mi1, Tm3 and Mi4's output synapses inside flyvis x1.5, the same in every column, never T4 or HS. The gain compounds
  through the Mi1/Tm3/Mi4 loops. Faster kinetics (Arenz et al. 2017) can't be expressed, because flyvis already
  trained those cells' time constants down to its 20 ms step. 3 seeds, HS preferred minus null, off -> on:
  - Low-contrast drum (0.3 / 0.7, picked with arousal off so nothing saturates), the real test: at 30 deg/s
    86 -> 123 Hz (+43%, direction selectivity -5%), which passes; at 60 deg/s 154 -> 148 Hz (-4%), which fails.
    Even the pass is a poor match: it is at the slowest drum, while real flies gain most at high speed, and there
    T4/T5 sit almost silent without arousal (~2 Hz, 96% of samples at 0) and rise ~5-fold with it, so the +43% is
    mostly cells being pushed over a fixed spike threshold, not a graded gain.
  - Full-contrast drum: 144 -> 150, 178 -> 165 and 216 -> 206 Hz at 30, 60 and 150 deg/s (+4%, -7%, -5%).
    Direction selectivity falls from ~0.96 to 0.93, 0.86 and 0.87: at 60 deg/s that is just past the 10% limit.
    The null direction rises 2.8 -> 5.6, 3.9 -> 13.8 and 5.5 -> 14.9 Hz, because Mi1 and Tm3's extra drive pushes
    null-direction T4/T5 over their fixed spike thresholds. At 150 deg/s, HS preferred sits at ~220 Hz under every
    variant, so the high-speed half of the test, where Suver saw most of the effect, is inconclusive.
  So the result is negative where it could be tested; the high-speed half is untested because HS saturates. It is not wired into the game, where the eyes are shut out in flight anyway (see the
  efference copy in `sim.py`). Wind at speed 1 reaches octopamine cells: the wind input is the lab's JO-C/E rule, and
  only its spread is wiring. From the left, the right OA-AL2b2 fires ~6 Hz; it is the cell that feeds Mi1, Tm3 and
  Mi4 (21,089, 9,554 and 6,309 FlyWire synapses). OA-VUMa1 fires ~6 Hz, but it has no optic lobe output (1 synapse).
  From the front, only OA-VUMa1 fires (~3 Hz). The *Octopamine* drug is still the old whole-brain approximation.

- **Backing away from what it sees (visual retreat), not there.** Real flies walk backward from something
  looming in front, through LC16 and the moonwalker neurons MDN (Wu et al. 2016, Sen et al. 2017). The wiring for
  it is in the model: LC16 driven at 150 Hz gives MDN ~34 Hz (3 seeds, and DNa02 ~41 Hz), above the 30 Hz at which the game walks it
  backward. The eyes never get there (`experiments/retreat.py`, 3 seeds): a dark disc looming straight ahead, the
  same disc receding, or one looming at its side all leave LC16 and MDN at 0 Hz. The signal stops at Tm20, LC16's
  biggest input: flyvis's Tm20 rises at most 0.12 above rest for the loom, under half the 0.26 at which it starts
  to spike (its top 0.15% for a drifting texture), so no Tm20, and no LC16, fires. A looming-aware calibration
  (above, under *Its eyes*) lowered that to 0.17, still out of reach, and was reverted. No contrast does better (black on white
  0.14, a small dark spot 0.11): light adaptation takes the contrast away, and a
  calibration that includes looms didn't help either (see *Its eyes*). LC16's next inputs (Tm37, Tm21,
  Tm5f, Tm36) are not in flyvis. Nothing is added to make it back away: MDN still fires only when you press
  Moonwalk, and the game's shadow, which has no direction, drives only LPLC2 (*Escape direction* below says why).

- **Escape style (fast vs slow takeoff), untested.** Real flies take off with the giant fiber (DNp01) from fast
  approaches and with other escape neurons (DNp02, DNp11, fed by LC4) from slow ones (von Reyn et al. 2014, 2017).
  LC4 driven at 150 Hz drives DNp02/DNp11 (~140/115 Hz per cell, `experiments/escape_mode.py`), and the giant fiber
  as well (~110 Hz). But the eyes don't reach LC4: a dark disc looming at the eye's centre with l/v 10 ms or 80 ms
  (3 seeds) leaves LC4 at ~0 Hz and DNp02/DNp11 silent, so only the giant fiber (fed by LPLC2) fires and there is
  no order to compare. LC4's inputs that the eyes drive (T2, Tm4, Tm2, Tm3: ~55,000 FlyWire synapses onto LC4)
  barely spike: T2 and Tm3 never, Tm2 at most 1% of cells, Tm4 11% at 0.02 Hz, under their calibration thresholds.
  So LC4 doesn't rise with angular velocity either (Ache et al. 2019; 0.02 / 0.03 / 0.01 Hz at l/v 10 / 20 / 80 ms),
  and grey alone leaves LC4, LPLC2, LC16 and the five DNs silent. The looming-aware calibration (*Its eyes*) got
  Tm4 to 44% of cells but T2/Tm3 still never, and LC4 the same; reverted.
  It has one escape, the giant fiber's jump.
- **Fear over the food: with her real eyes there is no feeding veto from anything the game draws.** The veto is in
  the wiring, but it needs more of the LPLC2 population than her eyes ever recruit, and on screen the threat wins by
  making her jump, not by shutting her mouth. Everything below is from one run of `experiments/threat_meal.py`,
  which runs the shipped scene and the registered clauses together; seeds are Poisson replicates of ONE brain (one
  weight set, one sign assignment), not three flies.
  **Her eyes, because that is the headline.** The shadow is a LABELLED RULE: `lab.py` drives all 210 LPLC2 cells
  directly at `STIM_HZ x level`, level = (chunks since it appeared + 1) / 8 (`World.loom`); only what follows LPLC2
  is wiring. Her eyes have to reach those cells through the wiring, and barely do. The right yardstick is LPLC2
  population recruitment, not DNp01. On her own 106 Hz meal, `vision.py`'s looming disc through `vision.Eyes` at the
  game's gains lights up **at most 34 of the 210** LPLC2 cells, holds DNp01 at 0-40 Hz, never gets the veto cell
  CB0565 off 0 Hz, and leaves MN9 below FEED_HZ in **1 of 78 chunks — the same 1 of 78 as no threat at all**. The
  rule lights **112-147 cells at its lowest rung** (10 of 78) and **209-210** at its top (78 of 78, MN9 flat 0).
  Only a full-field black-to-white strobe at maximum contrast, far past anything the game renders, reaches the
  rule's recruitment (124 cells) and the mouth with it (20 of 78), at the same CB0565 the rule shows for that
  recruitment — though a strobe floods the whole optic lobe, so that match is consistent with the loom route
  carrying it and is not proof of it. Either way it is an upper bound on what eyes can do here, which is all the
  conclusion needs: the only feeding veto in this game is the shadow rule driven past chunk 2 of its 8-step ramp —
  and she jumps at chunk 1.
  **The ladder, and it depends on the meal.** On the pilot's held 150 Hz sugar meal, 1 s from rest, LPLC2 at
  0 / 40 / 60 / 100 / 150 Hz leaves MN9 at 72-78 / 64-67 / 42-47 / 6-17 / 0 Hz. But the game feeds LB3c **106 Hz**
  (hunger 0.7, thirst 0.3), and there the ramp's own rungs 0 / 18.8 / 37.5 / 56.2 / 93.8 Hz give 59-62 / 49-54 /
  27-41 / 5-14 / 0-2. The mouth crosses FEED_HZ (20) at about **85 Hz** of LPLC2 on the pilot's meal and about
  **48 Hz** on the game's — ramp chunk 2 of 8. (An earlier version of this page said "about 100 Hz". That mixed two
  scales: it compared a DRIVE rung with the measured rate of the busiest LPLC2 cell, and it quoted the pilot's meal
  for the game's.)
  **The loom unplugs MN9 rather than inhibiting it.** Ranked by measured drive (each input's own rate x its signed
  synapses), MN9's push on the meal alone is CB0553 +56,875 against DNge051 -34,491 and CB0465 -31,381; under the
  loom the push is simply gone (the biggest left is +227) and the pull has shrunk too (DNge051 -15,414). CB0553 is
  **not** MN9's biggest excitatory input by synapses — DNge062 (+1209) beats its +900, and the game's own
  `inspect MN9` prints them in that order — but it is by far its biggest excitatory **drive on a meal**, because
  DNge062 is barely firing then. The decisive test, which the registered clause never asked for: **silencing CB0553
  with no loom anywhere** gives MN9 3/4/2 Hz, **96% of the loom's whole effect**. Silencing CB0565 under the loom
  gives back 51% (MN9 48/37/28), CB0565 + DNg108 together 67%, DNg108 alone 0% — so **CB0565 carries about half,
  not most**, and its larger target is not CB0553 (-251 synapses, drive -17,037) but **DNge059** (-320, -21,749):
  restoring DNge059 and CB0824 to their meal rates with CB0565 silenced brings MN9 all the way back (94/90/79). It
  is sufficient as well as necessary: holding CB0565 at its loom rate with no loom drops MN9 to 15/9/15. LPLC2 makes
  0 synapses onto MN9, CB0553, CB0565 or DNg108, so none of this is a direct line. **The registered clause (b) still
  FAILED**: it predicted silencing CB0565 would restore MN9 to >= 30 Hz in 3/3 and one seed came back at 28.
  **Clause (c), specificity, was FALSIFIED once the doses were matched.** The arms drive very different cell counts
  (loom 210, touch 77, CO2 67, musty 209, fruity 290, bitter 42). At the registered 150 Hz each, MN9 stays at 55-61
  (touch), 65-71 (CO2), 69-78 (musty), 68-75 (fruity), 0 (bitter, like the loom). Matched on cells x Hz, **touch at
  409 Hz gives MN9 17/20/19** — the registered falsifier — and it saturates there (600 Hz: 21-26), with CB0565 at
  0.0 Hz at every touch dose, so touch stops the mouth by a different route. The fair comparison is musty, already
  dose-matched at 150 Hz (209 cells against 210), which gives 69-78 against the loom's 0. **The mechanism is
  loom-specific; the readout is not.**
  There is NO persistence, so Gibson et al. 2015 (Curr Biol 25:1401), where a repeated shadow disperses feeding flies
  and they are slow to come back, is not reproduced: 500 ms of loom, then the meal alone, and MN9 is 0 for exactly
  one 50 ms chunk and from the next ranges 20-140 Hz (mean 83), 3/3 seeds. A fear state that outlasts the shadow
  would have to be a second rule, and there is none.
  **Clause (e), the ordering, was FALSIFIED — by the readout, not the biology.** On the game's own meal DNp01's
  100 ms mean crosses ESCAPE_HZ (60) at chunk 1 in 3/3 seeds — over the ramp's first two rungs, 18.8 and 37.5 Hz of
  LPLC2, well under the ~48 the mouth needs — while MN9 first falls below FEED_HZ at chunk 3 / 2 / 1: a tie in one
  seed, which the falsifier counts. The game reads DNp01 over 100 ms and MN9 over 50, so the shipped race is not a
  fair one. Over 12 seeds DNp01 is first in 10/12 (game meal) and 12/12 (pilot meal) as shipped, and **12/12 at
  both meal strengths once both are read over 100 ms**. The wobble is a one-spike-wide readout on a two-cell
  group, not an unstable fact about the model.
  **And on screen.** Running the *Constant threat* scene exactly as it ships — walking on, `react()` in the loop,
  the display read after `react()` — for 12 seeds x 1200 chunks, shadow-and-food-under-her comes up in 65 of 14,400
  chunks, and **she is still eating in 57 of them**. The state the old "Fear beats food: the threat shuts down the
  urge to eat" line needed came up in **8 of the 65** — it was reachable; an earlier version of this page said
  "0 of 56", which was an artefact of a broken harness (the shadow fired and was spent before the measurement
  started, and the fly could not walk). But replaying each of those 8 chunks with the same random numbers and LPLC2
  silenced — a paired counterfactual — shows why the line was still wrong: every one of the 8 was at 18.8 Hz of
  LPLC2 or less, where her mouth still runs at ~51 Hz; two had **no** loom drive at all (`react()` creates the
  shadow after `senses()` has been read); 3 of the 8 were just as quiet with the shadow removed; and MN9 is 2 cells
  read over 50 ms, so with food under her and no shadow it reads 0 in 7.2% of chunks anyway. **The line fired on
  Poisson zeros, not on a veto** — and one press of *Scare it once* on a sated fly fires it in 3/3 seeds, because at
  a 46 Hz sugar drive she is barely eating to begin with. It is gone; `lab.threat_line` says what actually wins, and
  the game charts CB0553 as "mouth go-cell" so you can watch the switch two steps before the muscle. (After the jump
  she lands 6-12 cells away in the terminal lab's bare `World()`; the 3D game's `room.world()` has surfaces, so
  `jump()` takes its `take_off()` branch and she flies across the room instead.)
- **Compass (a heading bump), not there.** A real fly's EPG neurons hold a bump of activity at its heading in the
  ellipsoid body (Seelig & Jayaraman 2015), kept up and moved by a loop through the PEN neurons (Green et al. 2017;
  Turner-Evans et al. 2017; a LIF model of the bridge holds one, Kakaria & de Bivort 2017). FlyWire names no EB
  wedges, so `experiments/compass.py` (3 seeds, the game's wiring) takes them from the wiring: each EPG's synapses
  onto Delta7/PEN_a/PEN_b form a ring (graph Laplacian eigenvalues 0.07, 0.11, then 0.27), opened at its widest gap
  and split into 8 equal arcs (seven of 6 EPGs, one of 5), a stand-in for wedges. The arcs look topographic: in the
  baseline kick PEN_b fires most in the kicked arc (83-100 Hz, the other arcs 9-63 Hz). It drives one arc at 150 Hz
  for 200 ms (EPGs keep their refractory period) and asks how long, afterwards, that arc stays the most active at
  >= 10 Hz. Prediction (a priori): > 500 ms for an attractor, falsified under 100 ms. Falsified in all four
  conditions. Baseline: 0 ms every seed (the kicked EPGs drop to 1.7 Hz), and PEN_a fires 0 Hz. PEN_a gets 2,868
  excitatory EPG synapses, but ExR6 (-3,291) and GLNO (-4,102) inhibit it. The kick drives ExR6 (2 cells, 6,002
  synapses from EPGs; 123-150 Hz in the kick) far more than GLNO (309 EPG synapses; 14-26 Hz): weighted by
  presynaptic rate, each PEN_a gets 2.5-2.8x more inhibition than excitation, so EPG reaches it only through
  feedforward inhibition. PEN_a is not the only loop, though: PEN_b also excites EPGs (4,282 synapses, vs PEN_a's
  5,399) and fires topographically in the baseline kick (above), yet the bump still dies, so an EPG-PEN loop already
  runs at baseline and sustains nothing; ExR6 also inhibits EPGs directly (-3,374). Silencing ExR6 and GLNO flips
  PEN_a's inhibition/excitation to 0.06-0.07x, and PEN_a fires 88-99 Hz in the kick; but within 100 ms of its end
  all 8 arcs are at >= half the peak and the whole ring keeps firing for the full second (PEN_a 104-106 Hz), so the
  bump is lost after 0-20 ms: with ExR6/GLNO lifted the activity runs away rather than holding a bump, and Delta7
  (only -249 synapses onto PEN_a; 14-17 Hz) doesn't confine it. A tonic bias of 5 mV on every EPG, PEN and Delta7
  (chosen beforehand, 2 mV under the 7 mV threshold; not in the published model, `FastBrain.set_bias`) changes
  little: bump 20-60 ms, PEN_a 0.2-0.8 Hz. Bias plus silencing: 0-20 ms, then the same ring-wide firing (PEN_a
  ~122 Hz). So the wiring, as modelled, holds no bump, even when ExR6/GLNO are lifted (a manipulation); the game
  shows no heading. Missing that may matter: real EPGs fire on their own and the model's don't; the signs are the
  model's, from transmitter: ExR6's known transmitter (FlyWire) is glutamate, inhibitory only under the model's
  glutamate-inhibits rule (Delta7 too), and GLNO has none annotated, so its sign is a prediction; the model's
  synapses are fast, with no slow (NMDA-like) currents or short-term plasticity, which may be what holds a real
  bump for seconds; and the wedges here are inferred, not annotated.
- **Clock -> ring path (DN1pB -| TuBu01), only at unphysiological rates.** One subset of DN1p clock neurons sends
  terminals to the anterior optic tubercle and inhibits sleep-promoting tubercular-bulbar (TuBu) neurons, which
  synapse onto ellipsoid-body ring neurons (Lamaze et al. 2018, Curr Biol 28:3098). Guo et al. 2018 (Neuron 100:624)
  trace an anterior-projecting DN1 -> TuBu -> sleep-centric ring path but call these DN1s sleep-promoting, so the sign
  of the behavioural effect is disputed. Their cells are TuBu_sup, and their "APDNs" are not FlyWire's APDN3 (0
  synapses to TuBu), so matching either paper to TuBu01/DN1pB here is by anatomy, not shown. FlyWire has DN1pB (4
  cells, known transmitter glutamate, CNMa, Dh31) -> TuBu01a -150, TuBu01b -309, TuBu07 -69 synapses (glutamate is
  inhibitory under the model's rule, GluCl in flies, consistent with the inhibition Lamaze reports); TuBu01 -> ER4m
  +2,684, ExR1 +711, ER5 +37; TuBu01 is driven by MeTu2a (+778 / +1,316) and is silent at rest.
  `experiments/clock_ring.py` (1 s per run, the game's wiring, about 25 s in all) drives MeTu2a directly. A direct
  inhibitory synapse cutting its target was near-guaranteed; the non-trivial parts are how the cut depends on DN1pB
  rate and MeTu2a drive, the TuTuB_b disinhibition path below, and the controls. Prediction: at MeTu2a 60 Hz, DN1pB at
  150 Hz cuts TuBu01 (mean over all TuBu01a+b cells) by >= 40% and ER4m by >= 30% in 3/3 seeds, falsified under 15%.
  The pilot's seeds 1-3 were reused for the first check, so it is not independent; on fresh seeds 4-6 it passes:
  TuBu01 34.7 -> 11.4 Hz (cut 71/66/65%), ER4m 14.5 -> 6.9 Hz (53/51/53%) (seeds 1-3: 66/67/62% and 48/51/46%). But
  150 Hz is some 30-50x what real DN1p fire (a few Hz). The rate sweep (seeds 1-3, % cut per seed, TuBu01 / ER4m): at
  MeTu2a 60, DN1pB 5 Hz 6/4/2 / 1/3/6, 10 Hz 10/4/4 / 3/0/6, 20 Hz 13/11/9 / 5/8/10, 30 Hz 19/16/14 / 8/15/13, 60 Hz
  32/35/27 / 19/25/21, so at 10-30 Hz the prediction is falsified by its own < 15% rule; at MeTu2a 30 the cut is
  larger (10 Hz 14/11/6 / 3/6/0, 20 Hz 28/25/18 / 17/20/15, 30 Hz 39/33/36 / 31/25/23, 150 Hz 80/89/83 / 71/84/77),
  partial at 20-30 Hz. So the gate is graded and strong only far above physiological DN1pB rates. DN1pA at 150
  changes nothing; grey (nothing driven) and DN1pB alone leave all silent. ER5 (the sleep-drive ring) rises slightly
  with DN1pB (0.3 -> 1.6 Hz at MeTu2a 60). ExR1's change depends on MeTu2a drive: with DN1pB 150 it falls at MeTu2a
  60 (36 -> 26 Hz) but rises at MeTu2a 30 (1.8-2.8 -> 10-11.5 Hz), although DN1pB has no synapse onto ExR1 and cuts
  its TuBu01 input. The rise is a 3-hop disinhibition (the script checks this known path, it does not search):
  DN1pB -| TuTuB_b (-287; 85 -> 20 Hz) -| TuBu06a/b (-235/-364; 3.8 -> 33 and 1.2 -> 21 Hz) -> ExR1 (+179/+408),
  against ER5 -| ExR1 (-4,974), which pushes the other way as ER5 wakes. TuTuB_b has no annotated transmitter, so that
  sign is the model's prediction. Not in the game: nothing drives MeTu2a there (its inputs R7 and DmDRA1 are not among
  `vision.py`'s driven types), so TuBu01 and ER4m stay silent; and the wiring carries no time of day to DN1pB (its main
  inputs are SLP064 -300, SLP364 -256, SMP523/524 +170; other clock cells give it only a few synapses, s-LNv +5, LNd
  +4, DN1-l -10, APDN3 -6), so its daily timing would be a rule.

**Heat avoidance** (tried and not used). Real flies turn away from heat by comparing their two antennae: the
antennal hot cells and Gr28B.d are needed to avoid mild (30 C) heat (hotter heat is still avoided without them), and
differences of 0.1-1 C between the antennae set the turn's direction (Simoes et al. 2021, Nat Commun 12:2044). The
wiring half does this: one antenna's heat cells (TRN_VP2) drive the far side's DNa01, a steering neuron that predicts
sustained low-gain turns toward its own side (Rayshubskiy et al. 2025, eLife 13:RP102230; there only DNa02 was
activated on one side, and silencing DNa01 on both sides cut sideways speed but left rotation unchanged).
`experiments/heat_turn.py` (16 seeds, 4-19, 1 s, the game's brain with DN1a's bias, VP2 at 117 Hz, the most the game's
lamp gives: square to the side, the next cell): right heat gives far-minus-near DNa01 (L-R) 10.2 +- 1.9 Hz (L >= 6 and
L-R >= 5 in 16/16), left heat (R-L) 5.4 +- 1.1 Hz (>= 3 in 16/16), cold or moist at 200 Hz |L-R| < 2 in 16/16, so it is
heat-specific and the only stimulus here that steers away rather than toward. Without the bias (the published model)
it is 10.8 +- 2.3 and 4.9 +- 2.1 Hz, left >= 3 in 14/16. The prediction passes, lopsided (~5 vs ~10 Hz); an earlier
3-seed run (4-6, no bias: left 0/4, 0/2, 0/2) had called it a fail on unlucky seeds. The details below are seeds 4-6
with the bias. The path, by rate x synapses: VP2 -> VP2_adPN -> M_l2PN3t18 -> PVLP076 -> PVLP141 (all right) -> left
DNa01 (+2,584), while PVLP141 also excites CB0677 (left), which inhibits the right DNa01 (-3,780). The lopsidedness is
not because the left antenna has 3 VP2 cells and the right 4: the heated side's VP2_adPN and PVLP141 fire about
equally (118-130 / 18-21 Hz left, 122-134 / 20-25 right), and matched drive does not even it out (left 156 Hz 0/9,
0/6, 2/8; right 88 Hz 8/0, 7/0, 7/0). Left heat also drives DNg74_a (+15/+19 Hz, mostly via DNp35 left), which
inhibits the right DNa01 (-1,525 rate x synapses); right heat holds DNg74_a to +6/+4 Hz through CB0534 (right, about
-5,300); and DNg74_a(left) -> DNa01(right) has 73 inhibitory synapses against 46 in the mirror. Silencing DNg74_a (a
lesion, not the game's brain) closes the gap: left heat at 117 Hz then gives 1/10, 1/9, 0/8, like right heat (12/0,
12/0, 11/0). But it is weak: 5-11 Hz at 117 Hz (right 14-16 at 200), against the 60 Hz the game's DNa02 rule needs
to turn, so the game does not read DNa01; a lamp is felt (DNb05, Mind) but not fled.
Nor is it jumped from. Through the wiring a lamp does reach the escape neuron DNp01 (giant fiber), but only to 14-16 Hz
on average (0 with nothing; a damp patch never made it jump in review runs): VP2_adPN (left) -> PVLP151 (97 synapses) -> DNp01 (190), and
DNp70 -> DNp01 (587 synapses, 322 onto the right cell). The game used to jump whenever one 50 ms chunk reached 60 Hz,
which is just 3 spikes, so this ~15 Hz crossed it by chance in 1-3% of chunks (0.9% beside the lamp, 2.5% on it):
the first chance jump came within 0.3-2 s in half the seeds beside it and 0.1-2.2 s in all on it. Counting noise, not
60-80 Hz from the wiring. Real flies don't jump from innocuous warmth (Xu et al. 2006, Genes
Brain Behav 5:602), and the giant fiber is the high-threshold escape (von Reyn et al. 2014, Nat Neurosci 17:962). The
game now jumps when DNp01's mean over 100 ms (this chunk and the one before: 6 spikes) reaches 60 Hz, a readout rule
picked from a pilot, not a property of the giant fiber, which adds 50 ms to every escape. Neither readout is
physiological: in real flies the timing of the giant fiber's spikes relative to parallel escape circuits, not a rate
held over 50 or 100 ms, selects the short-mode takeoff, and the giant fiber has the higher activation threshold (von
Reyn et al. 2014). `experiments/false_escape.py` (seeds 4-11, 5 s each, the game's brain) counts jumps under three
readouts, 60 Hz over 50 ms (old) / 60 Hz over 100 ms (now) / 40 Hz over 100 ms (tested):

| | old | now | 40 Hz / 100 ms |
|---|---|---|---|
| lamp beside it (117 Hz) | 4/8 | 0/8 | 5/8 |
| lamp under it (150 Hz) | 8/8 | 0/8 | 8/8 |
| shadow | 8/8 at 50 ms | 8/8 at 100 ms | 8/8 at 50-100 ms |
| male's song 150 Hz | 8/8 at 50 ms | 8/8 at 100 ms | 8/8 at 100 ms |
| male's song 75 Hz | 8/8 | 2/8 | 8/8 |
| loom seen through the eyes | 3/8 | 1/8 | 6/8 |
| walking floor (6.7 mm/s, share of 50 ms chunks) | 2.9% | 0.0% | 5.6% |
| nothing, eye-seen recede or sweep | 0 | 0 | 0 |

The cost of "now" is the eye-seen loom (`false_escape.py eyes`, vision.py's loom at the game's gains): its DNp01 is a
real collision-timed burst in the last ~250 ms before contact (busiest 100 ms 20-60 Hz, median 40; recede and sweep are 0
in the last ~250 ms, and their busiest 100 ms anywhere is <= 10 Hz, one spike at onset), and the old jumps came at 1000-1050 ms, locked to collision. 100 ms at 60 Hz loses most of it (3/8 -> 1/8).
40 Hz over 100 ms would keep it (6/8) but lets the lamp and the walking floor back in, so the game keeps 60 Hz: no
false jumps from warmth, at the price of a weaker eye-only loom escape. The game's shadow drives LPLC2 directly and
still jumps every time, 50 ms later.

**Escape direction** (tried and not used). Flies take off away from a looming stimulus (Card & Dickinson 2008, Curr
Biol 18:1300, among others, as quoted by Dombrovski et al. 2023, Nature 613:534, PMC9849133, whose Discussion speculates that left
and right descending neurons driven unequally by a side loom could vote for sideways moves; they tested only
forward/back, and their candidates were LC4-driven DNs, not the steering DNs read here). This tests a turning proxy
instead, which nobody has shown sets takeoff direction: `experiments/loom_side.py` (seeds 4-6, 1 s, the game's wiring) drives
one eye's LPLC2 at 75 Hz and the far side's steering neurons fire, the near ones stay silent: left eye DNa02 L/R 0/33,
0/25, 0/32 (DNa01 0/33, 0/26, 0/33), right eye 33/0, 35/0, 35/0 (DNa01 17/0, 19/0, 19/0), both eyes 2/8, 2/6, 5/6. The
object cells give the opposite sign: LC10a on the left gives DNa02 86/0, 86/0, 96/0, a turn toward, as unilateral LC10
activation orients males toward a female (Ribeiro et al. 2018, Cell 174:607; v783 is a female brain, a caveat). That is
the LEFT eye only, which is all this script drives; driven on the right, LC10a steers to the right (*Object fixation*
below). It
needs ~40 Hz of LPLC2 (20 Hz: 0/0; 40 Hz: 0/2-6; 150 Hz: 0/25-35). Silencing PVLP141 (the top two-step link, LPLC2 L
-> PVLP141 L -> DNa02 R) leaves DNa02 at 0/19-24 but cuts DNa01 to 0/12-13, so it carries part of the signal. The
prediction passed, but the game cannot use it: with the shadow's real ramp (LPLC2 = 150 Hz x 1/8 ... 1 over 50 ms
chunks) on one eye, the giant fiber passes the 60 Hz jump threshold in chunk 1 (50-100 ms) in 5 of 6 runs (chunk 0
in 1; measured with the old one-chunk readout, the 100 ms one jumps a chunk later, not rerun), the far DNa02 first reaches 20 Hz in chunk 1-3, and the far-minus-near DNa02 summed up to the jump is 0 in 5/6
runs (+20 Hz in one). The fly jumps before its steering neurons carry a direction (DNa02 timed) (LPLC2 and PVLP141 are already one-sided),
so the escape stays undirected. That fits the biology: the giant fiber's short-mode jump is not expected to set
takeoff direction (Dombrovski 2023); real flies aim through pre-jump postural adjustments (Card & Dickinson 2008),
which the model can't make (no nerve cord; LC4 -> DNp02/DNp11 unreached, see *Escape style*); a direction would
need a delayed or rule-made jump. No front/back either: LPLC2 does not reach DNp02/DNp11.

**Object fixation** (a server command, `{"cmd": "mote"}`; the Godot game has no button for it yet). LC10 visual
projection neurons answer to a small moving object; silencing them abolishes a male's orienting toward the target, and
switching them on down one side alone makes him orient that way (Ribeiro, Drews, Bahl, Machacek, Borst & Dickson 2018,
Cell 174:607). The caveats come first. Ribeiro et al. tested MALES and courtship, and v783 is a FEMALE brain: the only
claim here is that the female connectome carries the route and that it steers in this model. The object's drive is a
RULE, not vision: `vision.py` feeds T4/T5, Tm, T2/T3 and LPLC2 only, nothing in the facet stream reaches LC10, and
whether flyvis can drive LC10 at all is UNTESTED (a follow-up, not part of this). The mote's bearing alone sets the
rates - the near eye at 150 Hz, the far eye at 0.3 of that, a cosine between them (`lab.MOTE_TYPE`), the same shape as
the shadow's LPLC2 rule. The mote circles her at a fixed rate whatever she does, so her steering cannot catch it up:
the fixation loop does not close (marked `ponytail:` in `lab.py`).

What follows LC10d (188 cells, left 93 / right 95) is wiring. `experiments/fixation.py` (seeds 7-9, 1 s probes, the
prediction registered in its header before measuring) drives one side's LC10d at 75 Hz: the IPSILATERAL DNa02 fires 87,
92, 95 Hz from the left and 58, 50, 55 from the right, the contralateral one 0 Hz in 6/6 (DNa01 ipsilateral 12-29 Hz,
contralateral 0). At 40 Hz, 48, 49, 48 left (mean 48.3) and 41, 40, 36 right (mean 39.0): a 19% left/right asymmetry.
On the right it passes by one spike - over 15 held-out seeds (10-24) the right ipsilateral DNa02 is 49-66 Hz, median 57,
with 14/15 at or above the 50 Hz the prediction asked for. Looming pushes the other way, the double dissociation: LPLC2
driven at the rate that delivers the SAME input spikes per second (65 Hz left, 70 right, matching its 108/102 cells
against LC10d's 93/95) leaves the ipsilateral DNa02 at 0 Hz and fires the contralateral one at 25-30 (left) and 28-38
(right), in 6/6. Object pulls, looming pushes, at matched drive.

The ipsilateral push is specific to small-object cells, and cleanly so only for LC10 (LC9 is in the list too, but
one-sided). At 75 Hz, ipsi/contra DNa02 by type: LC10d 91/54
ipsi and 0 contra, LC10a 96/31 and 0, LC9 3/42 and 8, LC18 14/35 and 38, LC11 13/15 and 16, LC17 0/7 and 53, LPLC1 0/7
and 30, LC12 and LPLC2 0 ipsi (18 and 34 contra), JO-FV and Tm5b 0/0. LC10a reproduces the effect, and LC9 does it from
the right eye only. The game drives LC10d because LC10a's side bias is 3.1x (96 left against 31 right) and LC10d's only
1.7x (91 against 54) - not because LC10a collapses contralaterally. **Correction:** *Escape direction* above, and an
earlier version of this paragraph, said LC10a drives the LEFT DNa02 whichever eye is stimulated. That was wrong:
`experiments/loom_side.py` only ever drove LC10a on the left. Driven on the right it is ipsilateral too (25, 34, 35 Hz
right, 0 left).

The fourth clause was FALSIFIED for LC10d. LC10d -> DNa02 is 0 direct synapses, and the signed two-step
product makes AOTU025 the dominant relay (w1 x w2 / 100 = 1251 left, 1352 right, ahead of AOTU015a's 432/511). But
AOTU025 fires only 0-3 Hz under LC10d drive, and silencing it leaves DNa02 at 88/93/91 and 58/48/58 Hz: a 1% drop left
and -1% right, against 4% and 7% for AOTU063a, an off-route pair matched for its LC10d input (1969 synapses from LC10d,
0 onto DNa02). Silencing the top six relays by synapse product together drops it only 49% and 57%.

**The AOTU025 line is not broken here — it belongs to the other LC10 type.** Driven by LC10a instead, AOTU025 fires
125.3 Hz (left) and 88.3 (right), and silencing it takes DNa02 from 96.0 to 48.3 Hz (a 50% drop) and from 31.3 to 3.3
(89%): clause (d)'s predicted effect, on the sibling type. The difference is a synapse ratio, relay against inhibitor.
LC10d -> AOTU025 : LC10d -> AOTU041 is 749:4689 (0.16) and 878:5966 (0.15); LC10a -> AOTU025 : LC10a -> AOTU041 is
1368:2200 (0.62) and 1373:2834 (0.48). LC10d recruits the inhibitor three to four times harder relative to the relay,
so AOTU041 (4 cells, 203/215 Hz, -190/-297 onto AOTU025) vetoes LC10d's AOTU025 line and is outweighed on LC10a's.
Silence AOTU041 and AOTU025 wakes to 93/82 Hz under LC10d while DNa02 rises to 112/79; the same at 40 Hz (AOTU041
162/174 Hz, AOTU025 0 -> 59/53, DNa02 48 -> 95 and 39 -> 55), so the veto is not a saturation artifact at one dose.
So the registered prediction was wrong about which LC10 type owns AOTU025, and it was wrong because it was built on a
two-hop synapse product — that is this item's methodological finding, not a model defect. It also sits the right way
round with the literature: LC10a, not LC10d, is the channel whose gain courtship arousal turns up to steer a male's
pursuit, and its outputs run into the lateral accessory lobe where the steering descending neurons sit (Hindmarsh
Sten, Li, Otopalik & Ruta 2021, Nature 595:549, doi:10.1038/s41586-021-03714-w). Caveat on that citation: the paper
names the region, not the relay cells — searching, we found no publication naming AOTU025 (or AOTU019) as the
LC10a -> DNa02 relay, so the AOTU025 result above is this model's own, consistent with the published division of
labour rather than a reproduction of a published labelled line.

Ranked instead by MEASURED drive - each input's own firing rate times its synapses onto DNa02, as a percent of the
total positive drive - the route is findable. Left: PS013 +18%, AOTU015a +14%, DNae005 +13%, LAL018 +12%,
"PS230,PLP242" +10%, AOTU015b +6%, AOTU027 +3%, LAL027 +3%, against PS059 -14%, LAL046 -6%, CB0172 -4%. Right: PS013
+23%, AOTU015a +15%, DNae005 +11%, "PS230,PLP242" +9%, AOTU012 +6%, LAL018 +5%, AOTU026 +5%, LAL081 +5%, against PS059
-31% and PS049 -29% - most of why the right side is weaker. Silencing them cumulatively in that order takes DNa02 from
91 Hz left down by 19% -> 41% -> 53% -> 62% -> 69% -> 82% -> 85% -> 92% (11 cells), and from 54 Hz right by 37% -> 73%
-> 89% -> 90% -> 94% -> 98% (8 cells reach 98%; the last two groups in the ladder add nothing). AOTU015a is the only
strong two-hop relay (887 / 1060 synapses straight from LC10d); PS013, DNae005, "PS230,PLP242" and LAL081 take zero
direct LC10d synapses and LAL018 a negligible +3 on the right, so they sit three hops out, which
is exactly why the two-hop product ranking missed them. So the steering is real, ipsilateral and side-correct, and it
does run through nameable cells - just not two hops out and not one cell. Clauses (a)-(c) stand; (d) is wrong.

Driven on both sides at once at 75 Hz, DNa02 reads 66/15, 64/15, 61/15 Hz (L/R): a residual left bias of about +48 Hz,
the same direction as smell's and vision's, and not small. Through the server command the mote runs at full strength
and steers her toward it either way: out to her left, LC10d 149/45 Hz and DNa02 178/0; out to her right, LC10d 42/148
and DNa02 4/66 (`python sim.py`, 10 steps averaged with her heading held still) - nearly three times harder to the left.

**A goal she can hold** (a server command, `{"cmd": "goal", "bearing": degrees}`; like the mote, the Godot game has
no button for it yet). PFL3 cells compare the fly's heading with an internal goal, and the left-minus-right PFL3
difference is the turn; the two populations' bumps sit about 90 degrees either side of the goal, so that difference
runs with the sine of the bearing error (Westeinde, Kellogg, Dawson, Lu, Hamburg, Midler, Druckmann & Wilson 2024,
Nature 626(8000):819).

**The caveat leads, because it is the measured half of this item: the goal is a RULE, and so is the map from bearing
error to PFL3 rate.** Nothing in this connectome can set a goal, and that was tested before it was asserted
(`experiments/goal_steer.py`, clause (d), 8 seeds, registered as a negative *before* measuring). EPG, the heading
compass (47 cells), at 150 Hz leaves PFL3 at 1.9 Hz averaged over its 12 cells a side - and it carries no heading
either way: EPG driven on the left alone gives PFL3 9/5 Hz left/right, on the right alone 0/5, which does not follow
the driven side. Delta7 is why: -1833 synapses onto PFL3 against EPG's +671. Silence Delta7 and EPG does wake PFL3, to
27/32 Hz - awake, and 16% apart, which is no direction at all. hDeltaA, hDeltaI and PFNp at 150 Hz wake it to 81/69,
56/60 and 81/74 Hz, symmetric every time, and leave DNa02 at this game's standing LEFT bias (left minus right +35,
+31, +36). The published goal cells cannot do it either: FC2B at 150 Hz gives PFL3 0.4 Hz despite +785 synapses, FC2A
9/15, FC2C 0/2. Across that whole panel the largest DNa02 left-minus-right is 44 Hz averaged over the 8 seeds and 49
Hz in the worst single seed, both under the game's `TURN_HZ` of 60: none of it would move her legs. That worst
figure is measured on a deliberately HOT live set - every upstream type live at once, which leaves them firing
harder than this script's own operating point does - because the running game's live set is bigger still, and a
bigger target array both reorders the Poisson draws and leaves more cells refractory-free. The margin there is
10 Hz, not a comfortable one, and it is the upper bound the claim has to survive. One honest
wrinkle, since the clause did not say which readout it meant - EPG's *busiest* PFL3 cell does reach 12 Hz (18 at the
loudest seed), so "under 5 Hz" holds on the population mean and not on that cell.

Those figures replace the ones this bullet first carried, because the first measurement was **biased toward the
negative it was testing**. `live_start` zeroes the refractory period of every type in its target array, and the first
pass held Delta7, EPG, hDelta\*, PFNp and FC2\* in there at once - so the very cells clause (d) says are too weak were
firing harder than in any brain a player runs, and Delta7, whose -1833 synapses are the whole argument, hardest of
all. Re-run honestly (the game's own live types plus the one type each condition drives) the negative comes out
slightly **stronger**: the largest upstream steering falls from 44 Hz to 41. Clauses (a) to (c) did not move at all,
to the decimal, because nothing drives those cells there and with no input this brain is silent. The same effect is
why the game path below reads harder than the experiment: `sim.py` drives dozens more types - every sensor, the eyes,
SAG, PC1D, the sleep and clock drives - so a much larger set of cells runs refractory-free, and it reads a running
brain rather than 1 s from rest. Same wiring, same rule, different operating point, and both are quoted here.

So the game sets the goal from outside and maps the error onto PFL3 by a rule (`lab.goal_sides`): 20 to 75
Hz on the side whose crossed output turns her toward the goal, scaled by the sine of the error, silent within half a
heading step (`<=`, not `<`: a goal at 22.5 or 112.5 degrees sits exactly half a step from two of her eight headings
at once, and on `<` she would oscillate between them).

What follows PFL3 is wiring, and it is exactly crossed: PFL3 left -> DNa02 right +258 synapses, PFL3 right -> DNa02
left +238, both ipsilateral edges 0. Driven by the rule at the six bearing errors the game's 8-way heading can hold off
course, the contralateral DNa02 fires 92 +-3 Hz at -135 and -45 degrees, 101 +-4 at -90, 81 +-4 at +45 and +135 and
90 +-3 at +90 - the worst single seed 74 Hz - while the ipsilateral DNa02 was 0.0 Hz in 48 of 48 runs. Not low:
silent. DNp01, DNp09 and MDN stay at 0 throughout and DNa01 reaches 17-22 Hz, so this is a steering command and nothing
else. **And it is even-handed**, which no other steering channel here is: mirrored errors agree to 12%, 11% and 12%,
against object fixation's 1.7x, LC10a's 3.1x, a smell that turns her left whichever side it is on, and vision's +57 Hz
one way against -10 the other. It also overrides: a fruity smell at 150 Hz pulls DNa02 left-minus-right to +52.2 Hz and
a 75 Hz goal the other way takes it to -70.5, the sign reversed in 8/8 seeds and past `TURN_HZ` in 8/8 where the smell
alone never was (0/8); at the game's own dose a fruity patch beside her left goes +28.4 -> -81.5, again 8/8. The limit
ships with it: the mote at the game's own dose does NOT flip. Out to her left it drives DNa02 left-minus-right to
+127.2 Hz and the goal only pulls that back to +74.8, in 0 of 8 seeds. The goal beats a smell outright and the mote
only at the pilot's 75 Hz dose (-57.6 -> +71.5, 8/8).

Two more things, both predicted before measuring. Facing EXACTLY away from the goal the sine rule has no side to
prefer: it gives its 20 Hz floor, DNa02 reads +55.1 Hz left-minus-right, and that is under `TURN_HZ` in 8/8 seeds, so
she does not turn. That is the PFL3 system's own degeneracy rather than a bug in the rule. PFL2 - which the same
paper makes the "turn harder when you are facing away" signal - carries that same case to +78.0 Hz and 8/8 seeds *in
this experiment's cold setup* (next bullet) - but the degeneracy is the cold setup's too: **in the running game she
is already over `TURN_HZ` there with PFL2 silenced, in 8 of 8 brain seeds**, so there is nothing for PFL2 to rescue.

And unlike the mote, which circles her at a fixed rate whatever she does, **this loop CLOSES - measured now, not
asserted.** Let her heading go (`python sim.py`, the goal-loop block of the self-check: her position pinned so the only thing
moving is her heading, and the only thing moving it is DNa02; the goal 100 degrees off course and deliberately off her
eight-way grid, so the error can never reach zero). Her own turn takes the bearing error 100 -> 55 -> 10 degrees in 5
steps, 250 ms, and then she holds it - inside 10 degrees for all 19 steps after, stalled in the dead zone rather than
hunting back and forth across it. With her heading held still instead (10 steps averaged) a goal 90 degrees out to her
left reads PFL3 0/80 Hz and DNa02 172/0, out to her right 76/0 and 0/136 - 21% apart - and the fruity patch that
pulls her +26 Hz reads -82 Hz with a goal the other way. Those game figures run harder than `goal_steer.py`'s 101/90
and 11-12% for the `live_start` reason given above, not for any difference in the wiring or the rule. (They are
harder again since PFL2 joined that live set in the bullet below, which is why they differ from the ones this
bullet first carried - 128/0, 0/106 and 17% apart.)

**Facing away from that goal she turns harder** (no extra command: the same `goal` bearing drives it). The same
paper makes PFL2 the signal recruited as the heading swings away from the goal - it destabilises heading and raises
turning speed, and it names no direction.

**It is a RULE, the same two ways PFL3's is**, and the shape is the mirror of PFL3's: both PFL2 sides =
`GAIN_HZ * (1 - cos(bearing error)) / 2` (`lab.gain_hz`), zero on course, 150 Hz facing exactly away, silent inside
the same dead zone. `GAIN_HZ` is `STIM_HZ`, the full-strength drive every other rule here already uses - not a tuned
number, and the backing-up paragraph below is why it is never raised. Both sides get the *same* rate, which is why
PFL2 has one chart row where PFL3 has two.

What follows PFL2 is wiring, and almost none of it goes where you would expect: PFL2 -> DNa02 is only **+8**
synapses, so DNa02's rise is indirect; PFL2 -> MDN (the moonwalker neurons, i.e. backing up) is **+153**; PFL2 ->
PFL3 +48; and PFL2 -> DNp01, DNp09 and DNa01 are all exactly 0. Measured over 8 seeds before the game was touched
(`experiments/goal_gain.py`, registered as a prediction first). **It is a gain and not a direction**, which was the
clause the item turned on: at 150 Hz PFL2 puts *both* DNa02 sides over `TURN_HZ` (68 and 92 Hz). Judge that clause
at the dose the rule actually reaches and it is closer than it first looked - **25% apart on the mean at 150 Hz and
33% at the worst single seed**, against the 35% the clause asked for (the gentler doses, 20% and 17%, are what made
the earlier "17-25% apart" read comfortable). The 50% falsifier is still nowhere near. There is a consistent slight
right lean, about 23 Hz; that is this model's standing DNa02 asymmetry rather than something PFL2 brings, since
other bilateral central drives lean just as far here (+35, +31 and +36 Hz from hDeltaA, hDeltaI and PFNp, only to
the left). Added to a goal it leaves PFL3's direction intact: the contralateral DNa02 still wins in 8/8 seeds at
all six bearing errors, and rises at every one (92 -> 133 Hz at -135 degrees, 101 -> 126 at -90, 92 -> 100 at -45,
81 -> 88 at +45, 90 -> 116 at +90, 81 -> 125 at +135).

**A gain on both sides still moves a left-*minus*-right difference, which was registered as something that would
NOT happen.** It rises +9% at +-45 degrees, +24% and +29% at -90 and +90, +44% and +53% at -135 and +135. Two
different mechanisms, and the first write-up gave the wrong one for the headline case. At +-45 and +-90 it is
**rectification**: the ipsilateral DNa02 reads 0.0 Hz with the goal alone and cannot go below silent, so a gain
that is bilateral at the input lands on one side at the output. **At 180 degrees it is not.** There the quiet side
*leaves* zero (0.0 -> 25.9 Hz) and the difference grows only because the side already firing gains more than the
side that is not (55.1 -> 103.9, i.e. +48.8 against +25.9) - a threshold nonlinearity, not a floor. PFL2 alone also
leans right while that difference grows to the left, so the lean is not doing it either.

**And the rescue this describes is the model's floor, not the fly's wiring.** Facing *exactly* away, where PFL3's
sine rule has no side to prefer, DNa02 reads +55.1 Hz and clears `TURN_HZ` in 0 of 8 seeds on PFL3 alone, +78.0 Hz
in 8 of 8 with PFL2. That only works because the quiet DNa02 sits at exactly 0.0 Hz - which it does in 48 of 48
runs here, and which a real DNa02 does not: it has a spontaneous rate and swings both ways. Nothing in the fly
guarantees the floor the result leans on, and nothing in this model's cold 1-second-from-rest setup is the game.

**The game-side claim is RETRACTED: PFL2 is not what carries her over the threshold there.** The earlier version of
this bullet said that silencing PFL2 facing exactly away left her at a +56 Hz turn, under the `TURN_HZ` of 60, so
PFL2's +8 Hz "is the difference between her turning and not". That came from a control whose two arms sat in
different worlds - the PFL2-on arm was read mid-self-check with a fruity patch in the air (worth ~26 Hz of leftward
DNa02 on its own) and sleep pressure at 0.90, the PFL2-off arm ~30 steps later after a `scene roam` had wiped the
patch, with a different RNG state. Three confounds, each larger than the effect. Run **paired** instead - one
freshly built game, brain reset to rest, same world and the same world seed, silence -> 20 steps -> release -> 20
steps, over 8 brain seeds (`python sim.py`, last block) - and it comes out the other way: **+64 Hz of turn with
PFL2 SILENCED (+60 to +68), at or over `TURN_HZ` in 8 of 8 seeds**, against +104 released (+86 to +122). So in the
game PFL2 raises a turn she already makes without it by about **60%** (x1.6); it is a gain on her turning, which is
what the paper says it is, and it is not a rescue. The same fresh game facing exactly away reads PFL2 148 Hz on
both sides, PFL3 down to its floor 0/21, DNa02 121/21. The quiet side's 21 Hz there is PFL2's OWN doing - with
PFL2 silenced the game's quiet side reads exactly 0.0, the same floor as the experiment - so the reason the rescue
does not transfer is not a raised floor but a raised DRIVING side: at the game's hotter operating point it is
already at 64 Hz facing away - with the quiet side at 0, that difference IS the driving side - past
`TURN_HZ` before PFL2 adds anything.

**And the backing-up half: she does not back up, by about 2 Hz, and on one seed in eight she does.** That is the
pre-registered wrinkle, registered before measuring and deliberately left alone. PFL2's +153 synapses onto MDN get
it to 25.4 Hz at the experiment's worst operating point (27.7 on a deliberately hotter live set) and **27.4 Hz in a
fresh game, 26.5-30.5 across 8 brain seeds - over the `CMD_HZ` of 30 on one of them**, where `lab.react` puts her
legs in reverse. The earlier "3.5 Hz in the game" was read at step ~1000 of the self-check with sleep pressure at
0.90, which halves everything downstream; it made a 2 Hz margin look like 26. Two further places the margin does
not survive, both stated rather than buried: the game charts a command row as the *mean* over a type's cells and
MDN is 4 of them, so on MDN's **busiest** cell the same runs read 55-69 Hz, well over; and **at the operating point
clause (d) was registered at** - PFL2 driven alone at 150 Hz on the hot live set, which is where its quoted margin
came from - MDN reaches **32.4 Hz, over, so (d) FAILS as registered** and holds only at the game's own operating
point. Both verdicts are printed by `goal_gain.py` and neither is quoted without the other; the earlier PASS had
been taken from whichever condition cleared. `GAIN_HZ` stays where it is: the 2 Hz is the measurement, not a knob.

One clause failed as written and is reported rather than reworded. (c) asked that PFL2 leave PFL3's direction intact
*and raise both sides*; the ipsilateral side is already 0.0 Hz with the goal alone, so at four of the six errors it
has nowhere to rise to (0.0 -> 0.0, reaching 0.4 and 0.5 Hz at -135 and +135). The direction half holds 8/8 at every
error. That silent side is not a detail - it is half of why the difference moved at all.

Known gaps: there is no ventral nerve cord and no body feedback, so most senses (heat, wind, most smells)
reach the brain's descending neurons only weakly and cannot move the legs on their own. Wind, for one, reaches
its antennal mechanosensory centre side by side but not its steering neuron DNa02 (see *Wind* above). What it sees
steers it only weakly and to one side (above).

## Files

| File | What it is |
|---|---|
| `play3d.py` | Launches the brain server and the Godot game |
| `server.py`, `sim.py` | The game's brain server and simulation (world, brain, missions) |
| `godot/main.gd` | The 3D game, built entirely in code |
| `fastbrain.py`, `fastcore.c` | The fast spiking brain (numba on desktop, C on Android) |
| `android_main.py` | Entry point for the brain server inside the Android app |
| `brain.py` | Neuron atlas (types, sides, regions, positions) and the Brian2 reference model |
| `lab.py` | World rules: food, threats, walking, frustration, hunger, thirst (`python lab.py` tests them) |
| `fly.py`, `brainproc.py`, `brainmap.py` | The terminal lab |
| `valence.py` | Builds the pleasure and pain neuron groups |
| `mind.py` | Its mind: arousal, broadcast, perturbational complexity, confidence scores |
| `vision.py`, `data/ol_columns.csv` | Its eyes: flyvis optic lobe model, mapped onto FlyWire's columns |
| `godot/eye_facets.gdshader`, `eye_hexmap.gdshader`, `compound_eye.gdshader` | Its facets as its brain gets them, the I panel's hex map, the Eyes view |
| `model.py`, `example.ipynb`, `figures.ipynb` | The original model and paper notebooks |

## Built on

This is a fork of [philshiu/Drosophila_brain_model](https://github.com/philshiu/Drosophila_brain_model),
which accompanies *A Drosophila computational brain model reveals sensorimotor processing*
(Shiu et al., Nature 2024; [bioRxiv preprint](https://www.biorxiv.org/content/10.1101/2023.05.02.539144v1)).
The original code, notebooks and instructions for reproducing the paper (including the Colab notebook
and the conda environment) are unchanged in this repository. The connectome is from
[FlyWire](https://flywire.ai/) (Dorkenwald et al. 2024; Schlegel et al. 2024).

<details>
<summary>Original model usage (from the paper repository)</summary>

With the original model you can activate or silence any set of neurons by FlyWire ID and get spike
times and rates back:

- *Activation*: neurons fire Poisson spikes at a fixed rate, modelling optogenetic activation.
- *Silencing*: all synapses to and from those neurons are set to zero.

See [example.ipynb](example.ipynb) for a tutorial ([open in Colab](https://colab.research.google.com/github/philshiu/Drosophila_brain_model/blob/main/example.ipynb)),
[model.py](model.py) for the model and [figures.ipynb](figures.ipynb) for the paper's figures. The raw
paper output is in this [online archive](https://doi.org/10.17617/3.CZODIW).

```bash
conda env create -f environment.yml
```

The paper used FlyWire version 630. For public version 783, change the config:

```python
config = {
    'path_res'  : './results/new',
    'path_comp' : './Completeness_783.csv',
    'path_con'  : './Connectivity_783.parquet',
    'n_proc'    : -1,
}
```

For faster Brian2, follow its [C++ code generation instructions](https://brian2.readthedocs.io/en/stable/introduction/install.html#requirements-for-c-code-generation).

</details>
