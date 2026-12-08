"""Reject malformed currency instead of silently manufacturing a cart value."""
from decimal import Decimal

import pytest

from pages.cart_page import parse_money

pytestmark = pytest.mark.regression


@pytest.mark.parametrize('text,expected', [
    ('$14.15', '14.15'), ('$1,234.56', '1234.56'), (' 0.00 ', '0.00'),
    ('$00.00', '0.00'),
])
def test_parse_money_preserves_decimal_value(text, expected):
    assert parse_money(text) == Decimal(expected)


@pytest.mark.parametrize('text', ['', '$NaN', '14,15', '$1,23.45', 'free'])
def test_parse_money_rejects_invalid_display(text):
    with pytest.raises(ValueError):
        parse_money(text)
