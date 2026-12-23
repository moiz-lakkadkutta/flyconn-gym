# Reading spread-v4c (hand-written; numbers from `spread-v4c.md`)

Registration: `docs/metrics.md` (spread-v4c), committed before any v4c code. **Level A.**
flyconn 0.5.1. k = 4, min_weight = 5; otherwise the spread-v3 A/B design.

Runs: 6, 4 in parallel, 35–55 min each. Checks:
- **Pipeline:** at k = 3 the v4c script reproduces v3 A's real episodes exactly (0.0°).
- **Replay:** exact in every run. **lat_rewired:** every draw fully shuffled.
- **Memory:** peak RSS 2.9 GB (malecns), within the registered < 4 GB per process.

| dataset | k = 3 (v3) | k = 4 neurons / edges | readout coverage k = 3 → k = 4 |
|---|---|---|---|
| malecns | 2,721 / 100,596 | 23,294 / 1,164,056 | 0.744 → 0.877 |
| flywire | 1,539 / 29,962 | 11,643 / 356,157 | 0.728 → 0.982 |
| BANC | 803 / 6,308 | 3,722 / 68,564 | 0.333 → 0.733 |

m = 18, Bonferroni 99.722 %.

## Registered reading 2: does BANC still turn toward once the coverage gap closes?

| E_real under A (°) | k = 3 (v3 A) | **k = 4** | reading |
|---|---|---|---|
| malecns | +30.1 | **+28.5 (+27.7 to +29.3)** | away |
| flywire | +14.4 | **+16.5 (+15.0 to +18.1)** | away |
| BANC | −31.9 | **−32.1 (−33.7 to −30.4)** | toward |

- **Yes.** With BANC's readout coverage raised from 0.33 to 0.73, BANC still turns toward
  the loom by the same amount, and malecns and flywire still turn away. By the pre-stated
  rule, **the dataset disagreement is not a k = 3 coverage artefact.**
- All three numbers barely move although the subgraphs grow 4–9×. Under the per-brain scale
  the sign and size are set by the neurons within 3 hops; the 4th hop adds little.
- **Tension with v3:** v3 C-v2 made malecns and flywire turn toward by *raising the
  threshold* to BANC's coverage, and v4a showed random thinning does not. v4c now shows BANC
  keeps its sign when its own coverage rises. Together: BANC's sign is a property of BANC's
  wiring near the readouts, not of how much of DNa02's input the cut keeps.

## Registered reading 1: v2 claims at k = 4

| v2 claim | A (per-brain) | B (shared) | status (v3 rule) | status in v3 (k = 3) |
|---|---|---|---|---|
| malecns real > rewired | +31.6 | +4.2 (+0.2 to +8.3) | **survives** | normalisation-dependent |
| malecns real > sign_shuffled | +29.6 | +2.4 (+1.9 to +2.9) | **survives** | survives |
| flywire real > rewired | +22.5 | no evidence | normalisation-dependent | normalisation-dependent |
| flywire real > sign_shuffled | +25.2 | +2.6 (+0.6 to +4.6) | **survives** | normalisation-dependent |
| BANC real < rewired | −30.5 | no evidence | normalisation-dependent | normalisation-dependent |

- Three of five v2 claims survive the shared scale at k = 4, against one of five at k = 3.
- **Weakest of the three (added 2026-12-23):** malecns real > rewired holds under the registered
  percentile bootstrap (+0.2 to +8.3) but not under a paired t interval at the same Bonferroni
  level (−0.6 to +9.0). 5 of the 20 rewired draws turn away at least as much as the real brain's
  mean. See `../metrics.md`, "Limits of the claim rule".
- The shared-scale effects are still small: the real brains steer +2.4° (malecns), +1.8°
  (flywire) and −0.2° (BANC). All intervals exclude 0.
- real > lat_rewired holds in all six runs, again because lat_rewired turns hard toward
  (−27° to −52°).

## Prediction check (recorded beforehand, low confidence)

- A: malecns and flywire stay > 0: **held.**
- A: BANC moves to ≥ 0: **failed.** BANC stays at −32°.
- B: all real brains under 1°: **failed** for malecns (+2.4°) and flywire (+1.8°); held for
  BANC (−0.2°).
- **Why B is larger than at k = 3 (corrected 2026-12-23):** mostly because the shared scale
  shrank, not because the wider brain steers harder. From k = 3 to k = 4 the real brains' raw
  away asymmetry changed by ×0.84 (malecns), ×1.21 (flywire) and ×1.18 (BANC), while the shared
  turn scale, set by the nulls, fell by 3.8×, 4.7× and 2.3×. An earlier version of this note
  credited the wider brain.

## Raw asymmetry (descriptive), linking to spread-v4b

The real brains' raw turn asymmetry keeps the v4b pattern at k = 4, in both conditions:
- malecns flips sign with the loom side (away on both sides);
- flywire's right-loom asymmetry is close to 0 (+1e-5 to +2e-5);
- BANC's is negative on both sides, larger for a right loom (toward).

## What can and cannot be said (Level A)

- **Can:** widening the subgraph to 4 hops, which brings BANC's readout coverage to 0.73,
  changes none of the v2 signs. malecns and flywire turn away and BANC toward, with nearly
  the same sizes. Under a shared scale, malecns and flywire beat sign_shuffled, and malecns
  also beats rewired by the registered rule, though not under a paired t interval.
- **Cannot:** that BANC's opposite sign reflects real biology rather than a difference
  in the BANC reconstruction or I/O map near the DNs. Nor anything about real flies. The
  shared-scale effects are a few degrees at most.
- This was the last of the three owner follow-ups (a, b, c).
