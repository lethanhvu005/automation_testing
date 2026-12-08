"""Contact form actions shared by UI tests and future BDD steps."""
from pathlib import Path
from typing import Self

from playwright.sync_api import Page

from pages.base_page import BasePage


class ContactPage(BasePage):
    def __init__(self, page: Page, base_url: str, route_prefix: str = ''):
        super().__init__(page, base_url, route_prefix)
        self.first_name = page.get_by_test_id('first-name')
        self.last_name = page.get_by_test_id('last-name')
        self.email = page.get_by_test_id('email')
        self.subject = page.get_by_test_id('subject')
        self.message = page.get_by_test_id('message')
        self.attachment = page.get_by_test_id('attachment')
        self.submit_button = page.get_by_test_id('contact-submit')
        self.subject_error = page.get_by_test_id('subject-error')
        self.message_error = page.get_by_test_id('message-error')
        self.success = page.get_by_role('alert').filter(
            has_text='Thanks for your message! We will contact you shortly.')

    def open_contact(self) -> Self:
        super().open('/contact')
        self.subject.wait_for(state='visible', timeout=15_000)
        return self

    def fill_first_name(self, value: str) -> Self:
        self.first_name.fill(value)
        return self

    def fill_last_name(self, value: str) -> Self:
        self.last_name.fill(value)
        return self

    def fill_email(self, value: str) -> Self:
        self.email.fill(value)
        return self

    def select_subject(self, value: str) -> Self:
        self.subject.select_option(value)
        return self

    def fill_message(self, value: str) -> Self:
        self.message.fill(value)
        return self

    def fill_contact_form(self, first_name: str, last_name: str, email: str,
                          subject: str, message: str) -> Self:
        return (self.fill_first_name(first_name).fill_last_name(last_name).fill_email(email)
                .select_subject(subject).fill_message(message))

    def attach_file(self, path: Path) -> Self:
        self.attachment.set_input_files(path)
        return self

    def get_attachment(self) -> list[dict]:
        return self.attachment.evaluate(
            '(input) => Array.from(input.files, file => ({name: file.name, size: file.size}))')

    def submit(self) -> Self:
        self.submit_button.click()
        return self

    def get_validation_message(self, field: str) -> str:
        return {'subject': self.subject_error, 'message': self.message_error}[field].inner_text().strip()

    def get_success_message(self) -> str:
        return self.success.inner_text().strip()
