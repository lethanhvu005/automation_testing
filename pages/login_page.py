"""Login actions and UI indicators shared by PROD and BUGGY."""
from typing import Self

from playwright.sync_api import Page

from pages.base_page import BasePage
from report_security import remember_secret


class LoginPage(BasePage):
    def __init__(self, page: Page, base_url: str, route_prefix: str = ''):
        super().__init__(page, base_url, route_prefix)
        self.email = page.get_by_test_id('email')
        self.password = page.get_by_test_id('password')
        self.submit_button = page.get_by_test_id('login-submit')
        self.email_error = page.get_by_test_id('email-error')
        self.password_error = page.get_by_test_id('password-error')
        self.login_error = page.get_by_test_id('login-error')
        self.account_title = page.get_by_test_id('page-title')
        self.user_menu = page.get_by_test_id('nav-menu').or_(page.get_by_test_id('nav-user-menu'))
        self.sign_in = page.get_by_test_id('nav-sign-in')

    def open_login(self) -> Self:
        return super().open('/auth/login')

    def fill_email(self, email: str) -> Self:
        self.email.fill(email)
        return self

    def fill_password(self, password: str) -> Self:
        __tracebackhide__ = True
        remember_secret(password)
        self.password.fill(password)
        return self

    def submit(self) -> Self:
        self.submit_button.click()
        return self

    def login(self, email: str, password: str) -> Self:
        __tracebackhide__ = True
        return self.fill_email(email).fill_password(password).submit()
