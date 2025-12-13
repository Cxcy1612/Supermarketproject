# src/transactions.py
from typing import List, Dict, Tuple
from pathlib import Path
import csv

from .graph_structure import CoPurchaseGraph

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DEFAULT_CSV_NAME = "Supermarket_dataset_PAI.csv"

def load_transactions_from_csv(
    filename: str = DEFAULT_CSV_NAME,
) -> List[List[str]]:
    """
    Load all transactions from the supermarket CSV dataset and group them by
    "Member_number + Date".

    All items purchased by the same Member_number on the same Date are treated
    as a single shopping basket (transaction).

    Returns:
        List[List[str]]: A list of transactions, for example:
            [
                ["tropical fruit", "whole milk"],
                ["other vegetables", "whole milk", "pip fruit"],
                ...
            ]
    """
    csv_path = DATA_DIR / filename
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    baskets: Dict[Tuple[str, str], set] = {}

    with csv_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            member = row.get("Member_number")
            date = row.get("Date")
            item = row.get("itemDescription")

            if member is None or date is None or item is None:
                continue

            key = (member, date)
            if key not in baskets:
                baskets[key] = set()
            baskets[key].add(item.strip())

    # To List[List[str]]
    transactions: List[List[str]] = []
    for key, items in baskets.items():
        if items:
            transactions.append(sorted(items))

    return transactions


def build_graph_from_transactions(
    transactions: List[List[str]],
) -> CoPurchaseGraph:
    """
    Build a CoPurchaseGraph from a list of transactions.
    """
    graph = CoPurchaseGraph()
    for basket in transactions:
        graph.add_transaction(basket)
    return graph


def build_graph_from_csv(filename: str = DEFAULT_CSV_NAME) -> CoPurchaseGraph:
    """
    Load transactions from a CSV file and build the corresponding
    co-purchase graph.
    """
    transactions = load_transactions_from_csv(filename)
    return build_graph_from_transactions(transactions)
