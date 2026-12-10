"""Footer locators and real popup navigation, without business assertions."""
from playwright.sync_api import Page


class Footer:
    """Compose with any Toolshop page; environment routing belongs to BasePage."""

    def __init__(self, page: Page):
        self.page = page
        # The pinned BUGGY Docker image has the older app-footer > div markup.
        # Scope its exact accessible link name; never fall back to a page-wide URL match.
        legacy_link = page.get_by_role('link', name='GitHub repo', exact=True)
        legacy_root = page.locator('app-footer > div').filter(has=legacy_link)
        self.root = page.get_by_role('contentinfo').or_(legacy_root)
        self.github_link = self.root.get_by_test_id('footer-learn-github').or_(
            self.root.get_by_role('link', name='GitHub repo', exact=True))

    def open_github(self) -> Page:
        """Click the real link, capture its popup and return the new page."""
        with self.page.expect_popup() as event:
            self.github_link.click()
        popup = event.value
        popup.wait_for_load_state('domcontentloaded')
        return popup
