"""Visible sort labels must agree with the resulting price order."""
import pytest

from pages.home_page import HomePage

pytestmark = [pytest.mark.ui, pytest.mark.regression]


def test_sort_price_low_to_high_returns_ascending_prices(page, base_url, route_prefix):
    """Goal: sort ascending. Precondition: populated home. Expected: increasing prices for the Low-High label."""
    home = HomePage(page, base_url, route_prefix).open().sort_by_label('Price (Low - High)')
    prices = [product.price for product in home.read_products()]
    assert len(set(prices)) > 1, 'Sorting needs multiple distinct prices'
    assert prices == sorted(prices), f'Low-High label returned prices {prices}'
