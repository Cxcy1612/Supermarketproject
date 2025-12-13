from pathlib import Path

import pytest

from src.graph_structure import CoPurchaseGraph
from src.visualisation import (
    plot_global_top_edges,
    plot_ego_graph,
    plot_item_relationship_graph,
)


@pytest.fixture
def small_graph() -> CoPurchaseGraph:
    """
    Build a small co-purchase graph with clear relationships.
    Transactions:
      - milk+bread (x2)
      - milk+butter (x2)
      - milk+eggs (x1)
    """
    g = CoPurchaseGraph()
    g.add_transaction(["milk", "bread"])
    g.add_transaction(["milk", "bread"])
    g.add_transaction(["milk", "butter"])
    g.add_transaction(["milk", "butter"])
    g.add_transaction(["milk", "eggs"])
    return g


def test_plot_global_top_edges_saves_png(tmp_path: Path, small_graph: CoPurchaseGraph):
    out = tmp_path / "figs" / "global_top_edges.png"
    plot_global_top_edges(
        small_graph,
        top_k=5,
        save_path=out,
        show=False,
    )
    assert out.exists()
    assert out.stat().st_size > 0


def test_plot_ego_graph_saves_png(tmp_path: Path, small_graph: CoPurchaseGraph):
    out = tmp_path / "figs" / "milk_ego.png"
    plot_ego_graph(
        small_graph,
        center_item="milk",
        top_n_neighbors=3,
        save_path=out,
        show=False,
    )
    assert out.exists()
    assert out.stat().st_size > 0


def test_plot_ego_graph_center_not_found_raises(small_graph: CoPurchaseGraph):
    with pytest.raises(ValueError):
        plot_ego_graph(
            small_graph,
            center_item="not-exist",
            top_n_neighbors=5,
            show=False,
        )


def test_plot_item_relationship_graph_legacy_saves_png(tmp_path: Path, small_graph: CoPurchaseGraph):
    out = tmp_path / "legacy" / "relationship.png"
    plot_item_relationship_graph(
        small_graph,
        top_n_edges=20,
        highlight_top_k=5,
        save_path=out,
        show=False,
    )
    assert out.exists()
    assert out.stat().st_size > 0


def test_plot_global_top_edges_on_empty_graph_does_not_crash(tmp_path: Path):
    g = CoPurchaseGraph()
    out = tmp_path / "empty" / "global.png"

    plot_global_top_edges(g, top_k=10, save_path=out, show=False)
    assert not out.exists()
