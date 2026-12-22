#!/usr/bin/env python3
"""Unified entry point for Project 07 (Exam Simulator & Async Image Downloader)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parent
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from exercise0.simulator import run_exam_simulation  # noqa: E402
from exercise1.downloader import main as run_downloader_cli  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Project 07 — OOP, Functional, Multiprocessing & Async Paradigms"
    )
    parser.add_argument(
        "mode",
        choices=("exam", "download"),
        nargs="?",
        default="exam",
        help="Run 'exam' (Task 1 simulator) or 'download' (Task 2 async image downloader).",
    )
    parser.add_argument(
        "--speed",
        type=float,
        default=1.0,
        help="Time-scale multiplier for exam simulation (e.g. 0.1 for 10x faster).",
    )
    args = parser.parse_args()

    if args.mode == "exam":
        run_exam_simulation(time_scale=args.speed)
    else:
        run_downloader_cli()


if __name__ == "__main__":
    main()
