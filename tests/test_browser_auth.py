"""Offline checks for environment binding, cleanup and origin-restricted restoration."""
from dataclasses import replace
import json
from unittest.mock import Mock

import pytest

from browser_auth import AuthState, authenticate_context


pytestmark = pytest.mark.regression


@pytest.mark.parametrize('field,value', [('base_url', 'http://localhost:9010'),
                                        ('api_url', 'http://localhost:9011'),
                                        ('route_prefix', '/#')])
def test_auth_state_rejects_other_environment(settings, tmp_path, field, value):
    """Goal: bind state to config. Precondition: different target. Expected: reject before restoring."""
    state = AuthState(replace(settings, route_prefix=''), tmp_path / 'state.json', tmp_path / 'session.json')
    target = replace(state.environment, **{field: value})
    with pytest.raises(ValueError, match='different environment'):
        state.restore_session(Mock(), target)


def test_auth_state_cleanup_removes_both_files(settings, tmp_path):
    """Goal: remove session data. Precondition: captured files. Expected: both files removed, repeat safe."""
    state = AuthState(settings, tmp_path / 'state.json', tmp_path / 'session.json')
    state.storage_path.write_text('{}')
    state.session_path.write_text('{}')
    state.cleanup()
    state.cleanup()
    assert not state.storage_path.exists()
    assert not state.session_path.exists()


def test_auth_session_restore_only_applies_to_configured_origin(new_context, settings, tmp_path):
    """Goal: restrict session injection. Precondition: BUGGY state. Expected: no token on another origin."""
    config = replace(settings, route_prefix='/#')
    state = AuthState(config, tmp_path / 'state.json', tmp_path / 'session.json')
    state.session_path.write_text(json.dumps({'auth-token': 'origin-probe'}))
    context = new_context()
    # Serve local HTML for both origins; this test makes no public request.
    context.route('**/*', lambda route: route.fulfill(body='<title>Storage probe</title>', content_type='text/html'))
    state.restore_session(context, config)
    page = context.new_page()
    page.goto(config.base_url)
    assert page.evaluate("sessionStorage.getItem('auth-token') === 'origin-probe'")
    page.goto('http://unrelated.invalid')
    assert page.evaluate("sessionStorage.getItem('auth-token')") is None


def test_auth_prod_restore_does_not_inject_session_storage(settings, tmp_path):
    """Goal: keep PROD strategy separate. Precondition: PROD state. Expected: no session init script."""
    config = replace(settings, route_prefix='')
    state = AuthState(config, tmp_path / 'state.json', tmp_path / 'session.json')
    context = Mock()
    state.restore_session(context, config)
    context.add_init_script.assert_not_called()


@pytest.mark.parametrize('route_prefix,storage', [('', 'localStorage'), ('/#', 'sessionStorage')])
def test_authenticate_context_scopes_token_to_configured_origin(new_context, settings, route_prefix, storage):
    """Goal: authenticate mutable context safely. Precondition: PROD/BUGGY config. Expected: origin-only token."""
    config = replace(settings, route_prefix=route_prefix)
    context = new_context()
    context.route('**/*', lambda route: route.fulfill(body='<title>Auth probe</title>', content_type='text/html'))
    authenticate_context(context, config, 'private-token-probe')
    page = context.new_page()
    page.goto(config.base_url)
    assert page.evaluate(f"window.{storage}.getItem('auth-token')") == 'private-token-probe'
    page.goto('http://unrelated.invalid')
    assert page.evaluate(f"window.{storage}.getItem('auth-token')") is None


def test_authenticate_context_rejects_empty_token(settings):
    """Goal: fail fast on bad token. Precondition: blank token. Expected: ValueError before init script."""
    context = Mock()
    with pytest.raises(ValueError, match='non-empty'):
        authenticate_context(context, settings, '   ')
    context.add_init_script.assert_not_called()
