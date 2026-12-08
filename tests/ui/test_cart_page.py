"""Cart business checks use UI prices and a private browser context per test."""
from decimal import Decimal
import re

import pytest
from playwright.sync_api import expect

from pages.base_page import BasePage
from pages.cart_page import CartPage, parse_money

pytestmark = [pytest.mark.ui, pytest.mark.regression]


@pytest.fixture
def populated_cart(page, api_context, base_url, route_prefix):
    return _populate_cart(page, api_context, base_url, route_prefix)


def _populate_cart(page, api_context, base_url, route_prefix, item_count=2):
    """Temporary UI setup pending ProductPage #38; only catalog reads use the API.

    Anonymous carts are owned by the fresh function-scoped page context, never
    by a shared session account. Product selectors are confined to this helper.
    """
    response = api_context.get('/products')
    try:
        assert response.status == 200, 'Catalog unavailable during cart setup'
        products = response.json()['data']
    finally:
        response.dispose()
    available = [p for p in products if not p.get('is_rental') and p.get('in_stock', True)
                 and p.get('stock', 99) >= 3]
    chosen = list({p['name']: p for p in available}.values())[:item_count]
    assert len(chosen) == item_count, 'Setup needs distinct available catalog products'
    app = BasePage(page, base_url, route_prefix)
    prices = {}
    for count, product in enumerate(chosen, start=1):
        app.open('/product/' + str(product['id']))
        expect(page.get_by_test_id('product-name')).to_have_text(
            re.compile(r'^\s*' + re.escape(product['name']) + r'\s*$'))
        prices[product['name']] = parse_money(page.get_by_test_id('unit-price').inner_text())
        page.get_by_test_id('add-to-cart').click()
        expect(page.get_by_test_id('cart-quantity')).to_have_text(str(count), timeout=15_000)
    return CartPage(page, base_url, route_prefix).open_cart(), prices


def test_cart_reads_items_and_total(populated_cart):
    cart, prices = populated_cart
    items = cart.get_cart_items()
    assert {item.name for item in items} == set(prices)
    assert len(items) == 2
    for item in items:
        assert item.quantity == 1
        assert item.unit_price == prices[item.name]
        assert item.subtotal == prices[item.name]
    assert cart.get_cart_total() == sum(prices.values(), Decimal('0.00'))


def test_cart_updates_only_selected_quantity(populated_cart):
    cart, prices = populated_cart
    changed, unchanged = prices
    cart.update_quantity(changed, 3)
    assert cart.get_item_quantity(changed) == 3
    assert cart.get_item_subtotal(changed) == prices[changed] * 3
    assert cart.get_item_quantity(unchanged) == 1
    assert cart.get_item_subtotal(unchanged) == prices[unchanged]
    assert cart.get_cart_total() == prices[changed] * 3 + prices[unchanged]


def test_cart_removes_selected_item_then_last_item(populated_cart):
    cart, prices = populated_cart
    removed, remaining = prices
    cart.remove_item(removed)
    assert [item.name for item in cart.get_cart_items()] == [remaining]
    assert cart.get_item_quantity(remaining) == 1
    assert cart.get_item_subtotal(remaining) == prices[remaining]
    assert cart.get_cart_total() == prices[remaining]
    cart.remove_item(remaining)
    assert cart.is_cart_empty()
    assert cart.get_cart_items() == []
    assert cart.get_cart_total() == Decimal('0.00')


def test_cart_is_isolated_from_another_context(
        populated_cart, new_context, api_context, base_url, route_prefix):
    cart, prices = populated_cart
    other, other_prices = _populate_cart(
        new_context().new_page(), api_context, base_url, route_prefix, item_count=1)
    assert [item.name for item in other.get_cart_items()] == list(other_prices)
    assert len(other.get_cart_items()) == 1
    assert {item.name for item in cart.get_cart_items()} == set(prices)
    assert len(cart.get_cart_items()) == 2
    assert all(item.quantity == 1 for item in cart.get_cart_items())
