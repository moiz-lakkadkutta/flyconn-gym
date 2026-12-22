# Reading spread-v4b (hand-written; numbers from `spread-v4b.md`)

Registration: `docs/metrics.md` (spread-v4b), committed before any v4b code. **Level A**
labelling, though no decoder or steering enters the statistic. flyconn 0.5.1.

Runs: 3 processes in parallel, 1,000 draws per null, 20 open-loop stimuli per brain.
- Wall time: BANC 25 min, flywire 44 min, malecns 84 min.
- **Budget deviation:** the registration said "under 1 h per dataset". malecns took 84 min
  (about 2 s per null draw on 2,721 neurons). Nothing else changed; RAM stayed well under
  the 16 GB budget.

m = 9, Bonferroni α = 0.0056.

## The registered question: which way does the raw DN asymmetry point, with no scale at all?

| dataset | D_real | left loom: stimuli away | right loom: stimuli away | reading |
|---|---|---|---|---|
| malecns | **+1** | 10 / 10 | 10 / 10 | always away |
| flywire | **0** | 10 / 10 | 0 / 10 | same sign on both sides (a fixed rightward bias) |
| BANC | **0** | 10 / 10 | 0 / 10 | same sign on both sides (a fixed rightward bias) |

- **malecns:** the raw asymmetry flips with the loom side and always points away. This is
  the only dataset whose away-turning survives with no scale involved.
- **flywire and BANC:** `turn_right` exceeds `turn_left` for every stimulus, whichever side
  the loom is on. In sign terms that is not a looming response, just a bias.
  - The size of the asymmetry still moves with the stimulus: flywire's is 14× larger for a
    left loom (−2.3e-4) than a right one (−1.6e-5), the away direction. BANC's moves the
    other way (−5.5e-6 left, −3.0e-5 right), toward the loom.
  - That is what the v2/v3 per-brain scale turned into away (flywire) and toward (BANC)
    steering. The sign readout cannot see a modulation riding on a bias.
- All raw asymmetries are tiny (1e-5 to 4e-4, dimensionless rates). They are deterministic,
  so the signs are not noise, but they are small offsets.

## Wiring comparisons

| dataset | vs rewired | vs sign_shuffled | vs lat_rewired |
|---|---|---|---|
| malecns | no evidence (p = 0.37) | no evidence (p = 0.41) | **real > null** (p = 0.002) |
| flywire | no evidence (p = 1) | no evidence (p = 1) | **real > null** (p = 0.002) |
| BANC | no evidence (p = 1) | no evidence (p = 1) | **real > null** (p = 0.002) |

- **rewired / sign_shuffled:** 55–66 % of null draws also have D = 0 (a fixed bias), and
  18–23 % reach D = +1 (BANC sign_shuffled is the exception: 3 %, with 38 % at D = −1). So even malecns's perfect +1 is matched by roughly 1 in 5 null
  wirings (P(D_null ≥ 1) = 0.18 and 0.21). The pre-stated reading applies: the test cannot
  beat a null whose sign is often consistent by chance.
- **lat_rewired:** every draw in every dataset (one flywire draw excepted, −0.8) gives
  D = −1, always toward the loom. So "real > lat_rewired" holds everywhere, but it says more
  about lat_rewired than about the real wiring. This matches v3/v4a, where lat_rewired
  turns hard toward the loom.

## Prediction check (recorded beforehand)

- D_real +1 for malecns: **held.**
- D_real +1 for flywire: **failed.** It is 0; the right-loom sign is a rightward bias.
  v4a had already flagged flywire's right-loom asymmetry as near 0 (+0.003 × S_turn); here,
  open loop from rest, it lands just below 0.
- D_real 0 for BANC (left away, right toward): **held**, by exactly that pattern.
- No evidence vs rewired and sign_shuffled everywhere: **held** (for malecns, the one dataset
  where it matters, P(D_null ≥ 1) = 0.18 and 0.21, near the predicted 0.25).
- real > lat_rewired everywhere: **held.**

## What can and cannot be said (Level A)

- **Can:** with no scale anywhere, malecns's raw DN asymmetry points away from the loom on
  every stimulus, on both sides. flywire's and BANC's do not: both carry a fixed rightward
  bias, and only its size changes with the loom.
- **Cannot:** that the real wiring's sign is special compared with rewired or
  sign_shuffled wiring. About 1 in 5 random wirings point away just as consistently. Nor
  anything about real flies.
- **Consequence for v2/v3:** v2's flywire away-turning and BANC's toward-turning live in the
  stimulus-driven *change* of a biased asymmetry, which only a scale (or a baseline
  subtraction) can turn into steering. A bias-corrected readout (asymmetry minus a no-loom
  baseline) would be the natural next test; it was not registered here.
- (c), a wider subgraph, is next.
