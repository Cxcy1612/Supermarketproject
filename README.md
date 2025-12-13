# Task 2 – Supermarket Market Basket Analysis

Programming for Artificial Intelligence

## Project Overview

This project implements **Task 2** of the individual assessment, focusing on **data structure and algorithm design** using a real-world supermarket transaction dataset.

The goal is to analyse **customer purchasing patterns** and efficiently answer questions such as:

* Which items are most frequently bought together?
* What are the most common product bundles?
* How strongly are two items associated?
* How quickly can related items be discovered and recommended?

The implementation deliberately avoids external machine learning libraries and instead uses **data structures and algorithms covered in the module**, including:

* Lists and sets
* Graphs and graph traversal (BFS)
* Self-balancing binary search trees (AVL trees)

A benchmarking framework is provided to **compare the performance and behaviour** of three different approaches.

---

## Dataset

The dataset used is:

```
Supermarket_dataset_PAI.csv
```

Each row represents a purchased item and contains:

* Member_number
* Date
* itemDescription

Transactions are reconstructed by grouping purchases made by the **same customer on the same date**, producing realistic shopping baskets.

---

## Data Structures Compared

This project compares **three different data structure designs**, each solving the same queries but with different performance characteristics.

### 1. Transaction List (Baseline)

* Representation:
  `List[Set[str]]`
* Description:
  Each transaction is stored as a set of purchased items.
* Characteristics:

  * Very simple and intuitive
  * Most queries require scanning all transactions
  * Used as a baseline for comparison

### 2. Co-Purchase Graph

* Representation:
  Adjacency list with edge weights
* Description:

  * Nodes represent items
  * An edge connects two items if they appear together
  * Edge weight = number of co-occurrences
* Characteristics:

  * Efficient neighbour queries
  * Supports BFS traversal for multi-hop relationships
  * Natural fit for recommendation-style problems

### 3. AVL Index (Ranking Structure)

* Representation:

  * AVL tree (self-balancing BST)
  * Stores pairs or neighbours keyed by co-occurrence count
* Description:

  * Built on top of the graph
  * Optimised for fast top-k retrieval
* Characteristics:

  * Very fast query times
  * Higher construction cost
  * Demonstrates use of self-balancing trees in practice

---

## Implemented Queries

All three structures support the same logical queries:

1. Top-k co-purchased items for a given product
2. Top-k product bundles overall
3. Co-purchase statistics:

   * count
   * support
   * confidence
4. Breadth-first search (BFS) to find related items
5. Simple recommendation generation

---

## Benchmarking

The file `src/main.py` runs a **full benchmark** comparing all three approaches.

The benchmark measures:

* Data loading time
* Structure construction time
* Query execution time for each operation

Example output sections include:

* Top-k neighbour queries
* Global bundle ranking
* BFS traversal performance
* Recommendation latency

This allows a direct and transparent comparison of **time complexity and scalability**.

---

## Project Structure

```
Task2/
│
├── data/
│   └── Supermarket_dataset_PAI.csv   # Supermarket transaction dataset
│
├── src/
│   ├── __init__.py
│   ├── main.py                       # Benchmark runner (TransactionList vs Graph vs AVLIndex)
│   ├── transactions.py               # CSV loader and transaction grouping
│   ├── transactionList.py            # Baseline Transaction List model
│   ├── graph_structure.py             # Co-purchase graph (adjacency list)
│   ├── algorithms.py                  # Graph algorithms and queries
│   ├── avl_tree.py                    # AVL tree implementation
│   └── avl_index.py                   # AVL-based ranking index
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py                    # Shared pytest fixtures
│   ├── test_transactions.py           # CSV loading tests
│   ├── test_transaction_list.py       # TransactionList tests
│   ├── test_graph_structure.py         # Graph structure tests
│   ├── test_algorithms.py              # Graph algorithm tests
│   └── test_avl_index.py               # AVLIndex tests
│
├── pytest.ini                          # Pytest configuration
└── README.md
```

---

## Running the Program

Activate the virtual environment if applicable, then run:

```bash
python src/main.py
```

This will:

* Load the dataset
* Build all three data structures
* Execute and time all queries
* Print a detailed benchmark comparison

---

## Running Tests

This project follows a **test-driven development (TDD)** approach.

Run all tests using:

```bash
pytest
```

The test suite covers:

* Transaction reconstruction
* Graph construction and edge weights
* Algorithm correctness
* AVL index behaviour
* Edge cases and invalid inputs

All tests pass under the provided configuration.

---

## Design Rationale

* The Transaction List provides a clear and understandable baseline.
* The Graph structure naturally models co-purchase relationships and supports BFS.
* The AVL Index demonstrates how self-balancing trees can significantly improve query performance for ranking problems.

Together, these designs allow both **theoretical comparison** and **practical performance evaluation**, directly addressing the objectives of Task 2.

---

## Status

* Fully implemented
* All tests passing
* Benchmark results reproducible
* Ready for submission

---

