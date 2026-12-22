"""Task 3: Count squares and circles in a binary matrix using BFS."""

from __future__ import annotations

from collections import deque
from pathlib import Path
import sys

DEFAULT_INPUT = Path(__file__).resolve().parent / "input.txt"
SAMPLE_INPUT = Path(__file__).resolve().parent.parent / "data" / "figures_input.txt"


def bfs(
    matrix: list[list[int]],
    start_row: int,
    start_col: int,
    visited: set[tuple[int, int]],
) -> list[tuple[int, int]]:
    """Return all 4-connected '1' cells belonging to the shape at (start_row, start_col)."""
    rows = len(matrix)
    cols = len(matrix[0]) if rows else 0
    queue: deque[tuple[int, int]] = deque([(start_row, start_col)])
    visited.add((start_row, start_col))
    shape_cells: list[tuple[int, int]] = []

    directions = ((-1, 0), (1, 0), (0, -1), (0, 1))
    while queue:
        r, c = queue.popleft()
        shape_cells.append((r, c))
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if matrix[nr][nc] == 1 and (nr, nc) not in visited:
                    visited.add((nr, nc))
                    queue.append((nr, nc))

    return shape_cells


def bounding_box(shape_cells: list[tuple[int, int]]) -> tuple[int, int, int, int]:
    """Return (min_row, max_row, min_col, max_col) for a non-empty list of cells."""
    rows = [r for r, _ in shape_cells]
    cols = [c for _, c in shape_cells]
    return min(rows), max(rows), min(cols), max(cols)


def is_square(shape_cells: list[tuple[int, int]]) -> bool:
    """Return True if the cells completely fill a square bounding box."""
    min_row, max_row, min_col, max_col = bounding_box(shape_cells)
    height = max_row - min_row + 1
    width = max_col - min_col + 1
    return height == width and (height * width == len(shape_cells))


def count_shapes(matrix: list[list[int]]) -> tuple[int, int]:
    """Count (squares, circles) with area > 1 in a binary matrix."""
    if not matrix or not matrix[0]:
        return 0, 0
    rows = len(matrix)
    cols = len(matrix[0])
    visited: set[tuple[int, int]] = set()
    squares = 0
    circles = 0

    for r in range(rows):
        for c in range(cols):
            if matrix[r][c] == 1 and (r, c) not in visited:
                shape = bfs(matrix, r, c, visited)
                if len(shape) <= 1:
                    continue
                if is_square(shape):
                    squares += 1
                else:
                    circles += 1
    return squares, circles


def load_matrix(path: Path | str) -> list[list[int]]:
    """Read a whitespace-delimited binary matrix from a text file."""
    matrix: list[list[int]] = []
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            stripped = line.strip()
            if stripped:
                matrix.append([int(x) for x in stripped.split()])
    return matrix


def main(input_path: Path | str | None = None) -> None:
    if input_path is None:
        if len(sys.argv) > 1:
            path = Path(sys.argv[1])
        elif DEFAULT_INPUT.is_file():
            path = DEFAULT_INPUT
        else:
            path = SAMPLE_INPUT
    else:
        path = Path(input_path)

    try:
        matrix = load_matrix(path)
        squares, circles = count_shapes(matrix)
        print(squares, circles)
    except (OSError, ValueError):
        print("Error")


if __name__ == "__main__":
    main()
