import pytest
from src.transactions import build_graph_from_transactions
from src.algorithms import (
    top_k_with_item,
    top_k_pairs,
    co_purchase_stats,
    are_often_copurchased,
    bfs_related_items,
    recommend_for_item,
)

def test_top_k_with_item_basic(small_transactions):
    g = build_graph_from_transactions(small_transactions)
    res = top_k_with_item(g, "milk", k=2)
    assert res == [("bread", 2), ("butter", 2)] or res == [("butter", 2), ("bread", 2)]

def test_top_k_with_item_unknown_returns_empty(small_transactions):
    g = build_graph_from_transactions(small_transactions)
    assert top_k_with_item(g, "unknown", k=5) == []

def test_top_k_pairs_basic(small_transactions):
    g = build_graph_from_transactions(small_transactions)
    res = top_k_pairs(g, k=3)
    # All three pairs should appear and count=2
    assert len(res) == 3
    assert all(c == 2 for _, _, c in res)

    # (a,b) and (b,a) should not be repeated.
    seen = set()
    for a, b, _ in res:
        assert (b, a) not in seen
        seen.add((a, b))

def test_co_purchase_stats(small_transactions):
    g = build_graph_from_transactions(small_transactions)
    count, support, conf = co_purchase_stats(g, "milk", "bread")
    assert count == 2
    assert support == pytest.approx(2 / 4)
    assert conf == pytest.approx(2 / 3)

def test_are_often_copurchased_thresholds(small_transactions):
    g = build_graph_from_transactions(small_transactions)
    # support=0.5, conf~0.666
    assert are_often_copurchased(g, "milk", "bread", support_threshold=0.4, confidence_threshold=0.6)
    assert not are_often_copurchased(g, "milk", "bread", support_threshold=0.6, confidence_threshold=0.6)

def test_bfs_related_items_min_count_controls_expansion():
    # Create a graph: a-b(2), b-c(1)
    g = build_graph_from_transactions([
        ["a", "b"],
        ["a", "b"],
        ["b", "c"],
    ])
    # min_count=2 Only the path a<->b is allowed
    r = bfs_related_items(g, "a", min_count=2)
    assert r == {"a", "b"}

    # min_count=1 can lead to c
    r2 = bfs_related_items(g, "a", min_count=1)
    assert r2 == {"a", "b", "c"}

def test_bfs_related_items_unknown_returns_empty(small_transactions):
    g = build_graph_from_transactions(small_transactions)
    assert bfs_related_items(g, "zzz", min_count=1) == set()

def test_recommend_for_item_returns_names_only(small_transactions):
    g = build_graph_from_transactions(small_transactions)
    rec = recommend_for_item(g, "milk", k=2)
    assert set(rec) == {"bread", "butter"}
