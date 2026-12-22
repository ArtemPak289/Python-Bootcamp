"""Pure functional core logic for the exam simulator."""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from exercise0.models import ExamSummary, Examiner, Student

PHI = (1.0 + math.sqrt(5.0)) / 2.0
DATA_DIR = Path(__file__).resolve().parents[2] / "data"

_GENDER_MAP = {
    "M": "M",
    "М": "M",  # Cyrillic M compatibility
    "F": "F",
    "Ж": "F",  # Cyrillic Zh compatibility
}


def normalize_gender(raw: str) -> str:
    """Normalize English/Russian gender labels to 'M' or 'F'."""
    key = raw.strip().upper()
    if key not in _GENDER_MAP:
        raise ValueError(f"Unsupported gender marker: {raw!r}")
    return _GENDER_MAP[key]


def read_people(path: Path | str) -> list[tuple[str, str]]:
    """Read (name, normalized_gender) pairs from a whitespace-separated text file."""
    people: list[tuple[str, str]] = []
    with open(path, "r", encoding="utf-8") as fh:
        for line_no, raw_line in enumerate(fh, start=1):
            stripped = raw_line.strip()
            if not stripped:
                continue
            parts = stripped.split()
            if len(parts) != 2:
                raise ValueError(f"Invalid record on line {line_no}: {raw_line!r}")
            name, gender = parts[0], normalize_gender(parts[1])
            people.append((name, gender))
    return people


