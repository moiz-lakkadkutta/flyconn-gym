"""Record and build "This fly has no brain" (docs/no-brain-design.md). Local files only.

Usage (needs FLYCONN_CACHE; run it under the shared lock when other jobs are active):
  ``uv run python scripts/no_brain.py record [--seeds 10-17] [--jobs 6]``   resumable
  ``uv run python scripts/no_brain.py build``    check the recordings, write play/index.html
"""

from __future__ import annotations

import argparse
import base64
import csv
import gzip
import json
import os
import time
from collections import Counter
from multiprocessing import get_context
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DATASET = "malecns@1.0"
V3B = Path("runs/spread-v3/B") / DATASET
OUT = Path("runs/no-brain")
PLAY = Path("play")
WIRINGS = ("no_brain", "real", "rewired", "sign_shuffled")
RIGS_PER_SEED = 2 + 3 * 8  # no brain: go on/off; each wiring: go x brake x steering volume
MM = 0.005  # quantisation of stored positions


def record_seed(job: tuple[int, str]) -> str:
    """All rigs of one wiring on one seed."""
    from flyconn_gym.brain import BrainVariant
    from flyconn_gym.coupling import LevelAPolicy
    from flyconn_gym.datasets import load_looming
    from flyconn_gym.env import LoomingWalkEnv
    from flyconn_gym.nobrain import apply_rig, loom_side, record, rigs
    from flyconn_gym.runner import CALIBRATION_REFERENCE, CALIBRATION_STEPS, STEPS

    seed, wiring = job
    t0 = time.perf_counter()
    side = loom_side(seed)
    todo = [r for r in rigs((BrainVariant(wiring),)) if not (OUT / f"{seed}-{r.key}.npz").exists()]
    if not todo:
        return f"seed {seed} {wiring}: already saved"
    shared = json.loads((V3B / "meta.json").read_text())["shared_scale"]
    m, io = load_looming(DATASET)
    policy = LevelAPolicy.build(m, io, wiring, seed=seed)
    own = policy.calibrate(CALIBRATION_REFERENCE, CALIBRATION_STEPS)
    env = LoomingWalkEnv(max_steps=STEPS, loom_side=side)  # pyright: ignore[reportArgumentType]
    for rig in todo:
        apply_rig(policy, rig, shared, own)
        ep = record(env, policy, seed)
        meta = {
            "seed": seed,
            "side": side,
            "wiring": wiring,
            "go": rig.go,
            "brake": rig.brake,
            "turned_up": rig.turned_up,
            "turn_factor": shared["turn"] / own["turn"] if own.get("turn", 0) > 0 else None,
            **ep["summary"],
            "provenance": policy.provenance(),
        }
        tmp = OUT / f".{seed}-{rig.key}.tmp.npz"
        np.savez_compressed(
            tmp, frames=ep["frames"], loom=ep["loom"], meta=json.dumps(meta, default=str)
        )
        tmp.rename(OUT / f"{seed}-{rig.key}.npz")
    env.close()
    return f"seed {seed} {wiring}: {len(todo)} episodes in {time.perf_counter() - t0:.0f}s"


def do_record(seeds: list[int], jobs: int) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    # One thread per process; spawned workers inherit this before they load numpy.
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        os.environ.setdefault(v, "1")
    work = [(s, w) for s in seeds for w in WIRINGS]
    with get_context("spawn").Pool(jobs) as pool:
        for line in pool.imap_unordered(record_seed, work):
            print(line, flush=True)


def load_all() -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for f in sorted(OUT.glob("[0-9]*.npz")):
        with np.load(f) as z:
            out.append({**json.loads(str(z["meta"])), "frames": z["frames"], "loom": z["loom"]})
    return out


def check_against_v3(eps: list[dict[str, Any]]) -> float:
    """Default rigs must reproduce the saved spread-v3 B headings. Returns the worst gap."""
    old = pd.read_csv(V3B / "episodes.csv").set_index(["variant", "seed", "side"])
    worst, n = 0.0, 0
    for e in eps:
        if e["go"] and e["brake"] and not e["turned_up"]:
            want = float(old.loc[(e["wiring"], e["seed"], e["side"]), "dheading_deg"])  # pyright: ignore
            worst, n = max(worst, abs(e["dheading_deg"] - want)), n + 1
    print(f"{n} default recordings vs spread-v3 B: worst heading gap {worst:.2e} deg")
    if n == 0 or worst > 1e-6:
        raise SystemExit("recordings do not reproduce spread-v3 B")
    return worst


