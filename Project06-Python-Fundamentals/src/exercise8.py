"""Task 9: Evaluate the derivative of a polynomial at a point."""

from __future__ import annotations

from collections.abc import Sequence


def polynomial_derivative(degree: int, x0: float, coeffs: Sequence[float]) -> float:
    """Compute P'(x0) given highest degree and coefficients from x^degree down to x^0."""
    if degree < 0:
        raise ValueError("Degree must be non-negative")
    if len(coeffs) != degree + 1:
        raise ValueError("Expected degree + 1 coefficients")

    derivative = 0.0
    for i in range(degree):
        k = degree - i
        derivative += k * coeffs[i] * (x0 ** (k - 1))
    return derivative


def main() -> None:
    try:
        n_str, x0_str = input().split()
        degree = int(n_str)
        x0 = float(x0_str)
        coeffs = [float(input().strip()) for _ in range(degree + 1)]
        print(f"{polynomial_derivative(degree, x0, coeffs):.3f}")
    except (EOFError, ValueError):
        print("Error")


if __name__ == "__main__":
    main()
