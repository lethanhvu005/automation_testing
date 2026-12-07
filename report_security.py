"""Remove test credentials from report text and retained Playwright traces."""
import base64
import json
import re
import zipfile
from pathlib import Path

_secrets: set[str] = set()
_jwt = re.compile(r'eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+')
_truncated_jwt = re.compile(r'eyJ[A-Za-z0-9_.-]*\.\.\.[A-Za-z0-9_.-]+')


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
    return _jwt.sub('[REDACTED]', _truncated_jwt.sub('[REDACTED]', text))


def _redact_json(value):
    if isinstance(value, dict):
        return {key: _redact_json(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_redact_json(item) for item in value]
    if isinstance(value, str):
        redacted = redact_text(value)
        if redacted != value:
            return redacted
        # Playwright may encode POST data buffers in base64.
        try:
            decoded = base64.b64decode(value, validate=True).decode('utf-8')
        except (ValueError, UnicodeDecodeError):
            return value
        clean = redact_text(decoded)
        return base64.b64encode(clean.encode()).decode() if clean != decoded else value
    return value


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
