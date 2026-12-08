"""Footer popup acceptance; works independently of catalogue POM issue #38."""
import pytest
from playwright.sync_api import expect

from pages.base_page import BasePage
from pages.components.footer import Footer
from pages.login_page import LoginPage

pytestmark = [pytest.mark.ui, pytest.mark.regression]

EXPECTED_GITHUB_URL = 'https://github.com/testsmith-io/practice-software-testing'


def test_footer_github_opens_new_tab_and_original_remains_usable(
        page, base_url, route_prefix):
    """Goal: open GitHub in a new tab. Precondition: fresh Toolshop page. Expected: correct popup URL and usable original."""
    app = BasePage(page, base_url, route_prefix).open('/')
    footer = Footer(page)
    expect(footer.root).to_be_visible()
    expect(footer.github_link).to_have_attribute('href', EXPECTED_GITHUB_URL)
    expect(footer.github_link).to_have_attribute('target', '_blank')

    popup = footer.open_github()
    try:
        assert popup is not page
        assert popup.opener() is page
        expect(popup).to_have_url(EXPECTED_GITHUB_URL)
        expect(page).to_have_url(app.url_for('/'))
        expect(footer.github_link).to_be_visible()
    finally:
        popup.close()

    assert popup.is_closed()
    assert not page.is_closed()
    login = LoginPage(page, base_url, route_prefix).open_login()
    login.fill_email('footer-navigation@example.com')
    expect(page).to_have_url(app.url_for('/auth/login'))
    expect(login.email).to_have_value('footer-navigation@example.com')
