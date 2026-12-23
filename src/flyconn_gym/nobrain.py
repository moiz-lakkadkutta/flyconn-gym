"""Recorded episodes for "This fly has no brain": Level A with hand-written parts unplugged.

A :class:`Rig` names what is plugged in. The default rig is spread-v3 condition B (shared
readout scale), so its headings can be checked against the saved runs.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Any

import numpy as np

from flyconn_gym.brain import BrainVariant
from flyconn_gym.coupling import LevelAPolicy
from flyconn_gym.env import FLY, LoomingWalkEnv
from flyconn_gym.runner import DECODER

FRAME_EVERY = 8  # control steps (ms) between recorded frames
LEGS = ("lf", "lm", "lh", "rf", "rm", "rh")
LEG_LINKS = ("coxa", "trochanterfemur", "tibia", "tarsus1", "tarsus5")
# No "c_head": the locomotion fly has no separate head body, and FlyGym's get_body_positions
# then silently returns its last body instead (flygym 2.1.0).
BODY_LINKS = ("c_thorax", "c_abdomen6")
SEGMENTS = (*BODY_LINKS, *(f"{leg}_{link}" for leg in LEGS for link in LEG_LINKS))


@dataclass(frozen=True)
class Rig:
    """Which parts are plugged in for one recording."""

    wiring: BrainVariant
    go: bool = True  # constant tonic drive (hand-written)
    brake: bool = True  # escape readout -> slowing (hand-written)
    turned_up: bool = False  # turn readouts on this brain's own scale, not the shared one

    @property
    def key(self) -> str:
        return f"{self.wiring.value}-g{self.go:d}b{self.brake:d}t{self.turned_up:d}"


def rigs(wirings: tuple[BrainVariant, ...]) -> list[Rig]:
    """Every distinct rig. Without a brain, only the go signal can change anything."""
    out: list[Rig] = []
    for w in wirings:
        if w is BrainVariant.NO_BRAIN:
            out += [Rig(w, go=g) for g in (True, False)]
        else:
            flags = (True, False)
            out += [Rig(w, g, b, t) for g in flags for b in flags for t in flags]
    return out


def loom_side(seed: int) -> str:
    return "left" if seed % 2 == 0 else "right"


def apply_rig(
    policy: LevelAPolicy, rig: Rig, shared: Mapping[str, float], own: Mapping[str, float]
) -> None:
    """Set ``policy``'s decoder and readout scale for ``rig``."""
    policy.decoder = replace(
        DECODER,
        tonic=DECODER.tonic if rig.go else 0.0,
        escape_gain=DECODER.escape_gain if rig.brake else 0.0,
    )
    scale = dict(shared)
    if rig.turned_up and "turn" in own:
        scale["turn"] = own["turn"]
    policy.use_scale(scale)


def record(env: LoomingWalkEnv, policy: LevelAPolicy, seed: int) -> dict[str, Any]:
    """One episode with the 3D positions of :data:`SEGMENTS` every :data:`FRAME_EVERY` steps."""
    fly = env.sim.world.fly_lookup[FLY]
    names = [s.name for s in fly.get_bodysegs_order()]
    for s in SEGMENTS:  # raises KeyError if the physics model has no such body
        env.sim.mj_model.body(f"{FLY}/{s}")
    idx = [names.index(s) for s in SEGMENTS]

    def pose() -> np.ndarray:
        return np.asarray(env.sim.get_body_positions(FLY))[idx].copy()

    obs, info = env.reset(seed=seed)
    policy.reset()
    heading0 = float(np.arctan2(info["heading"][1], info["heading"][0]))
    frames, loom, drives, dn = [pose()], [info["loom_xy"]], [], []
    xy = [info["fly_xy"]]
    done = False
    while not done:
        action = policy.act(obs[:2])
        obs, _, terminated, truncated, info = env.step(action)
        done = terminated or truncated
        xy.append(info["fly_xy"])
        drives.append(action)
        dn.append([policy.last_readouts[k] for k in sorted(policy.last_readouts)])
        if len(drives) % FRAME_EVERY == 0 or done:
            frames.append(pose())
            loom.append(info["loom_xy"])
    path = np.array(xy)
    heading1 = float(np.arctan2(info["heading"][1], info["heading"][0]))
    h = np.array([np.cos(heading0), np.sin(heading0)])
    return {
        "frames": np.array(frames, dtype=np.float32),
        "loom": np.array(loom, dtype=np.float32),
        "summary": {
            "steps": len(drives),
            "hit": bool(info.get("hit", False)),
            "flipped": bool(info.get("flipped", False)),
            # Same definition as the spread reports: wrapped nowhere, start to end.
            "dheading_deg": float(np.degrees(heading1 - heading0)),
            "path_length_mm": float(np.linalg.norm(np.diff(path, axis=0), axis=1).sum()),
            "forward_mm": float((path[-1] - path[0]) @ h),
            "mean_drive": np.array(drives).mean(axis=0).tolist(),
            "dn_mean": dict(
                zip(sorted(policy.last_readouts), np.array(dn).mean(axis=0).tolist(), strict=True)
            ),
        },
    }
