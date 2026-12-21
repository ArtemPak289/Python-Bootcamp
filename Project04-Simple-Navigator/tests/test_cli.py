"""Unit tests for the SimpleNavigator console interface."""

from pathlib import Path
import re
from typing import Iterator

from console import ConsoleApp

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"


def _run_session(inputs: list[str]) -> tuple[ConsoleApp, str]:
    it: Iterator[str] = iter(inputs)
    outputs: list[str] = []

    def fake_input(_prompt: str) -> str:
        try:
            return next(it)
        except StopIteration as exc:
            raise EOFError from exc

    app = ConsoleApp(input_fn=fake_input, output_fn=outputs.append)
    app.run()
    return app, "\n".join(outputs)


class TestConsoleApp:
    """Tests covering all Part 5 and Part 6 console features."""

    def test_full_happy_path_workflow(self, tmp_path: Path) -> None:
        graph_path = str(EXAMPLES_DIR / "graph_11.txt")
        dot_path = str(tmp_path / "out.dot")

        app, out = _run_session(
            [
                "1",
                graph_path,
                "2",
                "1",
                "3",
                "1",
                "4",
                "1",
                "7",
                "5",
                "6",
                "7",
                "8",
                "2",
                "9",
                dot_path,
                "0",
            ]
        )

        assert app.graph.size == 11
        assert "Loaded undirected graph with 11 vertices" in out
        assert "BFS traversal: 1 ->" in out
        assert "DFS traversal: 1 ->" in out
        assert "Shortest path distance (1 -> 7):" in out
        assert "Shortest paths matrix (Floyd-Warshall):" in out
        assert "Minimum spanning tree adjacency matrix (Prim):" in out
        assert "Total MST weight: 150" in out
        assert "TSP Route (Ant Colony):" in out
        route_match = re.search(r"Route length:\s*(\d+(?:\.\d+)?)", out)
        assert route_match is not None
        assert 253 <= float(route_match.group(1)) <= 300
        assert "Comparing 3 TSP algorithms over 2 run(s)" in out
        assert "Ant Colony Optimization:" in out
        assert "Dynamic Programming (Held-Karp):" in out
        assert "Simulated Annealing:" in out
        assert f"Graph exported to '{dot_path}'." in out
        assert Path(dot_path).is_file()
        assert "Exiting SimpleNavigator." in out

    def test_error_handling_without_graph_and_bad_inputs(self) -> None:
        _, out = _run_session(
            [
                "2",
                "3",
                "4",
                "5",
                "6",
                "7",
                "8",
                "9",
                "99",
                "1",
                "",
                "1",
                "/nonexistent/graph.txt",
                "0",
            ]
        )
        assert out.count("Error: No graph is loaded.") == 8
        assert "Unknown option '99'" in out
        assert "Error: File path cannot be empty." in out
        assert "Error loading graph:" in out

    def test_algorithm_error_paths_in_cli(self) -> None:
        no_tsp = str(EXAMPLES_DIR / "graph_no_tsp.txt")
        directed = str(EXAMPLES_DIR / "graph_directed.txt")

        _, out = _run_session(
            [
                "1",
                no_tsp,
                "2",
                "abc",
                "2",
                "99",
                "3",
                "0",
                "4",
                "1",
                "xyz",
                "4",
                "1",
                "99",
                "7",
                "8",
                "0",
                "8",
                "1",
                "9",
                "",
                "1",
                directed,
                "6",
                "0",
            ]
        )
        assert "Error: Expected an integer, got 'abc'." in out
        assert "Error: Vertex 99 is out of range [1, 4]" in out
        assert "Error: Number of runs N must be at least 1." in out
        assert "Error: Output path cannot be empty." in out
        assert "requires an undirected graph" in out

    def test_unreachable_shortest_path_and_eof(self, tmp_path: Path) -> None:
        g_file = tmp_path / "dir.txt"
        g_file.write_text("2\n0 5\n0 0\n", encoding="utf-8")

        _, out = _run_session(["1", str(g_file), "4", "2", "1"])
        assert "No path exists between vertex 2 and vertex 1." in out
        assert "Exiting SimpleNavigator." in out
