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


def test_report_redacts_non_jwt_bearer_token():
    """Goal: mask opaque tokens. Precondition: Bearer header text. Expected: value redacted."""
    assert redact_text('Authorization: Bearer opaque-token-value-12345') == 'Authorization: Bearer [REDACTED]'


def test_trace_redacts_sensitive_fields_headers_cookies_and_multiline_json(tmp_path):
    """Goal: strip server hashes, headers and cookies. Precondition: trace ZIP. Expected: values masked, empty kept."""
    password_hash = 'e182077e2d7cd53a80e1cd56b9f46ced96e8164f5da653533cd30a6df6a6e831'
    multiline_response = json.dumps(
        {'id': 9, 'email': 'qa@example.com', 'password': password_hash, 'access_token': 'opaque-tok'},
        indent=2,
    )
    empty_password_request = json.dumps({'email': 'qa@example.com', 'password': ''})
    network_entry = json.dumps({
        'type': 'resource-snapshot',
        'snapshot': {
            'request': {
                'headers': [
                    {'name': 'Authorization', 'value': 'Bearer opaque-token-abc'},
                    {'name': 'Cookie', 'value': 'session=secret-cookie-123'},
                ],
                'cookies': [{'name': 'session', 'value': 'secret-cookie-123'}],
            },
            'response': {
                'headers': [{'name': 'Set-Cookie', 'value': 'session=new-secret; HttpOnly'}],
            },
        },
    })
    trace_entry = json.dumps({
        'type': 'before',
        'params': {'jsonData': json.dumps({'email': 'qa@example.com', 'password': 'unremembered-password'})},
    })
    path = tmp_path / 'trace-sensitive.zip'
    with zipfile.ZipFile(path, 'w') as archive:
        archive.writestr('resources/user.json', multiline_response)
        archive.writestr('resources/empty.json', empty_password_request)
        archive.writestr('trace.network', network_entry + '\n')
        archive.writestr('trace.trace', trace_entry + '\n')
        archive.writestr('resources/shot.png', b'\x89PNG\r\n')
    redact_trace(path)
    with zipfile.ZipFile(path) as archive:
        user_doc = json.loads(archive.read('resources/user.json'))
        assert user_doc['password'] == '[REDACTED]'
        assert user_doc['access_token'] == '[REDACTED]'
        assert password_hash not in archive.read('resources/user.json').decode('utf-8')
        assert json.loads(archive.read('resources/empty.json'))['password'] == ''
        net = json.loads(archive.read('trace.network'))
        req_headers = {h['name']: h['value'] for h in net['snapshot']['request']['headers']}
        assert req_headers['Authorization'] == 'Bearer [REDACTED]'
        assert req_headers['Cookie'] == '[REDACTED]'
        assert net['snapshot']['request']['cookies'][0]['value'] == '[REDACTED]'
        assert net['snapshot']['response']['headers'][0]['value'] == '[REDACTED]'
        tr = json.loads(archive.read('trace.trace'))
        assert json.loads(tr['params']['jsonData'])['password'] == '[REDACTED]'
        assert archive.read('resources/shot.png') == b'\x89PNG\r\n'
