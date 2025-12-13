# src/algorithms.py
from typing import List, Tuple, Set
from collections import deque
import heapq

from .graph_structure import CoPurchaseGraph
from .transactions import build_graph_from_transactions, build_graph_from_csv


# --------------------------------------------------
# Top-k items most frequently co-purchased
# --------------------------------------------------

def top_k_with_item(
    graph: CoPurchaseGraph,
    item: str,
    k: int = 5,
) -> List[Tuple[str, int]]:
    """
    For a given item, return the top-k items that are most frequently
    purchased together with it.

    """
    neighbors = graph.neighbors(item)
    if not neighbors:
        return []

    return heapq.nlargest(
        k,
        neighbors.items(),
        key=lambda pair: pair[1],  # pair = (other_item, count)
    )


# --------------------------------------------------
# Top-k product bundles (global item pairs)
# --------------------------------------------------

def top_k_pairs(
    graph: CoPurchaseGraph,
    k: int = 3,
) -> List[Tuple[str, str, int]]:
    """
    Return the top-k item pairs with the highest co-occurrence counts.

    Since the graph is undirected, only pairs where item1 < item2
    are considered to avoid duplicates.
    """
    pairs: List[Tuple[str, str, int]] = []

    for item1, neighbors in graph.adjacency.items():
        for item2, count in neighbors.items():
            if item1 < item2:
                pairs.append((item1, item2, count))

    # Use heap instead of full sorting for better scalability
    return heapq.nlargest(
        k,
        pairs,
        key=lambda triple: triple[2],  # triple = (item1, item2, count)
    )


# --------------------------------------------------
# Co-purchase statistics (support & confidence)
# --------------------------------------------------

def co_purchase_stats(
    graph: CoPurchaseGraph,
    item1: str,
    item2: str,
) -> Tuple[int, float, float]:
    """
    Return three co-purchase metrics:
    - count: number of transactions containing both items
    - support: count / total number of transactions
    - confidence: count / number of transactions containing item1
    """
    count = graph.get_cooccurrence_count(item1, item2)
    total_trx = graph.transaction_count or 1
    support = count / total_trx

    item1_count = graph.item_counts.get(item1, 1)
    confidence = count / item1_count

    return count, support, confidence


def are_often_copurchased(
    graph: CoPurchaseGraph,
    item1: str,
    item2: str,
    support_threshold: float = 0.01,
    confidence_threshold: float = 0.2,
) -> bool:
    """
    Determine whether two items are considered "frequently co-purchased"
    based on support and confidence thresholds.
    """
    _count, support, confidence = co_purchase_stats(graph, item1, item2)
    return (support >= support_threshold) and (confidence >= confidence_threshold)


# --------------------------------------------------
# BFS: find a related item network
# --------------------------------------------------

def bfs_related_items(
    graph: CoPurchaseGraph,
    start_item: str,
    min_count: int = 1,
) -> Set[str]:
    """
    Perform a breadth-first search (BFS) starting from start_item.
    """
    if start_item not in graph.adjacency:
        return set()

    visited: Set[str] = set()
    queue = deque([start_item])

    while queue:
        item = queue.popleft()
        if item in visited:
            continue
        visited.add(item)

        for neighbor, count in graph.adjacency[item].items():
            if count >= min_count and neighbor not in visited:
                queue.append(neighbor)

    return visited


# --------------------------------------------------
# Simple recommendation
# --------------------------------------------------

def recommend_for_item(
    graph: CoPurchaseGraph,
    item: str,
    k: int = 5,
) -> List[str]:
    """
    Recommend top-k items to be purchased together with the given item,
    based on co-occurrence frequency.
    """
    pairs = top_k_with_item(graph, item, k)
    return [other for (other, _count) in pairs]


# --------------------------------------------------
# Demo: build graph from CSV and print example results
# --------------------------------------------------

def demo_from_csv(
    filename: str = "Supermarket_dataset_PAI.csv",
    item: str = "whole milk",
) -> None:
    """
    Simple demo that builds the co-purchase graph from CSV
    and prints example query results.
    """
    graph = build_graph_from_csv(filename)

    print(f"Total transactions: {graph.transaction_count}")
    print(f"Unique items: {len(graph.item_counts)}")

    print(f"\nTop co-purchased items with '{item}':")
    for other, count in top_k_with_item(graph, item, k=5):
        print(f"  {item} + {other}: {count} times")

    print("\nTop 3 item pairs:")
    for a, b, c in top_k_pairs(graph, k=3):
        print(f"  {a} + {b}: {c} times")

    print("\nCo-purchase stats for 'whole milk' & 'other vegetables':")
    count, support, conf = co_purchase_stats(graph, "whole milk", "other vegetables")
    print(f"  count={count}, support={support:.4f}, confidence={conf:.4f}")


if __name__ == "__main__":
    demo_from_csv()
