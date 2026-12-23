"""Run the pre-registered spread-v4c design (docs/metrics.md): a wider k = 4 subgraph.

Usage (needs FLYCONN_CACHE):
  ``uv run python scripts/spread_v4c.py --check``                  k = 3 reproduces v3 A
  ``uv run python scripts/spread_v4c.py --dataset D --condition A|B``
  ``uv run python scripts/spread_v4c.py --summarize``
Writes ``runs/spread-v4c/...`` and ``docs/results/spread-v4c.md``.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import pandas as pd

from flyconn_gym.brain import BrainVariant
from flyconn_gym.datasets import REAL_DATASETS, load_looming
from flyconn_gym.metrics import spread_v2
from flyconn_gym.runner import run_condition
from flyconn_gym.subgraph import readout_coverage

# Registered in docs/metrics.md (spread-v4c); do not change.
K = 4
DATASETS = REAL_DATASETS
CONDITIONS = {"A": "own", "B": "shared"}
SEEDS = range(10, 30)
N_BOOT = 100_000
N_COMPARISONS = 18
# spread-v3 condition A, k = 3, seeds 10-29 (docs/results/spread-v3.md)
V3_E_REAL_A = {"malecns@1.0": 30.1, "flywire@783": 14.4, "banc@888": -31.93}
V2_CLAIMS = {
    ("malecns@1.0", "rewired"): "real > null",
    ("malecns@1.0", "sign_shuffled"): "real > null",
    ("flywire@783", "rewired"): "real > null",
    ("flywire@783", "sign_shuffled"): "real > null",
    ("banc@888", "rewired"): "real < null",
}
RUNS = Path("runs/spread-v4c")
RESULTS = Path("docs/results")


def check() -> None:
    """Pipeline check (not counted): this script's path at k = 3 reproduces v3 A for seed 10."""
    for ds in DATASETS:
        m, io = load_looming(ds, k=3)
        rows, _ = run_condition(
            lambda _s, m=m: m,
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
    m, io = load_looming(dataset, k=K)
    cov = readout_coverage(m, io)
    print(
        f"{dataset} {condition}: k = {K}, {m.n} neurons, {m.weights.nnz} edges, coverage {cov:.4f}",
        flush=True,
    )
    rows, meta = run_condition(
        lambda _s: m,
        io,
        SEEDS,
        CONDITIONS[condition],
        {"condition": condition, "dataset": dataset, "k": K},
        log=lambda s: print(s, flush=True),
    )
    pd.DataFrame(rows).to_csv(out / "episodes.csv", index=False)
    meta = {
        "condition": condition,
        "dataset": dataset,
        "k": K,
        "n_neurons": m.n,
        "n_edges": int(m.weights.nnz),
        "readout_coverage": cov,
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


def _claim_status(w: pd.DataFrame) -> pd.DataFrame:
    out: list[dict[str, str]] = []
    for (ds, null), claim in V2_CLAIMS.items():
        got = {
            c: str(w.set_index(["condition", "dataset", "null"]).at[(c, ds, null), "verdict"])
            for c in CONDITIONS
        }
        if got["A"] == claim and got["B"] == claim:
            status = "survives"
        elif got["A"] == claim:
            status = "normalisation-dependent"
        else:
            status = "does not replicate"
        out.append(
            {
                "dataset": ds,
                "null": null,
                "v2 claim": claim,
                "A": got["A"],
                "B": got["B"],
                "status": status,
            }
        )
    return pd.DataFrame(out)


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
            shared = meta["shared_scale"]
            checks.append(
                f"- {cond} / {ds}: {meta['n_neurons']} neurons, {meta['n_edges']} edges, "
                f"coverage {meta['readout_coverage']:.4f}; replay check {res['replay_check']}; "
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
    real = cast("pd.DataFrame", b[(b["variant"] == "real") & (b["condition"] == "A")])
    reading = real.assign(
        k3_v3_A=[V3_E_REAL_A[str(d)] for d in real["dataset"]],
        reading=real.apply(_reading, axis=1),
    )[["dataset", "k3_v3_A", "mean", "sd", "bonf_lo", "bonf_hi", "reading"]]
    table = w.assign(result=w.apply(_fmt, axis=1)).pivot_table(
        index=["condition", "dataset"], columns="null", values="result", aggfunc="first"
    )
    lines = [
        "# spread-v4c headline (wider k = 4 subgraph)",
        "",
        f"Generated by `scripts/spread_v4c.py --summarize` on {datetime.now(UTC):%Y-%m-%d}. "
        "**Level A.** Registered in `docs/metrics.md` (spread-v4c).",
        f"Seeds 10-29 (n = 20). m = {N_COMPARISONS}; intervals are Bonferroni at "
        f"{100 * level:.3f} % ({N_BOOT:,} resamples, seed 0). Degrees of turn-away,",
        "replay-corrected. A = per-brain scale, B = shared scale (as spread-v3).",
        "",
        "## Registered reading 1: v2 claims at k = 4",
        "",
        _claim_status(w).to_markdown(index=False),
        "",
        "## Registered reading 2: E_real under A (k = 3 value from spread-v3 A)",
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
    (RESULTS / "spread-v4c.md").write_text("\n".join(lines))
    print("\n".join(lines[:30]))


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
