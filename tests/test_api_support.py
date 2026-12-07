"""Offline failure-path checks for secret-safe API helpers."""
from unittest.mock import Mock
import pytest
from api_support import User, request_json, login_token


pytestmark = pytest.mark.regression


@pytest.mark.parametrize('status,body', [(500, {}), (200, [])])
def test_api_invalid_response_disposes_without_leaking_body(status, body):
    """Goal: safe failures. Precondition: invalid response. Expected: disposed, no raw secret."""
    response = Mock(status=status)
    response.json.return_value = body
    response.text.return_value = 'sensitive-response'
    api = Mock()
    api.fetch.return_value = response
    with pytest.raises(RuntimeError) as error:
        request_json(api, 'GET', '/users/me', 200)
    assert 'sensitive-response' not in str(error.value)
    response.dispose.assert_called_once()
    response.text.assert_not_called()


def test_auth_invalid_token_is_rejected_without_exposing_password():
    """Goal: validate auth contract. Precondition: empty token. Expected: safe failure."""
    user = User('test@example.com', 'private-value', '123')
    api = Mock()
    api.fetch.return_value.status = 200
    api.fetch.return_value.json.return_value = {'access_token': '', 'token_type': 'Bearer'}
    with pytest.raises(RuntimeError, match='valid Bearer token'):
        login_token(api, user)
    assert user.password not in repr(user)
