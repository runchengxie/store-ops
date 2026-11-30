"""Usage scanners preserve totals while reading only appended JSONL events."""
import json
import os
from concurrent.futures import ThreadPoolExecutor

import pytest

from app.routers import monitor


def claude(tokens=5):
    return {"message": {"model": "claude-test", "usage": {
        "input_tokens": tokens, "output_tokens": 2, "cache_read_input_tokens": 7,
    }}}


def codex(tokens=5):
    return {"timestamp": "2026-11-30T00:00:00Z", "payload": {
        "type": "token_count", "info": {"total_token_usage": {
            "input_tokens": tokens, "output_tokens": 2, "total_tokens": tokens + 2,
        }},
    }}


@pytest.fixture(params=["claude", "codex"])
def source(request, tmp_path, monkeypatch):
    path = tmp_path / "session.jsonl"
    if request.param == "claude":
        monkeypatch.setattr(monitor, "_claude_projects", lambda: tmp_path)
        return path, claude, lambda: monitor._scan_claude_sessions(0)[0]
    return path, codex, lambda: monitor._read_codex_rollout_usage(str(path))


def test_repeated_scan_does_not_reparse_existing_events(source, monkeypatch):
    path, event, scan = source
    path.write_text(json.dumps(event()) + "\n", encoding="utf-8")
    loads = json.loads
    parsed = []

    def count(raw, *args, **kwargs):
        parsed.append(raw)
        return loads(raw, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(json, "loads", count)
        first = scan()
        second = scan()
    assert first == second
    assert len(parsed) == 1


def test_append_partial_line_and_malformed_events(source):
    path, event, scan = source
    payload = json.dumps(event(10))
    path.write_text(json.dumps(event()) + "\n" + payload[:20], encoding="utf-8")
    assert scan()["input"] == 5
    with path.open("a", encoding="utf-8") as stream:
        stream.write(payload[20:])
    expected = 15 if event is claude else 10
    assert scan()["input"] == expected
    assert scan()["input"] == expected
    with path.open("a", encoding="utf-8") as stream:
        stream.write('\n{"broken":\nnull\n' + json.dumps(event(20)) + "\n")
    assert scan()["input"] == (35 if event is claude else 20)


def test_truncation_and_replacement_reset_usage(source):
    path, event, scan = source
    path.write_text(json.dumps(event(12345)) + "\n", encoding="utf-8")
    assert scan()["input"] == 12345
    path.write_text(json.dumps(event(8)) + "\n", encoding="utf-8")
    assert scan()["input"] == 8
    replacement = path.with_suffix(".new")
    replacement.write_text(json.dumps(event(9)) + "\n", encoding="utf-8")
    replacement.replace(path)
    assert scan()["input"] == 9
    stamp = path.stat().st_mtime_ns
    path.write_text(json.dumps(event(7)) + "\n", encoding="utf-8")
    os.utime(path, ns=(stamp + 1_000_000_000, stamp + 1_000_000_000))
    assert scan()["input"] == 7


def test_parallel_scans_and_returned_mutation_do_not_change_totals(source):
    path, event, scan = source
    path.write_text(json.dumps(event()) + "\n", encoding="utf-8")
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(lambda _: scan(), range(12)))
    assert all(row["input"] == 5 for row in rows)
    rows[0]["input"] = 999
    assert scan()["input"] == 5


def test_claude_keeps_cache_only_events_and_since_filter(tmp_path, monkeypatch):
    monkeypatch.setattr(monitor, "_claude_projects", lambda: tmp_path)
    path = tmp_path / "session.jsonl"
    event = claude(0)
    event["message"]["usage"]["output_tokens"] = 0
    path.write_text(json.dumps(event), encoding="utf-8")
    assert monitor._scan_claude_sessions(0)[0]["cache_read"] == 7
    assert monitor._scan_claude_sessions(path.stat().st_mtime + 1) == []


def test_bad_usage_does_not_partially_update_cached_totals(tmp_path, monkeypatch):
    monkeypatch.setattr(monitor, "_claude_projects", lambda: tmp_path)
    broken = claude(100)
    broken["message"]["usage"]["output_tokens"] = {"invalid": 1}
    (tmp_path / "session.jsonl").write_text(
        json.dumps(broken) + "\n" + json.dumps(claude()) + "\n", encoding="utf-8",
    )
    assert monitor._scan_claude_sessions(0)[0]["input"] == 5


def test_cache_eviction_reloads_without_changing_results(tmp_path):
    from app.services.token_jsonl import JsonlUsageCache
    cache = JsonlUsageCache(max_files=1)
    consumed = []

    def consume(state, event):
        consumed.append(event)
        state["total"] += event["tokens"]

    def initial():
        return {"total": 0}

    for name in ["a", "b", "a"]:
        path = tmp_path / name
        if not path.exists():
            padding = " " * 20 if name == "b" else ""
            path.write_text('{"tokens":5}' + padding + '\n', encoding="utf-8")
        assert cache.read(path, initial, consume) == {"total": 5}
    assert len(consumed) == 3


def test_scans_larger_than_capacity_do_not_evict_every_cached_file(tmp_path):
    from app.services.token_jsonl import JsonlUsageCache
    cache = JsonlUsageCache(max_files=2)
    consumed = []

    def consume(state, event):
        consumed.append(event)
        state["total"] += event["tokens"]

    def initial():
        return {"total": 0}

    paths = [tmp_path / name for name in ("a", "b", "c")]
    for path in paths:
        path.write_text('{"tokens":5}\n', encoding="utf-8")
    for _ in range(2):
        for path in paths:
            assert cache.read(path, initial, consume) == {"total": 5}
    assert len(consumed) == 4


def test_cached_nested_state_is_not_exposed_to_callers(tmp_path):
    from app.services.token_jsonl import JsonlUsageCache
    cache = JsonlUsageCache()
    path = tmp_path / "usage.jsonl"
    path.write_text('{"tokens":5}\n', encoding="utf-8")

    def consume(state, event):
        state["model"]["tokens"] += event["tokens"]

    def initial():
        return {"model": {"tokens": 0}}

    result = cache.read(path, initial, consume)
    result["model"]["tokens"] = 999
    assert cache.read(path, initial, consume)["model"]["tokens"] == 5


def test_archive_consumer_keeps_cache_tokens_without_double_counting(tmp_path, monkeypatch):
    from app.services import token_archive
    root = tmp_path / "sessions"
    root.mkdir()
    path = root / "session.jsonl"
    path.write_text(json.dumps(claude()) + "\n", encoding="utf-8")
    monkeypatch.setattr(monitor, "_claude_projects", lambda: root)
    monkeypatch.setattr(monitor, "_TOKEN_SOURCES", [("Claude Code", monitor._scan_claude)])
    monkeypatch.setattr(token_archive, "DB_PATH", tmp_path / "archive.sqlite3")
    token_archive.archive_run(7)
    token_archive.archive_run(7)
    records = token_archive.load_records(0)
    assert len(records) == 1
    assert (records[0]["input"], records[0]["output"], records[0]["cache_read"]) == (5, 2, 7)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(claude(10)) + "\n")
    token_archive.archive_run(7)
    records = token_archive.load_records(0)
    assert len(records) == 1
    assert (records[0]["input"], records[0]["output"], records[0]["cache_read"]) == (15, 4, 14)
