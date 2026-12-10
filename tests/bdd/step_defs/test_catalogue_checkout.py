"""Phan's search-to-cart outline reuses existing POM and private-user fixtures."""
import pytest
from playwright.sync_api import expect
from pytest_bdd import given, parsers, scenario, then, when

from pages.cart_page import CartPage
from pages.home_page import HomePage

pytestmark = [pytest.mark.bdd, pytest.mark.ui, pytest.mark.regression]


@scenario('catalogue_checkout.feature', 'Search product and retain quantity and prices in cart')
def test_catalogue_search_to_private_cart_preserves_quantity_and_prices():
    """Goal: preserve search/cart identity and totals. Precondition: private user. Expected: exact quantity and prices."""


@given('a private API-registered customer opens the catalogue', target_fixture='catalogue_journey')
def catalogue_customer(mutable_logged_in_page, base_url, route_prefix):
    """Each outline example gets a new private API account and plugin-managed browser context."""
    home = HomePage(mutable_logged_in_page, base_url, route_prefix).open()
    return {'page': mutable_logged_in_page, 'home': home}


@when(parsers.parse('the customer searches the catalogue for "{keyword}"'))
def search_catalogue(catalogue_journey, keyword):
    """Use the actual search action and verify the returned names before selecting a product."""
    home = catalogue_journey['home'].search(keyword)
    products = home.read_products()
    assert products, 'Known keyword must return at least one product'
    assert all(keyword.casefold() in product.name.casefold() for product in products)


@when('opens an available matching product')
def open_matching_product(catalogue_journey):
    """Choose an ID from current search results; never depend on fixed IDs or global catalogue counts."""
    home = catalogue_journey['home']
    available_ids = {str(item['id']) for item in home.last_products
                     if not item.get('is_rental') and item.get('in_stock', True)
                     and item.get('stock', 99) >= 3}
    selected = next((item for item in home.read_products() if item.product_id in available_ids), None)
    assert selected is not None, 'Journey requires a matching product with stock >= 3'
    product = home.open_product(selected.name)
    details = product.read_details()
    assert (details.product_id, details.name, details.price) == (
        selected.product_id, selected.name, selected.price)
    catalogue_journey.update(selected=selected, product=product)


@when(parsers.parse('adds {quantity:d} units of that product to the cart'))
def add_matching_product(catalogue_journey, quantity):
    """Add through ProductPage; the final step checks cart business values independently of toast wording."""
    product = catalogue_journey['product'].add_to_cart(quantity)
    expect(product.cart_quantity).to_have_text(str(quantity))


@then(parsers.parse('the private cart contains only that product with {quantity:d} units and matching prices'))
def check_private_cart(catalogue_journey, quantity, base_url, route_prefix):
    """Verify the sole cart row, quantity, unit price, subtotal and total against the selected catalogue product."""
    selected = catalogue_journey['selected']
    cart = CartPage(catalogue_journey['page'], base_url, route_prefix).open_cart()
    items = cart.get_cart_items()
    assert len(items) == 1
    item = items[0]
    assert item.name == selected.name
    assert item.quantity == quantity
    assert item.unit_price == selected.price
    assert item.subtotal == selected.price * quantity
    assert cart.get_cart_total() == selected.price * quantity
