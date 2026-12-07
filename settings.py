"""Environment configuration shared by API fixtures and future Page Objects."""
import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import dotenv_values


@dataclass(frozen=True)
class Settings:
    base_url: str
    api_url: str
    route_prefix: str


def load_settings(env_file: Path = Path(__file__).with_name('.env')) -> Settings:
    values = {**dotenv_values(env_file), **os.environ}
    urls = []
    for key in ('BASE_URL', 'API_URL'):
        value = values.get(key, '') or ''
        parts = urlsplit(value)
        if parts.scheme not in ('http', 'https') or not parts.netloc or parts.query or parts.fragment:
            raise ValueError(f'{key} must be an absolute HTTP(S) URL without query or fragment')
        urls.append(value.rstrip('/'))
    prefix = values.get('ROUTE_PREFIX', '') or ''
    if prefix not in ('', '/#'):
        raise ValueError('ROUTE_PREFIX must be empty or /#')
    return Settings(*urls, prefix)
