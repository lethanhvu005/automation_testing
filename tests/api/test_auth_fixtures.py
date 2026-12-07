"""Live acceptance tests; identical expectations on PROD and BUGGY."""
import pytest
from api_support import request_json

pytestmark = [pytest.mark.api, pytest.mark.regression]


@pytest.mark.smoke
def test_auth_session_token_returns_own_profile(api, auth_headers, test_user):
    """Goal: authenticate. Precondition: newly registered user. Expected: own profile."""
    __tracebackhide__ = True
    profile = request_json(api, 'GET', '/users/me', 200, headers=auth_headers)
    assert profile['email'] == test_user.email
    assert str(profile['id']) == str(test_user.id)


def test_auth_missing_token_is_unauthorized(api_context):
    """Goal: enforce auth. Precondition: anonymous context. Expected: HTTP 401."""
    response = api_context.get('/users/me')
    try:
        assert response.status == 401
        assert isinstance(response.json(), dict)
    finally:
        response.dispose()


@pytest.mark.parametrize('case', [1, 2])
def test_auth_mutable_user_has_separate_identity(api_context, mutable_user,
                                                mutable_auth_headers, test_user, case):
    """Goal: isolate writes. Precondition: function user. Expected: distinct authenticated identity."""
    __tracebackhide__ = True
    assert mutable_user.email != test_user.email
    profile = request_json(api_context, 'GET', '/users/me', 200, headers=mutable_auth_headers)
    assert profile['email'] == mutable_user.email
    assert str(profile['id']) == str(mutable_user.id)
