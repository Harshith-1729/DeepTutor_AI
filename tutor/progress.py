"""User-scoped progress tracking for student learning."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import List, Literal

from sqlalchemy import delete, select

from tutor.database import engine, progress


@dataclass
class ProgressRow:
    """A row of progress data for a single concept."""
    concept: str
    correct: int
    attempts: int
    accuracy: float
    verdict: Literal["strong", "improving", "weak", "unproven"]


def record(subject: str, concept: str, correct: bool, user_id: int) -> None:
    now = datetime.now(timezone.utc)
    with engine.begin() as conn:
        row = conn.execute(select(progress).where(progress.c.user_id == user_id, progress.c.subject == subject, progress.c.concept == concept)).first()
        if row:
            conn.execute(progress.update().where(progress.c.id == row.id).values(
                correct=row.correct + int(correct),
                attempts=row.attempts + 1,
                last_updated=now,
            ))
        else:
            conn.execute(progress.insert().values(
                user_id=user_id,
                subject=subject,
                concept=concept,
                correct=int(correct),
                attempts=1,
                last_updated=now,
            ))


def stats(subject: str, user_id: int) -> List[ProgressRow]:
    with engine.connect() as conn:
        rows = conn.execute(select(progress).where(progress.c.user_id == user_id, progress.c.subject == subject)).all()

    result = []
    for row in rows:
        accuracy = row.correct / row.attempts if row.attempts else 0.0
        if row.attempts < 2:
            verdict: Literal["strong", "improving", "weak", "unproven"] = "unproven"
        elif accuracy >= 0.8:
            verdict = "strong"
        elif accuracy < 0.6:
            verdict = "weak"
        else:
            verdict = "improving"
        result.append(ProgressRow(row.concept, row.correct, row.attempts, accuracy, verdict))
    return sorted(result, key=lambda item: item.accuracy)


def weak_concepts(subject: str, user_id: int) -> List[ProgressRow]:
    return [row for row in stats(subject, user_id) if row.verdict == "weak"]


def reset(subject: str, user_id: int) -> None:
    with engine.begin() as conn:
        conn.execute(delete(progress).where(progress.c.user_id == user_id, progress.c.subject == subject))

