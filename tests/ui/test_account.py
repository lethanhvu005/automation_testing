"""Profile persistence and isolation acceptance for #51 and #57."""
import secrets

import pytest
from playwright.sync_api import expect

from api_support import request_json
from pages.account_page import AccountPage, Profile
from pages.login_page import LoginPage

pytestmark = [pytest.mark.ui, pytest.mark.regression]


def test_account_profile_update_persists_after_reload(
        page, mutable_user, mutable_auth_headers, api_context, auth_headers, test_user,
        base_url, route_prefix):
    """Goal: persist edits. Precondition: private user. Expected: UI/API agree; shared reader unchanged."""
    __tracebackhide__ = True
    other_before = request_json(api_context, 'GET', '/users/me', 200, headers=auth_headers)
    login = LoginPage(page, base_url, route_prefix).open_login()
    login.login(mutable_user.email, mutable_user.password)
    expect(login.account_title).to_have_text('My account', timeout=30_000)
    account = AccountPage(page, base_url, route_prefix).open_account().open_profile()
    expect(account.title).to_have_text('Profile')
    assert account.read_profile().email == mutable_user.email
    expected = Profile('Vu' + secrets.token_hex(4), 'Profile', mutable_user.email, '0912345678')
    account.edit_profile(first_name=expected.first_name, last_name=expected.last_name, phone=expected.phone)
    try:
        response = account.save_profile()
        assert response.status == 200, f'Profile update returned HTTP {response.status}'
        expect(account.result).to_have_text('Your profile is successfully updated!')
        account.reload_profile()
        assert account.read_profile() == expected
        stored = request_json(api_context, 'GET', '/users/me', 200, headers=mutable_auth_headers)
        assert {key: stored[key] for key in ('first_name', 'last_name', 'email', 'phone')} == vars(expected)
        assert str(stored['id']) == str(mutable_user.id)
    finally:
        other_after = request_json(api_context, 'GET', '/users/me', 200, headers=auth_headers)
        assert other_after == other_before
        assert other_after['email'] == test_user.email
