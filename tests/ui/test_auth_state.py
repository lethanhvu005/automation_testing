"""Acceptance checks for reusable auth and per-test browser isolation (#53)."""
import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage


pytestmark = [pytest.mark.ui, pytest.mark.regression]


@pytest.mark.parametrize('run', [1, 2])
def test_auth_fresh_test_context_starts_without_previous_changes(logged_in_page, base_url, route_prefix, run):
    """Goal: isolate tests. Precondition: restored session. Expected: account opens, no previous probe."""
    app = LoginPage(logged_in_page, base_url, route_prefix).open('/account')
    expect(app.account_title).to_have_text('My account', timeout=30_000)
    assert logged_in_page.evaluate("localStorage.getItem('isolation-probe')") is None
    assert logged_in_page.evaluate("sessionStorage.getItem('isolation-probe')") is None
    logged_in_page.evaluate("localStorage.setItem('isolation-probe','changed'); sessionStorage.setItem('isolation-probe','changed')")


def test_auth_new_context_restores_session_without_shared_storage(authenticated_context_factory, base_url, route_prefix):
    """Goal: reuse auth. Precondition: two contexts. Expected: changes in one never reach the other."""
    first = authenticated_context_factory()
    second = authenticated_context_factory()
    one = LoginPage(first.new_page(), base_url, route_prefix).open('/account')
    two = LoginPage(second.new_page(), base_url, route_prefix).open('/account')
    expect(one.account_title).to_have_text('My account', timeout=30_000)
    expect(two.account_title).to_have_text('My account', timeout=30_000)
    one.page.evaluate("localStorage.clear(); sessionStorage.clear()")
    first.close()
    two.reload()
    expect(two.account_title).to_have_text('My account', timeout=30_000)


def test_auth_anonymous_page_remains_unauthenticated(page, logged_in_page, base_url, route_prefix):
    """Goal: separate anonymous sessions. Precondition: auth fixture exists. Expected: login form on anonymous page."""
    authenticated = LoginPage(logged_in_page, base_url, route_prefix).open('/account')
    expect(authenticated.account_title).to_have_text('My account', timeout=30_000)
    anonymous = LoginPage(page, base_url, route_prefix).open('/account')
    expect(anonymous.email).to_be_visible(timeout=30_000)
    expect(anonymous.password).to_be_visible()
    expect(anonymous.account_title).not_to_be_visible()
