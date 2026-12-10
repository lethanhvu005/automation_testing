"""Phan's negative registration and Bearer identity contracts."""
import pytest

from api_support import login_token, request_json

pytestmark = [pytest.mark.api, pytest.mark.regression]


def test_users_registration_missing_fields_returns_422_validation(api_context):
    """Goal: reject incomplete registration. Precondition: empty payload. Expected: 422 and required-field errors."""
    errors = request_json(api_context, 'POST', '/users/register', 422, data={})
    for field in ('first_name', 'last_name', 'email', 'password'):
        messages = errors[field]
        assert isinstance(messages, list) and messages, field
        assert all(isinstance(message, str) and message.strip() for message in messages), field
        assert any('required' in message.casefold() for message in messages), field
    assert 'id' not in errors
    assert 'access_token' not in errors


def test_users_bearer_tokens_return_only_their_own_private_identity(
        api_context, mutable_user, mutable_auth_headers, user_factory):
    """Goal: isolate Bearer identities. Precondition: two private API users. Expected: each token returns its own profile."""
    __tracebackhide__ = True
    other_user = user_factory()
    other_token = login_token(api_context, other_user)
    profiles = [
        request_json(api_context, 'GET', '/users/me', 200, headers=mutable_auth_headers),
        request_json(api_context, 'GET', '/users/me', 200,
                     headers={'Authorization': f'Bearer {other_token}'}),
    ]
    assert mutable_user.email != other_user.email
    assert str(mutable_user.id) != str(other_user.id)
    for profile, user in zip(profiles, (mutable_user, other_user), strict=True):
        assert isinstance(profile['id'], (str, int)) and not isinstance(profile['id'], bool)
        assert str(profile['id']) == str(user.id)
        assert profile['email'] == user.email
        for field in ('email', 'first_name', 'last_name'):
            assert isinstance(profile[field], str) and profile[field].strip(), field
    assert profiles[0]['email'] != profiles[1]['email']
    assert str(profiles[0]['id']) != str(profiles[1]['id'])
