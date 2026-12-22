"""OOP domain models for the multiparadigm exam simulator."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Person:
    name: str
    gender: str  # Normalized to "M" or "F"


@dataclass
class Student(Person):
    status: str = "In queue"  # "In queue", "Passed", "Failed"
    queue_order: int = 0
    exam_duration: float = 0.0
    finish_time: float = 0.0


@dataclass
class Examiner(Person):
    current_student: str = "-"
    total_students: int = 0
    failed_students: int = 0
    work_time: float = 0.0
    took_lunch: bool = False

    @property
    def failure_rate(self) -> float:
        if self.total_students == 0:
            return float("inf")
        return self.failed_students / self.total_students


@dataclass
class ExamSummary:
    total_time: float
    top_students: list[str] = field(default_factory=list)
    top_examiners: list[str] = field(default_factory=list)
    expelled_students: list[str] = field(default_factory=list)
    best_questions: list[str] = field(default_factory=list)
    passed_ratio: float = 0.0
    exam_succeeded: bool = False
