"""Configuration and API fixtures. Session users are read-only by convention."""
from collections.abc import Iterator
from pathlib import Path
from zipfile import BadZipFile
import pytest
from playwright.sync_api import APIRequestContext, Playwright
from api_support import User, register_user, login_token
from settings import load_settings
from browser_auth import authenticate_context, capture_auth_state
from report_security import redact_text, redact_trace


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item):
    """Sanitize reports after the Playwright plugin has attached its artifacts."""
    outcome = yield
    report = outcome.get_result()
    if report.longrepr:
        report.longrepr = redact_text(str(report.longrepr))
    report.sections = [(name, redact_text(content)) for name, content in report.sections]
    for name, value in report.user_properties:
        if name == 'playwright_trace':
            path = Path(value)
            if not path.is_absolute():
                path = Path(item.config.invocation_params.dir) / path
            try:
                redact_trace(path)
            except (OSError, ValueError, BadZipFile) as error:
                # Never leave an unsanitized trace available for publication.
                path.unlink(missing_ok=True)
                report.outcome = 'failed'
                report.longrepr = 'Unable to sanitize authentication trace; artifact removed: ' + redact_text(str(error))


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


@pytest.fixture(scope='session')
def auth_state(browser, browser_context_args, settings, auth_token, tmp_path_factory):
    """Capture once per worker/browser; temporary paths are unique for every run."""
    __tracebackhide__ = True
    directory = tmp_path_factory.mktemp('toolshop-auth')
    state = capture_auth_state(browser, browser_context_args, settings, auth_token, directory)
    try:
        yield state
    finally:
        state.cleanup()


@pytest.fixture
def authenticated_context_factory(new_context, auth_state, settings):
    """Each call creates a plugin-managed context; anonymous fixtures stay unchanged."""
    def create():
        __tracebackhide__ = True
        auth_state.validate(settings)
        context = new_context(storage_state=str(auth_state.storage_path))
        auth_state.restore_session(context, settings)
        return context
    return create


@pytest.fixture
def authenticated_context(authenticated_context_factory):
    return authenticated_context_factory()


@pytest.fixture
def logged_in_page(authenticated_context):
    return authenticated_context.new_page()


@pytest.fixture
def mutable_context_factory(new_context, api_context, user_factory, settings):
    """Create a plugin-managed context authenticated as a fresh private API user."""
    def create():
        __tracebackhide__ = True
        user = user_factory()
        token = login_token(api_context, user)
        context = new_context()
        authenticate_context(context, settings, token)
        return context, user
    return create


@pytest.fixture
def mutable_logged_in_page(mutable_context_factory):
    """Private authenticated page backed by a unique disposable API user for write tests."""
    context, _user = mutable_context_factory()
    return context.new_page()
