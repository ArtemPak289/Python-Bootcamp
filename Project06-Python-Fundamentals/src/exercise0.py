"""Task 1: Scalar (dot) product of two vectors in 3D space."""

from __future__ import annotations

from collections.abc import Sequence


def scalar_product(vector1: Sequence[float], vector2: Sequence[float]) -> float:
    """Return the dot product of two equal-length numeric vectors."""
    if len(vector1) != len(vector2):
        raise ValueError("Vectors must have the same dimension")
    return sum(a * b for a, b in zip(vector1, vector2))


def main() -> None:
    try:
        v1 = [float(x) for x in input().split()]
        v2 = [float(x) for x in input().split()]
        print(scalar_product(v1, v2))
    except (EOFError, ValueError) as exc:
        print(f"Error: {exc}")


if __name__ == "__main__":
    main()
