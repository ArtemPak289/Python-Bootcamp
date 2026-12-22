from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import pytest

_SRC = Path(__file__).resolve().parent.parent / "src"
_DATA = Path(__file__).resolve().parent.parent / "data"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

import exercise0  # noqa: E402
import exercise1  # noqa: E402
import exercise2  # noqa: E402
import exercise3  # noqa: E402
import exercise4  # noqa: E402
import exercise5  # noqa: E402
import exercise6  # noqa: E402
import exercise7  # noqa: E402
import exercise8  # noqa: E402
import exercise9  # noqa: E402


def test_exercise0_scalar_product():
    assert exercise0.scalar_product([1.0, 2.0, 3.0], [4.0, 5.0, 6.0]) == pytest.approx(32.0)
    assert exercise0.scalar_product([-1.5, 0.0, 2.0], [2.0, 9.0, 3.5]) == pytest.approx(4.0)
    with pytest.raises(ValueError):
        exercise0.scalar_product([1.0, 2.0], [1.0])


def test_exercise1_palindrome():
    assert exercise1.is_palindrome(1143411) is True
    assert exercise1.is_palindrome(0) is True
    assert exercise1.is_palindrome(7) is True
    assert exercise1.is_palindrome(12345) is False
    assert exercise1.is_palindrome(-121) is False


def test_exercise2_figures():
    matrix = exercise2.load_matrix(_DATA / "figures_input.txt")
    assert exercise2.count_shapes(matrix) == (3, 2)
    assert exercise2.count_shapes([]) == (0, 0)
    # Single isolated '1' should not be counted as a figure
    assert exercise2.count_shapes([[1, 0, 0], [0, 0, 0], [0, 0, 0]]) == (0, 0)


def test_exercise3_pascal_triangle(monkeypatch, capsys):
    assert exercise3.pascal_triangle(5) == [
        [1],
        [1, 1],
        [1, 2, 1],
        [1, 3, 3, 1],
        [1, 4, 6, 4, 1],
    ]
    assert exercise3.parse_natural("5") == 5
    assert exercise3.parse_natural("0") is None
    assert exercise3.parse_natural("-3") is None
    assert exercise3.parse_natural("f") is None
    assert exercise3.parse_natural("²") is None  # Unicode superscript must be rejected

    monkeypatch.setattr("sys.stdin", io.StringIO("0\n"))
    exercise3.main()
    assert capsys.readouterr().out.strip() == "Natural number was expected"


def test_exercise4_parse_float(monkeypatch, capsys):
    assert exercise4.parse_float("-14.97") == pytest.approx(-14.97)
    assert exercise4.parse_float("+19.2") == pytest.approx(19.2)
    assert exercise4.parse_float(".5") == pytest.approx(0.5)
    assert exercise4.parse_float("42.") == pytest.approx(42.0)
    assert exercise4.parse_float("0") == pytest.approx(0.0)
    assert exercise4.parse_float("") is None
    assert exercise4.parse_float("-") is None
    assert exercise4.parse_float(".") is None
    assert exercise4.parse_float("1.2.3") is None
    assert exercise4.parse_float("²") is None
    assert exercise4.parse_float("12abc") is None

    monkeypatch.setattr("sys.stdin", io.StringIO("-14.97\n"))
    exercise4.main()
    assert capsys.readouterr().out.strip() == "-29.940"


def test_exercise5_movies_merge(tmp_path: Path):
    output = exercise5.merge_movies_file(_DATA / "movies_input.json")
    parsed = json.loads(output)
    years = [m["year"] for m in parsed["list0"]]
    assert years == [1984, 1993, 1998, 2000, 2002, 2009]
    assert len(parsed["list0"]) == 6

    empty_file = tmp_path / "empty.json"
    empty_file.write_text("   \n", encoding="utf-8")
    assert exercise5.merge_movies_file(empty_file) == "Empty file"

    # Missing file -> Error
    assert exercise5.merge_movies_file(tmp_path / "missing.json") == "Error"

    # Invalid movie schema when second list is empty must still be caught
    bad_schema = json.dumps({"list1": [{"title": "Bad", "year": True}], "list2": []})
    assert exercise5.process_movies_json(bad_schema) == "Error"
    assert exercise5.process_movies_json("{not json") == "Error"


def test_exercise6_robot_max_coins():
    grid = [
        [3, 0, 2, 1],
        [6, 4, 8, 5],
        [3, 3, 6, 0],
    ]
    assert exercise6.max_coins(grid) == 27
    assert exercise6.max_coins([[5]]) == 5
    assert exercise6.max_coins([[1, 2, 3]]) == 6
    assert exercise6.max_coins([[1], [2], [3]]) == 6


def test_exercise7_distinct_integers(monkeypatch, capsys):
    assert exercise7.count_distinct([5, 3, 7, 3, 6, 3, 5, 2, 9, 4]) == 7
    # Numeric equivalence: "+5", "05", "5" are all integer 5
    monkeypatch.setattr("sys.stdin", io.StringIO("3\n5\n+5\n05\n"))
    exercise7.main()
    assert capsys.readouterr().out.strip() == "1"


def test_exercise8_polynomial_derivative():
    assert exercise8.polynomial_derivative(2, 3.0, [5.0, 1.2, -3.0]) == pytest.approx(31.2)
    assert exercise8.polynomial_derivative(0, 5.0, [42.0]) == pytest.approx(0.0)
    assert exercise8.polynomial_derivative(1, 0.0, [3.5, 9.0]) == pytest.approx(3.5)
    with pytest.raises(ValueError):
        exercise8.polynomial_derivative(2, 1.0, [1.0, 2.0])


def test_exercise9_machines(monkeypatch, capsys):
    machines = [
        (2023, 100, 14),
        (2020, 18, 347),
        (2023, 10000000, 34),
        (2023, 1000, 34),
        (2022, 10, 34),
    ]
    assert exercise9.min_machine_pair_cost(machines, 48) == 1100
    assert exercise9.min_machine_pair_cost([(2023, 10, 24)], 48) is None  # Cannot pair with self
    assert exercise9.min_machine_pair_cost([(2023, 10, 24), (2023, 25, 24)], 48) == 35

    monkeypatch.setattr("sys.stdin", io.StringIO("bad input\n"))
    exercise9.main()
    assert "Error" in capsys.readouterr().out
