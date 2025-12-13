import pytest
from src.transactionList import TransactionListModel


@pytest.fixture
def small_transactions():
    # 4 transactions
    # Milk appeared 3 times
    # Milk + Bread appeared together 2 times
    return [
        ["milk", "bread"],
        ["milk", "butter"],
        ["milk", "bread", "butter"],
        ["bread", "butter"],
    ]

@pytest.fixture
def model(small_transactions):
    return TransactionListModel.from_transactions(small_transactions)


# Build
def test_from_transactions_deduplicates_and_filters_empty():
    m = TransactionListModel.from_transactions([
        ["a", "a", "b"],
        [],
        ["b", "c"],
    ])
    assert m.transaction_count == 2
    assert {"a", "b"} in m.transactions

def test_top_k_with_item_basic(model):
    res = model.top_k_with_item("milk", k=2)
    assert res == [("bread", 2), ("butter", 2)]


def test_top_k_with_item_case_insensitive(model):
    res = model.top_k_with_item(" Milk ", k=1)
    assert res[0][0] == "bread"

def test_top_k_with_item_unknown_returns_empty(model):
    assert model.top_k_with_item("zzz", k=3) == []

def test_top_k_pairs_basic(model):
    res = model.top_k_pairs(k=3)
    pairs = {(a, b) for a, b, _ in res}
    assert ("bread", "milk") in pairs
    assert ("bread", "butter") in pairs

def test_co_purchase_stats(model):
    count, support, conf = model.co_purchase_stats("milk", "bread")
    assert count == 2
    assert support == pytest.approx(2 / 4)
    assert conf == pytest.approx(2 / 3)

def test_are_often_copurchased_threshold(model):
    assert model.are_often_copurchased(
        "milk", "bread", support_threshold=0.4, confidence_threshold=0.6
    )
    assert not model.are_often_copurchased(
        "milk", "bread", support_threshold=0.6, confidence_threshold=0.6
    )

# BFS
def test_bfs_related_items_min_count(model):
    r1 = model.bfs_related_items("milk", min_count=2)
    assert r1 == {"bread", "butter"}

    r2 = model.bfs_related_items("milk", min_count=1)
    assert "bread" in r2
    assert "butter" in r2


def test_bfs_unknown_item_returns_empty(model):
    assert model.bfs_related_items("zzz") == set()


# Recommendation
def test_recommend_for_item(model):
    rec = model.recommend_for_item("milk", k=2)
    assert set(rec) == {"bread", "butter"}
