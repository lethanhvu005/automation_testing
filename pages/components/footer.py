"""Footer locators and real popup navigation, without business assertions."""
from playwright.sync_api import Page


class Footer:
    """Compose with any Toolshop page; environment routing belongs to BasePage."""

    def __init__(self, page: Page):
        self.page = page
        self.root = page.get_by_role('contentinfo')
        self.github_link = self.root.get_by_test_id('footer-learn-github')

    def open_github(self) -> Page:
        """Click the real link, capture its popup and return the new page."""
        with self.page.expect_popup() as event:
            self.github_link.click()
        popup = event.value
        popup.wait_for_load_state('domcontentloaded')
        return popup
