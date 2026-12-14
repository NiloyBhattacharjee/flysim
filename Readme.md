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

The fly walks on its own. Use the buttons on the left to give it sugar, salt, water or bitter
poison, scare it with a shadow, cover its mouth, put glass in front of food, or bring in a
courting male. Scenes set up the floor for you (obstacle course, pain zone, glass maze, learning
test). With the left mouse button you place rocks, food, drops of vinegar, heat lamps and cold spots.

The bottom bar shows what the brain is doing right now: its feeding neuron (EAT), its escape
neuron (RUN), pleasure, pain, frustration, hunger and sleep need, followed by a plain-language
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

Every number carries a **confidence score**: 100 x grounding^0.35 x reliability^0.30 x validation^0.35,
that is, how directly it comes from the wiring, how steady it is against the effect it should detect,
and how well the measure tracks conscious state in real animals. The index is an interpretation, so its
confidence stays below about 40% by construction.

What it shows: isoflurane, modelled after Hines et al. 2024 as weaker excitatory release (the strength,
x0.4, is our choice), lowers complexity by more than half (0.31 to 0.14), as anaesthesia lowers it in animals. What it can't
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
senses here, and a bump driven into it vanishes within 50 ms, so the game shows no heading.

**Smell steering** (tried and not used). Each antenna smells at its own spot, 0.15 mm either side of the
midline, and drives its own side's receptor neurons (FlyWire labels them by antenna; their ~30-40% stronger
ipsilateral output, Gaudry et al. 2013, is in the wiring). Following a learned smell is still scripted: the
mushroom body says whether, the map says where. Its brain doesn't steer by itself
(`experiments/smell_steer.py`, 30 trials of 400 ms per side; numbers are left-minus-right firing with the
source on the left, minus the same with it on the right):

| | one antenna only | real spacing (~5% more on the near side) |
|---|---|---|
| vinegar projection neurons | +34 Hz (z 69) | -0.6 to +1.5 Hz (z -1 to +3) |
| DNa02, vinegar naive / good / bad | +26 / +26 / +23 Hz | +2.7 / +2.8 / +1.8 Hz (z 1-2) |
| DNa02, fruity naive / good / bad | +26 / +28 / +27 Hz | +3.0 / +2.0 / -2.2 Hz (z -1.5 to 1.7) |

The right sign with one antenna, but: any smell drives the left DNa02 (20-45 Hz) while the right stays near
silent, so it would always turn left; learning a smell as bad doesn't flip the difference, so it couldn't turn
away; and at a real antenna spacing the difference shrinks to ~2-3 Hz (consistent for vinegar, z ~3 pooled,
not for fruity), far below the 60 Hz it takes to turn.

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
game (`python sim.py`), DN1a fire ~12 Hz at 25 C in the morning, 0 in a 15 C room, ~54 in a 35 C room and ~38 with a cold
spot under the fly. At 85% sleep need a calm fly stays awake at 25 C (vote ~0) and falls asleep at 15 C (vote -0.29).
Asleep, its senses reach the brain at 30%, so warmth lifts DN1a less and wakes it only weakly.

### Chart mode (C)

![Chart mode, live: the fly is given sugar, scared, then courted by a male, while every chart updates](docs/chart-mode.gif)

*13 seconds of chart mode: the fly eats sugar (eat, pleasure and the sugar and fruity senses rise), is scared by a shadow (an escape spike), then a male arrives (his cVA smell shows under senses).*

Press **C** to track everything at once while you watch the fly act. On the left are a live camera
on the fly and its live brain. On the right:

- **Commands to its body**: the eat, escape, backward, forward, steering and heat/humidity
  command neurons, and the clock neurons DN1a, last 10 s.
- **Feelings**: pleasure, pain, frustration, hunger and sleep need, last 60 s.
- **Regions firing**: the share of each brain region's cells firing right now.
- **Senses**: its taste, touch, shadow, smell and temperature receptors, last 10 s.
- **Whole brain**: a raster of all 138,639 neurons grouped by region, last 10 s.

### Also in the game

