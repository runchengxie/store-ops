"""Regression coverage for selectively adopted upstream safety fixes."""
import os
from pathlib import Path
import subprocess
import sys

import pytest


@pytest.mark.parametrize("action", ["update", "service-stop", "service-start"])
@pytest.mark.parametrize("as_string", [False, True])
def test_agent_control_commands_are_blocked(tmp_path, action, as_string):
    # A missing executable keeps the pre-fix regression safe to run.
    executable = tmp_path / "ivyea.exe"
    args = [str(executable), "self", action]
    if as_string:
        args = f'"{executable}" self {action}'
    with pytest.raises(RuntimeError, match="Tests must not control IvyeaAgent"):
        subprocess.run(args, check=True, capture_output=True)


def test_agent_address_is_isolated():
    from app.services import ivyea_agent_service

    assert os.environ["IVYEA_AGENT_URL"] == "http://127.0.0.1:9"
    assert ivyea_agent_service.base_url() == "http://127.0.0.1:9"
    assert os.environ["IVYEA_AGENT_AUTO_START"] == "0"


@pytest.mark.parametrize("level", ["DEBUG", "INFO", "ERROR"])
def test_http_client_verbose_urls_are_suppressed(level):
    # Logging configuration is process-wide; exercise it in a child process.
    code = """
import logging
from app.core import obs
obs.configure_logging()
for name in ('httpx', 'httpcore'):
    logger = logging.getLogger(name)
    logger.debug('https://example.invalid/?token=debug-secret')
    logger.info('https://example.invalid/?token=info-secret')
logging.getLogger('ivyea.test').error('application-error-retained')
"""
    env = {**os.environ, "IVYEA_OPS_LOG_LEVEL": level, "IVYEA_OPS_LOG_FILE": "0"}
    result = subprocess.run(
        [sys.executable, "-c", code], env=env,
        cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, check=True,
    )
    assert "secret" not in result.stderr
    assert "application-error-retained" in result.stderr
