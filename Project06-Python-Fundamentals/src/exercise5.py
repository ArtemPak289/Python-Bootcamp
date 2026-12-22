"""Task 6: Merge two sorted JSON movie lists by year."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any

DEFAULT_INPUT = Path(__file__).resolve().parent / "input.txt"
SAMPLE_INPUT = Path(__file__).resolve().parent.parent / "data" / "movies_input.json"


def _validate_movie_list(items: Any) -> list[dict[str, Any]]:
    if not isinstance(items, list):
        raise ValueError("Movie list must be a JSON array")
    validated: list[dict[str, Any]] = []
    for entry in items:
        if not isinstance(entry, dict):
            raise ValueError("Movie entry must be an object")
        title = entry.get("title")
        year = entry.get("year")
        if not isinstance(title, str):
            raise ValueError("Movie title must be a string")
        if not isinstance(year, int) or isinstance(year, bool):
            raise ValueError("Movie year must be an integer")
        validated.append(entry)
    return validated


def merge_movie_lists(
    list1: list[dict[str, Any]],
    list2: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Merge two lists of movies sorted ascending by 'year'."""
    valid1 = _validate_movie_list(list1)
    valid2 = _validate_movie_list(list2)

    merged: list[dict[str, Any]] = []
    i, j = 0, 0
    while i < len(valid1) and j < len(valid2):
        if valid1[i]["year"] <= valid2[j]["year"]:
            merged.append(valid1[i])
            i += 1
        else:
            merged.append(valid2[j])
            j += 1

    merged.extend(valid1[i:])
    merged.extend(valid2[j:])
    return merged


def process_movies_json(content: str) -> str:
    """Parse raw JSON content and return merged JSON string, 'Empty file', or 'Error'."""
    if not content.strip():
        return "Empty file"
    try:
        data = json.loads(content)
        if not isinstance(data, dict) or "list1" not in data or "list2" not in data:
            return "Error"
        merged = merge_movie_lists(data["list1"], data["list2"])
        return json.dumps({"list0": merged}, indent=2)
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        return "Error"


def merge_movies_file(path: Path | str) -> str:
    """Read a JSON file and return the formatted merged result or error message."""
    try:
        content = Path(path).read_text(encoding="utf-8")
    except OSError:
        return "Error"
    return process_movies_json(content)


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
    print(merge_movies_file(path))


if __name__ == "__main__":
    main()
