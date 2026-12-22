"""Task 7: Robot maximum coin collection on a grid (dynamic programming)."""

from __future__ import annotations


def max_coins(grid: list[list[int]]) -> int:
    """Return the maximum sum of coins from top-left to bottom-right moving right/down."""
    if not grid or not grid[0]:
        raise ValueError("Grid must be non-empty")
    rows = len(grid)
    cols = len(grid[0])
    dp = [[0] * cols for _ in range(rows)]
    dp[0][0] = grid[0][0]

    for c in range(1, cols):
        dp[0][c] = dp[0][c - 1] + grid[0][c]

    for r in range(1, rows):
        dp[r][0] = dp[r - 1][0] + grid[r][0]

    for r in range(1, rows):
        for c in range(1, cols):
            dp[r][c] = grid[r][c] + max(dp[r - 1][c], dp[r][c - 1])

    return dp[rows - 1][cols - 1]


def main() -> None:
    try:
        rows, cols = map(int, input().split())
        if rows <= 0 or cols <= 0:
            raise ValueError("Grid dimensions must be positive")
        grid = []
        for _ in range(rows):
            row = [int(x) for x in input().split()]
            if len(row) != cols:
                raise ValueError("Row length mismatch")
            grid.append(row)
        print(max_coins(grid))
    except (EOFError, ValueError):
        print("Error")


if __name__ == "__main__":
    main()
