"""Load a connectome and its looming I/O map by name: the toy, or a registered real subgraph."""

from __future__ import annotations

from pathlib import Path

from flyconn.graph import ConnectivityMatrix

from flyconn_gym.iomap import IOMap
from flyconn_gym.toy import toy_connectome, toy_iomap

# Registered in docs/metrics.md (spread-v1 on real subgraphs; reused by spread-v2).
SUBGRAPH_K = 3
SUBGRAPH_MIN_WEIGHT = 5
REAL_DATASETS = ("malecns@1.0", "banc@888", "flywire@783")
IOMAP_DIR = Path(__file__).resolve().parents[2] / "data" / "iomaps" / "looming@1"


def load_looming(
    dataset: str, min_weight: int = SUBGRAPH_MIN_WEIGHT, k: int = SUBGRAPH_K
) -> tuple[ConnectivityMatrix, IOMap]:
    """``"toy"`` or a real dataset ref (reads the cached flyconn store; needs FLYCONN_CACHE).

    ``k`` and ``min_weight`` only apply to real datasets (spread-v4c uses k = 4).
    """
    if dataset == "toy":
        m = toy_connectome()
        return m, toy_iomap(m)
    from flyconn.data.store import Store

    from flyconn_gym.subgraph import load_subgraph

    io = IOMap.load(IOMAP_DIR / f"{dataset}.json")
    m = load_subgraph(Store.open(dataset), io, k=k, min_weight=min_weight)
    return m, io
