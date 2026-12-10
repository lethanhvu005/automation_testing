"""Capture actual private-stack UI after verification; output stays in artifacts."""
import argparse
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from playwright.sync_api import expect, sync_playwright

from pages.home_page import HomePage
from pages.login_page import LoginPage
from settings import load_settings
from verify import local_url


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--browser', choices=('chromium', 'firefox', 'webkit'), default='chromium')
    args = parser.parse_args()
    settings = load_settings()
    local_url('BASE_URL')
    api = local_url('API_URL')
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        p.selectors.set_test_id_attribute('data-test')
        browser = getattr(p, args.browser).launch()
        try:
            page = browser.new_page(viewport={'width': 1440, 'height': 1000})
            with page.expect_response(lambda r: urlsplit(r.url).path == '/products') as event:
                home = HomePage(page, settings.base_url, settings.route_prefix).open()
            actual_api = urlsplit(event.value.url)
            expected_api = urlsplit(api)
            if (actual_api.scheme, actual_api.netloc) != (expected_api.scheme, expected_api.netloc):
                raise RuntimeError('UI called an API outside the configured local stack')
            products = home.read_products()
            assert products, 'Private catalogue must contain seeded products'
            page.screenshot(path=str(args.output / '01-local-catalogue.png'))
            product = home.open_product(products[0].name)
            expect(product.name).to_have_text(products[0].name)
            page.screenshot(path=str(args.output / '02-local-product.png'))
            login = LoginPage(page, settings.base_url, settings.route_prefix).open_login()
            login.fill_email('docker-review@example.com')
            expect(login.email).to_have_value('docker-review@example.com')
            page.screenshot(path=str(args.output / '03-local-navigation.png'))
            print(json.dumps({'base_url': settings.base_url, 'observed_api_origin': api,
                              'browser': args.browser, 'product_count': len(products), 'screenshots': 3, 'checks': 'passed'}))
        finally:
            browser.close()


if __name__ == '__main__':
    main()
