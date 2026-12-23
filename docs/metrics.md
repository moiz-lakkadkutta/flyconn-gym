# Pre-registered metrics

Committed before any run that uses them. If something changes after results exist, add a
new version below; never edit an old one.

## spread-v1 (2026-10-25): looming turn-away, Level A

**Question.** Under a looming stimulus, does a wired brain turn the fly away from the
stimulus more than the controller does on its own, and more than its null wirings?

**Episode.** `LoomingWalkEnv` defaults: sphere of radius 1 mm starts 12 mm to the fly's left
or right and approaches at 15 mm/s; 800 control steps of 1 ms (0.8 s); physics at 0.1 ms.
Episode seed `s` sets the controller's initial CPG phases. For the null variants, the null
draw (rewire or sign shuffle) also uses seed `s`.

**Design.** Seeds `s = 0..9` × side ∈ {left, right} × variant ∈ {real, rewired,
sign_shuffled, no_brain}. One connectome per run (toy now; real datasets later).

**Primary metric: turn-away angle.** `θ_away = −σ · Δheading`, where Δheading (degrees,
counter-clockwise positive) is the change from reset to episode end, and σ = +1 for a loom on
the left, −1 on the right. Positive means the fly turned away.

**Drift correction.** The controller turns even under symmetric drive. For variant `v` and seed `s`:
`E_v(s) = mean over sides of [θ_away(v, s, side) − θ_away(no_brain, s, side)]`.
Averaging the two sides also cancels any constant drift.

**Comparisons.**
1. Brain effect: `E_v(s)` for v ∈ {real, rewired, sign_shuffled}.
2. Wiring effect: paired `E_real(s) − E_null(s)` for null ∈ {rewired, sign_shuffled}.

Report: mean, SD and 95 % percentile-bootstrap CI over seeds (10,000 resamples, bootstrap
seed 0). A claim ("real beats rewired") needs the 95 % CI of comparison 2 to exclude 0.
Otherwise it is reported as "no evidence". n = 10 seeds of one model, not animals.

**Secondary (descriptive only, no claims).** Minimum fly-sphere distance (mm), path length (mm),
and the fraction of episodes ending in a hit or a flip.

**Expected for the toy connectome:** no evidence. Its I/O map is arbitrary by design, so a
"win" there would point to a pipeline bug, not biology.

## spread-v1 on real-connectome subgraphs (registered 2026-10-26)

Same metric, design and claim rule as spread-v1 above; only the connectome changes. This
section fixes every free parameter before the run. Changing any of them after seeing results
needs a new, separately registered run.

- **Datasets:** malecns@1.0, banc@888, flywire@783, each with its `data/iomaps/looming@1` map.
- **Brain:** `flyconn_gym.subgraph.load_subgraph(k=3, min_weight=5)`. That is every neuron on
  an input-to-readout path of at most 3 hops over edges of at least 5 synapses, plus all I/O
  neurons. Weights are divided by whole-dataset input totals, and the rest of the brain is
  silent. `RateBrain` defaults (tau 20 ms, dt 1 ms, gain 2), `input_gain` 0.5, `DNDecoder`
  defaults. The null variants are drawn on the subgraph.
- **Disclosure:** before writing this section, an open-loop probe (constant input 1.0 to one
  eye for 300 ms, seed 0) showed that on the real subgraphs the turn readouts (DNa02) reach
  about 1e-3, the forward readout (DNp09) about 1e-3 and the escape readout (DNp01) 0.01–0.14.
  The rewired nulls reach about 1e-2 on every readout. The decoder was not tuned after this.
- **Prediction:** no evidence for a wiring effect on turn-away in any dataset, because the
  turn readouts are too weak to move the drive. A brain effect, if any, should come mostly
  through escape → slowing (secondary: path length), not through turning.
- **Extra secondary (descriptive):** the mean of each DN readout over the episode, per variant.

## spread-v2 (registered 2026-10-27): looming turn-away, steering isolated

