"""Toolshop registration adapter and safe authentication helpers."""
import secrets
from dataclasses import dataclass, field
from playwright.sync_api import APIRequestContext, Error
from report_security import remember_secret


@dataclass(frozen=True)
class User:
    email: str
    password: str = field(repr=False)
    id: str | int


def registration_payload(email: str, password: str, route_prefix: str) -> dict:
    common = dict(first_name='QA', last_name='Vu', email=email, password=password,
                  phone='0987654321', dob='1995-01-01')
    if route_prefix == '/#':
        return dict(common, address='Test Street 12', city='Hanoi', state='Hanoi',
                    country='VN', postcode='100000')
    return dict(common, address=dict(street='Test Street', house_number='12',
                city='Hanoi', state='Hanoi', country='VN', postal_code='100000'))


def request_json(api: APIRequestContext, method: str, path: str,
                 expected_status: int, **kwargs) -> dict:
    """Fail without exposing request credentials or raw response bodies."""
    __tracebackhide__ = True
    try:
        response = api.fetch(path, method=method, **kwargs)
    except Error:
        raise RuntimeError(f'{method} {path}: transport failure') from None
    try:
        if response.status != expected_status:
            raise RuntimeError(f'{method} {path}: expected {expected_status}, got {response.status}')
        try:
            body = response.json()
        except (ValueError, Error):
            raise RuntimeError(f'{method} {path}: invalid JSON') from None
        if not isinstance(body, dict):
            raise RuntimeError(f'{method} {path}: expected JSON object')
        return body
    finally:
        response.dispose()


def register_user(api: APIRequestContext, route_prefix: str) -> User:
    __tracebackhide__ = True
    email = f'qa-vu-{secrets.token_hex(12)}@example.com'
    password = 'Aa1!' + secrets.token_urlsafe(24)
    remember_secret(password)
    body = request_json(api, 'POST', '/users/register', 201,
                        data=registration_payload(email, password, route_prefix))
    if not isinstance(body.get('id'), (str, int)) or isinstance(body.get('id'), bool):
        raise RuntimeError('Registration response missing valid user id')
    if body.get('email') != email:
        raise RuntimeError('Registration response does not match created user')
    return User(email, password, body['id'])


def login_token(api: APIRequestContext, user: User) -> str:
    __tracebackhide__ = True
    body = request_json(api, 'POST', '/users/login', 200,
                        data={'email': user.email, 'password': user.password})
    token = body.get('access_token')
    if not isinstance(token, str) or not token.strip() or body.get('token_type', '').lower() != 'bearer':
        raise RuntimeError('Login response missing valid Bearer token')
    remember_secret(token)
    return token
