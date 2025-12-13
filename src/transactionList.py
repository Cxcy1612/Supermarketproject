# src/transactionList.py
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from typing import List, Tuple, Set, Dict

@dataclass
class TransactionListModel:
    """
    Baseline data structure using a list of item sets (Transaction List model).
    """

    transactions: List[Set[str]]

    @classmethod
    def from_transactions(cls, transactions: List[List[str]]) -> "TransactionListModel":
        return cls([set(basket) for basket in transactions if basket])

    @property
    def transaction_count(self) -> int:
        return len(self.transactions)

    def item_counts(self) -> Counter:
        c = Counter()
        for basket in self.transactions:
            c.update(basket)
        return c

    # 1: Top-k co-purchased item
    def top_k_with_item(self, item: str, k: int = 5) -> List[Tuple[str, int]]:
        item = item.strip().lower()
        co = Counter()

        for basket in self.transactions:
            if item in basket:
                for other in basket:
                    if other != item:
                        co[other] += 1

        # count desc, name asc
        return sorted(co.items(), key=lambda x: (-x[1], x[0]))[:k]

    def recommend_for_item(self, item: str, k: int = 5) -> List[str]:
        return [other for other, _cnt in self.top_k_with_item(item, k)]

    # 2: Global top-k item pairs
    def top_k_pairs(self, k: int = 10) -> List[Tuple[str, str, int]]:
        pair_counts = Counter()

        for basket in self.transactions:
            items = sorted(basket)
            for a, b in combinations(items, 2):
                pair_counts[(a, b)] += 1

        top = pair_counts.most_common(k)
        return [(a, b, cnt) for (a, b), cnt in top]

    # 3: support / confidence
    def co_purchase_stats(self, item1: str, item2: str) -> Tuple[int, float, float]:
        item1 = item1.strip().lower()
        item2 = item2.strip().lower()

        total = self.transaction_count
        if total == 0:
            return 0, 0.0, 0.0

        count = 0
        item1_count = 0

        for basket in self.transactions:
            if item1 in basket:
                item1_count += 1
                if item2 in basket:
                    count += 1

        support = count / total
        confidence = (count / item1_count) if item1_count > 0 else 0.0
        return count, support, confidence

    def are_often_copurchased(
        self,
        item1: str,
        item2: str,
        support_threshold: float = 0.01,
        confidence_threshold: float = 0.2,
    ) -> bool:
        _count, support, conf = self.co_purchase_stats(item1, item2)
        return (support >= support_threshold) and (conf >= confidence_threshold)

    # 4. BFS-like
    def bfs_related_items(self, start_item: str, min_count: int = 1) -> Set[str]:
        start_item = start_item.strip().lower()
        visited: Set[str] = set()
        queue: List[str] = [start_item]

        while queue:
            cur = queue.pop(0)
            if cur in visited:
                continue
            visited.add(cur)

            # Count co-occurrence frequencies of neighbors for the current item
            co = Counter()
            for basket in self.transactions:
                if cur in basket:
                    for other in basket:
                        if other != cur:
                            co[other] += 1

            for other, cnt in co.items():
                if cnt >= min_count and other not in visited:
                    queue.append(other)

        visited.discard(start_item)
        return visited
