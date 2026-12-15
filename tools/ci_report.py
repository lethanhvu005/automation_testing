"""Record final failures and plugin reruns from all xdist workers."""
import json
import os
from pathlib import Path

import pytest

FAILURES = []
RERUNS = []
TRANSPORT_ERRORS = ('net::ERR_CONNECTION_RESET', 'net::ERR_CONNECTION_CLOSED', 'ECONNRESET',
                    'ConnectionResetError')


def pytest_sessionstart(session):
    FAILURES.clear()
    RERUNS.clear()


def pytest_runtest_logreport(report):
    if report.failed or report.outcome == 'rerun':
        detail = report.longreprtext
        entry = {'nodeid': report.nodeid, 'phase': report.when,
                 'transport': 'AssertionError' not in detail
                 and any(error in detail for error in TRANSPORT_ERRORS)}
        if report.outcome == 'rerun':
            RERUNS.append(dict(entry, attempt=getattr(report, 'rerun', 0) + 1))
        else:
            FAILURES.append(entry)


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    if hasattr(session.config, 'workerinput'):
        return
    # The xdist controller receives rerun reports even though its own item list
    # may be empty. Preserve the fail-on-flaky policy on that controller too.
    if session.config.getoption('fail_on_flaky', default=False) and RERUNS and session.exitstatus == 0:
        session.exitstatus = 7
    destination = os.environ.get('CI_ATTEMPT_REPORT')
    if destination:
        Path(destination).write_text(json.dumps({'exit_code': int(session.exitstatus),
                                                'failures': FAILURES, 'reruns': RERUNS},
                                               indent=2), encoding='utf-8')
