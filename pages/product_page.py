"""Product detail actions shared by Phan's catalogue tests and Vu's cart tests."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Self
from urllib.parse import quote, unquote, urlsplit

from playwright.sync_api import Page, Response

from pages.base_page import BasePage


def parse_price(text: str) -> Decimal:
    """Read the English/USD amount shown by Toolshop without float arithmetic."""
    return Decimal(text.replace('$', '').replace(',', '').strip())


def product_id_from_url(url: str) -> str:
    """Read a dynamic product ID from regular or hash-based navigation."""
    parts = urlsplit(url)
    segments = (parts.fragment or parts.path).strip('/').split('/')
    if len(segments) != 2 or segments[0] != 'product' or not segments[1]:
        raise ValueError('Expected a product detail URL')
    return unquote(segments[1])


@dataclass(frozen=True)
class ProductSummary:
    product_id: str
    name: str
    price: Decimal


@dataclass(frozen=True)
class ProductDetails(ProductSummary):
    description: str
    quantity: int


class ProductPage(BasePage):
    _NAME_SELECTOR = '[data-test="product-name"]'
    _PRICE_SELECTOR = '[data-test="unit-price"]'

    def __init__(self, page: Page, base_url: str, route_prefix: str = ''):
        super().__init__(page, base_url, route_prefix)
        self.name = page.get_by_test_id('product-name')
        self.unit_price = page.get_by_test_id('unit-price')
        self.description = page.get_by_test_id('product-description')
        self.quantity = page.get_by_test_id('quantity')
        self.increase_button = page.get_by_test_id('increase-quantity')
        self.decrease_button = page.get_by_test_id('decrease-quantity')
        self.add_to_cart_button = page.get_by_test_id('add-to-cart')
        self.notification = page.get_by_role('alert')
        self.cart_quantity = page.get_by_test_id('cart-quantity')
        self.cart_link = page.get_by_test_id('nav-cart')

    def open_by_id(self, product_id: str | int) -> Self:
        """Open an ID supplied by the current environment, never a fixed fixture ID."""
        encoded = quote(str(product_id), safe='')
        with self.page.expect_response(
            lambda response: urlsplit(response.url).path == '/products/' + encoded
        ) as event:
            super().open('/product/' + encoded)
        return self._wait_for_loaded(event.value)

    def _wait_for_loaded(self, response: Response) -> Self:
        """Wait for DOM bindings to reflect the completed detail response."""
        product = response.json()
        self.unit_price.wait_for(state='visible')
        self.page.wait_for_function(
            """({nameSelector, priceSelector, expected}) => {
                const name = document.querySelector(nameSelector);
                const price = document.querySelector(priceSelector);
                const path = location.hash ? location.hash.slice(1) : location.pathname;
                const id = decodeURIComponent(path.split('/').filter(Boolean).pop() || '');
                return name && price && id === String(expected.id)
                    && name.textContent.trim() === expected.name.trim()
                    && Number(price.textContent.replace(/[$,\\s]/g, '')) === Number(expected.price);
            }""",
            arg={'nameSelector': self._NAME_SELECTOR,
                 'priceSelector': self._PRICE_SELECTOR, 'expected': product},
        )
        return self

    def read_details(self) -> ProductDetails:
        self.unit_price.wait_for(state='visible')
        return ProductDetails(
            product_id_from_url(self.page.url),
            self.name.inner_text().strip(),
            parse_price(self.unit_price.inner_text()),
            self.description.inner_text().strip(),
            int(self.quantity.input_value()),
        )

    def set_quantity(self, quantity: int) -> Self:
        """Respect the rendered input bounds before changing its value."""
        if isinstance(quantity, bool) or not isinstance(quantity, int):
            raise ValueError('Quantity must be an integer')
        minimum = int(self.quantity.get_attribute('min') or 1)
        maximum = self.quantity.get_attribute('max')
        if quantity < minimum or (maximum and quantity > int(maximum)):
            raise ValueError('Quantity is outside the displayed input bounds')
        self.quantity.fill(str(quantity))
        self.quantity.press('Tab')
        return self

    def increase_quantity(self) -> Self:
        self.increase_button.click()
        return self

    def decrease_quantity(self) -> Self:
        self.decrease_button.click()
        return self

    def add_to_cart(self, quantity: int = 1) -> Self:
        """Use a private user or anonymous context; tests verify message and totals."""
        self.set_quantity(quantity)
        # A prior toast can survive navigation; wait for its lifecycle to finish
        # so this call observes its own notification, including repeated adds.
        self.notification.wait_for(state='hidden')
        self.add_to_cart_button.click()
        self.notification.wait_for(state='visible')
        return self
