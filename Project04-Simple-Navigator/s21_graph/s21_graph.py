"""Graph data structure library using an adjacency matrix (s21_graph)."""

from __future__ import annotations

from pathlib import Path
import re
from typing import Sequence


class Graph:
    """Graph represented internally by a dynamic adjacency matrix.

    Vertices are 1-indexed (from 1 to ``size``) across all public methods.
    Edge weights are natural numbers (positive integers); 0 indicates the
    absence of an edge.
    """

    def __init__(self) -> None:
        self.__adjacency_matrix: list[list[int]] = []

    @property
    def size(self) -> int:
        """Return the number of vertices in the graph."""
        return len(self.__adjacency_matrix)

    @property
    def is_empty(self) -> bool:
        """Return True if the graph has no vertices loaded."""
        return len(self.__adjacency_matrix) == 0

    @property
    def is_directed(self) -> bool:
        """Return True if the adjacency matrix is asymmetric."""
        n = len(self.__adjacency_matrix)
        for i in range(n):
            for j in range(i + 1, n):
                if (
                    self.__adjacency_matrix[i][j]
                    != self.__adjacency_matrix[j][i]
                ):
                    return True
        return False

    @property
    def is_weighted(self) -> bool:
        """Return True if any edge has a weight greater than 1."""
        for row in self.__adjacency_matrix:
            for weight in row:
                if weight > 1:
                    return True
        return False

    def get_vertex_count(self) -> int:
        """Return the number of vertices in the graph."""
        return self.size

    def get_vertices(self) -> list[int]:
        """Return a list of all 1-based vertex numbers."""
        return list(range(1, self.size + 1))

    def _validate_vertex(self, vertex: int) -> None:
        if (
            isinstance(vertex, bool)
            or not isinstance(vertex, int)
            or vertex < 1
            or vertex > self.size
        ):
            raise ValueError(
                f"Vertex {vertex} is out of range [1, {self.size}]"
            )

    @staticmethod
    def _validate_matrix(matrix: Sequence[Sequence[int]]) -> list[list[int]]:
        n = len(matrix)
        if n == 0:
            raise ValueError("Graph must have at least one vertex")
        validated: list[list[int]] = []
        for row_idx, row in enumerate(matrix):
            if len(row) != n:
                raise ValueError(
                    f"Row {row_idx + 1} has length {len(row)}, expected {n}"
                )
            validated_row: list[int] = []
            for col_idx, val in enumerate(row):
                if isinstance(val, bool) or not isinstance(val, int):
                    raise ValueError(
                        f"Invalid weight at ({row_idx + 1}, {col_idx + 1}): "
                        f"{val!r} is not an integer"
                    )
                if val < 0:
                    raise ValueError(
                        f"Negative edge weight {val} at "
                        f"({row_idx + 1}, {col_idx + 1})"
                    )
                validated_row.append(val)
            validated.append(validated_row)
        return validated

    def load_from_matrix(self, matrix: Sequence[Sequence[int]]) -> None:
        """Load and validate a graph directly from a 2D adjacency matrix."""
        self.__adjacency_matrix = self._validate_matrix(matrix)

    def load_graph_from_file(self, filename: str | Path) -> None:
        """Load a graph from a text file in adjacency matrix format.

        File format:
            Line 1: positive integer N (number of vertices).
            Next N lines: N whitespace-separated non-negative integers each.
        """
        path = Path(filename)
        if not path.is_file():
            raise FileNotFoundError(f"Graph file not found: {filename}")

        with path.open("r", encoding="utf-8") as file:
            lines = [line.strip() for line in file if line.strip()]

        if not lines:
            raise ValueError("Graph file is empty")

        header_tokens = lines[0].split()
        if len(header_tokens) != 1:
            raise ValueError(
                "First line must contain a single integer (vertex count)"
            )
        try:
            vertex_count = int(header_tokens[0])
        except ValueError as exc:
            raise ValueError(
                f"Invalid vertex count: {header_tokens[0]!r}"
            ) from exc

        if vertex_count <= 0:
            raise ValueError(
                f"Vertex count must be a positive integer, got {vertex_count}"
            )

        matrix_lines = lines[1:]
        if len(matrix_lines) != vertex_count:
            raise ValueError(
                f"Expected {vertex_count} matrix rows, "
                f"found {len(matrix_lines)}"
            )

        matrix: list[list[int]] = []
        for row_idx, line in enumerate(matrix_lines):
            tokens = line.split()
            if len(tokens) != vertex_count:
                raise ValueError(
                    f"Row {row_idx + 1} has {len(tokens)} values, "
                    f"expected {vertex_count}"
                )
            row: list[int] = []
            for col_idx, token in enumerate(tokens):
                try:
                    weight = int(token)
                except ValueError as exc:
                    raise ValueError(
                        f"Non-integer weight {token!r} at "
                        f"({row_idx + 1}, {col_idx + 1})"
                    ) from exc
                row.append(weight)
            matrix.append(row)

        self.__adjacency_matrix = self._validate_matrix(matrix)

    def export_graph_to_dot(
        self,
        filename: str | Path,
        graph_name: str = "graphname",
    ) -> None:
        """Export the loaded graph to a Graphviz DOT file."""
        if self.is_empty:
            raise ValueError("Cannot export an empty graph")

        directed = self.is_directed
        weighted = self.is_weighted
        graph_type = "digraph" if directed else "graph"
        connector = "->" if directed else "--"
        n = self.size

        safe_name = (
            graph_name
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", graph_name)
            else '"' + graph_name.replace("\\", "\\\\").replace('"', '\\"') + '"'
        )
        lines: list[str] = [f"{graph_type} {safe_name} {{"]
        for vertex in range(1, n + 1):
            lines.append(f"    {vertex};")

        for i in range(n):
            col_start = 0 if directed else i
            for j in range(col_start, n):
                weight = self.__adjacency_matrix[i][j]
                if weight > 0:
                    edge = f"    {i + 1} {connector} {j + 1}"
                    if weighted:
                        edge += f" [label={weight}]"
                    lines.append(f"{edge};")

        lines.append("}")
        content = "\n".join(lines) + "\n"

        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def get_edge_weight(self, vertex1: int, vertex2: int) -> int:
        """Return weight of edge from vertex1 to vertex2 (0 if absent)."""
        self._validate_vertex(vertex1)
        self._validate_vertex(vertex2)
        return self.__adjacency_matrix[vertex1 - 1][vertex2 - 1]

    def has_edge(self, vertex1: int, vertex2: int) -> bool:
        """Return True if an edge exists from vertex1 to vertex2."""
        return self.get_edge_weight(vertex1, vertex2) > 0

    def get_neighbors(self, vertex: int) -> list[int]:
        """Return sorted 1-based vertices adjacent to the given vertex."""
        self._validate_vertex(vertex)
        row = self.__adjacency_matrix[vertex - 1]
        return [idx + 1 for idx, weight in enumerate(row) if weight > 0]

    def get_weighted_neighbors(self, vertex: int) -> list[tuple[int, int]]:
        """Return list of (neighbor, weight) pairs for the given vertex."""
        self._validate_vertex(vertex)
        row = self.__adjacency_matrix[vertex - 1]
        return [
            (idx + 1, weight) for idx, weight in enumerate(row) if weight > 0
        ]

    def get_adjacency_matrix(self) -> list[list[int]]:
        """Return a deep copy of the internal adjacency matrix."""
        return [row[:] for row in self.__adjacency_matrix]

    def __repr__(self) -> str:
        kind = "directed" if self.is_directed else "undirected"
        return f"Graph(vertices={self.size}, {kind})"
