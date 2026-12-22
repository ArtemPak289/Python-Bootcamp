# Project 06 — Python Fundamentals

A collection of 10 self-contained algorithmic and data-processing exercises covering Python core primitives, BFS flood-fill, dynamic programming, manual numeric parsing, JSON stream merging, and hash-map optimization — built as part of the **School 21** software engineering curriculum.

## Implemented Exercises

| File | Task | Core Concepts & Highlights |
|------|------|----------------------------|
| `src/exercise0.py` | Scalar Product | 3D vector dot product with dimension validation |
| `src/exercise1.py` | Integer Palindrome | Pure integer arithmetic reversal (no string conversion) |
| `src/exercise2.py` | Figures Classifier | 4-connected BFS shape extraction and bounding-box square vs. circle classification |
| `src/exercise3.py` | Pascal's Triangle | Iterative binomial row construction with strict natural-number (`>= 1`) validation |
| `src/exercise4.py` | Manual Float Parser | ASCII character-level decimal parser without `float()` / `int()`, multiplied by 2 |
| `src/exercise5.py` | Sorted Movies Merge | Linear two-pointer merge of sorted JSON movie arrays with strict schema validation |
| `src/exercise6.py` | Robot Coin Collector | 2D grid dynamic programming for maximum path sum (right/down moves) |
| `src/exercise7.py` | Distinct Integers | Integer parsing and set cardinality deduplication |
| `src/exercise8.py` | Polynomial Derivative | Analytic derivative evaluation $P'(x_0)$ formatted to 3 decimal places |
| `src/exercise9.py` | Machine Pair Selector | $O(N)$ hash-map lookup for minimum-cost same-year machine pairs hitting target runtime |

## Project Structure

```text
Project06-Python-Fundamentals/
├── src/
│   ├── exercise0.py .. exercise9.py
├── data/
│   ├── figures_input.txt
│   └── movies_input.json
├── tests/
│   └── test_fundamentals.py
├── requirements.txt
└── README.md
```

## How to Run

```bash
pip install -r requirements.txt

# Example: Scalar product
printf "1.0 2.0 3.0\n4.0 5.0 6.0\n" | python3 src/exercise0.py

# Example: Figures classifier (uses data/figures_input.txt by default)
python3 src/exercise2.py

# Example: Movies JSON merge (uses data/movies_input.json by default)
python3 src/exercise5.py
```

## How to Test

```bash
pytest -q
```
