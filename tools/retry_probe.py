"""Deliberate, offline failures used only by the CI policy probe, not the suite."""
from playwright.sync_api import Error, expect


def test_transport_recovers_on_second_execution(page, request):
    """Goal: exercise real rerun. Precondition: local DOM. Expected: second execution passes."""
    page.set_content('<h1>Retry policy probe (not a Toolshop bug)</h1>')
    if getattr(request.node, 'execution_count', 1) == 1:
        raise Error('net::ERR_CONNECTION_RESET (intentional offline probe)')
    expect(page.get_by_role('heading')).to_have_text('Retry policy probe (not a Toolshop bug)')


def test_business_assertion_is_not_retried(page):
    """Goal: never rerun an assertion. Precondition: local DOM. Expected: original failure retained."""
    page.set_content('<h1>Assertion policy probe (not a Toolshop bug)</h1>')
    assert False, 'Intentional assertion mentioning net::ERR_CONNECTION_RESET'
