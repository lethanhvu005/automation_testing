"""Contact acceptance checks, including the PROD zero-byte attachment contract."""
import secrets

import pytest
from playwright.sync_api import expect

from pages.contact_page import ContactPage

pytestmark = [pytest.mark.ui, pytest.mark.regression]


def test_contact_submits_zero_byte_attachment(page, base_url, route_prefix, tmp_path):
    """Goal: send Contact. Precondition: unique email and 0-byte txt. Expected: successful submission."""
    contact = ContactPage(page, base_url, route_prefix).open_contact()
    contact.fill_contact_form('QA', 'Vu', f'contact-{secrets.token_hex(12)}@example.com',
                              'customer-service',
                              'Automated contact acceptance check. Please ignore this test message.')
    attachment = tmp_path / 'empty.txt'
    attachment.write_bytes(b'')
    assert attachment.stat().st_size == 0
    contact.attach_file(attachment)
    assert contact.get_attachment() == [{'name': 'empty.txt', 'size': 0}]
    expect(contact.subject).to_have_value('customer-service')
    contact.submit()
    expect(contact.success).to_have_text(
        'Thanks for your message! We will contact you shortly.', timeout=15_000)
    assert contact.get_success_message() == 'Thanks for your message! We will contact you shortly.'


def test_contact_requires_subject_and_message(page, base_url, route_prefix):
    """Goal: require form fields. Precondition: empty subject/message. Expected: exact validation, no success."""
    contact = ContactPage(page, base_url, route_prefix).open_contact()
    contact.fill_first_name('QA').fill_last_name('Vu').fill_email(
        f'contact-{secrets.token_hex(12)}@example.com').submit()
    expect(contact.subject_error).to_have_text('Subject is required')
    expect(contact.message_error).to_have_text('Message is required')
    assert contact.get_validation_message('subject') == 'Subject is required'
    expect(contact.success).not_to_be_visible()