| | |
|---|---|
| **Day, night and sleep** | A 4-minute day. A calm fly falls asleep (sooner at night), senses less while asleep, and wakes when disturbed. Keep it awake and it gets sluggish, then sleeps longer to recover. A cold room makes it sleep more in the morning through its clock neurons DN1a, and a warm one keeps it up (see *Cold mornings*). |
| **A courting male** | He follows her and sings. His song reaches her hearing organ and his cVA pheromone her antenna; in this model the song startles her into jumping away. |
| **Learning** | Pair a smell with reward or punishment. Its mushroom body learns, and later it steers toward or away from that smell. It can learn four smells: fruity (sugar), musty (poison), vinegar (drops you place) and the male's cVA (teach her to avoid him). CO2 and mould (geosmin) aren't tracked by memory: in this wiring they barely activate its Kenyon cells, and in real flies they are hard-wired alarms. |
| **Hunger** | A starved fly's sugar neurons respond more and its bitter neurons less. A full fly stops eating. |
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
  *Cold mornings*).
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
  (escape), MDN (backward), DNp09 (forward) and DNa02 (steer). The legs and wings are animation on
  top of that (inverse kinematics and a tripod gait), not a physics model of the fly's body.

## The science, and its limits

What comes straight from the wiring:
sugar driving the feeding neuron, bitter vetoing it, looming shadows driving escape, the spread of
activity after any stimulus, and every partner list in the inspector.

What is added on top, and labelled as such in the game:

- **Smell fix.** 54 antennal-lobe neurons with low-confidence transmitter predictions are treated as
  inhibitory. Without that, any odor floods the brain; with it, 3-6% of Kenyon cells respond, as in a
  real fly.
- **Corrected wiring.** il3LN6, a GABA antennal-lobe neuron, is excitatory in the published connectome
  file, so taste on the right side spreads much further than on the left
  (philshiu/Drosophila_brain_model#11). The game flips both il3LN6 cells by default. The full correction gives about
  2,900 neurons the sign of their known transmitter (`known_nt`, Schlegel et al. 2024; GABA and
  glutamate inhibitory, acetylcholine excitatory). Sugar to MN9, the bitter veto and escape behave the
  same under all three settings (`python sim.py` checks them).
- **The feeding latch** is straight from the wiring (philshiu/Drosophila_brain_model#12): CB0216's two
  cells excite each other through about 455 synapses each way, and nothing in the model tires them, so
  once on it stays on. Only CB4149 switches it on: eating sugar alone never does (CB0216 stays at 0 Hz), so a feeding fly
  stops when it is full or the dish is empty. Real neurons adapt. With spike-frequency adaptation (`FastBrain(fatigue_mv=...)`)
  the latch still holds for 5 s at up to 1 mV per spike, and can't be set at all from 1.5 mV. The game
  runs without adaptation, as in the published model.
- **Learning.** Dopamine-gated depression at Kenyon cell to output neuron synapses. The teaching signal is
  delivered directly, because taste barely reaches the dopamine cells in this model. Memories fade
  over time, and meeting a smell with nothing following weakens the memory (extinction).
- **Hunger.** Starved flies' sugar neurons respond more and their bitter neurons less
  (Inagaki et al. 2012, 2014). Modelled as input gain.
- **Pleasure and pain.** We can't ask a fly what it feels. The meters show neurons that fire only for
  good tastes, or only for bitter or a looming threat.
- **Sleep.** Sleep need, falling asleep, the dulled senses and the recovery sleep are rules, not wiring.
  The real sleep-drive (ER5, the R2 ring neurons) and clock neurons (s-LNv, l-LNv, LNd) are driven by
  sleep need and time of day so you can see them, but in this model they barely affect anything else.
  One link is added on purpose: the clock neurons DN1a fire tonically (a bias current standing in for the clock),
  faster with warmth and silent with cold through the wiring, and in the morning their firing counts as a wake vote
  (a rule; Alpert et al. 2020, see *Cold mornings*).
- **The male** is scripted. Only her response is the brain: his song drives her hearing organ at about
  360 Hz and her escape neuron to about 60 Hz. Her courtship-decision neurons (pC1, vpoEN) never respond.
- **Frustration.** Not in the wiring at all; a game layer that builds when the brain says eat but
  the mouth is covered.

- **Its eyes** are a second model: flyvis for the optic lobe, the FlyWire spiking model after it. To keep up
  with real time on a CPU:
  - Each eye has 721 facets, the size flyvis was trained at (the real eye has ~750), on a regular grid;
    the real one is denser in front.
  - Only each cell type's strongest responses spike.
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
  / +25 Hz, a left turn every ~3.4 s at normal speed, and at slow speed the escape neuron passes 60 Hz in 2.9% of
  50 ms steps (jumps); standing still: 0. The veer comes from the motion channels alone (with them off: L-R ~0),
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
  `experiments/optomotor.py walk`). A still drum gives 0/0 (`experiments/optomotor.py`). Nothing is subtracted to hide it.
  `-- test head` in Godot switches each DNp15 on in turn. The proboscis stays on the body.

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
| `lab.py` | World rules: food, threats, walking, frustration, hunger (`python lab.py` tests them) |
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
