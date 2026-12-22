"""A readout no scale can change: the side of a brain's raw turn asymmetry, open loop (v4b).

Closed loop, a brain's steering changes what it sees, so even its raw readouts depend on
how they were scaled. Here every brain is driven open loop by the same recorded looming
features, and only the *sign* of its mean raw ``turn_left - turn_right`` is kept.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from flyconn_gym.coupling import LevelAPolicy
from flyconn_gym.env import LoomingWalkEnv

LOOM_SIGN = {"left": 1, "right": -1}


def record_features(env: LoomingWalkEnv, policy: LevelAPolicy, seed: int) -> np.ndarray:
    """The looming features ``obs[:2]`` that ``policy`` is given in one episode, ``(steps, 2)``."""
    obs, _ = env.reset(seed=seed)
    policy.reset()
    feats: list[np.ndarray] = []
    terminated = truncated = False
    while not (terminated or truncated):
        feats.append(np.asarray(obs[:2], dtype=float).copy())
        obs, _, terminated, truncated, _ = env.step(policy.act(obs[:2]))
    return np.array(feats)


def open_loop_asym(policy: LevelAPolicy, features: np.ndarray) -> float:
    """Mean raw ``turn_left - turn_right`` over ``features``, starting from rest."""
    policy.reset()
    total = 0.0
    for f in features:
        policy.act(f)  # the drive is discarded: open loop
        raw = policy.last_raw_readouts
        total += raw.get("turn_left", 0.0) - raw.get("turn_right", 0.0)
    policy.reset()
    return total / max(len(features), 1)


def away_score(asyms: Sequence[float], sides: Sequence[str]) -> float:
    """D = mean over stimuli of ``-sigma * sign(asym)``: +1 always away, -1 always toward."""
    a = [-LOOM_SIGN[s] * float(np.sign(x)) for x, s in zip(asyms, sides, strict=True)]
    return float(np.mean(a))


def perm_test(real: float, null: np.ndarray, alpha: float) -> dict[str, float | str]:
    """Two-sided permutation p for ``real`` against the null draws (spread-v4b)."""
    n = len(null)
    p_ge = (1 + int(np.sum(null >= real))) / (n + 1)
    p_le = (1 + int(np.sum(null <= real))) / (n + 1)
    p = min(1.0, 2 * min(p_ge, p_le))
    side = "real > null" if p_ge < p_le else "real < null"
    verdict = side if p < alpha else "no evidence"
    return {"p_ge": p_ge, "p_le": p_le, "p": p, "verdict": verdict}
