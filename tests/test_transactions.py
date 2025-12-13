import csv
import pytest
from pathlib import Path

from src import transactions as tx
from src.transactions import load_transactions_from_csv, build_graph_from_transactions

def test_load_transactions_from_csv_groups_by_member_and_date(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    fpath = data_dir / "tiny.csv"

    rows = [
        {"Member_number": "1", "Date": "2025-01-01", "itemDescription": "milk"},
        {"Member_number": "1", "Date": "2025-01-01", "itemDescription": "bread"},
        {"Member_number": "1", "Date": "2025-01-02", "itemDescription": "butter"},
        {"Member_number": "2", "Date": "2025-01-01", "itemDescription": "milk"},
    ]
    with fpath.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["Member_number", "Date", "itemDescription"])
        w.writeheader()
        w.writerows(rows)

    # Set the module's DATA_DIR to tmp
    monkeypatch.setattr(tx, "DATA_DIR", data_dir)

    transactions = load_transactions_from_csv("tiny.csv")
    # The desired arrangement is to divide the baskets into 3 baskets: (1,1) (1,2) (2,1)
    assert len(transactions) == 3
    # (1, 2025-01-01) should include milk and bread
    assert any(set(t) == {"milk", "bread"} for t in transactions)

def test_load_transactions_from_csv_missing_file_raises(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    monkeypatch.setattr(tx, "DATA_DIR", data_dir)

    with pytest.raises(FileNotFoundError):
        load_transactions_from_csv("nope.csv")

def test_build_graph_from_transactions_matches_expected(small_transactions):
    g = build_graph_from_transactions(small_transactions)
    assert g.transaction_count == 4
    assert g.get_cooccurrence_count("milk", "bread") == 2
