"""Task 4: Generate the first N rows of Pascal's triangle."""

from __future__ import annotations


def parse_natural(raw: str) -> int | None:
    """Parse a positive natural number (>= 1) using ASCII digits only."""
    cleaned = raw.strip()
    if not cleaned or not (cleaned.isascii() and cleaned.isdigit()):
        return None
    value = int(cleaned)
    return value if value > 0 else None


def pascal_triangle(n: int) -> list[list[int]]:
    """Return the first n rows of Pascal's triangle."""
    if n < 1:
        raise ValueError("Natural number was expected")
    rows: list[list[int]] = []
    for i in range(n):
        row = [1] * (i + 1)
        for j in range(1, i):
            row[j] = rows[i - 1][j - 1] + rows[i - 1][j]
        rows.append(row)
    return rows


def main() -> None:
    try:
        raw = input()
    except EOFError:
        print("Natural number was expected")
        return

    n = parse_natural(raw)
    if n is None:
        print("Natural number was expected")
        return

    for row in pascal_triangle(n):
        print(" ".join(map(str, row)))


if __name__ == "__main__":
    main()
