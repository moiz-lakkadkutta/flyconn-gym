from __future__ import annotations

import numpy as np
import pytest
from flyconn.graph import ConnectivityMatrix

from flyconn_gym.coupling import LevelAPolicy
from flyconn_gym.scalefree import away_score, open_loop_asym, perm_test
from flyconn_gym.toy import toy_iomap


def test_away_score_sign_convention() -> None:
    # Left loom: more turn_right (asym < 0) turns the fly right, away from the loom.
    assert away_score([-1e-4, 2e-6], ["left", "right"]) == 1.0
    assert away_score([3.0, -3.0], ["left", "right"]) == -1.0
    assert away_score([-1.0, -1.0], ["left", "right"]) == 0.0
    assert away_score([0.0], ["left"]) == 0.0


def test_away_score_ignores_any_positive_scale() -> None:
    x = np.array([-2e-5, 7e-4, 3e-3])
    sides = ["left", "right", "right"]
    assert away_score(list(x), sides) == away_score(list(x * 1e6), sides)


def test_perm_test_two_sided() -> None:
    null = np.zeros(999)
    assert perm_test(1.0, null, alpha=0.01)["verdict"] == "real > null"
    assert perm_test(-1.0, null, alpha=0.01)["verdict"] == "real < null"
    r = perm_test(0.0, null, alpha=0.01)
    assert r["verdict"] == "no evidence" and r["p"] == 1.0
    assert perm_test(1.0, null, alpha=0.01)["p"] == pytest.approx(2 / 1000)


def test_open_loop_asym_follows_the_stimulated_side(toy_matrix: ConnectivityMatrix) -> None:
    io = toy_iomap(toy_matrix)
    policy = LevelAPolicy.build(toy_matrix, io, "real", seed=0)
    left = np.tile([1.0, 0.0], (200, 1))
    right = np.tile([0.0, 1.0], (200, 1))
    a, b = open_loop_asym(policy, left), open_loop_asym(policy, right)
    assert a != 0.0 and b != 0.0
    assert open_loop_asym(policy, left) == a, "starts from rest each time"
