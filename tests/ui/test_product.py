"""Product detail identity, direct navigation and quantity actions."""
import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage
from pages.product_page import ProductPage

pytestmark = [pytest.mark.ui, pytest.mark.regression]


@pytest.mark.smoke
def test_product_opened_from_catalog_shows_matching_details(page, base_url, route_prefix):
    """Goal: preserve product identity. Precondition: catalogue card. Expected: detail ID/name/price match its snapshot."""
    home = HomePage(page, base_url, route_prefix).open()
    selected = home.read_products()[0]
    product = home.open_product(selected.name)
    details = product.read_details()
    assert (details.product_id, details.name, details.price) == (selected.product_id, selected.name, selected.price)
    assert details.description
    expect(product.quantity).to_have_value('1')


def test_product_open_by_dynamic_id_loads_correct_details(page, base_url, route_prefix):
    """Goal: navigate by dynamic ID. Precondition: product from this environment. Expected: same identity and price."""
    home = HomePage(page, base_url, route_prefix).open()
    selected = home.read_products()[0]
    details = ProductPage(page, base_url, route_prefix).open_by_id(selected.product_id).read_details()
    assert (details.product_id, details.name, details.price) == (selected.product_id, selected.name, selected.price)


def test_product_quantity_buttons_update_selected_quantity(page, base_url, route_prefix):
    """Goal: edit quantity. Precondition: available product. Expected: fill/increase/decrease affect the displayed value."""
    home = HomePage(page, base_url, route_prefix).open()
    available_ids = {str(item['id']) for item in home.last_products
                     if not item.get('is_rental') and item.get('in_stock', True)
                     and item.get('stock', 99) >= 3}
    selected = next((item for item in home.read_products() if item.product_id in available_ids), None)
    assert selected is not None, 'Quantity/cart checks need an available product with stock >= 3'
    product = home.open_product(selected.name)
    product.set_quantity(2).increase_quantity()
    expect(product.quantity).to_have_value('3')
    product.decrease_quantity()
    expect(product.quantity).to_have_value('2')
    assert product.read_details().quantity == 2
