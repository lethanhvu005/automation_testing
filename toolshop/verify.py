"""Read-only readiness checks for the isolated local PROD stack."""
import json
import os
from urllib.parse import urlsplit
from urllib.request import urlopen


def local_url(name):
    value = os.environ[name].rstrip('/')
    parts = urlsplit(value)
    if parts.scheme != 'http' or parts.hostname not in ('localhost', '127.0.0.1') or parts.username or parts.query or parts.fragment:
        raise ValueError(name + ' must point to the private loopback stack')
    return value


def main():
    base = local_url('BASE_URL')
    api = local_url('API_URL')
    if os.environ.get('ROUTE_PREFIX', ''):
        raise ValueError('PROD routing must have an empty ROUTE_PREFIX')
    with urlopen(api + '/status', timeout=10) as response:
        status = json.load(response)
    with urlopen(api + '/products', timeout=10) as response:
        products = json.load(response).get('data')
    if not isinstance(products, list) or not products:
        raise RuntimeError('Seed readiness failed: catalogue is empty')
    with urlopen(base, timeout=10) as response:
        if '<app-root' not in response.read().decode():
            raise RuntimeError('UI readiness failed: Angular app root not found')
    print(json.dumps({'stack': 'PROD', 'base_url': base, 'api_url': api,
                      'route_prefix': '', 'api_status': status,
                      'seeded_products_on_first_page': len(products), 'ready': True}))


if __name__ == '__main__':
    main()
