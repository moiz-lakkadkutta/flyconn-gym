from __future__ import annotations

import numpy as np
import pytest

from flyconn_gym.brain import BrainVariant
from flyconn_gym.coupling import LevelAPolicy
from flyconn_gym.env import LoomingWalkEnv
from flyconn_gym.nobrain import SEGMENTS, Rig, apply_rig, loom_side, record, rigs
from flyconn_gym.rollout import run_episode
from flyconn_gym.runner import DECODER
from flyconn_gym.toy import toy_connectome, toy_iomap


def _policy(variant: BrainVariant) -> LevelAPolicy:
    m = toy_connectome()
    return LevelAPolicy.build(m, toy_iomap(m), variant, seed=0)


def test_rigs_are_distinct_and_no_brain_only_varies_the_go_signal() -> None:
    all_rigs = rigs((BrainVariant.NO_BRAIN, BrainVariant.REAL))
    assert len({r.key for r in all_rigs}) == len(all_rigs) == 2 + 8


def test_default_rig_is_the_registered_shared_scale_setup() -> None:
    p = _policy(BrainVariant.REAL)
    shared = {"turn": 0.5, "forward": 0.4}
    apply_rig(p, Rig(BrainVariant.REAL), shared, {"turn": 0.01})
    assert p.decoder == DECODER
    assert p.scale_groups == shared


def test_unplugging_changes_only_that_part() -> None:
    p = _policy(BrainVariant.REAL)
    apply_rig(
        p,
        Rig(BrainVariant.REAL, go=False, brake=False, turned_up=True),
        {"turn": 0.5},
        {"turn": 0.01},
    )
    assert (p.decoder.tonic, p.decoder.escape_gain) == (0.0, 0.0)
    assert p.decoder.turn_gain == DECODER.turn_gain
    assert p.scale_groups == {"turn": 0.01}


def test_no_brain_without_go_signal_sends_no_command() -> None:
    p = _policy(BrainVariant.NO_BRAIN)
    apply_rig(p, Rig(BrainVariant.NO_BRAIN, go=False), {"turn": 0.5}, {})
    np.testing.assert_array_equal(p.act(np.array([1.0, 0.0])), [0.0, 0.0])


def test_loom_sides_alternate() -> None:
    assert [loom_side(s) for s in (10, 11)] == ["left", "right"]


@pytest.mark.physics
def test_recording_matches_run_episode() -> None:
    env = LoomingWalkEnv(max_steps=20, loom_side="left")
    p = _policy(BrainVariant.REAL)
    rec = record(env, p, seed=1)
    ep = run_episode(env, p, seed=1)
    env.close()
    assert rec["frames"].shape == (1 + 2 + 1, len(SEGMENTS), 3)
    assert rec["summary"]["dheading_deg"] == ep["summary"]["final_heading_deg"]
    assert rec["summary"]["path_length_mm"] == pytest.approx(ep["summary"]["path_length_mm"])
