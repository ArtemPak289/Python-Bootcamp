from __future__ import annotations

import random
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parent.parent
_SRC = _ROOT / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from exercise0.logic import (  # noqa: E402
    PHI,
    compute_summary,
    exam_one_student,
    examiner_correct_words,
    golden_weights,
    normalize_gender,
    read_people,
    read_questions,
    render_final_report,
    render_live_board,
    sort_students,
    student_answer,
)
from exercise0.models import Examiner, Student  # noqa: E402
from exercise0.simulator import run_exam_simulation  # noqa: E402


def test_golden_weights_properties():
    w1 = golden_weights(1)
    assert w1 == pytest.approx([1.0])

    w3 = golden_weights(3)
    assert sum(w3) == pytest.approx(1.0)
    assert w3[0] == pytest.approx(1.0 / PHI)
    assert w3[1] == pytest.approx((1.0 - w3[0]) / PHI)
    assert w3[0] > w3[1] > w3[2] > 0

    with pytest.raises(ValueError):
        golden_weights(0)


def test_gender_normalization_and_bias():
    assert normalize_gender("M") == "M"
    assert normalize_gender("М") == "M"  # Cyrillic compatibility
    assert normalize_gender("F") == "F"
    assert normalize_gender("Ж") == "F"  # Cyrillic compatibility
    with pytest.raises(ValueError):
        normalize_gender("X")

    rng_m = random.Random(42)
    rng_f = random.Random(42)
    q = "There is a table"
    m_picks = [student_answer(q, "M", rng=rng_m) for _ in range(2000)]
    f_picks = [student_answer(q, "F", rng=rng_f) for _ in range(2000)]
    assert m_picks.count("There") > m_picks.count("table")
    assert f_picks.count("table") > f_picks.count("There")


def test_examiner_correct_words_non_empty_subset():
    rng = random.Random(7)
    q = "Solar eclipses affect people"
    words = set(q.split())
    for _ in range(100):
        chosen = examiner_correct_words(q, gender="F", rng=rng)
        assert 1 <= len(chosen) <= len(words)
        assert chosen <= words


def test_read_people_and_questions_skip_blank_lines(tmp_path: Path):
    people_file = tmp_path / "students.txt"
    people_file.write_text("Petr M\n\nVarvara F\n  \nИван М\n", encoding="utf-8")
    assert read_people(people_file) == [("Petr", "M"), ("Varvara", "F"), ("Иван", "M")]

    bad_file = tmp_path / "bad.txt"
    bad_file.write_text("OnlyName\n", encoding="utf-8")
    with pytest.raises(ValueError):
        read_people(bad_file)

    q_file = tmp_path / "questions.txt"
    q_file.write_text("Q1 one two\n\nQ2 three four\n", encoding="utf-8")
    assert read_questions(q_file) == ["Q1 one two", "Q2 three four"]


def test_exam_one_student_duration_and_fields():
    rng = random.Random(123)
    questions = ["A B C", "D E F", "G H I", "J K L"]
    res = exam_one_student("Stepan", "M", questions, examiner_gender="M", rng=rng)
    assert isinstance(res["passed"], bool)
    assert 5.0 <= res["duration"] <= 7.0
    assert len(res["correct_questions"]) <= 3


def test_sort_and_compute_summary():
    students = [
        Student("A", "M", status="Failed", queue_order=0, exam_duration=4.0, finish_time=6.0),
        Student("B", "F", status="Passed", queue_order=1, exam_duration=3.0, finish_time=5.0),
        Student("C", "M", status="In queue", queue_order=2),
        Student("D", "F", status="Passed", queue_order=3, exam_duration=3.0, finish_time=8.0),
        Student("E", "M", status="Failed", queue_order=4, exam_duration=2.0, finish_time=4.0),
    ]
    ordered = sort_students(students)
    assert [s.name for s in ordered] == ["C", "B", "D", "A", "E"]

    examiners = [
        Examiner("Stepan", "M", total_students=2, failed_students=1, work_time=10.0),
        Examiner("Darya", "F", total_students=3, failed_students=1, work_time=12.0),
        Examiner("Idle", "M", total_students=0, failed_students=0, work_time=0.0),
    ]
    summary = compute_summary(
        [s for s in students if s.status != "In queue"],
        examiners,
        {"Q1": 3, "Q2": 3, "Q3": 1},
        total_time=12.5,
    )
    assert summary.top_students == ["B", "D"]
    assert summary.expelled_students == ["E"]
    assert summary.top_examiners == ["Darya"]
    assert summary.best_questions == ["Q1", "Q2"]
    assert summary.exam_succeeded is False  # 2/4 = 50% <= 85%

    live = render_live_board(students, examiners, elapsed=5.5)
    assert "Remaining in queue: 1 out of 5" in live
    report = render_final_report(students, examiners, summary)
    assert "Result: Exam failed" in report


def test_full_multiprocess_simulation():
    students, examiners, summary, report = run_exam_simulation(
        time_scale=0.002,
        lunch_after=5.0,
        render_live=False,
        seed=2026,
    )
    assert len(students) == 7
    assert all(s.status in ("Passed", "Failed") for s in students)
    assert sum(e.total_students for e in examiners) == 7
    assert all(e.current_student == "-" for e in examiners)
    assert summary.total_time >= 0
    assert "Time from exam start to finish:" in report
    assert "Result: Exam " in report
