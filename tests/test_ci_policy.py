"""Regression policy must not retry product assertions or any BUGGY failure."""
from pathlib import Path

import pytest

from tools.run_regression import pytest_command, retry_nodes

pytestmark = pytest.mark.regression


@pytest.mark.parametrize('environment,exit_code,expected', [
    ('prod', 1, ['test_transport']), ('buggy', 1, []), ('prod', 2, []), ('prod', 5, []),
])
def test_retry_only_prod_transport_test_failures(environment, exit_code, expected):
    """Goal: bound retries. Precondition: mixed failures. Expected: only PROD call transport nodes qualify."""
    failures = [{'nodeid': 'test_transport', 'transport': True},
                {'nodeid': 'test_assertion', 'transport': False}]
    assert retry_nodes(environment, exit_code, failures) == expected


def test_attempt_disables_plugin_retries_and_worker_restart(tmp_path):
    """Goal: preserve evidence. Precondition: attempt paths. Expected: no in-place rerun/restart."""
    command = pytest_command('chromium', 2, tmp_path / 'attempt-1', ['tests'])
    assert '--force-reruns=0' in command
    assert '--reruns=0' in command
    assert '--max-worker-restart=0' in command
    assert command[command.index('-n') + 1] == '2'
    assert '--output=' + str(tmp_path / 'attempt-1/artifacts') in command
