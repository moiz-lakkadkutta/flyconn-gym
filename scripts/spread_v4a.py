"""Run the pre-registered spread-v4a design (docs/metrics.md): coverage matching by sub-sampling.

Usage (needs FLYCONN_CACHE):
  ``uv run python scripts/spread_v4a.py --check``                     p = 1 reproduces v3 A
  ``uv run python scripts/spread_v4a.py --dataset D --condition D-v2|D-s``
  ``uv run python scripts/spread_v4a.py --summarize``
Writes ``runs/spread-v4a/...`` and ``docs/results/spread-v4a.md``.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import numpy as np
import pandas as pd
from flyconn.graph import ConnectivityMatrix

from flyconn_gym.brain import BrainVariant
from flyconn_gym.datasets import load_looming
from flyconn_gym.metrics import spread_v2
from flyconn_gym.runner import run_condition
from flyconn_gym.subgraph import readout_coverage, subsample_edges

# Registered in docs/metrics.md (spread-v4a); do not change.
TARGET = 0.3330  # BANC coverage at min_weight 5 (spread-v3-coverage.md)
COVERAGE_MW5 = {"malecns@1.0": 0.7437, "flywire@783": 0.7280}
DATASETS = tuple(COVERAGE_MW5)
CONDITIONS = {"D-v2": "own", "D-s": "shared"}
SEEDS = range(10, 30)
N_BOOT = 100_000
N_COMPARISONS = 12
V3_BANC_E_REAL = -31.93  # spread-v3 condition A, seeds 10-29
RUNS = Path("runs/spread-v4a")
RESULTS = Path("docs/results")


def keep_prob(dataset: str) -> float:
    return round(TARGET / COVERAGE_MW5[dataset], 4)


def check() -> None:
    """Pipeline check (not counted): p = 1 reproduces v3 A's real episodes for seed 10."""
    for ds in DATASETS:
        m, io = load_looming(ds)
        rows, _ = run_condition(
            lambda s, m=m: subsample_edges(m, 1.0, s),
            io,
            [10],
            "own",
            {"dataset": ds},
            variants=(BrainVariant.REAL,),
            log=lambda _: None,
        )
        old = pd.read_csv(Path("runs/spread-v3/A") / ds / "episodes.csv")
        old = old[(old["variant"] == "real") & (old["seed"] == 10)].set_index("side")
        for r in rows:
            d = abs(r["dheading_deg"] - float(old.loc[r["side"], "dheading_deg"]))
            print(f"{ds} {r['side']}: |Δheading vs v3 A| = {d:.2e}°", flush=True)
            if d > 1e-9:
                raise SystemExit("pipeline check failed")
    print("pipeline check passed")


def run(dataset: str, condition: str) -> None:
    out = RUNS / condition / dataset
    out.mkdir(parents=True, exist_ok=True)
    m, io = load_looming(dataset)
    p = keep_prob(dataset)
    print(f"{dataset} {condition}: p = {p}, {m.n} neurons, {m.weights.nnz} edges", flush=True)
    cov: dict[int, float] = {}

    def matrix_for_seed(seed: int) -> ConnectivityMatrix:
        sub = subsample_edges(m, p, seed)
        cov[seed] = readout_coverage(sub, io)
        return sub

    rows, meta = run_condition(
        matrix_for_seed,
        io,
        SEEDS,
        CONDITIONS[condition],
        {"condition": condition, "dataset": dataset, "keep_p": p},
        log=lambda s: print(s, flush=True),
    )
    pd.DataFrame(rows).to_csv(out / "episodes.csv", index=False)
    meta = {
        "condition": condition,
        "dataset": dataset,
        "keep_p": p,
        "n_neurons": m.n,
        "n_edges_full": int(m.weights.nnz),
        "coverage_by_seed": cov,
        **meta,
    }
    (out / "meta.json").write_text(json.dumps(meta, indent=2, default=str))
    print(f"wrote {out} in {meta['wall_s']:.0f}s", flush=True)


def _fmt(r: pd.Series) -> str:
    return f"{r['mean']:+.2f} ({r['bonf_lo']:+.2f} to {r['bonf_hi']:+.2f}) {r['verdict']}"


def _reading(e: pd.Series) -> str:
    lo, hi = float(cast("float", e["bonf_lo"])), float(cast("float", e["bonf_hi"]))
    if hi < 0:
        return "toward (E_real < 0)"
    if lo > 0:
        return "away (E_real > 0)"
    return "interval covers 0"


