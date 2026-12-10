"""Offline DOM stability checks for CartPage updates and removals without ElementHandle."""
from decimal import Decimal

import pytest

from pages.cart_page import CartPage

pytestmark = pytest.mark.regression

CART_HTML = """<!doctype html>
<html>
<body>
<div id="cart-root"></div>
<script>
const items = [
  { name: 'Combination Pliers', price: 14.15, quantity: 1 },
  { name: 'Pliers', price: 12.01, quantity: 1 },
];

function render() {
  const root = document.getElementById('cart-root');
  if (items.length === 0) {
    root.innerHTML = '<p>The cart is empty. Nothing to display.</p>';
    return;
  }
  const total = items.reduce((sum, item) => sum + item.price * item.quantity, 0);
  const rows = items.map((item, idx) => `
    <tr>
      <td data-test="product-title">${item.name}</td>
      <td><input data-test="product-quantity" value="${item.quantity}" data-index="${idx}"></td>
      <td data-test="product-price">$${item.price.toFixed(2)}</td>
      <td data-test="line-price">$${(item.price * item.quantity).toFixed(2)}</td>
      <td><a class="btn btn-danger" data-remove="${idx}">x</a></td>
    </tr>`).join('');
  // Replacing root.innerHTML destroys the old [data-test="cart-total"] element on every change.
  root.innerHTML = `<table><tbody>${rows}</tbody><tfoot><tr><td data-test="cart-total">$${total.toFixed(2)}</td></tr></tfoot></table>`;
  root.querySelectorAll('[data-test="product-quantity"]').forEach((input) => {
    input.addEventListener('blur', (event) => {
      const idx = Number(event.target.dataset.index);
      const next = Number(event.target.value);
      setTimeout(() => { items[idx].quantity = next; render(); }, 30);
    });
  });
  root.querySelectorAll('a.btn-danger').forEach((anchor) => {
    anchor.addEventListener('click', (event) => {
      const idx = Number(event.target.dataset.remove);
      const tr = event.target.closest('tr');
      // Hide the row first, then asynchronously swap table/total or empty state.
      tr.remove();
      items.splice(idx, 1);
      setTimeout(() => render(), 40);
    });
  });
}

render();
</script>
</body>
</html>"""


def test_cart_page_handles_replaced_total_element_and_delayed_empty_state(new_context):
    """Goal: verify DOM resilience. Precondition: re-rendered cart DOM. Expected: update/remove succeed without stale handle."""
    context = new_context()
    context.route('http://cart-contract.invalid/**',
                  lambda route: route.fulfill(body=CART_HTML, content_type='text/html'))
    page = context.new_page()
    cart = CartPage(page, 'http://cart-contract.invalid', '').open_cart()

    cart.update_quantity('Combination Pliers', 3)
    assert cart.get_item_quantity('Combination Pliers') == 3
    assert cart.get_cart_total() == Decimal('54.46')

    cart.remove_item('Combination Pliers')
    assert [item.name for item in cart.get_cart_items()] == ['Pliers']
    assert cart.get_cart_total() == Decimal('12.01')

    cart.remove_item('Pliers')
    assert cart.is_cart_empty()
    assert cart.get_cart_items() == []
    assert cart.get_cart_total() == Decimal('0.00')
