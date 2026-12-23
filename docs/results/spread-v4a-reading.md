# Reading spread-v4a (hand-written; numbers from `spread-v4a.md`)

Registration: `docs/metrics.md` (spread-v4a), committed before any v4a code. **Level A.**
flyconn 0.5.1.

The 4 runs took about 45 min each, 4 in parallel. Checks:
- **Pipeline:** with p = 1, the v3 A real episodes reproduce exactly (0.0°).
- **Replay:** exact in every run.
- **lat_rewired:** every draw fully shuffled.
- **Achieved coverage:** malecns 0.337 (0.303–0.364 over seeds) and flywire 0.331
  (0.282–0.366), against BANC's 0.333.

m = 12, Bonferroni 99.583 %.

## The registered question: does random thinning flip malecns and flywire like a threshold did?

| E_real, per-brain scale (°) | v3 A (full subgraph) | v3 C-v2 (higher threshold) | **v4a D-v2 (random edges)** | reading |
|---|---|---|---|---|
| malecns | +30.1 | −5.4 | **+24.3 (+10.1 to +36.4)**, SD 21.6 | away |
| flywire | +14.4 | −29.8 | **+7.3 (−10.4 to +22.0)**, SD 26.1 | interval covers 0 |
| BANC (target, not thinned) | −31.9 | — | — | — |

Per the pre-stated rule:
- **malecns: coverage alone does not flip it.** At BANC-level coverage reached by removing
  edges at random, malecns still turns away (16 of 20 seeds away, median +34.7°). So the v3
  flip to toward came from keeping *only strong edges*, not from lower coverage as such.
- **Unreported at first (added 2026-12-23):** in malecns seed 18 the thinned real brain has no
  signal at the turn readouts, so its effect is counted as exactly 0°. Without that seed the
  malecns mean is about +25.5° instead of +24.3°.
- **flywire: inconclusive.** The mean is still away (14 of 20 seeds, median +15.8°), but the
  spread across sub-samples is large (−55.5° to +37.5°), so the interval covers 0. Random
  thinning neither keeps nor reverses flywire's sign reliably.
- **Consequence for v3's coverage reading.** v3 said "coverage can explain BANC's sign". That
  holds only for the threshold way of matching. With a second matching method it holds for
  neither dataset clearly: malecns contradicts it, and flywire is undecided. A better summary
  is that BANC's sign matches the strong-edge-only cuts and not malecns's random thinning. That is
  a resemblance, not an explanation: v4c later raised BANC's own coverage and its sign stayed.
  (Softened 2026-12-23.) Whether BANC is in fact missing its weak edges is a question about the BANC
  reconstruction, which this repo cannot answer.

Prediction check (recorded beforehand): "away in both, smaller than v3 A, larger SD across
seeds". It holds for malecns (+24.3 vs +30.1; SD 21.6 vs 1.1). For flywire it is half right:
smaller with a much larger SD, but not reliably away.

## Wiring comparisons (descriptive for this question)

- **Per-brain scale (D-v2):**
  - malecns: real > rewired (+24.1) and real > lat_rewired (+83.1); no evidence vs
    sign_shuffled (+16.1, −2.6 to +34.1).
  - flywire: real > lat_rewired only (+70.5).
- **Shared scale (D-s):**
  - The real brains steer < 0.5° (malecns +0.41, flywire +0.35, both intervals above 0).
  - real > sign_shuffled at +0.30° to +0.42°, and real > lat_rewired. No evidence vs rewired.
- The same pattern as v3: v3's normalisation dependence carries over to sparse subgraphs. The
  real > lat_rewired gap again comes from lat_rewired turning hard toward the loom (−59° to
  −63°).
- **Raw asymmetry:** the real brains keep the away sign on both sides in both datasets and
  both conditions (malecns −0.23 / +0.16, flywire −0.07 / +0.003 × S_turn under D-v2).
  flywire's right-loom asymmetry is nearly 0, which fits its unstable sign.

## What can and cannot be said (Level A)

- **Can:** among the matching methods tried, malecns's away-turning survives random loss of
  more than half its edges. Only a strong-edge-only cut reverses it.
- **Cannot:** that BANC turns toward *because of* low coverage. One matching method says yes
  and the other says no for malecns. Nor anything about real flies.
- The (b) follow-up (a readout that doesn't depend on scale) and (c) (a wider subgraph) are
  next.