**Why v2.** On the real subgraphs, v1's one nominal win (BANC) came from the escape readout:
it slowed the fly by different amounts on the left and right, which scaled the controller's
own drift unevenly. And v1 used raw readout rates, whose scale was set by accident (the rate
gain and how much of each DN's input lies inside the subgraph). v2 fixes both before any v2
run. v1 results stay as they are.

**Episode, design, connectomes.** Same as v1 (seeds 0..9 × left/right × variants, 800 ms,
`LoomingWalkEnv` defaults). Connectomes: the registered k=3 / min_weight=5 subgraphs of
malecns@1.0, banc@888 and flywire@783 (`load_subgraph`), plus the toy as a pipeline check
(not counted). Brain: `RateBrain` defaults, `input_gain` 0.5. No wider subgraphs in v2.

**Fix 1: replay baseline (removes drift × slowing).** For each wired episode (variant v,
seed s, side), record the drive `(L_t, R_t)` at every step. Then replay on the same seed with
the symmetric drive `((L_t + R_t)/2, (L_t + R_t)/2)`. The replay has the same speed profile,
including every escape or backward slowing, but no left/right difference. Primary per-episode
quantity: `Δθ = θ_away(episode) − θ_away(replay)`, with θ_away as in v1 (positive = turned
away from the loom). `E_v(s)` = mean of Δθ over the two sides.
`no_brain` is symmetric by construction (Δθ ≡ 0). It is run once per seed and side only to
check that the replay is exact (|Δθ| < 1e-6°; otherwise the run is invalid and reported as
such).

**Fix 2: fixed readout scale.** Before each episode, each brain (variant and seed, so each
null draw is scaled on its own wiring) is calibrated open-loop. Feed input 1.0 to `loom_left`
only for 300 ms, reset, then the same for `loom_right` only (scaled by `input_gain`, as in
the loop). Record each readout's steady rate. Scale groups:
`turn = {turn_left, turn_right}` (one shared scale, so the left/right asymmetry survives),
and `forward`, `backward`, `escape` each on their own. Group scale `S_g` = the maximum rate
of any set in the group over both reference stimuli. In the loop, readout k in group g is
`clip(r_k / S_g, 0, 1)`. If `S_g < 1e-9`, the group is "unreachable": its readouts are 0
and this is reported. Decoder on the normalised readouts: tonic 1.0, forward_gain 0.25,
turn_gain 0.5, backward_gain 0.5, escape_gain 0.5, clip [-1, 1.5]. (By
`docs/results/dn-direction.md`, a normalised turn difference of 1 gives about 49° over
0.3 s.)

**Comparisons.** Brain effect `E_v(s)` for v ∈ {real, rewired, sign_shuffled}. Wiring effect:
paired `E_real(s) − E_null(s)`, null ∈ {rewired, sign_shuffled}.

**Headline and claim rule.** m = 6 wiring comparisons (3 datasets × 2 nulls). The headline is
the Bonferroni percentile-bootstrap CI at level 1 − 0.05/6 (99.17 %; 10,000 resamples,
bootstrap seed 0). A claim ("real > null" on a dataset) needs that interval to exclude 0.
The 95 % CI is reported beside it, descriptively. The toy is not one of the 6.

**Secondary (descriptive).** v1's no_brain-referenced E (to compare with v1), path length,
min distance, hits and flips, mean normalised readouts, the calibration scales `S_g`, and
which groups were unreachable.

**Disclosure.** Before this registration, the committed open-loop probe
(`docs/results/open-loop-looming.md`, seed 0, raw rates) showed small left/right asymmetries
in the real turn readouts. For example, malecns with a loom on the left: turn_left 0.0002,
turn_right 0.0011. After normalisation these become large. The rewired null at seed 0 was
nearly symmetric. So v2 could show real > null in malecns or flywire. If it does, that is a
statement about the *pattern* of a signal that is about 1e-3 of saturation in raw units.
"Only the relative pattern of DN activity matters" is a modelling assumption of v2, not a
finding.

**Prediction.** malecns and flywire: real turn-away > 0, direction uncertain against the
nulls. BANC: little signal (its raw turn readouts round to 0).

## spread-v3 (registered 2026-10-27): robustness of spread-v2

**Why.** The v2 calibration divides each brain's turn readouts by that brain's own maximum,
so an asymmetry of about 1e-3 of saturation becomes full-scale steering. "Real > null" may
therefore only mean "the real subgraph is lateralised and rewiring averages that out", and
the size of about 29° is a product of normalisation. Seeds 0–9 were partly seen before the
v2 registration. v3 tests the v2 claims under four owner-approved checks. Everything not
named here is as in spread-v2: episode, replay baseline (Δθ, E_v(s)), the replay-exactness
check, decoder gains, input gain, `RateBrain` defaults, calibration reference 1.0 for
300 ms, Level A.

**Variants.** real, rewired, sign_shuffled, **lat_rewired** (new, check 3), no_brain. Null
draws for seed s use seed s, as before.

**Check 1: held-out seeds.** Seeds 10–29 were never run or inspected before this
registration. They are the confirmatory set (n = 20 per comparison). Seeds 0–9 are run
only in condition A, below, and reported beside it, labelled exploratory.

**Check 2: scale independence.**
- (a) Shared scale. For each dataset and readout group g, one scale is used for every brain
  (real, all null draws and seeds) in a run: `S_g(d) = max` over the real brain and all null
  draws in that run (seeds 10–29, all three null types) of that brain's own v2 calibration
  scale for g. So no brain's readouts are clipped at the reference stimulus, and no brain is
  amplified relative to another. (The real brain's own scale was rejected as the shared
  scale. Null raw rates are 10–100× the real ones, so they would clip at 1 on both sides
  and be forced symmetric: a bias toward real.) Calibration is open-loop on the brains and
  uses no episode outcomes. A group whose shared scale is below 1e-9 is unreachable, as in v2.
- (b) Descriptive, every condition: per episode, the mean raw (unnormalised) turn asymmetry
  `turn_left − turn_right` and its ratio to the real brain's raw S_turn. Reported per variant
  and side next to the normalised results.

**Check 3: laterality-preserving null (`lat_rewired`).** Edges are split into blocks by
(pre side, post side), with side ∈ {left, right, other/unknown}. Within each block, edge
destinations are permuted and duplicate edges and self-loops are resolved by swaps within
the block. This is flyconn's `degree_preserving_rewire` algorithm applied per block. flyconn
0.4 has no block option, so it is implemented in flyconn-gym and logged in
`docs/upstream-notes.md`. It preserves each edge's source, weight, and (pre side, post side)
relation; each neuron's out-degree into each side; and each neuron's in-degree from each
side. If a block cannot be resolved in 1,000 rounds, it stays unshuffled and the number of
edges affected is reported. **Pre-stated interpretation:** if real > lat_rewired, the v2
effect is more than lateralisation. If not, the report says the v2 effect is explained by,
or not distinguishable from, lateralisation of the subgraph.

**Check 4: coverage matching.** Coverage of a subgraph = the mean, over the neurons in the
`turn_left`, `turn_right` and `escape` readout sets, of (input synapses from subgraph
neurons on simulated edges, i.e. weight ≥ min_weight) / (the neuron's whole-dataset input
total, the same totals used for normalisation). The target is T = the minimum coverage over
the three datasets at the registered k=3, min_weight=5. For each dataset, k stays 3 and
min_weight is the value in {5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50} whose coverage is
closest to T (ties go to the smaller value). The dataset that defines T keeps min_weight 5.
This matches downward only: no subgraph grows beyond its v2 size, so no widening. The
chosen min_weight and achieved coverage are reported before the outcomes.
**Pre-stated interpretation:** if malecns and flywire still turn away at BANC-level coverage
and BANC still turns toward, the dataset disagreement is not explained by readout-input
coverage. If malecns or flywire lose or flip their effect at matched coverage, coverage can
explain BANC's sign.

**Conditions (all seeds 10–29 unless stated).**
- **A:** v2 per-brain scale, v2 subgraphs. Seeds 0–29; 0–9 are exploratory.
- **B:** shared scale (2a), v2 subgraphs.
- **C-v2:** per-brain scale, coverage-matched subgraphs.
- **C-s:** shared scale, coverage-matched subgraphs.
For any dataset whose matched min_weight is 5, its C conditions are the A and B runs; they
are not run or counted twice.

**Comparisons and headline.** Wiring effect: paired E_real − E_null for null ∈ {rewired,
sign_shuffled, lat_rewired}, per dataset and condition, on seeds 10–29. m = 9 (A) + 9 (B)
+ 3 × (number of datasets whose matched min_weight ≠ 5) × 2 (C-v2, C-s). If one dataset
keeps min_weight 5, m = 9 + 9 + 12 = 30. Headline: the Bonferroni percentile-bootstrap
interval at level 1 − 0.05/m, with **100,000** resamples (bootstrap seed 0), because the
tails are extreme. The 95 % CI is descriptive.

**Survival rule for the v2 claims.** The v2 claims are: malecns real > rewired and
real > sign_shuffled; flywire real > rewired and real > sign_shuffled; banc
real < rewired. A claim **survives** only if the same verdict holds at the Bonferroni level
in both A (held-out replication) and B (shared scale). A claim that holds in A but not B is
reported as "normalisation-dependent". The laterality reading uses real vs lat_rewired in B
(and A, descriptively). The coverage reading uses C-v2 and C-s.

**Budget.** About 5.8 s per episode; condition A has 3 datasets × 30 seeds and B and C have
20 seeds each, with 5 variants plus replays: about 7.5 CPU-hours, run as at most 4 parallel
single-threaded processes on the shared laptop.

## spread-v4a (registered 2026-12-22): coverage matching by edge sub-sampling

**Why.** spread-v3 matched readout coverage by raising min_weight (malecns 25, flywire 15).
At BANC-level coverage both datasets then turned toward the loom, like BANC. But a higher
threshold removes *all weak edges*, so v3 cannot separate "less coverage" from "only strong
edges". v4a matches coverage a second way, by removing edges at random, which keeps the
weight mix of the v2 subgraph. Owner go-ahead 2026-12-22 (follow-up a). Everything not
named here is as in spread-v3 (episode, replay baseline, decoder, calibration, Level A,
seeds 10–29, 100,000 resamples, bootstrap seed 0). flyconn 0.5.1 (PR #6). malecns and
flywire are unchanged by 0.5.1.

**Sub-sampling.** Start from the v2 subgraph (k = 3, min_weight = 5). Keep each edge
independently with probability `p_d = T / C_d`, where:
- T = 0.3330 is BANC's coverage at min_weight 5 (`spread-v3-coverage.md`);
- C_d is the dataset's coverage at min_weight 5: malecns 0.7437, so p = 0.4478; flywire
  0.7280, so p = 0.4574.

Coverage is linear in the kept input weight, so its expected value is T. Kept edges keep
their weight and sign. The neuron set and the normalisation totals do not change.

Each seed s gets its own sub-sample (`numpy.random.default_rng([7, s])`). So "real" is a
fresh sparse sample of the real wiring on every seed. The nulls for seed s (rewired,
sign_shuffled, lat_rewired; seed s as before) are built from seed s's sub-sample. The
achieved coverage per seed is reported (mean, min, max). BANC is not sub-sampled: it is the
target.

**Conditions.** D-v2: per-brain scale. D-s: shared scale, the max over every brain in the
run, as in v3 check 2a. Both conditions on both datasets, on seeds 10–29.

**Comparisons.** E_real − E_null for null ∈ {rewired, sign_shuffled, lat_rewired}, per
dataset and condition. m = 2 × 2 × 3 = 12, so the Bonferroni level is 1 − 0.05/12 =
99.583 %. Brain effects E_v are reported at the same level.

**Pre-stated reading (coverage question).** This uses E_real under D-v2 per dataset,
compared with v3, where BANC's E_real at min_weight 5 was −31.9°:
- If E_real < 0 (the whole interval below 0) in both malecns and flywire: the coverage
  explanation of BANC's sign holds under a second matching method.
- If E_real > 0 in both: v3's flip came from keeping only strong edges, not from coverage
  as such. Coverage alone then does not explain BANC's sign.
- Otherwise (mixed signs, or an interval that covers 0): inconclusive for that dataset,
  reported per dataset.

D-s is reported beside D-v2, and the wiring comparisons are descriptive for this question.

**Prediction (recorded before running, low confidence).** E_real stays > 0 (away from the
loom) in both datasets, smaller than in v3 A and with a larger SD across seeds. The reason:
random thinning keeps the weak edges in proportion, so the subgraph's weight mix is unchanged.

**Pipeline check (not counted).** p = 1 must reproduce the v3 A real-brain episode for
seed 10 on each dataset (heading equal to 1e-9°). This also checks that flyconn 0.5.1 does
not change malecns or flywire results.

**Budget.** 4 runs of about 50–60 min each (5 variants × 20 seeds × 2 sides plus replays),
at most 4 single-threaded processes in parallel. Each needs < 2 GB RSS, well inside the
16 GB budget.

## spread-v4b (registered 2026-12-22): a scale-free readout (sign of the raw turn asymmetry)

**Why.** Every steering number in v2/v3 depends on how a brain's tiny DN readouts are scaled
before the decoder. v3 showed the per-brain scale makes the effect large, and a shared scale
makes it < 1°. v4b asks a question that no scale can change: on which side is the real
brain's raw DNa02 asymmetry, and is that unusual among null wirings? Owner go-ahead
2026-12-22 (follow-up b). flyconn 0.5.1. Level A labelling stays, though no decoder or
steering enters the statistic.

**Open loop, so nothing depends on a scale.** In closed loop the brain's steering changes
what it sees, so even raw readouts depend on the scale. v4b therefore runs every brain open
loop on recorded stimuli:
- the two looming features `obs[:2]` from no_brain episodes (800 ms) on fresh seeds 30–39,
  for each loom side;
- that is 20 stimuli, the same for every brain.

Each brain starts from rest for each stimulus, steps once per ms (as in the episodes), and
its raw `turn_left` and `turn_right` readouts are averaged over the stimulus. Brains are the
v2 k = 3, min_weight = 5 subgraphs with the committed I/O maps.

**Statistic.** For stimulus j with loom side σ_j (+1 left, −1 right):
`a_j = −σ_j · sign(mean raw turn_left − turn_right)`. a_j = +1 means the asymmetry points
away from the loom (a left loom drives turn_right more). sign(0) = 0. Per brain,
`D = mean_j a_j`, which ranges from −1 (always toward) to +1 (always away). D does not change
under any positive rescaling of a brain's readouts, shared or per brain.

**Nulls.** For each dataset and null type (rewired, sign_shuffled, lat_rewired), 1,000 draws
with null seeds 0–999, each scored on the same 20 stimuli. The real brain is scored once.

**Test.** Per dataset × null:
- p≥ = (1 + #{D_null ≥ D_real}) / 1001, and p≤ likewise;
- two-sided p = min(1, 2 · min(p≥, p≤));
- 9 comparisons, Bonferroni α = 0.05/9 = 0.0056;
- verdict "real > null" or "real < null" if p < α, otherwise "no evidence".

The null distributions of D are reported in full.

**Pre-stated reading.**
- "real > null" means the real wiring's away-pointing DN asymmetry is rare among null
  wirings, whatever the scale.
- "No evidence" means the sign of the real asymmetry is not unusual for that null. A null
  whose sign is a coin flip per side reaches D = +1 about 1/4 of the time. So the test cannot
  beat such a null unless the real brain's sign holds where the null's does not.

**Prediction (recorded before running).**
- D_real: +1 for malecns and flywire; 0 for BANC (left loom away, right loom toward), from
  the v3 per-side raw asymmetry.
- vs rewired and sign_shuffled: no evidence in all datasets. Their sign is close to a coin
  flip per side, so P(D_null ≥ 1) ≈ 0.25.
- vs lat_rewired: real > null in all three datasets, since lat_rewired points toward the
  loom almost always.
- BANC's lat_rewired draws use 0.5.1's complete BANC side labels (see the 0.5.1 drift check).

**Budget.** About 60k open-loop brain runs of 800 steps per dataset, with no physics. That
is under 1 h per dataset, 3 processes in parallel, each < 2 GB RSS.


## spread-v4c (registered 2026-12-22): option B, a wider subgraph (k = 4)

**Why.** v2–v4a all use k = 3 subgraphs. v3 found BANC's readout coverage is 0.333 there
(malecns 0.744, flywire 0.728), and v4a showed coverage matching gives different answers
depending on the method. Option B widens the subgraph instead. Owner go-ahead 2026-12-22
(follow-up c). flyconn 0.5.1. Level A.

**Size probe, done before this registration (sizes only, no episodes).** These are k = 4,
min_weight = 5 subgraphs:

| dataset | neurons | edges | readout coverage |
|---|---|---|---|
| BANC | 3,722 | 68,564 | 0.733 |
| flywire | 11,643 | 356,157 | 0.982 |
| malecns | 23,294 | 1,164,056 | 0.877 |

The peak build was 1.8 GB RSS. k = 5 reaches 71,418 neurons for malecns, which is close to
a whole-brain run, so it is out of scope. At k = 4 every dataset covers at least 73 % of
its readout input.

**Design.** As spread-v3 conditions A (per-brain scale) and B (shared scale), on seeds
10–29, except k = 4. That means the v3 episode, replay baseline, decoder, calibration,
variants (real, rewired, sign_shuffled, lat_rewired, no_brain), 100,000 resamples and
bootstrap seed 0. The committed I/O maps are used unchanged. BANC's lat_rewired uses
0.5.1's side labels. Code: `runner.run_condition` with the k = 4 subgraph.

**Comparisons.** E_real − E_null for 3 datasets × 2 conditions × 3 nulls, so m = 18. The
Bonferroni level is 1 − 0.05/18 = 99.722 %. Brain effects are reported at the same level.

**Pre-stated readings.**
1. *Do the v2 claims hold in a wider brain?* For each v2 claim (malecns and flywire
   real > rewired and > sign_shuffled; BANC real < rewired), the status is reported with
   v3's rule: "survives" if the same verdict holds in A and B; "normalisation-dependent" if
   in A only; "does not replicate" otherwise.
2. *Does BANC still turn toward at near-matched coverage?* This uses E_real under A:
   - If BANC's E_real < 0 (interval below 0) while malecns and flywire are > 0, the dataset
     disagreement is not a k = 3 coverage artefact.
   - If BANC's E_real is > 0 or its interval covers 0, the k = 3 BANC result is
     attributed to the 3-hop cut.
   - If malecns or flywire change sign at k = 4, then their k = 3 sign is also a property
     of the cut, and none of the v2 signs is robust to subgraph size.

**Prediction (recorded before running, low confidence).** In A, malecns and flywire stay
> 0. BANC moves to ≥ 0, since the coverage gap closes. In B, all real brains steer by under
1°, as in v3.

**Budget.** 6 runs; episodes are dominated by physics, with the brain step on 1.2 M edges
adding about 1 s per episode. Estimate 1–2 h per run, at most 4 single-threaded processes in
parallel, each < 4 GB RSS. That is inside the 16 GB budget.

## Limits of the claim rule (added 2026-12-23, after all runs above)

This section changes no registered rule and no registered verdict. It says how to read them.

- **The intervals are too narrow.** The percentile bootstrap of a mean undercovers at n = 10–20.
  In a simulation with normal data, the chance of at least one false claim in a whole design was
  about 11–21 % instead of the intended 5 %. A paired t interval at the same Bonferroni level
  reverses two verdicts: spread-v2 flywire real > sign_shuffled, and spread-v4c B malecns
  real > rewired.
- **The rule compares means.** "real > null" means the real wiring beats the *average* null draw.
  It does not mean that it beats every draw. In spread-v4c B, 5 of 20 malecns rewired draws turn
  away at least as much as the real brain's mean.
- New designs should report a paired t (or similar) interval and the share of null draws that
  match the real wiring.
