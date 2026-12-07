"""Browser-level acceptance check of the shared test ID configuration."""
import pytest
from playwright.sync_api import expect


pytestmark = pytest.mark.regression


@pytest.mark.smoke
def test_playwright_data_test_attribute_targets_expected_element(new_context):
    """Goal: select data-test. Precondition: autouse config. Expected: correct target in fresh contexts."""
    html = """
        <button data-test="fixture-probe">Configured attribute</button>
        <button data-testid="fixture-probe">Default attribute</button>
    """
    for _ in range(2):
        page = new_context().new_page()
        page.set_content(html)
        target = page.get_by_test_id('fixture-probe')

        expect(target).to_have_count(1)
        expect(target).to_have_text('Configured attribute')
