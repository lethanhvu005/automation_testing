"""Independent UI cart per outline example; same arithmetic on PROD and BUGGY."""
import pytest
from playwright.sync_api import expect
from pytest_bdd import given, parsers, scenarios, then, when

from pages.cart_page import CartPage
from pages.home_page import HomePage

pytestmark = [pytest.mark.bdd, pytest.mark.ui, pytest.mark.regression]
scenarios('cart_quantity.feature')


@given('a private cart with one available product', target_fixture='private_cart')
def private_cart(mutable_logged_in_page, base_url, route_prefix):
    """Precondition: private API-registered user in an isolated context and an available catalog product."""
    home = HomePage(mutable_logged_in_page, base_url, route_prefix).open()
    ids = {str(item['id']) for item in home.last_products if not item.get('is_rental')
           and item.get('in_stock', True) and item.get('stock', 99) >= 3}
    selected = next((item for item in home.read_products() if item.product_id in ids), None)
    assert selected is not None, 'Cart quantity scenario requires stock >= 3'
    product = home.open_product(selected.name).add_to_cart()
    expect(product.cart_quantity).to_have_text('1')
    cart = CartPage(mutable_logged_in_page, base_url, route_prefix).open_cart()
    return cart, selected


@when(parsers.parse('the customer changes its quantity to {quantity:d}'))
def change_quantity(private_cart, quantity):
    cart, product = private_cart
    cart.update_quantity(product.name, quantity)


@then(parsers.parse('its quantity is {quantity:d} and both totals equal unit price times quantity'))
def verify_totals(private_cart, quantity):
    cart, product = private_cart
    assert len(cart.get_cart_items()) == 1
    assert cart.get_item_quantity(product.name) == quantity
    assert cart.get_item_unit_price(product.name) == product.price
    assert cart.get_item_subtotal(product.name) == product.price * quantity
    assert cart.get_cart_total() == product.price * quantity
