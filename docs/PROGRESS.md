# Progress log

Running log so a later session can resume. Newest entry first. Scope: `PLAN.md`.

## 2026-12-23: "Who gets the credit?" (branch feat/no-brain)

- The owner found the "Who does what?" panel too wordy. It is now a guessing game with five behaviours. Each
  answer shows two recordings, then one everyday comparison, then the old text folded under "Numbers".
- Slowing and turning credit the brain and the builders. Turning also accepts luck: at the shared volume it goes
  away from the ball in only 4 of 8 starts. The exact wiring is credited to our volume setting.
- The turning replay is start 1, the largest of the eight (49 degrees); the numbers say so.

## 2026-12-23: shared cables (branch feat/no-brain)

- The owner pulled the leg link and asked why the brainless fly stopped too. Both flies use the leg link
  and the go signal, but the picture ran every cable to one fly. Shared cables now split to both flies,
  come loose at both, and say "Shared by both flies". The result text answers that question first.
- With either shared cable out the ball reaches the fly in 8 of 8 starts for every wiring, and the run ends
  there. With both in it never does. Fly and ball are the same colour, so the fly now gets a white edge.
- With a shared cable out, "Run all 8 starts" no longer calls standing still a win. No numbers changed.

## 2026-12-23: outsider fixes (branch feat/no-brain)

- The 8 races are now eight small numbered races with the winner marked. Sideways drift is left out of
  that picture only; the distances and winners are unchanged.
- "What is real?" starts with three plain lines, the ending keeps one sentence, and the expert version
  opens on the race and the choice of rival. The zig-zag mark in the head is gone.

## 2026-12-23: one question at a time (branch feat/no-brain)

- Two simulated outsiders followed the race but got lost once all the cables appeared. The simple version
  now has one next step each time: pull the red cable, guess whether it was luck (8 races), guess what a
  shuffled brain does, then the ending. Other cables, distances and the report are behind "I know this field".
- The page now says that slowing was the builders' choice. Checked against published abstracts: flies take
  off from looming objects (von Reyn et al. 2014, doi:10.1038/nn.3741) and flee or freeze in a closed arena
  (Zacarias et al. 2018, doi:10.1038/s41467-018-05875-1).

## 2026-12-23: playtest fixes (branch feat/no-brain)

Three simulated players (reports in `docs/playtests/`). Each finding was rechecked against the saved runs.

- Wording corrected. "Leg program unplugged" is now "Leg link": no walking command arrives, and both
  lanes show one standing recording. "Volume limiter" is now "Steering volume", a setting and not a part.
- "Shuffled brains slow the fly less" was removed. It holds on the shared scale (spread-v3 B). With each
  brain on its own scale (spread-v3 A, seeds 10 to 29) it reverses: mean path 9.4 mm real, 8.3 mm shuffled.
- Turns are always given as away from or toward the ball. The dead-heat line is 0.35 mm everywhere, so
  the real wiring and both shuffles now lose all 8 starts with every cable in.
- New opening: the brainless fly walks past the ball first, then the race. Cables arrive after the first
  one is pulled, and there is an ending. "I know this field" gives names, methods and a choice of rival.
- Keyboard: held and doubled presses do one thing, a short drag springs back, focus stays on the page
  during a race, and distances are in the announced text.
- The page says that the eight starts are one brain, not eight flies.

## 2026-12-23: live-sport interface (branch feat/no-brain)

- The owner picked direction A: back a fly, watch the race, pull a cable off the wired fly, run it
  again. Same recordings and numbers as the first version; only the interface changed.
- One cable is out at a time, and a faint fly shows the run with every cable in. "Next challenger"
  changes both the start and the wiring. The match report fills in as cables are tried.
- The display font is Archivo (SIL OFL 1.1), subset and embedded; licence in `play/fonts/OFL.txt`.

## 2026-12-23: "This fly has no brain", first playable version (branch feat/no-brain)

- Design: `docs/no-brain-design.md`. Record and build: `scripts/no_brain.py record`, then `build`;
  open `play/index.html` (gitignored, 2 MB, self-contained). 208 episodes, seeds 10-17, MaleCNS k = 3.
