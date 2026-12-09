"""Customer API contracts; anonymous authorization is covered in test_auth_fixtures."""
from decimal import Decimal

import pytest

from api_support import login_token, register_user, request_json

pytestmark = [pytest.mark.api, pytest.mark.regression]


def test_customer_product_detail_matches_dynamic_catalogue(api_context):
    """Goal: read a product. Precondition: current catalog. Expected: ID/name/price match its detail."""
    catalog = request_json(api_context, 'GET', '/products', 200)['data']
    assert catalog, 'Catalog must contain at least one product'
    selected = catalog[0]
    detail = request_json(api_context, 'GET', f"/products/{selected['id']}", 200)
    assert str(detail['id']) == str(selected['id'])
    assert detail['name'] == selected['name']
    assert Decimal(str(detail['price'])) == Decimal(str(selected['price']))
    assert isinstance(detail['description'], str) and detail['description'].strip()


def test_customer_registration_creates_usable_private_account(api_context, route_prefix):
    """Goal: register. Precondition: unique email. Expected: HTTP 201, then authenticated own profile."""
    __tracebackhide__ = True
    user = register_user(api_context, route_prefix)  # asserts POST /users/register == 201
    token = login_token(api_context, user)
    profile = request_json(api_context, 'GET', '/users/me', 200,
                           headers={'Authorization': f'Bearer {token}'})
    assert str(profile['id']) == str(user.id)
    assert profile['email'] == user.email
    assert profile['first_name'] == 'QA'
    assert profile['last_name'] == 'Vu'
