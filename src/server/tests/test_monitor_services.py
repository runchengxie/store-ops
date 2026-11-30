"""Installed systemd units are distinct from missing or stopped units."""
import subprocess

import pytest

from app.core import proc
from app.routers import monitor


@pytest.fixture
def linux(monkeypatch):
    monkeypatch.setattr(monitor, "_WINDOWS", False)
    monkeypatch.delenv("IVYEA_OPS_MONITOR_SERVICES", raising=False)


def test_only_installed_units_are_shown_in_one_query(linux, monkeypatch):
    calls = []

    def query(cmd, **kwargs):
        calls.append((cmd, kwargs))
        return subprocess.CompletedProcess(cmd, 0, stdout=(
            "Id=warp-svc.service\nLoadState=loaded\nActiveState=inactive\n\n"
            "Id=ivyea-ops.service\nLoadState=loaded\nActiveState=active\n\n"
            "Id=nginx.service\nLoadState=not-found\nActiveState=inactive\n"
            "\nId=ivyea-agent.service\nLoadState=masked\nActiveState=inactive\n"
        ), stderr="")

    monkeypatch.setattr(proc, "run", query)
    rows = monitor.services("admin")
    assert [r.name for r in rows] == ["ivyea-ops", "ivyea-agent", "warp-svc"]
    assert rows[0].active and rows[0].category == "critical"
    assert not rows[1].active and rows[1].category == "critical"
    assert rows[1].sub_state == "masked"
    assert not rows[2].active and rows[2].sub_state == "inactive"
    assert len(calls) == 1
    assert calls[0][0][:2] == ["systemctl", "show"]
    assert calls[0][1]["audit"] is False


def test_custom_units_are_validated_and_deduplicated(linux, monkeypatch):
    monkeypatch.setenv("IVYEA_OPS_MONITOR_SERVICES", "redis, redis,nginx,bad name,;rm,-bad,queue@worker")
    names = monitor._candidate_services()
    assert names.count("redis") == names.count("nginx") == 1
    assert "queue@worker" in names
    assert not {"bad name", ";rm", "-bad"}.intersection(names)
    assert "ivyea-ops" in names and "ivyea-agent" in names
    assert "IvyeaOps" not in names


def test_windows_does_not_query_systemd(monkeypatch):
    monkeypatch.setattr(monitor, "_WINDOWS", True)
    monkeypatch.setattr(proc, "run", lambda *_a, **_k: pytest.fail("systemd called on Windows"))
    assert monitor.services("admin") == []


def test_unavailable_systemctl_returns_empty(linux, monkeypatch, caplog):
    def unavailable(*_a, **_k):
        raise FileNotFoundError("systemctl")

    monkeypatch.setattr(proc, "run", unavailable)
    assert monitor.services("admin") == []
    assert "systemctl" in caplog.text
