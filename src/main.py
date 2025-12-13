# src/main.py
import time
import heapq
from typing import List, Tuple
from pathlib import Path

from src.transactions import load_transactions_from_csv, build_graph_from_transactions
from src.graph_structure import CoPurchaseGraph
from src.avl_index import AVLIndex
from src.visualisation  import plot_global_top_edges, plot_ego_graph

# TransactionList baseline
class TransactionListModel:
    def __init__(self, transactions: List[List[str]]):
        self.transactions = [set(t) for t in transactions]
        self.transaction_count = len(self.transactions)

        # item counts for confidence
        self.item_counts = {}
        for t in self.transactions:
            for x in t:
                self.item_counts[x] = self.item_counts.get(x, 0) + 1

    def top_k_with_item(self, item: str, k: int = 5) -> List[Tuple[str, int]]:
        co = {}
        for basket in self.transactions:
            if item in basket:
                for other in basket:
                    if other != item:
                        co[other] = co.get(other, 0) + 1
        return sorted(co.items(), key=lambda x: x[1], reverse=True)[:k]

    def top_k_pairs(self, k: int = 5) -> List[Tuple[str, str, int]]:
        co = {}
        for basket in self.transactions:
            items = sorted(basket)
            n = len(items)
            for i in range(n):
                for j in range(i + 1, n):
                    a, b = items[i], items[j]
                    co[(a, b)] = co.get((a, b), 0) + 1

        pairs = [(a, b, c) for (a, b), c in co.items()]
        pairs.sort(key=lambda t: t[2], reverse=True)
        return pairs[:k]

    def co_purchase_stats(self, item1: str, item2: str) -> Tuple[int, float, float]:
        count = 0
        for basket in self.transactions:
            if item1 in basket and item2 in basket:
                count += 1
        support = count / (self.transaction_count or 1)
        conf = count / (self.item_counts.get(item1, 1))
        return count, support, conf

    def bfs_related_items(self, start_item: str, min_count: int = 1):
        # baseline BFS by repeated scans
        if start_item not in self.item_counts:
            return set()

        from collections import deque

        visited = set()
        q = deque([start_item])

        def neighbors_of(x: str):
            co = {}
            for basket in self.transactions:
                if x in basket:
                    for y in basket:
                        if y != x:
                            co[y] = co.get(y, 0) + 1
            return {y for y, c in co.items() if c >= min_count}

        while q:
            x = q.popleft()
            if x in visited:
                continue
            visited.add(x)
            for y in neighbors_of(x):
                if y not in visited:
                    q.append(y)
        return visited

    def recommend_for_item(self, item: str, k: int = 5) -> List[str]:
        return [x for x, _ in self.top_k_with_item(item, k)]



# Graph helpers (cached pairs + heapq)
def _prepare_graph_pairs_cache(graph: CoPurchaseGraph) -> None:
    """
    Build once: list of (a, b, count) with a < b, cached on graph.
    """
    pairs: List[Tuple[str, str, int]] = []
    for a, neigh in graph.adjacency.items():
        for b, c in neigh.items():
            if a < b:
                pairs.append((a, b, c))

    # attach cache
    graph._pairs_cache = pairs
    graph._pairs_cache_ready = True


def graph_top_k_with_item(graph: CoPurchaseGraph, item: str, k: int = 5):
    neigh = graph.neighbors(item)
    return sorted(neigh.items(), key=lambda x: x[1], reverse=True)[:k]


def graph_top_k_pairs(graph: CoPurchaseGraph, k: int = 5):
    # lazy init cache (safe even if graph_structure doesn't predefine fields)
    if not getattr(graph, "_pairs_cache_ready", False):
        _prepare_graph_pairs_cache(graph)

    # O(P log k) selection
    return heapq.nlargest(k, graph._pairs_cache, key=lambda t: t[2])


def graph_co_purchase_stats(graph: CoPurchaseGraph, item1: str, item2: str):
    count = graph.get_cooccurrence_count(item1, item2)
    support = count / (graph.transaction_count or 1)
    conf = count / (graph.item_counts.get(item1, 1))
    return count, support, conf


def graph_bfs_related_items(graph: CoPurchaseGraph, start_item: str, min_count: int = 1):
    from collections import deque

    if start_item not in graph.adjacency:
        return set()

    visited = set()
    q = deque([start_item])

    while q:
        x = q.popleft()
        if x in visited:
            continue
        visited.add(x)
        for y, c in graph.adjacency[x].items():
            if c >= min_count and y not in visited:
                q.append(y)
    return visited


def graph_recommend(graph: CoPurchaseGraph, item: str, k: int = 5):
    return [x for x, _ in graph_top_k_with_item(graph, item, k)]


# Benchmark runner
def _timed(fn, *args, **kwargs):
    t0 = time.perf_counter()
    out = fn(*args, **kwargs)
    t1 = time.perf_counter()
    return out, (t1 - t0)


