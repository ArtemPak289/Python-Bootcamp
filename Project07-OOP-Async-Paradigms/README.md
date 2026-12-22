# Project 07 — OOP, Multiprocessing & Async Paradigms

A multiparadigm Python project combining **object-oriented modeling**, **pure functional probability logic**, **multiprocess concurrency**, and **asynchronous I/O** (`asyncio` + `aiohttp`) — built as part of the **School 21** software engineering curriculum.

## Implemented Tasks

### Task 1 — Multiprocess Oral Exam Simulator (`src/exercise0/`)
- **Golden-Ratio Probability Distribution**: Students select words from each question with probabilities partitioned by $\varphi = \frac{1 + \sqrt{5}}{2}$ (front-biased for `M`, end-biased for `F`). Examiners select one or more correct answers using the same distribution with a $1/3$ continuation probability.
- **Mood-Weighted Grading**: $1/8$ bad mood (auto-fail), $1/4$ good mood (auto-pass), $5/8$ neutral (pass if correct answers > wrong answers).
- **True Process-Level Concurrency**: Each examiner runs in an independent `multiprocessing.Process` drawing from a shared student queue, taking a 12–18 s lunch break once 30 s have elapsed.
- **Live & Post-Exam Reporting**: In-place ANSI console tables tracking students (`In queue` -> `Passed` -> `Failed`) and examiners, plus final rankings (fastest passing students, lowest-failure examiners, earliest failing students, best questions, and `> 85%` pass threshold).

### Task 2 — Asynchronous Image Downloader (`src/exercise1/`)
- **Non-Blocking Interactive Prompt**: Immediately prompts for the next URL while previous downloads run concurrently as `asyncio.Task` workers via `aiohttp`.
- **Resilient Error Handling**: Validates writable destination directories before starting, never terminates on bad URLs or HTTP errors, waits for in-flight downloads on empty input, and prints a formatted `Link | Status` ASCII summary table.

## Project Structure

```text
Project07-OOP-Async-Paradigms/
├── data/
│   ├── examiners.txt
│   ├── students.txt
│   └── questions.txt
├── src/
│   ├── main.py
│   ├── exercise0/
│   │   ├── models.py       # OOP entities (Person, Student, Examiner, ExamSummary)
│   │   ├── logic.py        # Functional probability, analytics & ASCII table formatters
│   │   └── simulator.py    # Multiprocess simulation loop & live dashboard
│   └── exercise1/
│       └── downloader.py   # Async image downloader (asyncio + aiohttp)
├── tests/
│   ├── test_exam_simulator.py
│   └── test_image_downloader.py
├── requirements.txt
└── README.md
```

## How to Run

```bash
pip install -r requirements.txt

# Task 1: Run the live exam simulator (use --speed 0.1 for a fast demo)
python3 src/main.py exam
python3 src/main.py exam --speed 0.1

# Task 2: Run the interactive async image downloader
python3 src/main.py download
```

## How to Test

```bash
pytest -q
```
