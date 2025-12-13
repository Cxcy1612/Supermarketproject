import pytest
from src.graph_structure import CoPurchaseGraph

def test_add_transaction_updates_counts_and_edges(small_transactions):
    g = CoPurchaseGraph()
    for t in small_transactions:
        g.add_transaction(t)

    assert g.transaction_count == 4
    assert g.item_counts["milk"] == 3
    assert g.item_counts["bread"] == 3
    assert g.item_counts["butter"] == 3

    # Number of co-occurrences
    assert g.get_cooccurrence_count("milk", "bread") == 2
    assert g.get_cooccurrence_count("milk", "butter") == 2
    assert g.get_cooccurrence_count("bread", "butter") == 2

    # Undirected edge symmetry
    assert g.get_cooccurrence_count("bread", "milk") == 2

def test_add_transaction_ignores_empty():
    g = CoPurchaseGraph()
    g.add_transaction([])
    assert g.transaction_count == 0
    assert g.item_counts == {}
    assert g.adjacency == {}

def test_add_transaction_deduplicates_within_basket(small_transactions_with_duplicates):
    g = CoPurchaseGraph()
    for t in small_transactions_with_duplicates:
        g.add_transaction(t)

    # Two transactions
    assert g.transaction_count == 2

    # First transaction: milk + bread appear together once
    assert g.get_cooccurrence_count("milk", "bread") == 1

def test_neighbors_returns_dict():
    g = CoPurchaseGraph()
    g.add_transaction(["a", "b", "c"])
    neigh = g.neighbors("a")
    assert isinstance(neigh, dict)
    assert neigh["b"] == 1
    assert neigh["c"] == 1

def test_get_cooccurrence_count_unknown_returns_zero():
    g = CoPurchaseGraph()
    assert g.get_cooccurrence_count("x", "y") == 0
