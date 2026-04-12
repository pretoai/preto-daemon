"""Tests for the Codex parser — best-effort smoke tests."""

from __future__ import annotations

import json
from pathlib import Path


class TestCodexJSONLParser:
    """Smoke tests for Codex JSONL format (format TBD)."""

    def test_empty_sessions_dir(self, tmp_path):
        from preto.parsers.codex import CodexParser

        parser = CodexParser(log_root=tmp_path)
        assert parser.log_paths() == []

    def test_basic_jsonl_entry(self, tmp_path):
        from preto.parsers.codex import CodexParser

        sessions = tmp_path / "sessions"
        sessions.mkdir()
        entry = {
            "id": "codex-session-1",
            "session_id": "codex-session-1",
            "timestamp": "2026-04-11T10:00:00Z",
            "model": "gpt-4o",
            "input_tokens": 200,
            "output_tokens": 100,
        }
        f = sessions / "session1.jsonl"
        f.write_text(json.dumps(entry) + "\n")

        parser = CodexParser(log_root=tmp_path)
        paths = parser.log_paths()
        assert len(paths) == 1

        events = [ev for ev, _ in parser.parse_file(f) if ev is not None]
        assert len(events) == 1
        assert events[0].input_tokens == 200
        assert events[0].output_tokens == 100
        assert events[0].provider == "openai"

    def test_malformed_jsonl_skipped(self, tmp_path):
        from preto.parsers.codex import CodexParser

        sessions = tmp_path / "sessions"
        sessions.mkdir()
        f = sessions / "bad.jsonl"
        f.write_text("not json\n")
        parser = CodexParser(log_root=tmp_path)
        events = [ev for ev, _ in parser.parse_file(f) if ev is not None]
        assert events == []


class TestCodexSQLiteFallback:
    """SQLite fallback: no crash when DB is absent or schema unknown."""

    def test_missing_sqlite(self, tmp_path):
        from preto.parsers.codex import CodexParser

        parser = CodexParser(log_root=tmp_path)
        # No sessions/ dir and no SQLite → no paths
        assert parser.log_paths() == []

    def test_sqlite_no_sessions_table(self, tmp_path):
        """Parser should not crash when sessions table is missing."""
        import sqlite3

        from preto.parsers.codex import CodexParser

        db_path = tmp_path / "logs_1.sqlite"
        conn = sqlite3.connect(str(db_path))
        conn.execute("CREATE TABLE other (id INTEGER PRIMARY KEY, data TEXT)")
        conn.commit()
        conn.close()

        parser = CodexParser(log_root=tmp_path)
        paths = parser.log_paths()
        assert str(db_path) in [str(p) for p in paths]

        events = [ev for ev, _ in parser.parse_file(db_path) if ev is not None]
        assert events == []  # No sessions table → empty result, no crash
