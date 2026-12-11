#!/usr/bin/env python3
"""Smoke tests for session persistence behavior."""

from __future__ import annotations

from tutor import sessions


def main() -> None:
    # Back up any existing sessions file so the test is non-destructive.
    original = sessions.SESSIONS_FILE
    backup = original.with_suffix(".json.bak")
    if original.exists():
        backup.write_text(original.read_text(encoding="utf-8"), encoding="utf-8")

    try:
        if original.exists():
            original.unlink()

        s1 = sessions.ensure_store()
        assert s1 == "session-1"
        assert sessions.list_sessions()[0]["id"] == "session-1"

        sessions.save_session(
            s1,
            messages=[{"role": "user", "content": "hello"}],
            display=[{"role": "user", "text": "hello", "image": None}],
        )

        loaded_messages, loaded_display = sessions.load_session(s1)
        assert loaded_messages and loaded_messages[0]["content"] == "hello"
        assert loaded_display and loaded_display[0]["text"] == "hello"

        s2 = sessions.create_session()
        assert s2 == "session-2"
        sessions.rename_session(s2, "SAT Prep")

        rows = sessions.list_sessions()
        names = {row["id"]: row["name"] for row in rows}
        assert names[s2] == "SAT Prep"

        next_id = sessions.delete_session(s2)
        assert next_id == "session-1"

        print("sessions smoke test passed")
    finally:
        if backup.exists():
            original.write_text(backup.read_text(encoding="utf-8"), encoding="utf-8")
            backup.unlink()
        elif original.exists():
            original.unlink()


if __name__ == "__main__":
    main()


