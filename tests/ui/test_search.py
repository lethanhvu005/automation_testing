"""Search data and repeat navigation through HomePage (#38, reused by #46)."""
import json
from pathlib import Path

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = [pytest.mark.ui, pytest.mark.regression]
CASES = json.loads((Path(__file__).parents[2] / 'data/search_cases.json').read_text(encoding='utf-8'))


@pytest.mark.parametrize('case', CASES, ids=[case['id'] for case in CASES])
def test_search_keywords_return_expected_results(page, base_url, route_prefix, case):
    """Goal: search correctly. Precondition: fresh catalogue. Expected: matching products or empty message."""
    home = HomePage(page, base_url, route_prefix).open().search(case['keyword'])
    products = home.read_products()
    if case['expected_kind'] == 'found':
        assert products, 'Search must return products for the selected known keyword'
        assert all(case['keyword'].casefold() in p.name.casefold() for p in products)
    else:
        expect(home.product_names).to_have_count(0)
        expect(home.no_results).to_have_text('There are no products found.')


def test_home_reopened_after_search_restores_initial_catalogue(page, base_url, route_prefix):
    """Goal: reopen home safely. Precondition: searched catalogue. Expected: initial products and cleared query."""
    home = HomePage(page, base_url, route_prefix).open()
    initial = home.read_products()
    home.search(CASES[-1]['keyword']).open()
    expect(home.search_box).to_have_value('')
    assert home.read_products() == initial
