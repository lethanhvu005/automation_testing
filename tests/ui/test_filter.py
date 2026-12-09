"""Category, dynamic brand and real keyboard price-slider coverage."""
from decimal import Decimal

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = [pytest.mark.ui, pytest.mark.regression]


def test_filter_category_returns_matching_products(page, base_url, route_prefix):
    """Goal: filter category. Precondition: Hammer exists. Expected: nonempty matching products and reversible checkbox."""
    home = HomePage(page, base_url, route_prefix).open().filter_category('Hammer')
    expect(home.category_checkbox('Hammer')).to_be_checked()
    assert home.read_products()
    assert all(product.get('category', {}).get('name') == 'Hammer' for product in home.last_products)
    home.filter_category('Hammer', checked=False)
    expect(home.category_checkbox('Hammer')).not_to_be_checked()
    assert home.read_products()


def test_filter_dynamic_brand_returns_matching_products(page, base_url, route_prefix):
    """Goal: filter brand. Precondition: brand from current data. Expected: nonempty products of the selected brand."""
    home = HomePage(page, base_url, route_prefix).open()
    brand = home.last_products[0]['brand']['name']
    home.filter_brand(brand)
    expect(home.brand_checkbox(brand)).to_be_checked()
    assert home.read_products()
    assert all(product.get('brand', {}).get('name') == brand for product in home.last_products)
    home.filter_brand(brand, checked=False)
    expect(home.brand_checkbox(brand)).not_to_be_checked()


def test_price_slider_selected_range_limits_product_prices(page, base_url, route_prefix):
    """Goal: constrain prices. Precondition: populated home. Expected: real slider 10-20 and all prices within range."""
    home = HomePage(page, base_url, route_prefix).open().set_price_range(10, 20)
    expect(home.price_slider_min).to_have_attribute('aria-valuenow', '10')
    expect(home.price_slider_max).to_have_attribute('aria-valuenow', '20')
    prices = [product.price for product in home.read_products()]
    assert prices, 'The chosen range must contain products'
    assert all(Decimal('10') <= price <= Decimal('20') for price in prices), prices
