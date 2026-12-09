"""Product-to-cart handoff acceptance; CartPage business checks belong to Vu."""
import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.cart_page import CartPage

pytestmark = [pytest.mark.ui, pytest.mark.regression]


def test_product_add_to_cart_shows_confirmation_and_quantity(page, mutable_user, base_url, route_prefix):
    """Goal: add a product. Precondition: private user/clean cart. Expected: success toast, quantity 2 and correct prices."""
    __tracebackhide__ = True
    login = LoginPage(page, base_url, route_prefix).open_login().login(mutable_user.email, mutable_user.password)
    expect(login.account_title).to_have_text('My account', timeout=30_000)
    home = HomePage(page, base_url, route_prefix).open()
    available_ids = {str(item['id']) for item in home.last_products
                     if not item.get('is_rental') and item.get('in_stock', True)
                     and item.get('stock', 99) >= 3}
    selected = next((item for item in home.read_products() if item.product_id in available_ids), None)
    assert selected is not None, 'Quantity/cart checks need an available product with stock >= 3'
    product = home.open_product(selected.name).add_to_cart(2)
    expect(product.notification).to_have_text('Product added to shopping cart.', timeout=1000)
    expect(product.cart_quantity).to_have_text('2')
    cart = CartPage(page, base_url, route_prefix).open_cart()
    assert cart.get_item_unit_price(selected.name) == selected.price
    assert cart.get_item_quantity(selected.name) == 2
    assert cart.get_item_subtotal(selected.name) == selected.price * 2
    assert cart.get_cart_total() == selected.price * 2
