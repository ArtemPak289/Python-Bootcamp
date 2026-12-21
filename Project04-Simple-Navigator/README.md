# Project 04 — Simple Navigator (Graph Algorithms Suite)

A pure-Python graph algorithms library and interactive CLI built around custom `Stack` and `Queue` data structures, developed as part of the **School 21** software engineering curriculum.

## Implemented Modules & Algorithms

- **`s21_stack` / `s21_queue`**: Custom LIFO stack and FIFO queue containers.
- **`s21_graph`**: Adjacency-matrix graph loader with strict validation and safe **Graphviz DOT** export (escaped identifier quoting).
- **`s21_graph_algorithms`**:
  - Non-recursive **DFS** & **BFS** traversals
  - **Dijkstra** shortest path between two vertices
  - **Floyd–Warshall** all-pairs shortest paths matrix
  - **Prim** minimum spanning tree (MST)
  - **TSP Solvers**:
    1. **Ant Colony Optimization (ACO)** with hyperparameter validation
    2. **Held–Karp Dynamic Programming** (exact bitmask DP up to 20 vertices)
    3. **Simulated Annealing (SA)** with 2-opt / swap moves and iterative Hamiltonian fallback search
- **`console` / `main.py`**: Interactive menu-driven CLI with algorithm benchmarking comparison.

## Run & Test

```bash
pip install -r requirements.txt
python main.py
pytest -v tests/
```