def summarize() -> None:
    level = 1 - 0.05 / N_COMPARISONS
    wiring: list[dict[str, Any]] = []
    brain: list[dict[str, Any]] = []
    asym: list[pd.DataFrame] = []
    checks: list[str] = []
    for cond in CONDITIONS:
        for ds in DATASETS:
            d = RUNS / cond / ds
            ep = pd.read_csv(d / "episodes.csv")
            meta = json.loads((d / "meta.json").read_text())
            res = spread_v2(ep, n_comparisons=N_COMPARISONS, n_boot=N_BOOT)
            c = np.array(list(meta["coverage_by_seed"].values()), dtype=float)
            shared = meta["shared_scale"]
            checks.append(
                f"- {cond} / {ds}: p = {meta['keep_p']}; achieved coverage mean {c.mean():.4f} "
                f"(min {c.min():.4f}, max {c.max():.4f}); replay check {res['replay_check']}; "
                f"lat_rewired unshuffled edges (max) {meta['lat_unshuffled_edges_max']}; turn "
                + (f"scale shared {shared.get('turn', 0):.2e}" if shared else "scale per brain")
                + f"; wall {meta['wall_s']:.0f} s."
            )
            for _, w in res["wiring_effect"].iterrows():
                wiring.append({"condition": cond, "dataset": ds, **w.to_dict()})
            for _, b in res["brain_effect"].iterrows():
                brain.append({"condition": cond, "dataset": ds, **b.to_dict()})
            wired = cast("pd.DataFrame", ep[ep["variant"] != "no_brain"])
            cols = ["raw_turn_asym", "raw_turn_asym_ratio"]
            a = cast("pd.DataFrame", wired.groupby(["variant", "side"])[cols].mean()).reset_index()
            a.insert(0, "dataset", ds)
            a.insert(0, "condition", cond)
            asym.append(a)
    w = pd.DataFrame(wiring)
    w.to_csv(RUNS / "wiring_effect.csv", index=False)
    b = pd.DataFrame(brain)
    real = cast("pd.DataFrame", b[(b["variant"] == "real") & (b["condition"] == "D-v2")])
    reading = real.assign(reading=real.apply(_reading, axis=1))[
        ["dataset", "mean", "sd", "bonf_lo", "bonf_hi", "reading"]
    ]
    table = w.assign(result=w.apply(_fmt, axis=1)).pivot_table(
        index=["condition", "dataset"], columns="null", values="result", aggfunc="first"
    )
    lines = [
        "# spread-v4a headline (coverage matching by edge sub-sampling)",
        "",
        f"Generated by `scripts/spread_v4a.py --summarize` on {datetime.now(UTC):%Y-%m-%d}. "
        "**Level A.** Registered in `docs/metrics.md` (spread-v4a).",
        f"Seeds 10-29 (n = 20). m = {N_COMPARISONS}; intervals are Bonferroni at "
        f"{100 * level:.3f} % ({N_BOOT:,} resamples, seed 0). Degrees of turn-away,",
        "replay-corrected. Each seed's brains use that seed's own edge sub-sample.",
        "",
        f"## Registered reading: E_real under D-v2 (BANC at min_weight 5: {V3_BANC_E_REAL}°)",
        "",
        reading.round(2).to_markdown(index=False),
        "",
        "## Wiring comparisons (E_real - E_null)",
        "",
        table.to_markdown(),
        "",
        "## Brain effect E_v (Bonferroni interval)",
        "",
        b[["condition", "dataset", "variant", "mean", "sd", "bonf_lo", "bonf_hi"]]
        .round(2)
        .to_markdown(index=False),
        "",
        "## Raw turn asymmetry (descriptive)",
        "",
        "Mean raw turn_left - turn_right (rate units) and its ratio to the same seed's real",
        "brain's raw S_turn. Positive = more left-DN activity.",
        "",
        pd.concat(asym).round(5).to_markdown(index=False),
        "",
        "## Run checks",
        "",
        *checks,
        "",
    ]
    (RESULTS / "spread-v4a.md").write_text("\n".join(lines))
    print("\n".join(lines[:20]))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dataset", choices=DATASETS)
    ap.add_argument("--condition", choices=list(CONDITIONS))
    ap.add_argument("--summarize", action="store_true")
    args = ap.parse_args()
    if args.check:
        check()
    elif args.summarize:
        summarize()
    elif args.dataset and args.condition:
        run(args.dataset, args.condition)
    else:
        ap.error("give --check, --summarize, or --dataset with --condition")


if __name__ == "__main__":
    main()
