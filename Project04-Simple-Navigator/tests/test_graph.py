"""Unit tests for the s21_graph library."""

from pathlib import Path

import pytest

from s21_graph import Graph

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"


class TestGraph:
    """Tests for Graph loading, validation, querying, and DOT export."""

    def test_initial_empty_state(self) -> None:
        g = Graph()
        assert g.is_empty
        assert g.size == 0
        assert g.get_vertex_count() == 0
        assert g.get_vertices() == []
        assert g.get_adjacency_matrix() == []
        assert not g.is_directed
        assert not g.is_weighted
        assert repr(g) == "Graph(vertices=0, undirected)"

    def test_load_graph_11_from_file(self) -> None:
        g = Graph()
        g.load_graph_from_file(EXAMPLES_DIR / "graph_11.txt")
        assert not g.is_empty
        assert g.size == 11
        assert g.get_vertex_count() == 11
        assert g.get_vertices() == list(range(1, 12))
        assert not g.is_directed
        assert g.is_weighted
        assert g.get_edge_weight(1, 2) == 29
        assert g.get_edge_weight(1, 9) == 4
        assert g.get_edge_weight(6, 10) == 3
        assert g.get_edge_weight(1, 1) == 0
        assert g.has_edge(1, 9)
        assert not g.has_edge(1, 1)
        assert len(g.get_neighbors(1)) == 10
        assert (9, 4) in g.get_weighted_neighbors(1)

    def test_load_directed_graph_from_file(self) -> None:
        g = Graph()
        g.load_graph_from_file(EXAMPLES_DIR / "graph_directed.txt")
        assert g.size == 4
        assert g.is_directed
        assert g.is_weighted
        assert g.get_edge_weight(1, 2) == 10
        assert g.get_edge_weight(2, 1) == 5
        assert repr(g) == "Graph(vertices=4, directed)"

    def test_load_graph_with_blank_lines_and_reload(
        self, tmp_path: Path
    ) -> None:
        file1 = tmp_path / "g1.txt"
        file1.write_text("\n3\n\n0 1 0\n1 0 1\n0 1 0\n\n", encoding="utf-8")
        g = Graph()
        g.load_graph_from_file(file1)
        assert g.size == 3
        assert not g.is_weighted

        g.load_graph_from_file(EXAMPLES_DIR / "graph_undirected.txt")
        assert g.size == 5
        assert g.is_weighted

    def test_load_graph_error_cases_and_exception_safety(
        self, tmp_path: Path
    ) -> None:
        g = Graph()
        g.load_from_matrix([[0, 2], [2, 0]])

        with pytest.raises(FileNotFoundError):
            g.load_graph_from_file(tmp_path / "does_not_exist.txt")

        bad_files = [
            ("empty.txt", "   \n\n"),
            ("two_header.txt", "2 3\n0 1\n1 0\n"),
            ("bad_header.txt", "abc\n0 1\n1 0\n"),
            ("zero_size.txt", "0\n"),
            ("neg_size.txt", "-2\n0 1\n1 0\n"),
            ("short_rows.txt", "3\n0 1 0\n1 0 1\n"),
            ("bad_cols.txt", "2\n0 1 2\n1 0\n"),
            ("non_int.txt", "2\n0 1.5\n1 0\n"),
            ("neg_weight.txt", "2\n0 -1\n1 0\n"),
        ]
        for name, content in bad_files:
            bad_path = tmp_path / name
            bad_path.write_text(content, encoding="utf-8")
            with pytest.raises(ValueError):
                g.load_graph_from_file(bad_path)

        # Previous valid graph must remain untouched
        assert g.size == 2
        assert g.get_edge_weight(1, 2) == 2

    def test_load_from_matrix_validation(self) -> None:
        g = Graph()
        with pytest.raises(ValueError):
            g.load_from_matrix([])
        with pytest.raises(ValueError):
            g.load_from_matrix([[0, 1], [1]])
        with pytest.raises(ValueError):
            g.load_from_matrix([[0, -3], [3, 0]])
        with pytest.raises(ValueError):
            g.load_from_matrix([[0, True], [1, 0]])
        with pytest.raises(ValueError):
            g.load_from_matrix([[0, 1.5], [1, 0]])  # type: ignore[list-item]

    def test_vertex_validation_and_matrix_copy(self) -> None:
        g = Graph()
        g.load_from_matrix([[0, 5], [5, 0]])

        matrix_copy = g.get_adjacency_matrix()
        matrix_copy[0][1] = 999
        assert g.get_edge_weight(1, 2) == 5

        for bad_vertex in (0, -1, 3, True):
            with pytest.raises(ValueError):
                g.get_neighbors(bad_vertex)
            with pytest.raises(ValueError):
                g.get_weighted_neighbors(bad_vertex)
            with pytest.raises(ValueError):
                g.get_edge_weight(bad_vertex, 1)
            with pytest.raises(ValueError):
                g.get_edge_weight(1, bad_vertex)

    def test_export_dot_undirected_unweighted(self, tmp_path: Path) -> None:
        g = Graph()
        g.load_graph_from_file(EXAMPLES_DIR / "graph_unweighted.txt")
        dot_file = tmp_path / "unweighted.dot"
        g.export_graph_to_dot(dot_file)

        text = dot_file.read_text(encoding="utf-8")
        assert text.startswith("graph graphname {\n")
        assert "    1;\n    2;\n    3;\n    4;\n" in text
        assert "    1 -- 2;\n" in text
        assert "    2 -- 3;\n" in text
        assert "    2 -- 4;\n" in text
        assert "2 -- 1" not in text
        assert "[label=" not in text
        assert text.endswith("}\n")

    def test_export_dot_undirected_weighted_with_loops(
        self, tmp_path: Path
    ) -> None:
        g = Graph()
        g.load_graph_from_file(EXAMPLES_DIR / "graph_loops.txt")
        dot_file = tmp_path / "loops.dot"
        g.export_graph_to_dot(dot_file, graph_name="loop_graph")

        text = dot_file.read_text(encoding="utf-8")
        assert text.startswith("graph loop_graph {\n")
        assert "    1 -- 1 [label=3];\n" in text
        assert "    1 -- 2 [label=2];\n" in text
        assert "    2 -- 1" not in text

    def test_export_dot_directed_weighted(self, tmp_path: Path) -> None:
        g = Graph()
        g.load_graph_from_file(EXAMPLES_DIR / "graph_directed.txt")
        dot_file = tmp_path / "directed.dot"
        g.export_graph_to_dot(dot_file)

        text = dot_file.read_text(encoding="utf-8")
        assert text.startswith("digraph graphname {\n")
        assert "    1 -> 2 [label=10];\n" in text
        assert "    2 -> 1 [label=5];\n" in text

    def test_export_dot_directed_unweighted(self, tmp_path: Path) -> None:
        g = Graph()
        g.load_from_matrix([[0, 1, 0], [0, 0, 1], [0, 0, 0]])
        dot_file = tmp_path / "dir_unweighted.dot"
        g.export_graph_to_dot(dot_file)

        text = dot_file.read_text(encoding="utf-8")
        assert text.startswith("digraph graphname {\n")
        assert "    1 -> 2;\n" in text
        assert "    2 -> 3;\n" in text
        assert "[label=" not in text

    def test_export_dot_empty_graph_raises(self, tmp_path: Path) -> None:
        g = Graph()
        with pytest.raises(ValueError):
            g.export_graph_to_dot(tmp_path / "empty.dot")
