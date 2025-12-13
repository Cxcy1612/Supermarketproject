# src/avl_tree.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Generator, Optional, Set, Tuple


@dataclass
class _Node:
    key: int
    values: Set[Any]
    height: int = 1
    left: Optional["_Node"] = None
    right: Optional["_Node"] = None


def _h(n: Optional[_Node]) -> int:
    return n.height if n else 0


def _update(n: _Node) -> None:
    n.height = max(_h(n.left), _h(n.right)) + 1


def _balance_factor(n: _Node) -> int:
    return _h(n.left) - _h(n.right)


def _rotate_right(y: _Node) -> _Node:
    x = y.left
    t2 = x.right if x else None

    x.right = y
    y.left = t2

    _update(y)
    _update(x)
    return x


def _rotate_left(x: _Node) -> _Node:
    y = x.right
    t2 = y.left if y else None

    y.left = x
    x.right = t2

    _update(x)
    _update(y)
    return y


def _rebalance(n: _Node) -> _Node:
    _update(n)
    bf = _balance_factor(n)

    # Left heavy
    if bf > 1:
        if n.left and _balance_factor(n.left) < 0:
            n.left = _rotate_left(n.left)
        return _rotate_right(n)

    # Right heavy
    if bf < -1:
        if n.right and _balance_factor(n.right) > 0:
            n.right = _rotate_right(n.right)
        return _rotate_left(n)

    return n


class AVLMultimap:
    """
    AVL Tree:
      key = int
      values = set of entities under this key (e.g. item pairs)

      - insert(key, value)
      - remove(key, value)  (removes node if values becomes empty)
      - iter_descending()   (keys high -> low)
    """

    def __init__(self) -> None:
        self.root: Optional[_Node] = None
        self.size_keys = 0  # number of distinct keys in tree

    # insert
    def insert(self, key: int, value: Any) -> None:
        self.root = self._insert(self.root, key, value)

    def _insert(self, node: Optional[_Node], key: int, value: Any) -> _Node:
        if node is None:
            self.size_keys += 1
            return _Node(key=key, values={value})

        if key < node.key:
            node.left = self._insert(node.left, key, value)
        elif key > node.key:
            node.right = self._insert(node.right, key, value)
        else:
            node.values.add(value)
            return node

        return _rebalance(node)

    # remove value
    def remove(self, key: int, value: Any) -> None:
        self.root = self._remove(self.root, key, value)

    def _remove(self, node: Optional[_Node], key: int, value: Any) -> Optional[_Node]:
        if node is None:
            return None

        if key < node.key:
            node.left = self._remove(node.left, key, value)
        elif key > node.key:
            node.right = self._remove(node.right, key, value)
        else:
            # found key node
            if value in node.values:
                node.values.remove(value)

            # if still has values, keep node
            if node.values:
                return node

            # delete this key node
            self.size_keys -= 1

            # 0 or 1 child
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left

            # 2 children: replace with inorder predecessor (max of left)
            pred = self._max_node(node.left)
            node.key = pred.key
            node.values = set(pred.values)
            # remove predecessor node entirely (all its values)
            node.left = self._remove_key(node.left, pred.key)
        # rebalance on the way up
        return _rebalance(node) if node else None

    def _remove_key(self, node: Optional[_Node], key: int) -> Optional[_Node]:
        """Remove a whole key node (ignoring values)."""
        if node is None:
            return None

        if key < node.key:
            node.left = self._remove_key(node.left, key)
        elif key > node.key:
            node.right = self._remove_key(node.right, key)
        else:
            self.size_keys -= 1
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            pred = self._max_node(node.left)
            node.key = pred.key
            node.values = set(pred.values)
            node.left = self._remove_key(node.left, pred.key)

        return _rebalance(node) if node else None

    def _max_node(self, node: _Node) -> _Node:
        cur = node
        while cur.right is not None:
            cur = cur.right
        return cur

    # iterate
    def iter_descending(self) -> Generator[Tuple[int, Set[Any]], None, None]:
        yield from self._iter_desc(self.root)

    def _iter_desc(self, node: Optional[_Node]) -> Generator[Tuple[int, Set[Any]], None, None]:
        if node is None:
            return
        yield from self._iter_desc(node.right)
        yield (node.key, node.values)
        yield from self._iter_desc(node.left)
