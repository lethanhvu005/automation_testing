"""Keep the same navigation contract across public and pinned Docker footer markup."""
import pytest
from playwright.sync_api import expect

from pages.components.footer import Footer

pytestmark = pytest.mark.regression


@pytest.mark.parametrize('markup', [
    '<app-footer><footer><a data-test="footer-learn-github" href="/repo" target="_blank">GitHub</a></footer></app-footer>',
    '<app-footer><div><p><a href="/repo" target="_blank">GitHub repo</a></p></div></app-footer>',
], ids=['public', 'docker'])
def test_footer_locators_stay_scoped_to_component(page, markup):
    """Goal: support both DOMs. Precondition: duplicate link outside footer. Expected: one scoped target."""
    page.set_content('<nav><a href="/wrong">GitHub repo</a></nav>' + markup)
    footer = Footer(page)
    expect(footer.root).to_have_count(1)
    expect(footer.root).to_be_visible()
    expect(footer.github_link).to_have_count(1)
    expect(footer.github_link).to_have_attribute('href', '/repo')
    expect(footer.github_link).to_have_attribute('target', '_blank')
