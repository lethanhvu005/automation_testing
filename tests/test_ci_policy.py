"""Contract checks for the CI retry policy, independent of network availability."""
import json
from pathlib import Path
import re
from types import SimpleNamespace

import pytest

from tools import ci_report
from tools.run_regression import ASSERTION_PATTERN, TRANSPORT_PATTERN, pytest_command

pytestmark = pytest.mark.regression


@pytest.mark.parametrize('environment,enabled', [('prod', True), ('buggy', False)])
def test_retry_flags_match_environment(tmp_path, environment, enabled):
    """Goal: bound retries. Precondition: each target. Expected: PROD only retries transport."""
    command = pytest_command(environment, 'chromium', 2, tmp_path / 'attempt-1', ['tests'])
    assert f'--reruns={int(enabled)}' in command
    assert f'--force-reruns={int(enabled)}' in command
    assert ('--fail-on-flaky' in command) == enabled
    assert ('--only-rerun' in command) == enabled
    assert ('--rerun-except' in command) == enabled
    assert '--max-worker-restart=0' in command
    assert command[command.index('-n') + 1] == '2'
    assert '--output=' + str(tmp_path / 'attempt-1/artifacts') in command
    if enabled:
        assert re.search(TRANSPORT_PATTERN, 'Error: Page.goto: net::ERR_CONNECTION_RESET')
        assert re.search(TRANSPORT_PATTERN, 'Error: Page.goto: net::ERR_CONNECTION_CLOSED')
        assert re.search(TRANSPORT_PATTERN, 'ConnectionResetError: [Errno 104] Connection reset by peer')
        assert not re.search(TRANSPORT_PATTERN, 'TimeoutError: 30000ms exceeded')
        assert not re.search(TRANSPORT_PATTERN, 'AssertionError: net::ERR_CONNECTION_RESET')
        assert re.search(ASSERTION_PATTERN, 'AssertionError: expected product total')


@pytest.mark.parametrize('exit_code,expected', [(0, 7), (1, 1), (2, 2)])
def test_controller_records_rerun_without_hiding_failure(tmp_path, monkeypatch, exit_code, expected):
    """Goal: keep flaky outcomes visible. Precondition: worker rerun. Expected: recorded rerun and nonzero exit."""
    monkeypatch.setattr(ci_report, 'FAILURES', [])
    monkeypatch.setattr(ci_report, 'RERUNS', [])
    destination = tmp_path / 'outcomes.json'
    monkeypatch.setenv('CI_ATTEMPT_REPORT', str(destination))
    config = SimpleNamespace(getoption=lambda name, default=False: True)
    session = SimpleNamespace(config=config, exitstatus=exit_code)
    report = SimpleNamespace(failed=False, outcome='rerun', when='call',
                             nodeid='tests/test_probe.py::test_probe',
                             longreprtext='Error: net::ERR_CONNECTION_RESET', rerun=0)
    ci_report.pytest_runtest_logreport(report)
    ci_report.pytest_sessionfinish(session, exit_code)
    result = json.loads(destination.read_text(encoding='utf-8'))
    assert result['exit_code'] == session.exitstatus == expected
    assert result['reruns'] == [{'nodeid': report.nodeid, 'phase': 'call',
                                 'transport': True, 'attempt': 1}]
    assert not result['failures']
