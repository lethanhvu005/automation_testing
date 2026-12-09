"""Login UI requirements; expectations do not change between environments (#48)."""
import secrets
import json
from pathlib import Path

import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage


pytestmark = [pytest.mark.ui, pytest.mark.regression]
LOGIN_CASES = json.loads((Path(__file__).resolve().parents[2] / 'data/login_cases.json').read_text(encoding='utf-8'))


def test_login_valid_account_displays_authenticated_identity(page, mutable_user, base_url, route_prefix):
    """Goal: verify login. Precondition: new private user. Expected: account page and correct user name."""
    __tracebackhide__ = True
    login = LoginPage(page, base_url, route_prefix).open_login()
    login.login(mutable_user.email, mutable_user.password)
    expect(login.account_title).to_have_text('My account', timeout=30_000)
    expect(login.user_menu).to_have_text('QA Vu', timeout=10_000)


@pytest.mark.parametrize('case', LOGIN_CASES, ids=lambda case: case['id'])
def test_login_invalid_or_empty_is_rejected(page, base_url, route_prefix, case):
    """Goal: reject JSON cases. Precondition: anonymous user. Expected: exact errors and no account access."""
    login = LoginPage(page, base_url, route_prefix).open_login()
    email = case['email'].format(unique='nonexistent-' + secrets.token_hex(12))
    login.login(email, case['password'])
    errors = {'email': login.email_error, 'password': login.password_error, 'login': login.login_error}
    for field, message in case['expected_errors'].items():
        expect(errors[field]).to_have_text(message, timeout=15_000)
    expect(login.email).to_be_visible()
    login.open('/account')
    expect(login.email).to_be_visible(timeout=15_000)
    expect(login.account_title).not_to_be_visible()
