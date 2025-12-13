import pytest
import matplotlib
matplotlib.use("Agg")

@pytest.fixture
def small_transactions():
    # 4 transactions (each a basket)
    return [
        ["milk", "bread"],
        ["milk", "butter"],
        ["bread", "butter"],
        ["milk", "bread", "butter"],
    ]

@pytest.fixture
def small_transactions_with_duplicates():
    # Duplicate items appear in the same transaction; remove duplicates from the image.
    return [
        ["milk", "milk", "bread"],
        ["bread", "butter", "butter"],
    ]
