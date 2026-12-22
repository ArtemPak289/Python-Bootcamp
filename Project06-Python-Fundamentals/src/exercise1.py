"""Task 2: Determine whether an integer is a palindrome without using strings."""

from __future__ import annotations


def is_palindrome(number: int) -> bool:
    """Return True if a non-negative integer reads the same backwards."""
    if number < 0:
        return False
    n = number
    reversed_number = 0
    while n > 0:
        reversed_number = reversed_number * 10 + (n % 10)
        n //= 10
    return reversed_number == number


def main() -> None:
    try:
        number = int(input().strip())
        print(is_palindrome(number))
    except (EOFError, ValueError):
        print("Error")


if __name__ == "__main__":
    main()
