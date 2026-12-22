"""Run the pre-registered spread-v4b design (docs/metrics.md): a scale-free sign readout.

Usage (needs FLYCONN_CACHE):
  ``uv run python scripts/spread_v4b.py --dataset D``   (record stimuli, score real + nulls)
  ``uv run python scripts/spread_v4b.py --summarize``
Writes ``runs/spread-v4b/<dataset>/`` and ``docs/results/spread-v4b.md``.
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from flyconn_gym.brain import BrainVariant
from flyconn_gym.coupling import LevelAPolicy
from flyconn_gym.datasets import REAL_DATASETS, load_looming
from flyconn_gym.env import LoomingWalkEnv
from flyconn_gym.runner import DECODER, STEPS
from flyconn_gym.scalefree import away_score, open_loop_asym, perm_test, record_features

# Registered in docs/metrics.md (spread-v4b); do not change.
STIMULUS_SEEDS = range(30, 40)
SIDES = ("left", "right")
N_DRAWS = 1000
NULLS = ("rewired", "sign_shuffled", "lat_rewired")
N_COMPARISONS = 9
ALPHA = 0.05 / N_COMPARISONS
RUNS = Path("runs/spread-v4b")
RESULTS = Path("docs/results")


def run(dataset: str) -> None:
    out = RUNS / dataset
    out.mkdir(parents=True, exist_ok=True)
    m, io = load_looming(dataset)
    t0 = time.perf_counter()
    quiet = LevelAPolicy.build(m, io, BrainVariant.NO_BRAIN, seed=0)
    quiet.decoder = DECODER
    stimuli: list[np.ndarray] = []
    sides: list[str] = []
    for side in SIDES:
        env = LoomingWalkEnv(max_steps=STEPS, loom_side=side)
        for seed in STIMULUS_SEEDS:
            stimuli.append(record_features(env, quiet, seed))
            sides.append(side)
        env.close()
    np.savez_compressed(out / "stimuli.npz", *stimuli, sides=np.array(sides))
    print(
        f"{dataset}: {len(stimuli)} stimuli recorded ({time.perf_counter() - t0:.0f}s)", flush=True
    )

    def asyms(policy: LevelAPolicy) -> list[float]:
        return [open_loop_asym(policy, f) for f in stimuli]

    rows: list[dict[str, Any]] = []
    real = asyms(LevelAPolicy.build(m, io, BrainVariant.REAL, seed=0))
    rows.append({"variant": "real", "draw": 0, "D": away_score(real, sides), "asyms": real})
    for null in NULLS:
        for draw in range(N_DRAWS):
            a = asyms(LevelAPolicy.build(m, io, BrainVariant(null), seed=draw))
            rows.append({"variant": null, "draw": draw, "D": away_score(a, sides), "asyms": a})
            if draw % 100 == 99:
                print(f"{null} {draw + 1} ({time.perf_counter() - t0:.0f}s)", flush=True)
    df = pd.DataFrame(rows)
    df["asyms"] = df["asyms"].map(json.dumps)
    df.to_csv(out / "scores.csv", index=False)
    meta = {
        "dataset": dataset,
        "n_neurons": m.n,
        "n_edges": int(m.weights.nnz),
        "stimuli": {"seeds": list(STIMULUS_SEEDS), "sides": list(SIDES), "steps": STEPS},
        "n_draws": N_DRAWS,
        "wall_s": round(time.perf_counter() - t0, 1),
    }
    (out / "meta.json").write_text(json.dumps(meta, indent=2))
    print(f"wrote {out} in {meta['wall_s']:.0f}s", flush=True)


def summarize() -> None:
    tests: list[dict[str, Any]] = []
    dists: list[dict[str, Any]] = []
    per_side: list[dict[str, Any]] = []
    checks: list[str] = []
    for ds in REAL_DATASETS:
        df = pd.read_csv(RUNS / ds / "scores.csv")
        meta = json.loads((RUNS / ds / "meta.json").read_text())
        stim = np.load(RUNS / ds / "stimuli.npz")
        sides = [str(s) for s in stim["sides"]]
        d_real = float(df.loc[df["variant"] == "real", "D"].iloc[0])
        real_asym = json.loads(str(df.loc[df["variant"] == "real", "asyms"].iloc[0]))
        for side in SIDES:
            xs = [x for x, s in zip(real_asym, sides, strict=True) if s == side]
            per_side.append(
                {
                    "dataset": ds,
                    "loom": side,
                    "mean raw asym": float(np.mean(xs)),
                    "stimuli pointing away": sum(away_score([x], [side]) > 0 for x in xs),
                    "of": len(xs),
                }
            )
        for null in NULLS:
            null_d = df.loc[df["variant"] == null, "D"].to_numpy(dtype=float)
            t = perm_test(d_real, null_d, ALPHA)
            tests.append(
                {
                    "dataset": ds,
                    "null": null,
                    "D_real": d_real,
                    "null mean D": float(null_d.mean()),
                    "P(D_null >= D_real)": float(np.mean(null_d >= d_real)),
                    "p (two-sided)": t["p"],
                    "verdict": t["verdict"],
                }
            )
            vals, counts = np.unique(np.round(null_d, 2), return_counts=True)
            dists.append(
                {
                    "dataset": ds,
                    "null": null,
                    "D_null distribution (value: draws)": ", ".join(
                        f"{v:+.2f}: {c}" for v, c in zip(vals, counts, strict=True)
                    ),
                }
            )
        checks.append(
            f"- {ds}: {meta['n_neurons']} neurons, {meta['n_edges']} edges; "
            f"{meta['n_draws']} draws per null; wall {meta['wall_s']:.0f} s."
        )
    lines = [
        "# spread-v4b headline (scale-free sign readout, open loop)",
        "",
        f"Generated by `scripts/spread_v4b.py --summarize` on {datetime.now(UTC):%Y-%m-%d}. "
        "Registered in `docs/metrics.md` (spread-v4b). Level A subgraph brains; no decoder or",
        "steering enters the statistic. Each brain runs open loop on the same 20 recorded",
        "stimuli (no_brain episodes, seeds 30-39, both loom sides). D = mean of",
        "-sigma * sign(raw turn_left - turn_right): +1 always away, -1 always toward.",
        f"Two-sided permutation p over {N_DRAWS} null draws; Bonferroni alpha = 0.05/"
        f"{N_COMPARISONS} = {ALPHA:.4f}.",
        "",
        "## Tests",
        "",
        pd.DataFrame(tests).round(4).to_markdown(index=False),
        "",
        "## Real brain per loom side",
        "",
        pd.DataFrame(per_side).to_markdown(index=False, floatfmt=".2e"),
        "",
        "## Null distributions of D",
        "",
        pd.DataFrame(dists).to_markdown(index=False),
        "",
        "## Run checks",
        "",
        *checks,
        "",
    ]
    (RESULTS / "spread-v4b.md").write_text("\n".join(lines))
    print("\n".join(lines[:22]))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", choices=REAL_DATASETS)
    ap.add_argument("--summarize", action="store_true")
    args = ap.parse_args()
    if args.summarize:
        summarize()
    elif args.dataset:
        run(args.dataset)
    else:
        ap.error("give --dataset or --summarize")


if __name__ == "__main__":
    main()
