# Playtest: "This fly has no brain", as a sceptical motor-control researcher (2026-12-23)

Laptop view, 1280x800, headless browser. Three sessions at normal speed (one per wired contestant, not
every cable in each), then a scripted pass with animations skipped: all 24 contestant x start pairs, each with no cable
out, each of the 4 cables out, and "Run all 8 starts" each time (264 result sentences). Every number was
recomputed from `runs/no-brain/*.npz` with separate code. No new simulations.

## Wrong numbers
None of substance. 263 of 264 sentences match. The other is rounding: scrambled, start 15, brake out shows
9.1 mm, the saved run gives 9.151 (9.2). The page stores positions in 0.005 mm steps.

Mean forward distance (mm), 8 starts:

| cables | no brain | real | scrambled | mixed signals |
|---|---|---|---|---|
| all in | 10.39 | 7.53 | 8.32 | 9.48 |
| brake out | 10.39 | 10.39 | 9.01 | 10.38 |
| go signal out | 0.07 | -0.70 | -0.30 | 0.12 |
| volume limiter out | 10.39 | 7.23 | 8.30 | 9.11 |

## Explanations the runs do not support
1. **"Shuffled brains slow the fly too, but less on average" depends on our scaling choice.** It holds on
   the shared scale used here (path length in spread-v3 B: real shorter than scrambled in 40/40 pairs).
   With each brain on its own scale (spread-v3 A) it reverses: scrambled 8.31 mm, real 9.38 mm, and real
   is shorter in only 3/60 pairs. Mixed signals is then a coin toss (real shorter in 33/60).
   The page does not mention this.
2. **"Leg program unplugged" was never run.** `key()` returns the brainless, go-signal-off recording for
   both lanes. The leg controller was still running at zero command. The wired lane shows the brainless
   fly's recording, although the info box says "Each run was simulated beforehand". The feet also shift
   0.5-0.9 mm while settling, so "neither fly moves a leg" is too strong; "takes a step" is fine.
3. **There is no "volume limiter" part.** Pulling it swaps the shared scale for the brain's own. The
   signal is small relative to the loudest brain in the set; nothing holds it down.
4. **Scrambled, brake out: "The brake was only part of what held it back" is true but unexplained.** The
   rest fits another hand-written rule: backward neurons (MDN) reduce drive. That readout averages 0.50
   in scrambled, 0.01 in real. Forward, backward and turn rules have no cable and are not mentioned.

The main explanation **is supported** for real wiring: removing only the brake moves all 8 starts to within
0.04 mm of the brainless fly. Same for mixed signals (within 0.02 mm).

## Overclaims and suggested wording
| Now | Suggested |
|---|---|
| "The same neurons, connected at random." | "The same neurons. Each keeps its number of connections, but the targets are shuffled." |
| "Shuffled brains slow the fly too, but less on average" | "On the shared scale we chose, shuffled brains slow the fly less. With each brain on its own scale, scrambled slows it more." |
| "Barely visible: 0.9° away from the ball on average." | "No clear direction: 0.9° on average, away in 4 of 8 starts." |
| "Turned up 46×, 25°, away in 8 of 8" | Add: "33-49° with the ball on the left, 9-13° on the right." |
| "Without it, a brain makes no difference." | "In this model the brain only sends a speed and a turn command. With no leg program, nothing carries them out." |
| "Without it neither fly moves a leg." | "With no walking command, neither fly takes a step. (Shown with the standing recording.)" |
| "Volume limiter: Keeps its steering signal quiet." | "Steering volume: we set it the same for every brain. Pull to turn this one up." |
| "What held the wired fly back?" | Fine, but add near a win: "Further is not better: slowing is what our rule asks for." |
| "They react to the ball." | "They get a computed signal of how fast the ball looms." (no eye is simulated) |
| "The rest of the brain is silent" | "The rest of the brain is left out." |

**Is "no brain" fair?** Yes: no neurons, constant drive 1.0 to both sides. But both flies share that drive
and the leg controller, so the comparison is "constant command" against "constant command plus brain
signals through our rules". The info box says so; the first screen does not.

**Are wins meaningful?** The gaps are consistent, not noise: no brain minus real is 2.86 mm (range
2.57-3.19). But the 8 starts are one brain with 8 first steps, not 8 flies. The real wiring is a single
connectome. The 1 mm dead-heat line hides a steady effect for mixed signals: "2 wins, 6 dead heats",
yet no brain is ahead in all 8, by 0.68-1.23 mm. Suggest "ahead in all 8, by under 1 mm in 6".

Nothing says a real fly would do this or that the wiring walks by itself; the caption under the race
credits the leg program. The headline "No brain wins" can still be read as "the brain is useless".

## Bugs (each seen at least twice)
1. **Swerve label contradicts its own number.** Scrambled, start 13: "Barely a swerve", 13° off. Real,
   start 13: "It swerves away from the ball", 9° off. The label uses the change (8° cut-off), the text the
   total. The text also drops direction: scrambled 13 turns *toward* the ball, and real 13 goes from 1.4°
   toward to 8.6° away, both shown unsigned.
2. **"No brain leads by 0.9 mm." turns into "Dead heat."** Mixed signals, starts 14 and 15. The live call
   uses 0.35 mm, the result 1 mm.

Minor: cables cover the 5 mm or 10 mm label in several views.

## What checked out
- Distance is the thorax displacement along the starting heading (matches `forward_mm` to 0.00003 mm). The info box
  says "straight ahead from the start line"; the race screen does not. Path length is about 40% longer.
- Page poses equal the saved physics poses to 0.0025 mm. Both flies share one clock; measured 5.0x slow.
- Win counts, averages, headings, factors and the match report. No console errors.
- "Creeps backwards" is due to the brake: with go and brake both out, those starts end within 0.15 mm of 0.
- Mixed signals is described correctly. Each start has its own shuffle, as stated.

## Not tested
Phone sizes, dragging cables, keyboard play, other browsers, sound. The page has no export, share button
or outgoing link. The connectome and the 2,721 count were not re-derived. The own-scale comparison uses
saved path lengths from 30 starts, not this page's recordings.
