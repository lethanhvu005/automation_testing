"""Configuration acceptance checks; no public network access."""
import pytest
from settings import load_settings


pytestmark = pytest.mark.regression


@pytest.mark.smoke
@pytest.mark.parametrize('prefix', ['', '/#'])
def test_config_shell_values_override_dotenv(monkeypatch, tmp_path, prefix):
    """Goal: honor shell configuration. Precondition: conflicting dotenv. Expected: shell wins."""
    env = tmp_path / '.env'
    env.write_text('BASE_URL=http://localhost:8000\nAPI_URL=http://localhost:8001\nROUTE_PREFIX=/#\n')
    monkeypatch.setenv('BASE_URL', 'http://localhost:9000')
    monkeypatch.setenv('API_URL', 'http://localhost:9001')
    monkeypatch.setenv('ROUTE_PREFIX', prefix)
    config = load_settings(env)
    assert (config.base_url, config.api_url, config.route_prefix) == ('http://localhost:9000', 'http://localhost:9001', prefix)


def test_config_missing_urls_fail_clearly(monkeypatch, tmp_path):
    """Goal: reject missing config. Precondition: no URL sources. Expected: named error."""
    monkeypatch.delenv('BASE_URL', raising=False)
    monkeypatch.delenv('API_URL', raising=False)
    with pytest.raises(ValueError, match='BASE_URL'):
        load_settings(tmp_path / 'missing.env')
