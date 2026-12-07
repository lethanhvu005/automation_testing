"""Configuration and API fixtures. Session users are read-only by convention."""
from collections.abc import Iterator
import pytest
from playwright.sync_api import APIRequestContext, Playwright
from api_support import User, register_user, login_token
from settings import load_settings


@pytest.fixture(scope='session', autouse=True)
def configure_playwright(playwright: Playwright) -> None:
    """Use Toolshop's data-test attribute in every browser context."""
    playwright.selectors.set_test_id_attribute('data-test')


@pytest.fixture(scope='session')
def settings():
    return load_settings()


@pytest.fixture(scope='session')
def base_url(settings):
    return settings.base_url


@pytest.fixture(scope='session')
def api_url(settings):
    return settings.api_url


@pytest.fixture(scope='session')
def route_prefix(settings):
    return settings.route_prefix


@pytest.fixture(scope='session')
def api(playwright: Playwright, api_url: str) -> Iterator[APIRequestContext]:
    context = playwright.request.new_context(base_url=api_url,
        extra_http_headers={'Accept': 'application/json'}, timeout=30000)
    try:
        yield context
    finally:
        context.dispose()


@pytest.fixture
def api_context(playwright: Playwright, api_url: str) -> Iterator[APIRequestContext]:
    context = playwright.request.new_context(base_url=api_url,
        extra_http_headers={'Accept': 'application/json'}, timeout=30000)
    try:
        yield context
    finally:
        context.dispose()


@pytest.fixture(scope='session')
def test_user(api, route_prefix) -> User:
    """One newly registered read-only user per pytest worker."""
    return register_user(api, route_prefix)


@pytest.fixture(scope='session')
def auth_token(api, test_user) -> str:
    return login_token(api, test_user)


@pytest.fixture(scope='session')
def auth_headers(auth_token) -> dict[str, str]:
    return {'Authorization': f'Bearer {auth_token}'}


@pytest.fixture
def user_factory(api_context, route_prefix):
    """Each call creates a unique user, exclusively for this test."""
    return lambda: register_user(api_context, route_prefix)


@pytest.fixture
def mutable_user(user_factory) -> User:
    return user_factory()


@pytest.fixture
def mutable_auth_headers(api_context, mutable_user) -> dict[str, str]:
    __tracebackhide__ = True
    return {'Authorization': f'Bearer {login_token(api_context, mutable_user)}'}
