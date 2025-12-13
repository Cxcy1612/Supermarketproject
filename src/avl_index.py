# src/avl_index.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
from .avl_tree import AVLMultimap
from .graph_structure import CoPurchaseGraph


Pair = Tuple[str, str]  # (item1, item2) with item1 < item2


@dataclass
class AVLIndex:
    """
    Build AVL-based ranking indices from an existing CoPurchaseGraph.
    - pair_index: for global top-k bundles (item pairs)
    - item_indices: for top-k neighbors for each item
    """

    graph: CoPurchaseGraph
    pair_index: AVLMultimap
    pair_counts: Dict[Pair, int]
    item_indices: Dict[str, AVLMultimap]

    @classmethod
    def build(cls, graph: CoPurchaseGraph, build_item_indices: bool = True) -> "AVLIndex":
        pair_index = AVLMultimap()
        pair_counts: Dict[Pair, int] = {}

        # Build global pair index
        for a, neighbors in graph.adjacency.items():
            for b, count in neighbors.items():
                if a < b:
                    pair = (a, b)
                    pair_counts[pair] = count
                    pair_index.insert(count, pair)

        item_indices: Dict[str, AVLMultimap] = {}
        if build_item_indices:
            for item, neighbors in graph.adjacency.items():
                t = AVLMultimap()
                for other, count in neighbors.items():
                    t.insert(count, other)
                item_indices[item] = t

        return cls(graph=graph, pair_index=pair_index, pair_counts=pair_counts, item_indices=item_indices)

    # -------- Queries (Top-K) --------
    def top_k_pairs(self, k: int = 5) -> List[Tuple[str, str, int]]:
        out: List[Tuple[str, str, int]] = []
        for count, pairs in self.pair_index.iter_descending():
            for (a, b) in pairs:
                out.append((a, b, count))
                if len(out) >= k:
                    return out
        return out

    def top_k_with_item(self, item: str, k: int = 5) -> List[Tuple[str, int]]:
        """
        Return top-k neighbors for an item using AVL (if built),
        otherwise fall back to building a small AVL on the fly.
        """
        if item in self.item_indices:
            tree = self.item_indices[item]
        else:
            tree = AVLMultimap()
            for other, count in self.graph.neighbors(item).items():
                tree.insert(count, other)

        out: List[Tuple[str, int]] = []
        for count, others in tree.iter_descending():
            for other in others:
                out.append((other, count))
                if len(out) >= k:
                    return out
        return out
