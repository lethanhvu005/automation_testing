"""Catalogue usability when image requests are deliberately aborted (#57)."""
import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = [pytest.mark.ui, pytest.mark.route, pytest.mark.regression]


def test_catalogue_search_and_details_work_with_images_blocked(page, base_url, route_prefix):
    """Goal: isolate images. Precondition: route before navigation. Expected: aborted images, usable search/detail."""
    blocked = []
    failed_images = []

    def intercept(route):
        if route.request.resource_type == 'image':
            blocked.append(route.request.url)
            route.abort('failed')
        else:
            route.continue_()

    def record_failure(request):
        if request.resource_type == 'image':
            failed_images.append(request.url)

    page.route('**/*', intercept)
    page.on('requestfailed', record_failure)
    try:
        home = HomePage(page, base_url, route_prefix).open()
        products = home.read_products()
        assert products, 'Catalogue must remain readable without images'
        selected = products[0]
        home.search(selected.name)
        expect(home.product_card(selected.name)).to_be_visible()
        detail = home.open_product(selected.name).read_details()
        assert detail.name == selected.name
        assert detail.price == selected.price
        assert detail.product_id == selected.product_id
        assert blocked, 'The route must actually intercept an image request'
        assert set(blocked) & set(failed_images), 'Browser must report an aborted image request'
    finally:
        page.unroute('**/*', intercept)
        page.remove_listener('requestfailed', record_failure)
