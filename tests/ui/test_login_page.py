"""Login UI requirements; expectations do not change between environments (#48)."""
import secrets

import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage


pytestmark = [pytest.mark.ui, pytest.mark.regression]


def test_login_valid_account_displays_authenticated_identity(page, mutable_user, base_url, route_prefix):
    """Goal: verify login. Precondition: new private user. Expected: account page and correct user name."""
    __tracebackhide__ = True
    login = LoginPage(page, base_url, route_prefix).open_login()
    login.login(mutable_user.email, mutable_user.password)
    expect(login.account_title).to_have_text('My account', timeout=30_000)
    expect(login.user_menu).to_have_text('QA Vu', timeout=10_000)


def test_login_nonexistent_account_is_rejected(page, base_url, route_prefix):
    """Goal: reject invalid login. Precondition: nonexistent email. Expected: error and no account access."""
    login = LoginPage(page, base_url, route_prefix).open_login()
    login.login(f'nonexistent-{secrets.token_hex(12)}@example.com', 'Invalid-Login-123!')
    expect(login.login_error).to_have_text('Invalid email or password', timeout=15_000)
    expect(login.email).to_be_visible()
    login.open('/account')
    expect(login.email).to_be_visible(timeout=15_000)
    expect(login.account_title).not_to_be_visible()


@pytest.mark.parametrize('email,password,missing', [
    ('', 'Unused-Password-123!', 'email'),
    ('unused@example.com', '', 'password'),
    ('', '', 'both'),
], ids=['email-empty', 'password-empty', 'both-empty'])
def test_login_required_fields_show_validation(page, base_url, route_prefix, email, password, missing):
    """Goal: validate required inputs. Precondition: empty fields. Expected: field-specific messages."""
    login = LoginPage(page, base_url, route_prefix).open_login().login(email, password)
    if missing in ('email', 'both'):
        expect(login.email_error).to_have_text('Email is required')
    if missing in ('password', 'both'):
        expect(login.password_error).to_have_text('Password is required')
    expect(login.account_title).not_to_be_visible()
