"""Shared navigation for Page Objects, using the project's environment configuration."""
from typing import Self
from urllib.parse import urlsplit

from playwright.sync_api import Page


class BasePage:
    """Keep browser actions separate from assertions in tests."""

    def __init__(self, page: Page, base_url: str, route_prefix: str = ''):
        self.page = page
        self.base_url = base_url.rstrip('/')
        self.route_prefix = route_prefix

    def url_for(self, path: str = '/') -> str:
        """Resolve an app-relative path for regular or hash-based routing."""
        parts = urlsplit(path)
        if parts.scheme or parts.netloc or parts.fragment:
            raise ValueError(
                'Use an app-relative path without a fragment; '
                'BASE_URL and ROUTE_PREFIX configure the destination'
            )
        return f"{self.base_url}{self.route_prefix}/{path.lstrip('/')}"

    def open(self, path: str = '/') -> Self:
        """Navigate without waiting for background network traffic to stop."""
        self.page.goto(self.url_for(path), wait_until='domcontentloaded')
        return self

    def reload(self) -> Self:
        """Reload the current page; tests assert its resulting state."""
        self.page.reload(wait_until='domcontentloaded')
        return self

    def go_back(self) -> Self:
        """Return to the previous history entry without asserting a destination."""
        self.page.go_back(wait_until='domcontentloaded')
        return self
