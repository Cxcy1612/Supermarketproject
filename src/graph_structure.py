# src/graph_structure.py
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class CoPurchaseGraph:
    adjacency: Dict[str, Dict[str, int]] = field(default_factory=dict)
    item_counts: Dict[str, int] = field(default_factory=dict)
    transaction_count: int = 0

    # cache for top-k pairs
    _pairs_cache: List[tuple] = field(default_factory=list, init=False, repr=False)
    _pairs_cache_ready: bool = field(default=False, init=False, repr=False)

    def add_item(self, item: str) -> None:
        if item not in self.adjacency:
            self.adjacency[item] = {}
        if item not in self.item_counts:
            self.item_counts[item] = 0

    def add_transaction(self, items: List[str]) -> None:
        unique_items = sorted(set(items))
        if not unique_items:
            return

        self.transaction_count += 1

        for item in unique_items:
            self.add_item(item)
            self.item_counts[item] += 1

        n = len(unique_items)
        for i in range(n):
            for j in range(i + 1, n):
                a = unique_items[i]
                b = unique_items[j]

                self.adjacency[a][b] = self.adjacency[a].get(b, 0) + 1
                self.adjacency[b][a] = self.adjacency[b].get(a, 0) + 1

        # graph changed to invalidate cache
        self._pairs_cache_ready = False
        self._pairs_cache = []

    def get_cooccurrence_count(self, item1: str, item2: str) -> int:
        if item1 not in self.adjacency:
            return 0
        return self.adjacency[item1].get(item2, 0)

    def neighbors(self, item: str) -> Dict[str, int]:
        return self.adjacency.get(item, {})
