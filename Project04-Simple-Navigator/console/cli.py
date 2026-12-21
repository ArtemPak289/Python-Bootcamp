"""Console interface for testing s21_graph and s21_graph_algorithms."""

from __future__ import annotations

import math
import time
from typing import Callable, Optional, Sequence

from s21_graph import Graph
from s21_graph_algorithms import GraphAlgorithms, TsmResult


class ConsoleApp:
    """Interactive console application for SimpleNavigator."""

    MENU = (
        "\n========== SimpleNavigator ==========\n"
        "1. Load graph from file\n"
        "2. Breadth-first search (BFS)\n"
        "3. Depth-first search (DFS)\n"
        "4. Shortest path between two vertices (Dijkstra)\n"
        "5. Shortest paths between all pairs (Floyd-Warshall)\n"
        "6. Minimum spanning tree (Prim)\n"
        "7. Solve Traveling Salesman Problem (Ant Colony)\n"
        "8. Compare TSP algorithms speed (Bonus)\n"
        "9. Export loaded graph to DOT file\n"
        "0. Exit\n"
        "====================================="
    )

    def __init__(
        self,
        input_fn: Callable[[str], str] = input,
        output_fn: Callable[[str], None] = print,
    ) -> None:
        self._input = input_fn
        self._output = output_fn
        self._graph = Graph()
        self._loaded_path: Optional[str] = None

    @property
    def graph(self) -> Graph:
        """Return the currently loaded Graph instance."""
        return self._graph

    def _require_loaded_graph(self) -> bool:
        if self._graph.is_empty:
            self._output(
                "Error: No graph is loaded. "
                "Please load a graph first (option 1)."
            )
            return False
        return True

    def _prompt_int(self, prompt: str) -> Optional[int]:
        raw = self._input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            self._output(f"Error: Expected an integer, got {raw!r}.")
            return None

    @staticmethod
    def _format_matrix(matrix: Sequence[Sequence[int | float]]) -> str:
        str_rows: list[list[str]] = []
        col_widths: list[int] = [0] * len(matrix)
        for row in matrix:
            formatted_row: list[str] = []
            for col_idx, val in enumerate(row):
                cell = "inf" if math.isinf(val) else str(int(val))
                formatted_row.append(cell)
                if len(cell) > col_widths[col_idx]:
                    col_widths[col_idx] = len(cell)
            str_rows.append(formatted_row)

        lines = [
            "  ".join(
                cell.rjust(col_widths[idx])
                for idx, cell in enumerate(row)
            )
            for row in str_rows
        ]
        return "\n".join(lines)

    def _handle_load_graph(self) -> None:
        filename = self._input("Enter path to graph file: ").strip()
        if not filename:
            self._output("Error: File path cannot be empty.")
            return
        try:
            self._graph.load_graph_from_file(filename)
            self._loaded_path = filename
            kind = "directed" if self._graph.is_directed else "undirected"
            self._output(
                f"Loaded {kind} graph with {self._graph.size} vertices "
                f"from '{filename}'."
            )
        except (FileNotFoundError, OSError, ValueError) as exc:
            self._output(f"Error loading graph: {exc}")

    def _handle_bfs(self) -> None:
        if not self._require_loaded_graph():
            return
        start = self._prompt_int(
            f"Enter start vertex (1..{self._graph.size}): "
        )
        if start is None:
            return
        try:
            order = GraphAlgorithms.breadth_first_search(self._graph, start)
            self._output("BFS traversal: " + " -> ".join(map(str, order)))
        except ValueError as exc:
            self._output(f"Error: {exc}")

    def _handle_dfs(self) -> None:
        if not self._require_loaded_graph():
            return
        start = self._prompt_int(
            f"Enter start vertex (1..{self._graph.size}): "
        )
        if start is None:
            return
        try:
            order = GraphAlgorithms.depth_first_search(self._graph, start)
            self._output("DFS traversal: " + " -> ".join(map(str, order)))
        except ValueError as exc:
            self._output(f"Error: {exc}")

    def _handle_shortest_path(self) -> None:
        if not self._require_loaded_graph():
            return
        v1 = self._prompt_int(f"Enter start vertex (1..{self._graph.size}): ")
        if v1 is None:
            return
        v2 = self._prompt_int(f"Enter target vertex (1..{self._graph.size}): ")
        if v2 is None:
            return
        try:
            distance = GraphAlgorithms.get_shortest_path_between_vertices(
                self._graph, v1, v2
            )
            if math.isinf(distance):
                self._output(
                    f"No path exists between vertex {v1} and vertex {v2}."
                )
            else:
                self._output(
                    f"Shortest path distance ({v1} -> {v2}): {distance}"
                )
        except ValueError as exc:
            self._output(f"Error: {exc}")

    def _handle_all_shortest_paths(self) -> None:
        if not self._require_loaded_graph():
            return
        try:
            matrix = GraphAlgorithms.get_shortest_paths_between_all_vertices(
                self._graph
            )
            self._output("Shortest paths matrix (Floyd-Warshall):")
            self._output(self._format_matrix(matrix))
        except ValueError as exc:
            self._output(f"Error: {exc}")

    def _handle_mst(self) -> None:
        if not self._require_loaded_graph():
            return
        try:
            mst_matrix = GraphAlgorithms.get_least_spanning_tree(self._graph)
            total_weight = sum(sum(row) for row in mst_matrix) // 2
            self._output("Minimum spanning tree adjacency matrix (Prim):")
            self._output(self._format_matrix(mst_matrix))
            self._output(f"Total MST weight: {total_weight}")
        except ValueError as exc:
            self._output(f"Error: {exc}")

    def _handle_tsp(self) -> None:
        if not self._require_loaded_graph():
            return
        try:
            result = GraphAlgorithms.solve_traveling_salesman_problem(
                self._graph
            )
            route_str = " -> ".join(map(str, result.vertices))
            self._output(f"TSP Route (Ant Colony): {route_str}")
            self._output(f"Route length: {result.distance:g}")
        except ValueError as exc:
            self._output(f"Error: {exc}")

    def _handle_tsp_comparison(self) -> None:
        if not self._require_loaded_graph():
            return
        runs = self._prompt_int("Enter number of runs N (N >= 1): ")
        if runs is None:
            return
        if runs < 1:
            self._output("Error: Number of runs N must be at least 1.")
            return

        alg = GraphAlgorithms
        solvers: list[tuple[str, Callable[[Graph], TsmResult]]] = [
            (
                "Ant Colony Optimization",
                alg.solve_traveling_salesman_problem,
            ),
            (
                "Dynamic Programming (Held-Karp)",
                alg.solve_traveling_salesman_problem_dynamic_programming,
            ),
            (
                "Simulated Annealing",
                alg.solve_traveling_salesman_problem_simulated_annealing,
            ),
        ]

        self._output(
            f"\nComparing 3 TSP algorithms over {runs} run(s) "
            f"(vertices={self._graph.size}):"
        )
        for name, solver in solvers:
            try:
                best_result: Optional[TsmResult] = None
                start_time = time.perf_counter()
                for _ in range(runs):
                    res = solver(self._graph)
                    if (
                        best_result is None
                        or res.distance < best_result.distance
                    ):
                        best_result = res
                elapsed = time.perf_counter() - start_time
                avg_ms = (elapsed / runs) * 1000.0
                assert best_result is not None
                route_str = "-".join(map(str, best_result.vertices))
                self._output(
                    f"  {name}:\n"
                    f"    Total time: {elapsed:.6f} s "
                    f"(avg {avg_ms:.3f} ms/run)\n"
                    f"    Best length: {best_result.distance:g} | "
                    f"Route: {route_str}"
                )
            except ValueError as exc:
                self._output(f"  {name}: Error - {exc}")

    def _handle_export_dot(self) -> None:
        if not self._require_loaded_graph():
            return
        filename = self._input("Enter output .dot file path: ").strip()
        if not filename:
            self._output("Error: Output path cannot be empty.")
            return
        try:
            self._graph.export_graph_to_dot(filename)
            self._output(f"Graph exported to '{filename}'.")
        except (OSError, ValueError) as exc:
            self._output(f"Error exporting graph: {exc}")

    def run(self) -> None:
        """Start the interactive menu loop."""
        actions: dict[str, Callable[[], None]] = {
            "1": self._handle_load_graph,
            "2": self._handle_bfs,
            "3": self._handle_dfs,
            "4": self._handle_shortest_path,
            "5": self._handle_all_shortest_paths,
            "6": self._handle_mst,
            "7": self._handle_tsp,
            "8": self._handle_tsp_comparison,
            "9": self._handle_export_dot,
        }

        while True:
            self._output(self.MENU)
            if self._loaded_path is not None:
                self._output(
                    f"Current graph: {self._loaded_path} "
                    f"({self._graph.size} vertices)"
                )
            try:
                choice = self._input("Select option: ").strip()
            except (EOFError, KeyboardInterrupt):
                self._output("\nExiting SimpleNavigator.")
                break

            if choice == "0":
                self._output("Exiting SimpleNavigator.")
                break

            action = actions.get(choice)
            if action is None:
                self._output(
                    f"Unknown option {choice!r}. Please choose 0-9."
                )
                continue

            try:
                action()
            except (EOFError, KeyboardInterrupt):
                self._output("\nExiting SimpleNavigator.")
                break
