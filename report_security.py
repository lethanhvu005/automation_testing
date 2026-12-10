"""Remove test credentials from report text and retained Playwright traces."""
import base64
import json
import re
import zipfile
from pathlib import Path

_secrets: set[str] = set()
_jwt = re.compile(r'eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+')
_truncated_jwt = re.compile(r'eyJ[A-Za-z0-9_.-]*\.\.\.[A-Za-z0-9_.-]+')
_bearer = re.compile(r'(?i)(\bBearer\s+)(?!\[REDACTED\])[^\s\'",;}\]]+')
_SENSITIVE_FIELDS = frozenset({
    'password', 'current_password', 'new_password', 'password_confirmation',
    'access_token', 'refresh_token', 'id_token', 'totp_secret', 'auth-token',
})
_SENSITIVE_HEADERS = frozenset({'authorization', 'cookie', 'set-cookie', 'x-api-key'})


def remember_secret(value: str) -> None:
    """Keep values in process memory only, for redaction before report publication."""
    if value:
        _secrets.add(value)


def redact_text(text: str) -> str:
    for secret in sorted(_secrets, key=len, reverse=True):
        text = text.replace(secret, '[REDACTED]')
        # Pytest truncates long fixture representations to prefix...suffix.
        if len(secret) > 80:
            text = re.sub(re.escape(secret[:30]) + r"[^\s'\"]*\.\.\.[^\s'\"]*",
                          '[REDACTED]', text)
    text = _truncated_jwt.sub('[REDACTED]', text)
    text = _jwt.sub('[REDACTED]', text)
    return _bearer.sub(r'\1[REDACTED]', text)


def _redact_header_value(header_name: str, value: str) -> str:
    if not value:
        return value
    if header_name == 'authorization' and value.lower().startswith('bearer '):
        return 'Bearer [REDACTED]'
    return '[REDACTED]'


def _redact_json(value):
    if isinstance(value, dict):
        header_name = value.get('name')
        is_sensitive_header = (
            isinstance(header_name, str)
            and header_name.lower() in _SENSITIVE_HEADERS
            and 'value' in value
        )
        result = {}
        for key, item in value.items():
            key_lower = key.lower()
            if is_sensitive_header and key_lower == 'value' and isinstance(item, str):
                result[key] = _redact_header_value(header_name.lower(), item)
            elif key_lower in _SENSITIVE_FIELDS and isinstance(item, str) and item:
                result[key] = '[REDACTED]'
            elif key_lower == 'cookies' and isinstance(item, list):
                result[key] = [
                    {**_redact_json(cookie), 'value': '[REDACTED]'}
                    if isinstance(cookie, dict) and isinstance(cookie.get('value'), str) and cookie['value']
                    else _redact_json(cookie)
                    for cookie in item
                ]
            else:
                result[key] = _redact_json(item)
        return result
    if isinstance(value, list):
        return [_redact_json(item) for item in value]
    if isinstance(value, str):
        stripped = value.strip()
        if len(stripped) >= 2 and ((stripped[0] == '{' and stripped[-1] == '}')
                                   or (stripped[0] == '[' and stripped[-1] == ']')):
            try:
                nested = json.loads(value)
            except (ValueError, TypeError):
                nested = None
            if isinstance(nested, (dict, list)):
                return json.dumps(_redact_json(nested))
        redacted = redact_text(value)
        if redacted != value:
            return redacted
        # Playwright may encode POST data buffers in base64.
        try:
            decoded = base64.b64decode(value, validate=True).decode('utf-8')
        except (ValueError, UnicodeDecodeError):
            return value
        clean = _redact_string_payload(decoded)
        return base64.b64encode(clean.encode()).decode() if clean != decoded else value
    return value


def _redact_string_payload(text: str) -> str:
    stripped = text.strip()
    if len(stripped) >= 2 and ((stripped[0] == '{' and stripped[-1] == '}')
                               or (stripped[0] == '[' and stripped[-1] == ']')):
        try:
            parsed = json.loads(text)
        except (ValueError, TypeError):
            parsed = None
        if isinstance(parsed, (dict, list)):
            return json.dumps(_redact_json(parsed))
    return redact_text(text)


def redact_trace(path: Path) -> None:
    """Preserve the ZIP structure, screenshots and actions for Trace Viewer."""
    temporary = path.with_suffix('.tmp')
    try:
        with zipfile.ZipFile(path) as original, zipfile.ZipFile(temporary, 'w', zipfile.ZIP_DEFLATED) as clean:
            for info in original.infolist():
                raw = original.read(info.filename)
                try:
                    text = raw.decode('utf-8')
                except UnicodeDecodeError:
                    clean.writestr(info, raw)
                    continue
                # Handle whole-file JSON resources (including multi-line JSON) before JSONL.
                try:
                    parsed_doc = json.loads(text)
                except (ValueError, TypeError):
                    parsed_doc = None
                if isinstance(parsed_doc, (dict, list)):
                    suffix = '\n' if text.endswith('\n') else ''
                    clean.writestr(info, (json.dumps(_redact_json(parsed_doc)) + suffix).encode('utf-8'))
                    continue
                lines = []
                for line in text.splitlines(keepends=True):
                    try:
                        lines.append(json.dumps(_redact_json(json.loads(line))) + '\n')
                    except (ValueError, TypeError):
                        lines.append(redact_text(line))
                clean.writestr(info, ''.join(lines).encode('utf-8'))
        # The Playwright driver may retain a Windows handle that permits deletion
        # but blocks ReplaceFile. Remove the source after the clean ZIP is closed.
        path.unlink()
        temporary.rename(path)
    finally:
        temporary.unlink(missing_ok=True)
