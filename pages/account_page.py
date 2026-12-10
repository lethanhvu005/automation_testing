"""Profile actions for a private mutable user; never changes passwords."""
from dataclasses import dataclass
from typing import Self
from urllib.parse import urlsplit

from playwright.sync_api import Page, Response

from pages.base_page import BasePage


@dataclass(frozen=True)
class Profile:
    first_name: str
    last_name: str
    email: str
    phone: str


class AccountPage(BasePage):
    _EMAIL_SELECTOR = '[data-test="email"]'

    def __init__(self, page: Page, base_url: str, route_prefix: str = ''):
        super().__init__(page, base_url, route_prefix)
        self.title = page.get_by_test_id('page-title').or_(
            page.get_by_role('heading', name='Profile', exact=True))
        self.profile_link = page.get_by_test_id('nav-profile')
        self.first_name = page.get_by_test_id('first-name')
        self.last_name = page.get_by_test_id('last-name')
        self.email = page.get_by_test_id('email')
        self.phone = page.get_by_test_id('phone')
        self.save_button = page.get_by_test_id('update-profile-submit')
        self.result = page.get_by_role('alert')

    def open_account(self) -> Self:
        super().open('/account')
        self.profile_link.wait_for(state='visible', timeout=15_000)
        return self

    def open_profile(self) -> Self:
        super().open('/account/profile')
        return self._wait_for_profile()

    def _wait_for_profile(self) -> Self:
        self.email.wait_for(state='visible', timeout=15_000)
        # Inputs render before /users/me populates the form. Avoid overwriting
        # a user's edit with the late response; tests verify the actual values.
        self.page.wait_for_function(
            """(selector) => {
                const email = document.querySelector(selector);
                return Boolean(email && email.value.trim().length > 0);
            }""",
            arg=self._EMAIL_SELECTOR,
            timeout=15_000,
        )
        return self

    def read_profile(self) -> Profile:
        return Profile(self.first_name.input_value(), self.last_name.input_value(),
                       self.email.input_value(), self.phone.input_value())

    def edit_profile(self, *, first_name: str, last_name: str, phone: str) -> Self:
        self.first_name.fill(first_name)
        self.last_name.fill(last_name)
        self.phone.fill(phone)
        return self

    def save_profile(self) -> Response:
        # Observe both existing routes, including BUGGY's incorrect singular
        # endpoint. Return the response unchanged so the test exposes its 404.
        with self.page.expect_response(lambda r: r.request.method == 'PUT'
                                       and urlsplit(r.url).path.startswith(('/users/', '/user/')),
                                       timeout=15_000) as event:
            self.save_button.click()
        self.result.wait_for(state='visible', timeout=15_000)
        return event.value

    def reload_profile(self) -> Self:
        super().reload()
        return self._wait_for_profile()