- Check: all 32 default recordings reproduce the spread-v3 B headings exactly (0.0 deg).
- Exploratory, not registered (8 seeds, one loom side each, mean distance along the start heading):
  no brain 10.4 mm, real 7.5, rewired 8.3, sign_shuffled 9.5. Real is the slowest on all 8 seeds.
  Without the hand-written escape -> slowing rule, real equals no brain (10.4 mm).
- FlyGym 2.1.0 quirk: this fly has no separate `c_head` body, and `get_body_positions` silently
  returns the last body for it. The recorder now refuses segments the physics model lacks.
- Waiting at Gate A: the owner plays it. Not done: the report for professionals (stage 4).

## 2026-12-23: wording corrections in the result notes (branch feat/no-brain)

- A review found overstated wording; each point was re-checked on the saved episodes. No table,
  registered rule or verdict changed. Corrected: why shared-scale steering grew at k = 4 (smaller
  scale, not a stronger brain), the "10–400×" null scales (not true of sign_shuffled), the
  strong-edge reading of BANC, and one unreported dead seed in v4a. Added to `docs/metrics.md`:
  "Limits of the claim rule".

## 2026-12-22: spread-v4c, a wider k = 4 subgraph (branch spread-v4c, on spread-v4b)

- Owner follow-up (c), option B, registered before any code. k = 4, min_weight = 5, the v3
  A/B design, seeds 10–29, m = 18. `load_looming` gained a `k` parameter.
- Sizes: malecns 23,294 neurons / 1.16 M edges, flywire 11,643 / 356 k, BANC 3,722 / 69 k.
  BANC's readout coverage rises from 0.33 to 0.73. Peak RSS 2.9 GB; runs 35–55 min, 4 parallel.
- Result (`docs/results/spread-v4c.md`, reading in `spread-v4c-reading.md`):
  - E_real under A barely moves: malecns +28.5°, flywire +16.5°, BANC −32.1°. So BANC's
    toward-turning is not a k = 3 coverage artefact (prediction "BANC ≥ 0" failed).
  - Shared scale: 3 of 5 v2 claims survive (1 of 5 at k = 3); real brains steer +2.4° /
    +1.8° / −0.2° (prediction "< 1°" failed for malecns and flywire).

## 2026-12-22: spread-v4b, a scale-free sign readout (branch spread-v4b, on spread-v4a)

- Owner follow-up (b), registered before any code. Each brain runs open loop on the same 20
  recorded looming stimuli (no_brain episodes, seeds 30–39, both sides). D = mean of
  −σ · sign(raw turn_left − turn_right), so no scale can change it. 1,000 draws per null, m = 9.
- New: `scalefree.py` (stimulus recording, open-loop asymmetry, away score, two-sided
  permutation test) and `scripts/spread_v4b.py`.
- Result (`docs/results/spread-v4b.md`, reading in `spread-v4b-reading.md`):
  - malecns D = +1: away on every stimulus, both sides.
  - flywire and BANC D = 0: a fixed rightward bias on both sides; only its size moves with
    the loom (away for flywire, toward for BANC). Prediction failed for flywire (+1 expected).
  - No evidence vs rewired / sign_shuffled anywhere (about 1 in 5 null wirings also reach
    +1); real > lat_rewired everywhere, because lat_rewired is always −1.
  - malecns took 84 min, over the registered "< 1 h" budget.

## 2026-12-22: spread-v4a, coverage matching by edge sub-sampling (branch spread-v4a, on deps-flyconn-0.5.1)

- Owner follow-up (a), registered before any code. Each seed keeps each edge of the v2
  subgraph with p = T/C (malecns 0.4478, flywire 0.4574). Achieved coverage is 0.337 / 0.331
  against BANC's 0.333. m = 12.
- New: `subgraph.subsample_edges`, and `runner.run_condition` (the v3 loop, reusable).
  Pipeline check: p = 1 reproduces v3 A exactly under flyconn 0.5.1.
- Result (`docs/results/spread-v4a.md`, reading in `spread-v4a-reading.md`):
  - malecns still turns away: +24.3° (+10.1 to +36.4).
  - flywire is inconclusive: +7.3°, the interval covers 0, and the SD over sub-samples is 26°.
  - So v3's "coverage can explain BANC's sign" holds only for threshold matching. BANC
    resembles a strong-edge-only subgraph, not a randomly sparser one.
  - Shared scale: the real brains steer < 0.5° again.

## 2026-12-22: flyconn 0.5.1 (branch deps-flyconn-0.5.1)

