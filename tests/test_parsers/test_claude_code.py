"""Tests for the Claude Code JSONL parser."""

from __future__ import annotations

from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent.parent / "fixtures"


def _collect_events(path: Path):
    """Run parser on a fixture file and return only non-None events."""
    from preto.parsers.claude_code import ClaudeCodeParser

    parser = ClaudeCodeParser(log_root=path.parent)
    events = [ev for ev, _ in parser.parse_file(path) if ev is not None]
    return events


class TestBasicSession:
    """Three-turn session: 2 assistant writes, 1 bash command."""

    fixture = FIXTURES / "claude_code_session.jsonl"

    def test_event_count(self):
        events = _collect_events(self.fixture)
        # 3 assistant entries → 3 events
        assert len(events) == 3

    def test_session_id_consistent(self):
        events = _collect_events(self.fixture)
        session_ids = {e.session_id for e in events}
        assert len(session_ids) == 1
        assert "sess-abc123" in session_ids

    def test_turn_numbers_increment(self):
        events = _collect_events(self.fixture)
        turn_numbers = [e.turn_number for e in events]
        assert turn_numbers == [1, 2, 3]

    def test_token_extraction_turn1(self):
        events = _collect_events(self.fixture)
        e = events[0]
        assert e.input_tokens == 150
        assert e.output_tokens == 80
        assert e.cache_read_tokens == 0
        assert e.cache_write_tokens == 0

    def test_cache_tokens_turn2(self):
        events = _collect_events(self.fixture)
        e = events[1]
        assert e.cache_read_tokens == 120
        assert e.cache_write_tokens == 150

    def test_files_written(self):
        events = _collect_events(self.fixture)
        e = events[0]
        assert "/home/user/project/hello.py" in e.files_written

    def test_commands_run(self):
        events = _collect_events(self.fixture)
        e = events[1]
        assert any("python hello.py" in cmd for cmd in e.commands_run)

    def test_model_and_provider(self):
        events = _collect_events(self.fixture)
        for e in events:
            assert e.model == "claude-opus-4-5-20251001"
            assert e.provider == "anthropic"

    def test_source(self):
        events = _collect_events(self.fixture)
        for e in events:
            assert e.source == "daemon"


class TestCompactionSession:
    """Session with compact_boundary system entry."""

    fixture = FIXTURES / "claude_code_compact.jsonl"

    def test_event_count(self):
        events = _collect_events(self.fixture)
        # 2 assistant entries + 1 compaction marker = 3 events
        assert len(events) == 3

    def test_compaction_event(self):
        events = _collect_events(self.fixture)
        compaction_events = [e for e in events if e.is_compaction]
        assert len(compaction_events) == 1
        assert compaction_events[0].pre_compaction_tokens == 12345

    def test_post_compaction_files_read(self):
        events = _collect_events(self.fixture)
        non_compaction = [e for e in events if not e.is_compaction]
        last = non_compaction[-1]
        assert "/home/user/project/main.py" in last.files_read

    def test_high_cache_write_turn1(self):
        events = _collect_events(self.fixture)
        non_compaction = [e for e in events if not e.is_compaction]
        first = non_compaction[0]
        assert first.cache_write_tokens == 7500


class TestIncrementalParsing:
    """Verify that start_offset skips already-processed lines."""

    fixture = FIXTURES / "claude_code_session.jsonl"

    def test_start_from_offset(self):
        from preto.parsers.claude_code import ClaudeCodeParser

        parser = ClaudeCodeParser(log_root=self.fixture.parent)

        # First pass: collect all events and offsets
        all_pairs = list(parser.parse_file(self.fixture))
        non_none = [(ev, off) for ev, off in all_pairs if ev is not None]
        assert len(non_none) == 3

        # Second pass: start from offset after first event
        first_event_offset = non_none[0][1]
        second_pass = [
            ev
            for ev, _ in parser.parse_file(self.fixture, start_offset=first_event_offset)
            if ev is not None
        ]
        # Should see 2 remaining events
        assert len(second_pass) == 2


class TestMalformedInput:
    """Parser should not crash on malformed lines."""

    def test_empty_file(self, tmp_path):
        from preto.parsers.claude_code import ClaudeCodeParser

        f = tmp_path / "empty.jsonl"
        f.write_text("")
        parser = ClaudeCodeParser(log_root=tmp_path)
        events = [ev for ev, _ in parser.parse_file(f) if ev is not None]
        assert events == []

    def test_malformed_json(self, tmp_path):
        from preto.parsers.claude_code import ClaudeCodeParser

        f = tmp_path / "bad.jsonl"
        f.write_text("not json\n{also bad\n")
        parser = ClaudeCodeParser(log_root=tmp_path)
        events = [ev for ev, _ in parser.parse_file(f) if ev is not None]
        assert events == []

    def test_unknown_version_yields_zero_tokens(self, tmp_path):
        """Unknown version → zero-token record, no crash."""
        import json

        from preto.parsers.claude_code import ClaudeCodeParser

        entry = {
            "type": "assistant",
            "uuid": "test-uuid",
            "sessionId": "sess-unknown",
            "timestamp": "2026-04-11T09:00:00Z",
            "version": "99.0.0",  # Unknown
            "message": {
                "role": "assistant",
                "model": "claude-opus-4-5-20251001",
                "usage": {"input_tokens": 999, "output_tokens": 999},
                "content": [],
            },
        }
        f = tmp_path / "unknown_version.jsonl"
        f.write_text(json.dumps(entry) + "\n")
        parser = ClaudeCodeParser(log_root=tmp_path)
        events = [ev for ev, _ in parser.parse_file(f) if ev is not None]
        # Should emit event with zero tokens (not crash)
        assert len(events) == 1
        assert events[0].input_tokens == 0
        assert events[0].output_tokens == 0
