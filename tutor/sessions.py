"""User-scoped conversation session persistence."""

from __future__ import annotations

import base64
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import delete, select

from tutor.database import engine, sessions


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _serialize_display(display: list[dict[str, Any]]) -> list[dict[str, Any]]:
    serialized = []
    for item in display:
        row = dict(item)
        image = row.get("image")
        if isinstance(image, bytes):
            row["image"] = {"__bytes_b64__": base64.b64encode(image).decode("ascii")}
        serialized.append(row)
    return serialized


def _deserialize_display(display: list[dict[str, Any]]) -> list[dict[str, Any]]:
    restored = []
    for item in display:
        row = dict(item)
        image = row.get("image")
        if isinstance(image, dict) and "__bytes_b64__" in image:
            row["image"] = base64.b64decode(image["__bytes_b64__"])
        restored.append(row)
    return restored


def ensure_store(user_id: int) -> str:
    with engine.begin() as conn:
        row = conn.execute(select(sessions.c.id).where(sessions.c.user_id == user_id).order_by(sessions.c.updated_at.desc())).first()
        if row:
            return row.id
        session_id = "session-1"
        conn.execute(sessions.insert().values(id=session_id, user_id=user_id, name="Session 1", messages=[], display=[], updated_at=_utc_now()))
        return session_id


def list_sessions(user_id: int) -> list[dict[str, str]]:
    with engine.connect() as conn:
        rows = conn.execute(select(sessions.c.id, sessions.c.name, sessions.c.updated_at).where(sessions.c.user_id == user_id).order_by(sessions.c.updated_at.desc())).all()
    return [{"id": row.id, "name": row.name, "updated_at": str(row.updated_at)} for row in rows]


def load_session(session_id: str, user_id: int) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    with engine.connect() as conn:
        row = conn.execute(select(sessions).where(sessions.c.id == session_id, sessions.c.user_id == user_id)).first()
    if not row:
        return [], []
    return list(row.messages or []), _deserialize_display(list(row.display or []))


def save_session(session_id: str, messages: list[dict[str, Any]], display: list[dict[str, Any]], user_id: int) -> None:
    with engine.begin() as conn:
        conn.execute(sessions.update().where(sessions.c.id == session_id, sessions.c.user_id == user_id).values(messages=messages, display=_serialize_display(display), updated_at=_utc_now()))


def create_session(user_id: int) -> str:
    existing = list_sessions(user_id)
    n = 1
    used = {row["id"] for row in existing}
    while f"session-{n}" in used:
        n += 1
    session_id = f"session-{n}"
    with engine.begin() as conn:
        conn.execute(sessions.insert().values(id=session_id, user_id=user_id, name=f"Session {n}", messages=[], display=[], updated_at=_utc_now()))
    return session_id


def delete_session(session_id: str, user_id: int) -> str:
    with engine.begin() as conn:
        conn.execute(delete(sessions).where(sessions.c.id == session_id, sessions.c.user_id == user_id))
    remaining = list_sessions(user_id)
    if remaining:
        return remaining[0]["id"]
    return ensure_store(user_id)


def rename_session(session_id: str, name: str, user_id: int) -> None:
    clean = name.strip()[:80]
    if not clean:
        return
    with engine.begin() as conn:
        conn.execute(sessions.update().where(sessions.c.id == session_id, sessions.c.user_id == user_id).values(name=clean, updated_at=_utc_now()))


