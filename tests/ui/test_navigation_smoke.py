"""Live navigation acceptance checks for issue #37."""
import re

import pytest
from playwright.sync_api import expect

from pages.base_page import BasePage


pytestmark = [pytest.mark.ui, pytest.mark.regression]


@pytest.mark.smoke
@pytest.mark.parametrize('path', ['/', '/auth/login'])
def test_navigation_configured_path_opens_toolshop(
        page, base_url, route_prefix, path):
    """Goal: open Toolshop. Precondition: configured live site. Expected: correct URL and app title."""
    app = BasePage(page, base_url, route_prefix).open(path)

    expect(app.page).to_have_url(
        base_url.rstrip('/') + route_prefix + path,
        timeout=30_000,
    )
    expect(app.page).to_have_title(
        re.compile(r'Practice Software Testing', re.IGNORECASE),
        timeout=30_000,
    )