def own_scale_paths() -> dict[str, float]:
    """Mean path length with each brain on its own scale (spread-v3 A, seeds 10-29, both sides)."""
    paths: dict[str, list[float]] = {w: [] for w in WIRINGS}
    with (Path("runs/spread-v3/A") / DATASET / "episodes.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            if int(row["seed"]) >= 10 and row["variant"] in paths:
                paths[row["variant"]].append(float(row["path_length_mm"]))
    return {w: round(sum(v) / len(v), 3) for w, v in paths.items()}


def build() -> None:
    eps = load_all()
    n_rigs = Counter(e["seed"] for e in eps)
    full = {s for s, n in n_rigs.items() if n == RIGS_PER_SEED}
    if skipped := sorted(set(n_rigs) - full):
        print(f"WARNING: seeds {skipped} are incomplete and left out")
    eps = [e for e in eps if e["seed"] in full]
    check_against_v3(eps)
    blob, clips, offset = bytearray(), {}, 0
    for e in eps:
        # Quantise, then store frame-to-frame differences: small numbers that compress well.
        q = np.round(e["frames"].reshape(len(e["frames"]), -1) / MM).astype(np.int32)
        lo = np.round(e["loom"] / MM).astype(np.int32)
        a = np.concatenate([q, lo], axis=1)
        d = np.diff(a, axis=0, prepend=0)
        if np.abs(d).max() > 32767:
            raise SystemExit("position outside the stored range")
        raw = d.astype("<i2").T.tobytes()
        key = f"{e['seed']}-{e['wiring']}-{e['go']:d}{e['brake']:d}{e['turned_up']:d}"
        clips[key] = {
            "at": offset,
            "n": len(a),
            "path": round(e["path_length_mm"], 2),
            "fwd": round(e["forward_mm"], 4),
            "turn": round(e["dheading_deg"], 2),
            "hit": e["hit"],
            "factor": e["turn_factor"] and round(e["turn_factor"], 1),
        }
        blob += raw
        offset += len(raw)
    seeds = sorted({e["seed"] for e in eps})
    data = {
        "mm": MM,
        "cols": 3 * eps[0]["frames"].shape[1] + 2,
        "frame_ms": 8,
        "seeds": seeds,
        "sides": {e["seed"]: e["side"] for e in eps},
        "clips": clips,
        "own_scale_path_mm": own_scale_paths(),
        "blob": base64.b64encode(gzip.compress(bytes(blob), 9, mtime=0)).decode(),
    }
    PLAY.mkdir(exist_ok=True)
    html = (PLAY / "template.html").read_text()
    font = base64.b64encode((PLAY / "fonts" / "archivo-latin.woff2").read_bytes()).decode()
    html = html.replace("/*FONT*/", font)
    html = html.replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
    (PLAY / "index.html").write_text(html)
    print(f"wrote play/index.html: {len(clips)} clips, {len(html) / 1e6:.1f} MB")


def summary() -> None:
    cols = ["wiring", "go", "brake", "turned_up"]
    keep = [{k: v for k, v in e.items() if k not in ("frames", "loom")} for e in load_all()]
    df = pd.DataFrame(keep)
    g = df.groupby(cols)[["path_length_mm", "forward_mm", "dheading_deg", "hit"]]
    print(g.agg(["mean", "min", "max"]).round(2).to_string())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("record", "summary", "build"))
    ap.add_argument("--seeds", default="10-17")
    ap.add_argument("--jobs", type=int, default=6)
    args = ap.parse_args()
    if args.what == "record":
        lo, _, hi = args.seeds.partition("-")
        do_record(list(range(int(lo), int(hi or lo) + 1)), args.jobs)
    elif args.what == "summary":
        summary()
    else:
        build()


if __name__ == "__main__":
    main()
