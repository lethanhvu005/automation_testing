"""Cart observations and actions; monetary expectations belong to tests."""
from dataclasses import dataclass
from decimal import Decimal
import re
from typing import Self

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


def parse_money(text: str) -> Decimal:
    value = text.strip().removeprefix('$').strip()
    if not re.fullmatch(r'(?:\d+|\d{1,3}(?:,\d{3})+)\.\d{2}', value):
        raise ValueError(f'Unsupported money display: {text!r}')
    return Decimal(value.replace(',', ''))


@dataclass(frozen=True)
class CartItem:
    name: str
    quantity: int
    unit_price: Decimal
    subtotal: Decimal


class CartPage(BasePage):
    _TOTAL_SELECTOR = '[data-test="cart-total"]'

    def __init__(self, page: Page, base_url: str, route_prefix: str = ''):
        super().__init__(page, base_url, route_prefix)
        self.titles = page.get_by_test_id('product-title')
        self.rows = page.get_by_role('row').filter(has=self.titles)
        self.total = page.get_by_test_id('cart-total')
        self.empty_message = page.get_by_text('The cart is empty. Nothing to display.', exact=True)

    def open_cart(self) -> Self:
        super().open('/checkout')
        self.total.or_(self.empty_message).wait_for(state='visible', timeout=15_000)
        return self

    def item_row(self, name: str) -> Locator:
        title = self.page.get_by_test_id('product-title').filter(
            has_text=re.compile(r'^\s*' + re.escape(name) + r'\s*$'))
        return self.rows.filter(has=title)

    def quantity(self, name: str) -> Locator:
        return self.item_row(name).get_by_test_id('product-quantity')

    def subtotal(self, name: str) -> Locator:
        return self.item_row(name).get_by_test_id('line-price')

    def get_item_quantity(self, name: str) -> int:
        return int(self.quantity(name).input_value())

    def get_item_unit_price(self, name: str) -> Decimal:
        return parse_money(self.item_row(name).get_by_test_id('product-price').inner_text())

    def get_item_subtotal(self, name: str) -> Decimal:
        return parse_money(self.subtotal(name).inner_text())

    def get_cart_items(self) -> list[CartItem]:
        names = [text.strip() for text in self.titles.all_inner_texts()]
        return [CartItem(name, self.get_item_quantity(name), self.get_item_unit_price(name),
                         self.get_item_subtotal(name)) for name in names]

    def get_cart_total(self) -> Decimal:
        if self.is_cart_empty():
            return Decimal('0.00')
        return parse_money(self.total.inner_text())

    def _wait_for_total_change(self, previous_total: str) -> None:
        """Re-query the total node on each check so DOM replacement never stalls on a stale handle."""
        self.page.wait_for_function(
            """([selector, previous]) => {
                const element = document.querySelector(selector);
                if (!element) return false;
                const text = element.textContent.trim();
                return text.length > 0 && text !== previous;
            }""",
            arg=[self._TOTAL_SELECTOR, previous_total.strip()],
            timeout=15_000,
        )

    def update_quantity(self, name: str, quantity: int) -> Self:
        if isinstance(quantity, bool) or not isinstance(quantity, int) or not 1 <= quantity <= 99:
            raise ValueError('Quantity must be an integer between 1 and 99')
        if self.get_item_quantity(name) == quantity:
            return self
        previous_total = self.total.inner_text().strip()
        quantity_input = self.quantity(name)
        quantity_input.fill(str(quantity))
        quantity_input.press('Tab')
        # Wait for a rendered change without assuming the new business value or a /carts API.
        self._wait_for_total_change(previous_total)
        return self

    def remove_item(self, name: str) -> Self:
        row = self.item_row(name)
        row.wait_for(state='visible', timeout=15_000)
        remaining_rows = self.rows.count() - 1
        previous_total = self.total.inner_text().strip()
        # The inspected remove anchor has no test ID, accessible name, or href.
        row.locator('a.btn-danger').click()
        row.wait_for(state='hidden', timeout=15_000)
        if remaining_rows == 0:
            self.empty_message.wait_for(state='visible', timeout=15_000)
        else:
            self._wait_for_total_change(previous_total)
        return self

    def is_cart_empty(self) -> bool:
        return self.empty_message.is_visible() and self.rows.count() == 0
