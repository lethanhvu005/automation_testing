"""Phan's catalogue API contract: dynamic IDs and typed paginated JSON."""
from decimal import Decimal

import pytest

from api_support import request_json

pytestmark = [pytest.mark.api, pytest.mark.regression]


def test_products_catalogue_returns_valid_paginated_json_schema(api_context):
    """Goal: validate catalogue schema. Precondition: seeded API. Expected: typed pagination and unique valid products."""
    body = request_json(api_context, 'GET', '/products', 200)
    for field in ('current_page', 'last_page', 'per_page', 'total'):
        assert type(body[field]) is int, field
    assert body['current_page'] >= 1
    assert body['last_page'] >= body['current_page']
    assert body['per_page'] >= 1
    products = body['data']
    assert isinstance(products, list) and products, 'Seeded catalogue must contain products'
    assert len(products) <= body['per_page']
    assert body['total'] >= len(products)
    ids = []
    for product in products:
        assert isinstance(product, dict)
        identifier = product['id']
        assert isinstance(identifier, (str, int)) and not isinstance(identifier, bool)
        assert str(identifier).strip()
        ids.append(str(identifier))
        for field in ('name', 'description'):
            assert isinstance(product[field], str) and product[field].strip(), field
        assert isinstance(product['price'], (int, float)) and not isinstance(product['price'], bool)
        price = Decimal(str(product['price']))
        assert price.is_finite() and price >= 0
        for field in ('category', 'brand'):
            related = product[field]
            assert isinstance(related, dict)
            assert isinstance(related['id'], (str, int)) and not isinstance(related['id'], bool)
            assert str(related['id']).strip()
            assert isinstance(related['name'], str) and related['name'].strip()
        assert isinstance(product['product_image'], dict)
        image = product['product_image']['file_name']
        assert isinstance(image, str) and image.strip()
    assert len(ids) == len(set(ids)), 'A catalogue page must not repeat a product ID'
