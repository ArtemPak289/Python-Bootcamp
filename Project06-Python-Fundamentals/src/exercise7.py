"""Task 8: Count the number of distinct integers entered."""

from __future__ import annotations

from collections.abc import Iterable


def count_distinct(numbers: Iterable[int]) -> int:
    """Return the count of unique integers."""
    return len(set(numbers))


def main() -> None:
    try:
        n = int(input().strip())
        if n < 0:
            raise ValueError("Count must be non-negative")
        numbers = [int(input().strip()) for _ in range(n)]
        print(count_distinct(numbers))
    except (EOFError, ValueError):
        print("Error")


if __name__ == "__main__":
    main()
