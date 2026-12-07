"""Checks that reporting retains diagnostics without authentication values."""
import base64
import json
import zipfile

import pytest

from report_security import redact_text, redact_trace, remember_secret


pytestmark = pytest.mark.regression


def test_report_redacts_password_and_dynamic_jwt():
    """Goal: protect report output. Precondition: password/token in message. Expected: redacted values."""
    password = 'unit-private-password'
    token = 'eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.signature'
    remember_secret(password)
    assert redact_text(f'{password} {token}') == '[REDACTED] [REDACTED]'
    assert redact_text('eyJhbGciOiJIUzI1NiJ9.eyJz...signature') == '[REDACTED]'


def test_trace_redacts_post_data_and_preserves_archive(tmp_path):
    """Goal: keep usable evidence. Precondition: trace with credentials. Expected: masked JSON, intact binary."""
    password = 'trace-private-password'
    remember_secret(password)
    payload = base64.b64encode(json.dumps({'password': password}).encode()).decode()
    path = tmp_path / 'trace.zip'
    with zipfile.ZipFile(path, 'w') as archive:
        archive.writestr('test.trace', json.dumps({'params': {'value': password, 'buffer': payload}}))
        archive.writestr('resources/image.png', b'\x89PNG\xff')
    redact_trace(path)
    with zipfile.ZipFile(path) as archive:
        event = json.loads(archive.read('test.trace'))
        assert event['params']['value'] == '[REDACTED]'
        assert password not in base64.b64decode(event['params']['buffer']).decode()
        assert archive.read('resources/image.png') == b'\x89PNG\xff'
