"""Product-to-cart handoff acceptance; CartPage business checks belong to Vu."""
import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage
from pages.login_page import LoginPage

pytestmark = [pytest.mark.ui, pytest.mark.regression]


def test_product_add_to_cart_shows_confirmation_and_quantity(page, mutable_user, base_url, route_prefix):
    """Goal: hand off product actions. Precondition: private mutable user and clean cart. Expected: success and quantity 2."""
    __tracebackhide__ = True
    login = LoginPage(page, base_url, route_prefix).open_login().login(mutable_user.email, mutable_user.password)
    expect(login.account_title).to_have_text('My account', timeout=30_000)
    home = HomePage(page, base_url, route_prefix).open()
    product = home.open_product(home.read_products()[0].name).add_to_cart(2)
    expect(product.notification).to_have_text('Product added to shopping cart.', timeout=1000)
    expect(product.cart_quantity).to_have_text('2')
