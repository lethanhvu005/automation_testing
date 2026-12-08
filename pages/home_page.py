"""Catalogue actions with response/DOM synchronization for PROD and BUGGY."""
import re
from typing import Callable, Self
from urllib.parse import urlsplit

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage
from pages.product_page import ProductPage, ProductSummary, parse_price, product_id_from_url


class HomePage(BasePage):
    _NAME_SELECTOR = '[data-test="product-name"]'
    _PRICE_SELECTOR = '[data-test="product-price"]'

    def __init__(self, page: Page, base_url: str, route_prefix: str = ''):
        super().__init__(page, base_url, route_prefix)
        self.search_box = page.get_by_test_id('search-query')
        self.search_button = page.get_by_test_id('search-submit')
        self.sort_select = page.get_by_test_id('sort')
        self.product_names = page.get_by_test_id('product-name')
        self.product_prices = page.get_by_test_id('product-price')
        self.product_cards = page.get_by_role('link').filter(has=self.product_names)
        self.no_results = page.get_by_test_id('no-results')
        self.search_completed = page.get_by_test_id('search_completed')
        self.sorting_completed = page.get_by_test_id('sorting_completed')
        self.filter_completed = page.get_by_test_id('filter_completed')
        self.category_filters = page.locator('input[data-test^="category-"]')
        self.brand_filters = page.locator('input[data-test^="brand-"]')
        self.price_slider_min = page.get_by_role('slider', name='ngx-slider', exact=True)
        self.price_slider_max = page.get_by_role('slider', name='ngx-slider-max', exact=True)
        self.last_products: tuple[dict, ...] = ()

    def _update(self, action: Callable[[], object], path: str) -> Self:
        # Match the endpoint, not a fixed HTTP method: PROD uses QUERY, BUGGY GET.
        with self.page.expect_response(
            lambda response: urlsplit(response.url).path.rstrip('/') == path
        ) as event:
            action()
        response = event.value
        body = response.json()
        products = body.get('data') if isinstance(body, dict) else None
        if isinstance(products, list):
            self.last_products = tuple(products)
            self.page.wait_for_function(
                """({nameSelector, priceSelector, expected}) => {
                    const names = Array.from(document.querySelectorAll(nameSelector));
                    const prices = Array.from(document.querySelectorAll(priceSelector));
                    return names.length === expected.length && prices.length === expected.length
                        && names.every((name, index) => {
                            const link = name.closest('a');
                            if (!link) return false;
                            const url = new URL(link.href, location.href);
                            const path = url.hash ? url.hash.slice(1) : url.pathname;
                            const id = decodeURIComponent(path.split('/').filter(Boolean).pop() || '');
                            return id === String(expected[index].id)
                                && name.textContent.trim() === expected[index].name.trim()
                                && Number(prices[index].textContent.replace(/[$,\\s]/g, ''))
                                    === Number(expected[index].price);
                        });
                }""",
                arg={'nameSelector': self._NAME_SELECTOR,
                     'priceSelector': self._PRICE_SELECTOR, 'expected': products},
            )
        else:
            # Error/mocked responses can be inspected by UI tests without a schema assertion here.
            self.last_products = ()
        return self

    def open(self) -> Self:
        """Reload the same home URL so hash routing actually emits a fresh request."""
        def navigate():
            if self.page.url == self.url_for('/'):
                self.reload()
            else:
                super(HomePage, self).open('/')
        return self._update(navigate, '/products')

    def search(self, keyword: str) -> Self:
        self.search_box.fill(keyword)
        return self._update(self.search_button.click, '/products/search')

    def sort_by_label(self, label: str) -> Self:
        """Follow the visible UI label, exposing wrong label/value mappings on BUGGY."""
        return self._update(lambda: self.sort_select.select_option(label=label), '/products')

    def category_checkbox(self, name: str) -> Locator:
        return self.page.get_by_role('checkbox', name=name, exact=True).and_(self.category_filters)

    def brand_checkbox(self, name: str) -> Locator:
        return self.page.get_by_role('checkbox', name=name, exact=True).and_(self.brand_filters)

    def filter_category(self, name: str, checked: bool = True) -> Self:
        checkbox = self.category_checkbox(name)
        if checkbox.is_checked() == checked:
            return self
        return self._update(lambda: checkbox.set_checked(checked), '/products')

    def filter_brand(self, name: str, checked: bool = True) -> Self:
        checkbox = self.brand_checkbox(name)
        if checkbox.is_checked() == checked:
            return self
        return self._update(lambda: checkbox.set_checked(checked), '/products')

    def _move_slider(self, handle: Locator, target: int) -> None:
        minimum = int(handle.get_attribute('aria-valuemin'))
        maximum = int(handle.get_attribute('aria-valuemax'))
        if not minimum <= target <= maximum:
            raise ValueError('Price target is outside the displayed slider bounds')
        page_jump = max(1, (maximum - minimum) // 10)
        use_page_keys = True
        for _ in range((maximum - minimum) * 2 + 2):
            current = int(handle.get_attribute('aria-valuenow'))
            if current == target:
                return
            right = target > current
            large = use_page_keys and abs(target - current) >= page_jump
            key = ('PageUp' if right else 'PageDown') if large else ('ArrowRight' if right else 'ArrowLeft')
            self._update(lambda: handle.press(key), '/products')
            changed = int(handle.get_attribute('aria-valuenow'))
            if changed == current:
                raise RuntimeError('Price slider did not move using the keyboard')
            if (right and changed > target) or (not right and changed < target):
                use_page_keys = False
        raise RuntimeError('Price slider could not reach the requested value')

    def set_price_range(self, minimum: int, maximum: int) -> Self:
        if any(isinstance(value, bool) or not isinstance(value, int) for value in (minimum, maximum)):
            raise ValueError('Price range must use integer slider values')
        if minimum > maximum:
            raise ValueError('Minimum price must not exceed maximum price')
        for handle, target in ((self.price_slider_min, minimum), (self.price_slider_max, maximum)):
            lower = int(handle.get_attribute('aria-valuemin'))
            upper = int(handle.get_attribute('aria-valuemax'))
            if not lower <= target <= upper:
                raise ValueError('Price target is outside the displayed slider bounds')
        current_max = int(self.price_slider_max.get_attribute('aria-valuenow'))
        if minimum > current_max:
            self._move_slider(self.price_slider_max, maximum)
            self._move_slider(self.price_slider_min, minimum)
        else:
            self._move_slider(self.price_slider_min, minimum)
            self._move_slider(self.price_slider_max, maximum)
        return self

    def read_products(self) -> list[ProductSummary]:
        products = []
        for card in self.product_cards.all():
            products.append(ProductSummary(
                product_id_from_url(card.get_attribute('href')),
                card.get_by_test_id('product-name').inner_text().strip(),
                parse_price(card.get_by_test_id('product-price').inner_text()),
            ))
        return products

    def product_card(self, name: str) -> Locator:
        exact_name = self.product_names.filter(
            has_text=re.compile(r'^\s*' + re.escape(name) + r'\s*$')
        )
        return self.product_cards.filter(has=exact_name)

    def open_product(self, name: str) -> ProductPage:
        card = self.product_card(name)
        product_id = product_id_from_url(card.get_attribute('href'))
        with self.page.expect_response(
            lambda response: urlsplit(response.url).path == '/products/' + product_id
        ) as event:
            card.click()
        product = ProductPage(self.page, self.base_url, self.route_prefix)
        return product._wait_for_loaded(event.value)
