"""Ivyea session discovery and history must agree with the Agent process."""
import json
from pathlib import Path

import pytest

from app.agents import db, ivyea_driver, repos, synchronizer
from app.services import agent_skills, hermes_config_sync


@pytest.mark.parametrize("custom", [False, True])
def test_ivyea_home_across_readers(tmp_path, monkeypatch, custom):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setenv("AGENTS_DB_PATH", str(tmp_path / "index.db"))
    default = Path.home() / ".ivyea"
    if custom:
        root = tmp_path / "agent data"
        monkeypatch.setenv("IVYEA_HOME", str(root))
        assert ivyea_driver._proc_env()["IVYEA_HOME"] == str(root)
    else:
        monkeypatch.delenv("IVYEA_HOME", raising=False)
        root = default

    assert agent_skills._agent_settings_file() == root / "settings.json"
    assert hermes_config_sync._agent_mcp_file() == root / "mcp.json"
    db.init_db()
    sessions = root / "sessions"
    sessions.mkdir(parents=True)
    record = sessions / "example.json"
    record.write_text(json.dumps({
        "id": "example", "created": 1700000000, "updated": 1700000001,
        "messages": [{"role": "user", "content": "Synthetic question"}],
    }), encoding="utf-8")

    assert synchronizer.synchronize_ivyea() == 1
    assert ivyea_driver.read_history("example")["total"] == 1
    assert synchronizer.index_ivyea_session("example", "Updated title")
    with db.db_conn() as conn:
        row = repos.get_session_by_id(conn, "example")
        assert Path(row["project_path"]) == sessions
        assert Path(row["jsonl_path"]) == record
    if custom:
        assert not default.exists()


def test_setup_uses_agent_data_directory(tmp_path):
    from app.routers.setup import _ivyea_install_shell

    script = _ivyea_install_shell(tmp_path)
    for name in ("knowledge", "models"):
        assert '"${IVYEA_HOME:-$HOME/.ivyea}/' + name + '"' in script