def read_questions(path: Path | str) -> list[str]:
    """Read non-empty question lines from a text file."""
    with open(path, "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip()]


def golden_weights(n: int) -> list[float]:
    """Return n probability weights partitioned by the golden ratio phi."""
    if n < 1:
        raise ValueError("Number of words must be at least 1")
    left = 1.0
    weights: list[float] = []
    for _ in range(n - 1):
        piece = left / PHI
        weights.append(piece)
        left -= piece
    weights.append(left)
    return weights


def _ordered_weights(n: int, gender: str) -> list[float]:
    weights = golden_weights(n)
    if normalize_gender(gender) == "F":
        return weights[::-1]
    return weights


def student_answer(
    question: str,
    gender: str,
    rng: random.Random | None = None,
) -> str:
    """Choose one word from the question using golden-ratio weights by gender."""
    words = question.split()
    if not words:
        raise ValueError("Question must contain at least one word")
    chooser = rng or random
    weights = _ordered_weights(len(words), gender)
    return chooser.choices(words, weights=weights, k=1)[0]


def examiner_correct_words(
    question: str,
    gender: str = "M",
    rng: random.Random | None = None,
) -> set[str]:
    """Select one or more correct words using golden-ratio weights and 1/3 continuation."""
    words = question.split()
    if not words:
        raise ValueError("Question must contain at least one word")
    chooser = rng or random

    remaining = list(words)
    correct: set[str] = set()
    while remaining:
        weights = _ordered_weights(len(remaining), gender)
        picked = chooser.choices(remaining, weights=weights, k=1)[0]
        correct.add(picked)
        remaining.remove(picked)
        if not remaining or chooser.random() >= 1.0 / 3.0:
            break
    return correct


def exam_one_student(
    examiner_name: str,
    student_gender: str,
    questions: Sequence[str],
    examiner_gender: str = "M",
    rng: random.Random | None = None,
) -> dict[str, Any]:
    """Simulate a single student's oral exam with one examiner."""
    if not questions:
        raise ValueError("Question bank must not be empty")
    chooser = rng or random
    num_asked = min(3, len(questions))
    asked = chooser.sample(list(questions), num_asked)

    correct_questions: list[str] = []
    for q in asked:
        answer = student_answer(q, student_gender, rng=chooser)
        if answer in examiner_correct_words(q, gender=examiner_gender, rng=chooser):
            correct_questions.append(q)

    correct = len(correct_questions)
    wrong = num_asked - correct

    mood = chooser.random()
    if mood < 1.0 / 8.0:
        passed = False
    elif mood < 1.0 / 8.0 + 1.0 / 4.0:
        passed = True
    else:
        passed = correct > wrong

    name_len = max(1, len(examiner_name))
    low = max(0.1, float(name_len - 1))
    high = float(name_len + 1)
    duration = chooser.uniform(low, high)

    return {
        "passed": passed,
        "duration": duration,
        "correct_questions": correct_questions,
    }


def sort_students(students: Sequence[Student]) -> list[Student]:
    """Sort students: In queue (queue order), then Passed, then Failed."""
    order = {"In queue": 0, "Passed": 1, "Failed": 2}
    return sorted(students, key=lambda s: (order.get(s.status, 3), s.queue_order))


def compute_summary(
    students: Sequence[Student],
    examiners: Sequence[Examiner],
    question_hits: dict[str, int],
    total_time: float,
) -> ExamSummary:
    """Compute end-of-exam rankings and pass/fail verdict (>85% threshold)."""
    passed = [s for s in students if s.status == "Passed"]
    failed = [s for s in students if s.status == "Failed"]

    top_students: list[str] = []
    if passed:
        min_dur = min(s.exam_duration for s in passed)
        top_students = [
            s.name for s in passed if math.isclose(s.exam_duration, min_dur, rel_tol=1e-6, abs_tol=1e-6)
        ]

    expelled_students: list[str] = []
    if failed:
        min_fail_finish = min(s.finish_time for s in failed)
        expelled_students = [
            s.name for s in failed if math.isclose(s.finish_time, min_fail_finish, rel_tol=1e-6, abs_tol=1e-6)
        ]

    active_examiners = [e for e in examiners if e.total_students > 0]
    top_examiners: list[str] = []
    if active_examiners:
        best_rate = min(e.failure_rate for e in active_examiners)
        top_examiners = [
            e.name
            for e in active_examiners
            if math.isclose(e.failure_rate, best_rate, rel_tol=1e-9, abs_tol=1e-9)
        ]

    best_questions: list[str] = []
    if question_hits:
        max_hits = max(question_hits.values())
        if max_hits > 0:
            best_questions = [q for q, hits in question_hits.items() if hits == max_hits]

    total_students = len(students)
    ratio = (len(passed) / total_students) if total_students else 0.0
    return ExamSummary(
        total_time=total_time,
        top_students=top_students,
        top_examiners=top_examiners,
        expelled_students=expelled_students,
        best_questions=best_questions,
        passed_ratio=ratio,
        exam_succeeded=ratio > 0.85,
    )


def format_ascii_table(headers: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    """Render a clean ASCII bordered table."""
    widths = [len(h) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], len(str(cell)))

    sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    header_line = "|" + "|".join(f" {h:<{widths[i]}} " for i, h in enumerate(headers)) + "|"
    body_lines = [
        "|" + "|".join(f" {str(cell):<{widths[i]}} " for i, cell in enumerate(row)) + "|"
        for row in rows
    ]
    return "\n".join([sep, header_line, sep, *body_lines, sep])


def render_live_board(
    students: Sequence[Student],
    examiners: Sequence[Examiner],
    elapsed: float,
) -> str:
    """Render the live console dashboard during the exam."""
    ordered = sort_students(students)
    student_table = format_ascii_table(
        ("Student", "Status"),
        [(s.name, s.status) for s in ordered],
    )
    examiner_table = format_ascii_table(
        ("Examiner", "Current student", "Total students", "Failed", "Work time"),
        [
            (e.name, e.current_student, str(e.total_students), str(e.failed_students), f"{e.work_time:.2f}")
            for e in examiners
        ],
    )
    in_queue = sum(1 for s in students if s.status == "In queue")
    return (
        f"{student_table}\n\n"
        f"{examiner_table}\n\n"
        f"Remaining in queue: {in_queue} out of {len(students)}\n"
        f"Time since exam started: {elapsed:.2f}"
    )


def render_final_report(
    students: Sequence[Student],
    examiners: Sequence[Examiner],
    summary: ExamSummary,
) -> str:
    """Render the post-exam tables and analytics summary."""
    ordered = sort_students(students)
    student_table = format_ascii_table(
        ("Student", "Status"),
        [(s.name, s.status) for s in ordered],
    )
    examiner_table = format_ascii_table(
        ("Examiner", "Total students", "Failed", "Work time"),
        [
            (e.name, str(e.total_students), str(e.failed_students), f"{e.work_time:.2f}")
            for e in examiners
        ],
    )
    verdict = "Exam passed" if summary.exam_succeeded else "Exam failed"
    return (
        f"{student_table}\n\n"
        f"{examiner_table}\n\n"
        f"Time from exam start to finish: {summary.total_time:.2f}\n"
        f"Top-performing students: {', '.join(summary.top_students) or '-'}\n"
        f"Top examiners: {', '.join(summary.top_examiners) or '-'}\n"
        f"Students to be expelled: {', '.join(summary.expelled_students) or '-'}\n"
        f"Best questions: {', '.join(summary.best_questions) or '-'}\n"
        f"Result: {verdict}"
    )