- The pin moves from `>=0.4,<0.5` to `>=0.5.1,<0.6`. 0.5.1 re-pins the BANC v888 metadata:
  the edges are identical, and `side` is filled in for neurons that had none.
- Drift check against the shared cache (rebuilt with 0.5.1 on 2026-12-18):
  - malecns and flywire: no change. Re-resolving the I/O maps gives the same ids, and the
    subgraphs are 2,721 / 1,539 neurons as before.
  - BANC subgraph: unchanged (803 neurons, 6,308 edges, coverage 0.3330), because the
    committed I/O map is fixed.
  - BANC: re-resolving the map *would* add 4 loom_left and 1 loom_right neurons. The
    registered map in `data/iomaps/looming@1/` is kept as it is.
  - BANC: every neuron in the subgraph now has a side (390 left, 413 right). So
    `lat_rewired`'s side blocks for BANC differ from the ones spread-v3 used. The v3 BANC
    `lat_rewired` numbers were made with the 0.4.0 labels. Later BANC `lat_rewired` results
    are not directly comparable with them; real, rewired and sign_shuffled are.

## 2026-10-27: spread-v3 robustness (branch m4-spread-v3, stacked on m3-spread-v2)

- The owner approved four checks. They were registered in `docs/metrics.md` and committed
  before any code that produces numbers:
  - held-out seeds 10–29;
  - a shared turn scale (B);
  - a laterality-preserving null `lat_rewired` (`nulls.lateral_rewire`, logged in
    `upstream-notes.md`);
  - readout-coverage matching by min_weight (malecns 25, flywire 15, BANC 5, chosen before
    any episode).
- m = 30, Bonferroni 99.833 %, 100k resamples. 10 runs, 41–78 min each, 4 in parallel. All
  replay checks were exact, and all lat draws were fully shuffled.
- Result (`docs/results/spread-v3.md`, reading in `spread-v3-reading.md`):
  - All five v2 claims replicate on held-out seeds under per-brain scaling (A).
  - Under a shared scale (B), the real brains steer < 1°. Only malecns real > sign_shuffled
    survives (+0.54°). The other four are normalisation-dependent.
  - Real > lat_rewired everywhere. This is carried by lat_rewired turning hard toward the
    loom (−47° to −68°), not by the real brains turning away.
  - At BANC-level coverage, malecns (−5.4°) and flywire (−29.8°) turn toward, like BANC
    (−31.9°). Coverage can explain BANC's sign. The v2 sign depends on the edge threshold.
- Next (needs the owner): option B (wider subgraph); a second coverage-matching method; a
  scale-free readout.

## 2026-10-27: spread-v2 (branch m3-spread-v2, stacked on m2-subgraph)

- The owner chose option A (spread-v2 before widening the subgraph). Registered in
  `docs/metrics.md` before the code and before any run:
  - **replay baseline:** each episode's own drive is replayed symmetrically on the same seed,
    so speed is matched and steering is removed;
  - **fixed readout scale:** open-loop calibration per brain, with one shared scale for
    turn_left and turn_right; decoder gains 0.25 / 0.5 / 0.5 / 0.5;
  - **headline:** a Bonferroni 99.17 % interval over m = 6 comparisons.
- Code: `LevelAPolicy.calibrate`, `rollout.replay_drive` / `symmetric`, `metrics.spread_v2`,
  `datasets.load_looming`, `scripts/spread_v2.py`. A physics test checks that a replay
  reproduces its episode exactly; in all runs the replay check is 0.0°.
- Result (`docs/results/spread-v2.md`, reading in `spread-v2-reading.md`):
  - malecns real > both nulls (+29.1°, +26.7°);
  - flywire real > both nulls (+15.4°, +17.2°);
  - BANC real < rewired (−31.2°: it turns *toward* the loom), and no evidence against
    sign_shuffled;
  - toy: no evidence (pipeline check).
- Exploratory diagnostics:
  - the effect comes from the scale fix (the raw turn signal is about 1e-3 of saturation),
    not from the replay;
  - side labels are consistent (LPLC2/LC4 → giant fibre is 100 % ipsilateral everywhere);
  - no direct loom → DNa02 synapses;
  - BANC has low coverage: DNa02 in-subgraph input is 24 % vs 56–70 %, and LPLC2 → GF is 473
    vs 4,862 synapses in malecns, lopsided.
