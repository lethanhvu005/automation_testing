"""Offline checks of the shared navigation contract."""
from unittest.mock import Mock
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import Page

from pages.base_page import BasePage


pytestmark = pytest.mark.regression


@pytest.mark.parametrize('prefix,path,expected_suffix', [
    ('', '/', '/'),
    ('', 'auth/login', '/auth/login'),
    ('/#', '/', '/#/'),
    ('/#', '/auth/login', '/#/auth/login'),
    ('', '/products?q=pliers', '/products?q=pliers'),
    ('/#', 'products?q=pliers', '/#/products?q=pliers'),
])
def test_navigation_relative_path_uses_configured_routing(
        base_url, prefix, path, expected_suffix):
    """Goal: resolve paths. Precondition: configured origin. Expected: correct regular/hash URL."""
    page = Mock(spec=Page)
    base = BasePage(page, base_url + '/', prefix)

    assert base.open(path) is base
    page.goto.assert_called_once_with(
        base_url.rstrip('/') + expected_suffix,
        wait_until='domcontentloaded',
    )


@pytest.mark.parametrize('path_kind', ['absolute', 'network', 'fragment'])
def test_navigation_external_or_prefixed_path_is_rejected(base_url, path_kind):
    """Goal: protect routing. Precondition: non-app path. Expected: no browser navigation."""
    paths = {
        'absolute': base_url + '/auth/login',
        'network': '//' + urlsplit(base_url).netloc + '/auth/login',
        'fragment': '/#/auth/login',
    }
    page = Mock(spec=Page)
    base = BasePage(page, base_url, '/#')

    with pytest.raises(ValueError, match='app-relative path'):
        base.open(paths[path_kind])
    page.goto.assert_not_called()
