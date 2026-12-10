"""Capture and restore verified Toolshop browser authentication."""
import json
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import Browser, BrowserContext, expect

from pages.base_page import BasePage
from settings import Settings


def origin_of(url: str) -> str:
    parts = urlsplit(url)
    return f'{parts.scheme}://{parts.netloc}'


def storage_script(origin: str, storage: str, values: dict[str, str]) -> str:
    """Only restore auth on the configured UI origin, including child frames."""
    if storage not in ('localStorage', 'sessionStorage'):
        raise ValueError('Unsupported browser storage')
    return f'''(() => {{
        if (window.location.origin !== {json.dumps(origin)}) return;
        const values = {json.dumps(values)};
        for (const [key, value] of Object.entries(values)) {{
            window.{storage}.setItem(key, value);
        }}
    }})();'''


@dataclass(frozen=True)
class AuthState:
    environment: Settings
    storage_path: Path = field(repr=False)
    session_path: Path = field(repr=False)

    def validate(self, settings: Settings) -> None:
        if self.environment != settings:
            raise ValueError('Authentication state belongs to a different environment')

    def restore_session(self, context: BrowserContext, settings: Settings) -> None:
        __tracebackhide__ = True
        self.validate(settings)
        if settings.route_prefix == '/#':
            values = json.loads(self.session_path.read_text(encoding='utf-8'))
            context.add_init_script(storage_script(origin_of(settings.base_url), 'sessionStorage', values))

    def cleanup(self) -> None:
        self.storage_path.unlink(missing_ok=True)
        self.session_path.unlink(missing_ok=True)


def authenticate_context(context: BrowserContext, settings: Settings, token: str) -> None:
    """Attach an API-issued token to the configured UI origin without sharing session state."""
    __tracebackhide__ = True
    if not isinstance(token, str) or not token.strip():
        raise ValueError('Authentication token must be a non-empty string')
    storage = 'sessionStorage' if settings.route_prefix == '/#' else 'localStorage'
    context.add_init_script(storage_script(origin_of(settings.base_url), storage, {'auth-token': token}))


def capture_auth_state(browser: Browser, context_args: dict, settings: Settings,
                       token: str, directory: Path) -> AuthState:
    """Use the API token mechanism verified against real UI login on both sites."""
    __tracebackhide__ = True
    args = {key: value for key, value in context_args.items()
            if key not in ('storage_state', 'record_video_dir', 'record_video_size')}
    context = browser.new_context(**args)
    state = AuthState(settings, directory / 'storage-state.json', directory / 'session-state.json')
    try:
        authenticate_context(context, settings, token)
        page = context.new_page()
        BasePage(page, settings.base_url, settings.route_prefix).open('/account')
        expect(page.get_by_test_id('page-title')).to_have_text('My account', timeout=30_000)
        # Capture from the initialized application rather than constructing a state file.
        context.storage_state(path=state.storage_path)
        session_values = {}
        if settings.route_prefix == '/#':
            value = page.evaluate("sessionStorage.getItem('auth-token')")
            if value != token:
                raise RuntimeError('Browser session did not retain authentication')
            session_values['auth-token'] = value
        state.session_path.write_text(json.dumps(session_values), encoding='utf-8')
        return state
    except BaseException:
        state.cleanup()
        raise
    finally:
        context.close()
