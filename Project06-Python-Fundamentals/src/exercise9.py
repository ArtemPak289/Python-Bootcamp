"""Task 10: Select two same-year machines with required total runtime and minimum cost."""

from __future__ import annotations

from collections.abc import Sequence


def min_machine_pair_cost(
    machines: Sequence[tuple[int, int, int]],
    target_hours: int,
) -> int | None:
    """Find minimum combined cost of two distinct same-year machines summing to target_hours.

    Each machine is (year, cost, running_time). Uses O(N) hash-map lookup.
    """
    if target_hours <= 0:
        raise ValueError("Target running time must be positive")

    best_cost: dict[tuple[int, int], int] = {}
    min_total: int | None = None

    for year, cost, runtime in machines:
        if year <= 0 or cost <= 0 or runtime <= 0:
            raise ValueError("Machine attributes must be positive natural numbers")
        needed = target_hours - runtime
        if needed > 0 and (year, needed) in best_cost:
            total = cost + best_cost[(year, needed)]
            if min_total is None or total < min_total:
                min_total = total
        key = (year, runtime)
        if key not in best_cost or cost < best_cost[key]:
            best_cost[key] = cost

    return min_total


def main() -> None:
    try:
        header = [int(x) for x in input().split()]
        if len(header) != 2:
            print("Error: expected two positive integers (N and required time)")
            return
        n, hours = header
        if n <= 0 or hours <= 0:
            print("Error: N and required time must be positive integers")
            return

        machines: list[tuple[int, int, int]] = []
        for _ in range(n):
            parts = [int(x) for x in input().split()]
            if len(parts) != 3 or any(v <= 0 for v in parts):
                print("Error: each machine must have 3 positive integers")
                return
            machines.append((parts[0], parts[1], parts[2]))
    except (EOFError, ValueError):
        print("Error: invalid input values")
        return

    result = min_machine_pair_cost(machines, hours)
    if result is None:
        print("No solution found")
    else:
        print(result)


if __name__ == "__main__":
    main()
