"""Task 5: Manual string-to-float parser (without float()) multiplied by 2."""

from __future__ import annotations


def parse_float(raw: str) -> float | None:
    """Parse a decimal real number without using float() or int() on the string."""
    s = raw.strip()
    if not s:
        return None

    sign = 1
    i = 0
    if s[0] in ("+", "-"):
        if s[0] == "-":
            sign = -1
        i = 1

    if i >= len(s):
        return None

    int_part = 0
    has_digits = False

    while i < len(s) and "0" <= s[i] <= "9":
        int_part = int_part * 10 + (ord(s[i]) - ord("0"))
        has_digits = True
        i += 1

    frac_part = 0
    frac_div = 1
    if i < len(s) and s[i] == ".":
        i += 1
        while i < len(s) and "0" <= s[i] <= "9":
            frac_part = frac_part * 10 + (ord(s[i]) - ord("0"))
            frac_div *= 10
            has_digits = True
            i += 1

    if i != len(s) or not has_digits:
        return None

    return sign * (int_part + frac_part / frac_div)


def main() -> None:
    try:
        raw = input()
    except EOFError:
        print("Error")
        return

    result = parse_float(raw)
    if result is None:
        print("Error")
    else:
        print(f"{result * 2:.3f}")


if __name__ == "__main__":
    main()
