"""The spread episode loop shared by the spread-v4 follow-ups (same loop as spread-v3).

For each seed, every variant is built from ``matrix_for_seed(seed)``, calibrated open-loop,
optionally put on one shared scale (the max over every brain in the run), and run on both
loom sides with a symmetric replay. One row per episode, with the raw turn asymmetry.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Iterable, Mapping
from typing import Any

import numpy as np
from flyconn.graph import ConnectivityMatrix

from flyconn_gym.brain import V3_VARIANTS, BrainVariant
from flyconn_gym.coupling import DNDecoder, LevelAPolicy
from flyconn_gym.env import LoomingWalkEnv
from flyconn_gym.iomap import IOMap
from flyconn_gym.rollout import replay_drive, run_episode, symmetric

# As registered for spread-v2/v3.
CALIBRATION_REFERENCE = 1.0
CALIBRATION_STEPS = 300
DECODER = DNDecoder(tonic=1.0, forward_gain=0.25, turn_gain=0.5, backward_gain=0.5, escape_gain=0.5)
STEPS = 800


def run_condition(
    matrix_for_seed: Callable[[int], ConnectivityMatrix],
    io: IOMap,
    seeds: Iterable[int],
    mode: str,
    label: Mapping[str, Any],
    variants: tuple[BrainVariant, ...] = V3_VARIANTS,
    steps: int = STEPS,
    log: Callable[[str], None] = print,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Episodes for one condition. ``mode`` is ``"own"`` (per-brain scale) or ``"shared"``."""
    if mode not in ("own", "shared"):
        raise ValueError(f"mode must be 'own' or 'shared', not {mode!r}")
    seeds = list(seeds)
    policies: dict[tuple[str, int], LevelAPolicy] = {}
    own: dict[tuple[str, int], dict[str, float]] = {}
    real_raw: dict[int, float] = {}
    matrix_prov: dict[int, dict[str, Any]] = {}
    for seed in seeds:
        m = matrix_for_seed(seed)
        matrix_prov[seed] = dict(m.provenance)
        for v in variants:
            p = LevelAPolicy.build(m, io, v, seed=seed)
            p.decoder = DECODER
            own[(v.value, seed)] = p.calibrate(CALIBRATION_REFERENCE, CALIBRATION_STEPS)
            policies[(v.value, seed)] = p
        real_raw[seed] = own.get(("real", seed), {}).get("turn", 0.0)
    shared: dict[str, float] | None = None
    if mode == "shared":
        groups = {g for s in own.values() for g in s}
        shared = {g: max(s.get(g, 0.0) for s in own.values()) for g in groups}
        for p in policies.values():
            p.use_scale(shared)

    envs = {side: LoomingWalkEnv(max_steps=steps, loom_side=side) for side in ("left", "right")}
    rows: list[dict[str, Any]] = []
    t0 = time.perf_counter()
    for seed in seeds:
        for v in variants:
            policy = policies[(v.value, seed)]
            for side, env in envs.items():
                ep = run_episode(env, policy, seed=seed)
                rep = replay_drive(env, symmetric(ep["drive"]), seed=seed)
                names = ep["dn_names"]
                raw = dict(zip(names, ep["dn_raw"].mean(axis=0), strict=True))
                norm = dict(zip(names, ep["dn"].mean(axis=0), strict=True))
                asym = float(raw.get("turn_left", 0.0) - raw.get("turn_right", 0.0))
                s = ep["summary"]
                rows.append(
                    {
                        **label,
                        "variant": v.value,
                        "seed": seed,
                        "side": side,
                        "dheading_deg": s["final_heading_deg"],
                        "dheading_replay_deg": rep["final_heading_deg"],
                        "path_length_mm": s["path_length_mm"],
                        "hit": s["hit"],
                        "flipped": s["flipped"],
                        "raw_turn_asym": asym,
                        "raw_turn_asym_ratio": asym / real_raw[seed]
                        if real_raw[seed] > 0
                        else np.nan,
                        "scale_turn_used": policy.scale_groups.get("turn", 0.0),
                        "scale_turn_own": own[(v.value, seed)].get("turn", 0.0),
                        **{f"dn_{k}": float(x) for k, x in norm.items()},
                    }
                )
        log(f"seed {seed} done ({time.perf_counter() - t0:.0f}s)")
    for env in envs.values():
        env.close()
    unshuffled = [
        p.brain.matrix.provenance.get("unshuffled_edges") or 0
        for k, p in policies.items()
        if k[0] == "lat_rewired" and p.brain is not None
    ]
    meta = {
        "scale_mode": mode,
        "shared_scale": shared,
        "real_raw_turn_scale": real_raw,
        "lat_unshuffled_edges_max": max(unshuffled, default=0),
        "matrix_provenance": matrix_prov,
        "wall_s": round(time.perf_counter() - t0, 1),
    }
    return rows, meta
