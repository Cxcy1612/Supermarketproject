# src/visualisation.py
from __future__ import annotations
from pathlib import Path
from typing import List, Tuple, Optional, Union

import matplotlib.pyplot as plt
import networkx as nx

from .graph_structure import CoPurchaseGraph

SavePath = Optional[Union[str, Path]]


def _ensure_parent_dir(save_path: SavePath) -> None:
    """Create parent directory if needed."""
    if save_path is None:
        return
    p = Path(save_path)
    if p.parent and not p.parent.exists():
        p.parent.mkdir(parents=True, exist_ok=True)


def _top_edges(graph: CoPurchaseGraph, top_n: int) -> List[Tuple[str, str, int]]:
    """Return top-N undirected edges (a<b) by co-occurrence count."""
    edges: List[Tuple[str, str, int]] = []
    for a, neighbors in graph.adjacency.items():
        for b, w in neighbors.items():
            if a < b:
                edges.append((a, b, w))
    edges.sort(key=lambda x: x[2], reverse=True)
    return edges[:top_n]


def plot_global_top_edges(
    graph: CoPurchaseGraph,
    *,
    top_k: int = 20,
    title: str = "Global Top-k Strongest Co-Purchase Relationships",
    save_path: SavePath = None,
    show: bool = True,
) -> None:
    """
    Figure 1 : Global overview using only the top-k strongest edges.
    This keeps the graph small and readable.
    """
    edges = _top_edges(graph, top_k)
    if not edges:
        print("No edges to plot.")
        return

    G = nx.Graph()
    for a, b, w in edges:
        G.add_edge(a, b, weight=w)

    # more spacing for readability
    pos = nx.spring_layout(G, seed=42, k=1.2, iterations=100)

    weights = [G[u][v]["weight"] for u, v in G.edges()]
    max_w = max(weights) if weights else 1

    plt.figure(figsize=(10, 8))
    plt.title(title)

    nx.draw_networkx_nodes(G, pos, node_size=900)
    nx.draw_networkx_edges(
        G,
        pos,
        width=[(w / max_w) * 4 for w in weights],
        alpha=0.7,
    )
    nx.draw_networkx_labels(G, pos, font_size=9)

    plt.axis("off")

    if save_path:
        _ensure_parent_dir(save_path)
        plt.savefig(Path(save_path), dpi=220, bbox_inches="tight")

    if show:
        plt.show()
    else:
        plt.close()


def plot_ego_graph(
    graph: CoPurchaseGraph,
    *,
    center_item: str = "whole milk",
    top_n_neighbors: int = 15,
    title: Optional[str] = None,
    save_path: SavePath = None,
    show: bool = True,
) -> None:
    """
    Figure 2 : Ego network around a single center item.
    Only the top-N strongest neighbors are shown for clarity.
    """
    if center_item not in graph.adjacency:
        raise ValueError(f"'{center_item}' not found in graph.")

    neighbors = sorted(
        graph.adjacency[center_item].items(),
        key=lambda x: x[1],
        reverse=True,
    )[:top_n_neighbors]

    if not neighbors:
        print(f"No neighbors to plot for '{center_item}'.")
        return

    G = nx.Graph()
    G.add_node(center_item)
    for nb, w in neighbors:
        G.add_edge(center_item, nb, weight=w)

    # Radial-style layout
    # Put center at origin; neighbors around a circle.
    pos = {center_item: (0.0, 0.0)}
    # Create a temporary graph of neighbors to get circular positions
    H = nx.Graph()
    H.add_nodes_from([n for n, _ in neighbors])
    circ = nx.circular_layout(H, scale=2.5)
    pos.update({n: tuple(circ[n]) for n, _ in neighbors})

    weights = [G[center_item][n]["weight"] for n, _ in neighbors]
    max_w = max(weights) if weights else 1

    plt.figure(figsize=(10, 8))
    plt.title(title or f"Ego Network of '{center_item}'")

    # center node (highlight)
    nx.draw_networkx_nodes(
        G, pos,
        nodelist=[center_item],
        node_size=1600,
        node_color="orange",
    )
    # neighbor nodes
    nx.draw_networkx_nodes(
        G, pos,
        nodelist=[n for n, _ in neighbors],
        node_size=900,
    )

    # edges (thickness by weight)
    nx.draw_networkx_edges(
        G, pos,
        width=[(w / max_w) * 4 for w in weights],
        alpha=0.75,
    )

    nx.draw_networkx_labels(G, pos, font_size=9)

    plt.axis("off")

    if save_path:
        _ensure_parent_dir(save_path)
        plt.savefig(Path(save_path), dpi=220, bbox_inches="tight")

    if show:
        plt.show()
    else:
        plt.close()


# keep the original function for backwards compatibility
def plot_item_relationship_graph(
    graph: CoPurchaseGraph,
    *,
    top_n_edges: int = 120,
    highlight_top_k: int = 20,
    min_weight: Optional[int] = None,
    title: str = "Item Relationship Graph (Strongest Associations)",
    save_path: SavePath = None,
    show: bool = True,
) -> None:
    """
    Legacy: plot many strong edges + highlight top-k edges.
    This can be dense; prefer plot_global_top_edges + plot_ego_graph for reports.
    """
    edges = _top_edges(graph, top_n_edges)
    if min_weight is not None:
        edges = [e for e in edges if e[2] >= min_weight]

    if not edges:
        print("No edges to plot.")
        return

    G = nx.Graph()
    for a, b, w in edges:
        G.add_edge(a, b, weight=w)

    # increase k to reduce crowding a bit
    pos = nx.spring_layout(G, seed=42, k=1.0, iterations=80)

    edges_sorted = sorted(edges, key=lambda x: x[2], reverse=True)
    highlight_set = {
        (a, b) if a < b else (b, a)
        for a, b, _ in edges_sorted[:highlight_top_k]
    }

    normal_edges, highlight_edges = [], []
    for a, b, _ in edges_sorted:
        key = (a, b) if a < b else (b, a)
        (highlight_edges if key in highlight_set else normal_edges).append((a, b))

    plt.figure(figsize=(12, 9))
    plt.title(title)

    nx.draw_networkx_nodes(G, pos, node_size=260)
    nx.draw_networkx_edges(G, pos, edgelist=normal_edges, width=0.6, alpha=0.3)
    nx.draw_networkx_edges(G, pos, edgelist=highlight_edges, width=3.0, alpha=0.9)

    if G.number_of_nodes() <= 60:
        nx.draw_networkx_labels(G, pos, font_size=8)

    plt.axis("off")

    if save_path:
        _ensure_parent_dir(save_path)
        plt.savefig(Path(save_path), dpi=220, bbox_inches="tight")

    if show:
        plt.show()
    else:
        plt.close()
