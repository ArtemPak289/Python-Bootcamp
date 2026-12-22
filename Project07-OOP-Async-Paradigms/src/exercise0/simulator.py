"""Multiprocess exam simulation engine and live console renderer."""

from __future__ import annotations

import multiprocessing as mp
import os
import queue
import random
import sys
import time
from pathlib import Path

from exercise0.logic import (
    DATA_DIR,
    compute_summary,
    exam_one_student,
    read_people,
    read_questions,
    render_final_report,
    render_live_board,
)
from exercise0.models import ExamSummary, Examiner, Student


def _examiner_worker(
    examiner_name: str,
    examiner_gender: str,
    questions: list[str],
    student_queue: mp.Queue,
    event_queue: mp.Queue,
    start_monotonic: float,
    time_scale: float,
    lunch_after: float,
    seed: int,
) -> None:
    """Run one examiner in a dedicated process consuming from the shared student queue."""
    rng = random.Random(seed)
    took_lunch = False
    work_time = 0.0

    while True:
        try:
            student_idx, student_name, student_gender = student_queue.get_nowait()
        except queue.Empty:
            break

        event_queue.put(("started", examiner_name, student_name))
        result = exam_one_student(
            examiner_name=examiner_name,
            student_gender=student_gender,
            questions=questions,
            examiner_gender=examiner_gender,
            rng=rng,
        )
        duration = result["duration"]
        if time_scale > 0:
            time.sleep(duration * time_scale)
        work_time += duration
        elapsed = (time.monotonic() - start_monotonic) / time_scale if time_scale > 0 else work_time

        event_queue.put(
            (
                "finished",
                examiner_name,
                student_idx,
                result["passed"],
                duration,
                elapsed,
                work_time,
                result["correct_questions"],
            )
        )

        # Permit one lunch break after lunch_after simulated seconds
        if not took_lunch and elapsed >= lunch_after:
            took_lunch = True
            lunch_duration = rng.uniform(12.0, 18.0)
            event_queue.put(("lunch_start", examiner_name, work_time))
            if time_scale > 0:
                time.sleep(lunch_duration * time_scale)
            event_queue.put(("lunch_end", examiner_name, work_time))

    event_queue.put(("done", examiner_name, work_time))


def _clear_and_print(frame: str, live_ansi: bool) -> None:
    if live_ansi:
        sys.stdout.write("\033[H\033[J" + frame + "\n")
    else:
        sys.stdout.write(frame + "\n")
    sys.stdout.flush()


def run_exam_simulation(
    examiners_path: Path | str | None = None,
    students_path: Path | str | None = None,
    questions_path: Path | str | None = None,
    *,
    time_scale: float = 1.0,
    lunch_after: float = 30.0,
    render_live: bool = True,
    seed: int | None = None,
) -> tuple[list[Student], list[Examiner], ExamSummary, str]:
    """Run the full multiprocess exam simulation and return state + formatted final report."""
    ex_path = Path(examiners_path) if examiners_path else DATA_DIR / "examiners.txt"
    st_path = Path(students_path) if students_path else DATA_DIR / "students.txt"
    q_path = Path(questions_path) if questions_path else DATA_DIR / "questions.txt"

    examiner_pairs = read_people(ex_path)
    student_pairs = read_people(st_path)
    questions = read_questions(q_path)

    if not examiner_pairs:
        raise ValueError("Examiners list must not be empty")
    if not student_pairs:
        raise ValueError("Students list must not be empty")
    if not questions:
        raise ValueError("Questions list must not be empty")

    students = [
        Student(name=name, gender=gender, queue_order=idx)
        for idx, (name, gender) in enumerate(student_pairs)
    ]
    examiners = [Examiner(name=name, gender=gender) for name, gender in examiner_pairs]
    examiner_by_name = {e.name: e for e in examiners}
    question_hits = {q: 0 for q in questions}

    src_dir = str(Path(__file__).resolve().parents[1])
    prev_pythonpath = os.environ.get("PYTHONPATH")
    if prev_pythonpath:
        if src_dir not in prev_pythonpath.split(os.pathsep):
            os.environ["PYTHONPATH"] = src_dir + os.pathsep + prev_pythonpath
    else:
        os.environ["PYTHONPATH"] = src_dir

    ctx = mp.get_context("spawn")
    student_queue: mp.Queue = ctx.Queue()
    event_queue: mp.Queue = ctx.Queue()

    for s in students:
        student_queue.put((s.queue_order, s.name, s.gender))

    base_seed = seed if seed is not None else random.randrange(1 << 30)
    start_mono = time.monotonic()

    processes: list[mp.Process] = []
    for idx, ex in enumerate(examiners):
        proc = ctx.Process(
            target=_examiner_worker,
            args=(
                ex.name,
                ex.gender,
                questions,
                student_queue,
                event_queue,
                start_mono,
                time_scale,
                lunch_after,
                base_seed + idx * 997,
            ),
        )
        proc.start()
        processes.append(proc)

    live_ansi = render_live and sys.stdout.isatty()
    finished_examiners = 0
    last_render = 0.0

    try:
        while finished_examiners < len(examiners):
            try:
                event = event_queue.get(timeout=0.05)
                kind = event[0]
                if kind == "started":
                    _, ex_name, st_name = event
                    examiner_by_name[ex_name].current_student = st_name
                elif kind == "finished":
                    _, ex_name, st_idx, passed, duration, finish_ts, work_time, correct_qs = event
                    st = students[st_idx]
                    st.status = "Passed" if passed else "Failed"
                    st.exam_duration = duration
                    st.finish_time = finish_ts
                    ex = examiner_by_name[ex_name]
                    ex.current_student = "-"
                    ex.total_students += 1
                    if not passed:
                        ex.failed_students += 1
                    ex.work_time = work_time
                    for q in correct_qs:
                        question_hits[q] = question_hits.get(q, 0) + 1
                elif kind in ("lunch_start", "lunch_end"):
                    _, ex_name, work_time = event
                    ex = examiner_by_name[ex_name]
                    ex.current_student = "-"
                    ex.work_time = work_time
                elif kind == "done":
                    _, ex_name, work_time = event
                    ex = examiner_by_name[ex_name]
                    ex.current_student = "-"
                    ex.work_time = work_time
                    finished_examiners += 1
            except queue.Empty:
                pass

            now = time.monotonic()
            if render_live and (now - last_render >= 0.1):
                elapsed_sim = (now - start_mono) / time_scale if time_scale > 0 else max(
                    (e.work_time for e in examiners), default=0.0
                )
                _clear_and_print(render_live_board(students, examiners, elapsed_sim), live_ansi)
                last_render = now
    finally:
        for proc in processes:
            proc.join(timeout=5.0)
            if proc.is_alive():
                proc.terminate()
                proc.join()

    total_time = (
        (time.monotonic() - start_mono) / time_scale
        if time_scale > 0
        else max((e.work_time for e in examiners), default=0.0)
    )
    summary = compute_summary(students, examiners, question_hits, total_time)
    report = render_final_report(students, examiners, summary)
    if render_live:
        _clear_and_print(report, live_ansi)
    return students, examiners, summary, report


def main() -> None:
    run_exam_simulation()


if __name__ == "__main__":
    main()