def main():
    print("=== Benchmark (TransactionList vs Graph vs AVLIndex) ===")
    filename = "Supermarket_dataset_PAI.csv"
    target_item = "whole milk"
    k = 5
    min_count = 1

    print(f"Dataset: data/{filename}")
    print(f"Target item: '{target_item}', k={k}, bfs min_count={min_count}\n")

    # Load transactions
    transactions, t_load = _timed(load_transactions_from_csv, filename)
    print(f"[Load] transactions={len(transactions)}  time={t_load:.4f}s\n")

    # Build models
    tl, t_tl = _timed(TransactionListModel, transactions)

    graph, t_graph = _timed(build_graph_from_transactions, transactions)

    # build cache once
    _, t_cache = _timed(_prepare_graph_pairs_cache, graph)

    avl, t_avl = _timed(AVLIndex.build, graph, True)

    print("[Build]")
    print(f"  TransactionList build time: {t_tl:.4f}s")
    print(f"  Graph build time:          {t_graph:.4f}s")
    print(f"  Graph pair-cache time:     {t_cache:.4f}s")
    print(f"  AVLIndex build time:       {t_avl:.4f}s")
    print(f"  Graph transactions:        {graph.transaction_count}")
    print(f"  Graph unique items:        {len(graph.item_counts)}\n")

    # Top co-purchased items with target
    print(" Top co-purchased items with target")
    r1, t1 = _timed(tl.top_k_with_item, target_item, k)
    r2, t2 = _timed(graph_top_k_with_item, graph, target_item, k)
    r3, t3 = _timed(avl.top_k_with_item, target_item, k)
    print(f"  TransactionList time: {t1:.6f}s  result={r1}")
    print(f"  Graph          time: {t2:.6f}s  result={r2}")
    print(f"  AVLIndex       time: {t3:.6f}s  result={r3}\n")

    # Top bundles overall
    print(" Top bundles overall")
    r1, t1 = _timed(tl.top_k_pairs, k)
    r2, t2 = _timed(graph_top_k_pairs, graph, k)
    r3, t3 = _timed(avl.top_k_pairs, k)
    print(f"  TransactionList time: {t1:.6f}s  result={r1}")
    print(f"  Graph          time: {t2:.6f}s  result={r2}")
    print(f"  AVLIndex       time: {t3:.6f}s  result={r3}\n")

    # Co-purchase stats (support/confidence)
    print(" Co-purchase stats (support/confidence)")
    pair_item = "other vegetables"
    r1, t1 = _timed(tl.co_purchase_stats, target_item, pair_item)
    r2, t2 = _timed(graph_co_purchase_stats, graph, target_item, pair_item)
    # AVL doesn't change stats; still using graph stats
    r3, t3 = _timed(graph_co_purchase_stats, graph, target_item, pair_item)
    print(f"  Pair: '{target_item}' with '{pair_item}'")
    print(f"  TransactionList time: {t1:.6f}s  (count,support,conf)={r1}")
    print(f"  Graph          time: {t2:.6f}s  (count,support,conf)={r2}")
    print(f"  AVLIndex       time: {t3:.6f}s  (count,support,conf)={r3}\n")

    # BFS related items
    print(" BFS related items")
    r1, t1 = _timed(tl.bfs_related_items, target_item, min_count)
    r2, t2 = _timed(graph_bfs_related_items, graph, target_item, min_count)
    # AVL not used for traversal; still graph traversal
    r3, t3 = _timed(graph_bfs_related_items, graph, target_item, min_count)
    print(f"  TransactionList time: {t1:.6f}s  size={len(r1)}")
    print(f"  Graph          time: {t2:.6f}s  size={len(r2)}")
    print(f"  AVLIndex       time: {t3:.6f}s  size={len(r3)}\n")

    # Recommendations
    print(" Recommendations")
    r1, t1 = _timed(tl.recommend_for_item, target_item, k)
    r2, t2 = _timed(graph_recommend, graph, target_item, k)
    r3, t3 = _timed(lambda: [x for x, _ in avl.top_k_with_item(target_item, k)])
    print(f"  TransactionList time: {t1:.6f}s  result={r1}")
    print(f"  Graph          time: {t2:.6f}s  result={r2}")
    print(f"  AVLIndex       time: {t3:.6f}s  result={r3}\n")

    print("[Summary]")
    print(f"  Load transactions: {t_load:.4f}s")
    print(f"  Build TL:          {t_tl:.4f}s")
    print(f"  Build Graph:       {t_graph:.4f}s")
    print(f"  Graph pair-cache:  {t_cache:.4f}s")
    print(f"  Build AVLIndex:    {t_avl:.4f}s")

    # ----------------------------
    # Visualisation
    # ----------------------------
    try:

        PROJECT_ROOT = Path(__file__).resolve().parents[1]
        OUTPUT_DIR = PROJECT_ROOT / "outputs"
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        # Figure 1: Global Top-20 strongest edges
        plot_global_top_edges(
            graph,
            top_k=20,
            title="Global Top-20 Strongest Co-Purchase Relationships",
            save_path=OUTPUT_DIR / "global_top_edges.png",
            show=True,
        )
        print(f"\n[Visualisation] Saved to {OUTPUT_DIR / 'global_top_edges.png'}")

        # Figure 2: Whole milk ego graph
        plot_ego_graph(
            graph,
            center_item="whole milk",
            top_n_neighbors=15,
            title="Ego Network of 'Whole Milk'",
            save_path=OUTPUT_DIR / "whole_milk_ego.png",
            show=True,
        )
        print(f"[Visualisation] Saved to {OUTPUT_DIR / 'whole_milk_ego.png'}")

    except Exception as e:
        print(f"\n[Visualisation] Skipped (reason: {e})")


if __name__ == "__main__":
    main()
