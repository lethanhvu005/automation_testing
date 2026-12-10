"""An empty catalogue is fulfilled at the configured API and verified through HomePage."""
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect

from api_support import request_json
from pages.home_page import HomePage

pytestmark = [pytest.mark.ui, pytest.mark.route, pytest.mark.regression]


def test_catalogue_mocked_empty_response_shows_empty_state_and_recovers(
        page, api_context, api_url, base_url, route_prefix):
    """Goal: handle empty catalogue. Precondition: route before navigation. Expected: empty UI, then live recovery."""
    catalogue = request_json(api_context, 'GET', '/products', 200)
    assert catalogue['data'], 'Live catalogue is the positive control for this mock'
    empty = dict(catalogue, data=[], current_page=1, last_page=1, total=0, **{'from': None, 'to': None})
    api = urlsplit(api_url)
    endpoint = api.path.rstrip('/') + '/products'
    pattern = api_url.rstrip('/') + '/products*'
    intercepted = []

    def fulfill_empty(route):
        url = urlsplit(route.request.url)
        if ((url.scheme, url.netloc, url.path) == (api.scheme, api.netloc, endpoint)
                and route.request.method in ('GET', 'QUERY')):
            intercepted.append(route.request.method)
            route.fulfill(status=200, content_type='application/json', json=empty)
        else:
            route.continue_()

    page.route(pattern, fulfill_empty)
    try:
        home = HomePage(page, base_url, route_prefix).open()
        assert intercepted, 'The configured catalogue endpoint must actually be mocked'
        assert home.last_products == ()
        expect(home.product_names).to_have_count(0)
        expect(home.no_results).to_have_text('There are no products found.')
        expect(home.search_box).to_be_visible()
    finally:
        page.unroute(pattern, fulfill_empty)
    home.open()
    assert home.read_products(), 'Removing the route must restore the real catalogue'
    expect(home.no_results).not_to_be_visible()
