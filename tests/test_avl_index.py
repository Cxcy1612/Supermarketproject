import pytest

from src.graph_structure import CoPurchaseGraph
from src.avl_index import AVLIndex


@pytest.fixture
def small_graph() -> CoPurchaseGraph:
    # Here's a small graph: 3 transactions
    # T1: milk, bread
    # T2: milk, butter
    # T3: milk, bread, butter
    #
    # Co-occurrence counts:
    # milk-bread: 2
    # milk-butter: 2
    # bread-butter: 1
    g = CoPurchaseGraph()
    g.add_transaction(["milk", "bread"])
    g.add_transaction(["milk", "butter"])
    g.add_transaction(["milk", "bread", "butter"])
    return g


def test_build_creates_pair_index_and_pair_counts_no_duplicates(small_graph: CoPurchaseGraph):
    idx = AVLIndex.build(small_graph, build_item_indices=True)

    # pair_counts should only store pairs where a < b
    assert idx.pair_counts[("bread", "milk")] == 2
    assert idx.pair_counts[("butter", "milk")] == 2
    assert idx.pair_counts[("bread", "butter")] == 1

    # The reverse should not exist
    assert ("milk", "bread") not in idx.pair_counts
    assert ("milk", "butter") not in idx.pair_counts
    assert ("butter", "bread") not in idx.pair_counts

    # item_indices should be created for each item.
    assert "milk" in idx.item_indices
    assert "bread" in idx.item_indices
    assert "butter" in idx.item_indices


def test_build_without_item_indices(small_graph: CoPurchaseGraph):
    idx = AVLIndex.build(small_graph, build_item_indices=False)
    assert idx.item_indices == {}


def test_top_k_pairs_returns_sorted_and_truncated(small_graph: CoPurchaseGraph):
    idx = AVLIndex.build(small_graph, build_item_indices=True)

    top2 = idx.top_k_pairs(k=2)
    assert len(top2) == 2

    # The count of both pairs should be 2.
    assert top2[0][2] == 2
    assert top2[1][2] == 2

    # These two should be milk-bread and milk-butter
    got_pairs = {(a, b) for (a, b, _c) in top2}
    assert got_pairs == {("bread", "milk"), ("butter", "milk")}

    # k=3 will include bread-butter(1)
    top3 = idx.top_k_pairs(k=3)
    assert len(top3) == 3
    assert ("bread", "butter", 1) in top3


def test_top_k_pairs_empty_graph_returns_empty():
    g = CoPurchaseGraph()
    idx = AVLIndex.build(g, build_item_indices=True)
    assert idx.top_k_pairs(k=5) == []


def test_top_k_with_item_uses_prebuilt_item_index(small_graph: CoPurchaseGraph):
    idx = AVLIndex.build(small_graph, build_item_indices=True)

    # Milk's neighbors: bread(2), butter(2)
    res = idx.top_k_with_item("milk", k=5)

    # The result should include two neighbors, with a count of 2 for each.
    assert len(res) == 2
    assert set(res) == {("bread", 2), ("butter", 2)}


def test_top_k_with_item_fallback_builds_on_the_fly_when_item_indices_missing(small_graph: CoPurchaseGraph):
    # If you don't create item_indices -> top_k_with_item, you should use fallback.
    idx = AVLIndex.build(small_graph, build_item_indices=False)

    res = idx.top_k_with_item("milk", k=5)
    assert set(res) == {("bread", 2), ("butter", 2)}


def test_top_k_with_item_unknown_item_returns_empty(small_graph: CoPurchaseGraph):
    idx = AVLIndex.build(small_graph, build_item_indices=True)
    assert idx.top_k_with_item("does_not_exist", k=5) == []