- Not claimed: that flies steer away using DNa02 (Level A, silent rest of brain, amplified
  1e-3 signal).
- Next (each needs a registration or the owner's go-ahead): robustness of the sign
  (reference amplitude, held-out seeds); a coverage-matched comparison; option B (wider
  subgraph) measured with v2.

## 2026-10-26: M2 real-connectome subgraphs, DN direction, verified citations (branch m2-subgraph)

- **Citations** checked by DOI (subagent, web). Fixes: LC4 is von Reyn et al. 2017
  *Neuron*, not Nat Neurosci; DNa02 now cites Rayshubskiy et al. 2025 eLife (the published
  version) plus Yang et al. 2024 Cell (which tests DNa02 and DNg13, not DNa01); DNp09 only
  partly supports "forward" (P9 walking includes ipsilateral turning); the giant fibre cites
  Namiki 2018 eLife (DNp01) + von Reyn 2017. The resolved maps were regenerated: same
  neuron ids, new citation text.
- **Subgraph brains** (`subgraph.py`): k-hop input→readout paths, BFS over the store a
  frontier at a time. With k=3 and min_weight 5: malecns 2,721 neurons / 100,596 edges,
  flywire 1,539 / 29,962, banc 803 / 6,308. Under 1 s to build, at most 1.5 GB RSS.
  Normalisation uses whole-dataset input totals (`input_synapses_total`, or the sum of stored
  edges for flywire).
- **DN direction** (`checks.py`, physics test + `scripts/dn_direction.py`, 10 seeds): clamped
  turn_left=0.1 → +10.0° (SD 1.1), turn_right=0.1 → −10.1° over 0.3 s; linear up to 0.5
  (±49°). A readout of 0.001 gives about 0.1°. Correct per Yang 2024 / Rayshubskiy 2025
  (ipsilateral turning).
- **Open loop** (`scripts/open_loop.py`): real subgraphs drive escape (DNp01) to 0.01–0.14
  but steering DNs only to about 1e-3; the rewired nulls give about 1e-2 on every readout.
  This probe ran before the registration and is disclosed there.
- **spread-v1 on real subgraphs** (registered in `docs/metrics.md` before running; results in
  `docs/results/spread-v1-real.md`): 5 of 6 wiring comparisons give no evidence. BANC
  real − rewired = +0.27° (CI 0.02 to 0.51) passes the registered rule but not Bonferroni
  (99.17 % CI −0.06 to 0.60), and correlates with per-seed drift (r = 0.64). The likely
  cause is the uneven left/right escape slowing interacting with drift, not steering.
- Next (each needs owner input or a new registration):
  - spread-v2: remove the drift × slowing confound and fix the readout scale up front;
  - larger k or a lower min_weight to see whether more of the steering pathway is reached
    (memory grows fast past k=3);
  - LIF stepping API upstream (owner's batched flyconn milestone).

## 2026-10-25: CI green, M1 I/O maps, spread-v1 on the toy (branches ci-green, m1-iomaps)

- **CI (PR #1, ci-green):** run 40176798299 passed on ubuntu-24.04 and macos-latest × py3.12/3.13
  (17 passed on each). MuJoCo/FlyGym install and run headless on the Linux runner, so the physics
  tests run there. `FLYCONN_GYM_SKIP_PHYSICS=1` skips them if a runner ever can't.
- **M1 maps:** `LOOMING_V1` spec (LPLC2+LC4 per lobe → DNp09 forward, MDN backward
  (optional), DNa02 L/R turn, DNp01 escape) is resolved from cached flyconn stores (neuron
  tables only) into `data/iomaps/looming@1/{malecns@1.0,banc@888,flywire@783}.json` with
  store provenance; counts are in `docs/iomaps.md`. Loom-input counts:

  | dataset | loom_left | loom_right |
  |---|---|---|
  | malecns@1.0 | 165 | 146 |
  | banc@888 | 135 | 153 |
  | flywire@783 | 162 | 152 |

  The DN sets have 1–4 neurons each. flywire@783 has no MDN annotation in any column (MaleCNS's
  `fafb_783_cell_type` says "MDN"), so `backward` is optional and missing there.
  manc@1.2.1 can't host looming (no optic lobe). Citations are marked UNVERIFIED (from memory).
- **spread-v1** (pre-registered in `docs/metrics.md`, committed before the run; 10 seeds ×
  2 sides × 4 variants, 401 s wall):
  - controller drift (no_brain) is seed-dependent: mean −1.75°, SD 8.95°, range −13.4 to +12.8°.
    The "+12.8° drift" in the 2026-10-24 entry was seed 0 only.
  - Brain effect E_v, drift-corrected turn-away:

    | variant | E_v | 95 % CI |
    |---|---|---|
    | real | +1.26° | 0.57 to 1.92 |
    | rewired | −0.86° | −2.92 to 1.24 |
    | sign_shuffled | +1.25° | −0.67 to 3.02 |

  - Wiring effect: real − rewired +2.11° (CI −0.03 to 4.39), real − sign_shuffled +0.01°
    (−1.52 to 1.75). Both are **no evidence**, as pre-registered for an arbitrary toy map.
- Next:
  - run the loop on a real-connectome subnetwork: a k-hop subgraph between the loom inputs and the
    DN readouts, so the rate model stays small (no whole-brain runs on the shared laptop);
  - check the citations;
  - a dedicated DN-direction check (does DNa02-left actually turn the body left at Level A
    through the decoder?);
  - the LIF stepping API is going into a batched flyconn milestone (owner's call).

## 2026-10-24: M0 + Level A tracer bullet (branch m0-tracer)

- Scaffold: uv, Python 3.12 (`>=3.12,<3.15`), src layout, Apache-2.0, ruff, pyright strict
  (same relaxations as flyconn), pytest with hypothesis, `scripts/check.sh`, and a CI file
  (`.github/workflows/ci.yml`; not pushed, no remote exists).
  Resolved: flyconn 0.4.0 (PyPI), flygym 2.1.0, mujoco 3.9.0, gymnasium 1.4.0, torch 2.14.1.
- **flygym 2.x findings:** the walking controllers moved out of `flygym` into the bundled
  `flygym_demo.complex_terrain` module. `HybridTurningController.step(descending_signal (2,), obs)`
  sets CPG amplitude per side and reverses frequency for negative drive. Measured with
  `scripts/spike_walk.py`, 0.5 s:
  - (1, 1) walks 6.0 mm forward;
  - (1.2, 0.4) turns right (Δy −2.9 mm);
  - (0.4, 1.2) turns left (Δy +4.0 mm);
  - (0, 0) stands still.
  Convention: left drive > right drive turns right.
- **Speed (M4 Pro CPU, headless):** 1,444 physics steps/s at a 0.1 ms timestep, 0.14× real time
  (`spike_walk.py`). In the full loop with rendering (rate brain on the 120-neuron toy graph
  plus a 320×240 camera): 1,294–1,355 steps/s, so the toy brain costs almost nothing.
- **Stepping API:** flyconn's `simulate()` can't advance in chunks with persistent state
  (details and proposed API in `docs/upstream-notes.md`). v0 uses `RateBrain`, a rate model
  over flyconn's signed, input-normalised `ConnectivityMatrix`.
- **Loop:** `LoomingWalkEnv` (Gymnasium; action = FlyGym descending drive) + `LevelAPolicy`
  (geometric looming → toy sensory sets → `RateBrain` → toy DN sets forward / turn_left /
  turn_right → `DNDecoder` with tonic drive). Controls: `BrainVariant` real / rewired /
  sign_shuffled / no_brain. A unit test shows the three wired variants give different DN
  traces under the same left-looming input; `no_brain` gives constant drive.
- **Toy run** (`scripts/render_toy.py --steps 800`, seed 0, loom from the left; output in
  `runs/toy/`, gitignored). Final heading change:

  | variant | heading change |
  |---|---|
  | real | −9.9° |
  | rewired | +12.4° |
  | sign_shuffled | +5.8° |
  | no_brain | +12.8° |

  The no_brain number is the controller's own drift. One seed on a synthetic graph: it shows
  the pipeline works, not any result.
- Not done: no real-connectome I/O maps; no multi-seed runs or metrics; no retina-based
  vision; ADR only as a draft (`docs/flyconn-adr-draft.md`).
- Next:
  - M1 I/O maps (LPLC2/LC4 → giant fibre / DNp01 first; MaleCNS + BANC);
  - multi-seed spread, which needs controller seeding (the CPG has its own RNG);
  - upstream LIF stepping API in flyconn.
