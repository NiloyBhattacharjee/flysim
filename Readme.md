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

- **Commands to its body**: the eat, escape, backward, forward, steering, heat/humidity, moist-air, ocellus
  (DNp28 L/R), bitter DN (DNp42) and head (DNp15 L/R) command neurons, and the clock neurons DN1a, last 10 s.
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
| **Thirst** | Thirst rises slowly (a third as fast as hunger) and falls as it drinks. A thirsty fly on water drinks; a quenched one ignores it. Bitter in the water stops it. |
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
sugar driving the feeding neuron, water driving it too once thirst (an added rule) pushes its input above ~190 Hz, bitter vetoing both, looming shadows driving escape, the spread of
activity after any stimulus, and every partner list in the inspector.

What is added on top, and labelled as such in the game:

- **Smell fix.** 54 antennal-lobe neurons with low-confidence transmitter predictions are treated as
  inhibitory. Without that, any odor floods the brain; with it, 3-6% of Kenyon cells respond, as in a
  real fly.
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
  glutamate inhibitory, acetylcholine excitatory). Sugar to MN9, the bitter veto and escape behave the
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
  over time, and meeting a smell with nothing following weakens the memory (extinction) — a flat decay, not the
  compartment-specific dopaminergic event Felsenberg et al. 2018 describe.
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
- **Hunger.** Starved flies' sugar neurons respond more and their bitter neurons less
  (Inagaki et al. 2012, 2014). Modelled as input gain.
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
  pC1a fire ~27 Hz and DNp37 ~22 Hz (`python sim.py`), a mated female's 0 and 0. `experiments/mated.py` (seeds 4-6,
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
  decays to 0 over 25 s. Like her mating status, that drive ignores sleep. In the game it gives pC1d 110 Hz, aIPg1
  20 Hz and DNa11 40 Hz (`python sim.py`). `experiments/aggression.py` (seeds 4-6, 1 s, per-seed max Hz): pC1d at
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
  drive probed, aIPg3 only trickles (2/2/1 Hz at the game's 100 Hz, 0 at 60 Hz) and pC1e reaches at most 0/3/2 Hz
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
