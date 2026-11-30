"""Transient marker sharing errors must not discard an acknowledged cancel."""
from pathlib import Path

import pytest

from app.services import automation_control
from app.services import supervisor_bridge as bridge

JOB = "a" * 32


@pytest.fixture
def marker(tmp_path, monkeypatch):
    monkeypatch.setattr(bridge.settings, "data_dir", tmp_path)
    bridge.cancel("shop", JOB)
    return bridge._path(JOB).with_suffix(".cancel")


def deny_reads(monkeypatch, marker, failures):
    real_open = Path.open
    attempts = []

    def open_path(path, *args, **kwargs):
        if path == marker:
            attempts.append(path)
            if len(attempts) <= failures:
                raise PermissionError("simulated cancellation marker sharing conflict")
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", open_path)
    return attempts


def test_transient_permission_error_still_observes_cancel(marker, monkeypatch):
    attempts = deny_reads(monkeypatch, marker, 2)
    assert bridge._cancelled("shop", JOB) is True
    assert len(attempts) == 3


def test_permanent_permission_error_is_bounded_and_fails_closed(marker, monkeypatch):
    attempts = deny_reads(monkeypatch, marker, 100)
    with pytest.raises(PermissionError):
        bridge._cancelled("shop", JOB)
    assert len(attempts) == 4


def test_worker_keeps_unknown_on_persistent_marker_error(tmp_path, monkeypatch):
    monkeypatch.setattr(bridge.settings, "data_dir", tmp_path)

    def worker(store, collect):
        bridge.cancel(store, JOB)
        deny_reads(monkeypatch, bridge._path(JOB).with_suffix(".cancel"), 100)
        automation_control.checkpoint()
        pytest.fail("Worker must not continue after unreadable cancellation intent")

    assert bridge.run("shop", JOB, run_fn=worker)["status"] == "unknown"


def test_malformed_marker_is_not_ignored(marker):
    marker.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid cancellation identity"):
        bridge._cancelled("shop", JOB)
