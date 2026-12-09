"""Emit sanitized retry decisions on the controller, including xdist worker reports."""
import json
import os
from pathlib import Path

FAILURES = []
TRANSPORT_ERRORS = ('net::ERR_CONNECTION_RESET', 'net::ERR_CONNECTION_CLOSED', 'ECONNRESET')


def pytest_runtest_logreport(report):
    if report.failed:
        detail = report.longreprtext
        FAILURES.append({'nodeid': report.nodeid, 'phase': report.when,
                         'transport': report.when == 'call' and 'AssertionError' not in detail
                         and any(error in detail for error in TRANSPORT_ERRORS)})


def pytest_sessionfinish(session, exitstatus):
    if hasattr(session.config, 'workerinput'):
        return
    destination = os.environ.get('CI_ATTEMPT_REPORT')
    if destination:
        Path(destination).write_text(json.dumps({'exit_code': int(exitstatus), 'failures': FAILURES},
                                              indent=2), encoding='utf-8')
