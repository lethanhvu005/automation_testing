"""Validate portable pytest HTML/trace bundles before CI artifact upload."""
import argparse
import base64
from html.parser import HTMLParser
import json
import os
from pathlib import Path
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET
import zipfile


def require(condition, message):
    if not condition:
        raise ValueError(message)


class ReportData(HTMLParser):
    def __init__(self):
        super().__init__()
        self.blob = None
        self.external_assets = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'data-jsonblob' in attrs:
            self.blob = json.loads(attrs['data-jsonblob'])
        if (tag == 'script' and attrs.get('src')) or (
                tag == 'link' and 'stylesheet' in attrs.get('rel', '').split()):
            self.external_assets.append(attrs.get('src') or attrs.get('href'))


def verify(output: Path, environment: str, browser: str) -> dict:
    """Check diagnostics independently of pytest's pass/fail; never change its exit policy."""
    output = output.resolve()
    summary = json.loads((output / 'summary.json').read_text(encoding='utf-8'))
    require(summary['environment'] == environment and summary['browser'] == browser,
            'Report identity differs from selected environment/browser')
    require(summary['attempts'] in (1, 2), 'Unexpected number of regression attempts')
    attempts = []
    for number in range(1, summary['attempts'] + 1):
        directory = output / f'attempt-{number}'
        html = directory / 'report.html'
        parser = ReportData()
        parser.feed(html.read_text(encoding='utf-8'))
        require(parser.blob is not None and 'tests' in parser.blob, f'Missing HTML data: {html}')
        require(not parser.external_assets, f'HTML requires external CSS/JS: {html}')
        suites = ET.parse(directory / 'junit.xml').getroot()
        counts = {key: sum(int(s.get(key, '0')) for s in suites.iter('testsuite'))
                  for key in ('tests', 'failures', 'errors', 'skipped')}
        outcomes = json.loads((directory / 'outcomes.json').read_text(encoding='utf-8'))
        expected_exit = summary['first_exit_code'] if number == 1 else summary['retry_exit_code']
        require(outcomes['exit_code'] == expected_exit, 'Attempt exit codes disagree')
        if summary.get('retry_policy') == 'pytest-rerunfailures':
            require(outcomes.get('reruns', []) == summary['reruns'], 'Rerun records disagree')
            require(len(summary['reruns']) == summary['rerun_count'], 'Rerun count disagrees')
            require(environment != 'buggy' or not summary['reruns'], 'BUGGY must not rerun')
            require(not summary['reruns'] or summary['final_exit_code'] != 0,
                    'Recovered flaky run must not be green')
        traces = set()
        screenshots = 0
        for rows in parser.blob['tests'].values():
            for row in rows:
                for extra in row.get('extras', []):
                    if extra.get('name') == 'Trace':
                        url = urlsplit(extra['content'])
                        require(not url.scheme and not url.netloc and not url.path.startswith('/'),
                                'Trace link must be relative to report.html')
                        path = (directory / unquote(url.path)).resolve()
                        require(path.is_relative_to(directory) and path.is_file(),
                                f'Missing or escaping trace link in {html}')
                        traces.add(path)
                    elif extra.get('name') == 'Screenshot':
                        prefix = 'data:image/png;base64,'
                        require(extra['content'].startswith(prefix), 'Screenshot must be embedded in HTML')
                        png = base64.b64decode(extra['content'][len(prefix):], validate=True)
                        require(png.startswith(b'\x89PNG\r\n\x1a\n'), 'Invalid embedded screenshot PNG')
                        screenshots += 1
        # Check every retained trace, including additional contexts in the same test.
        traces.update(directory.glob('artifacts/**/trace*.zip'))
        for path in traces:
            with zipfile.ZipFile(path) as archive:
                require(archive.testzip() is None, f'Corrupt trace ZIP: {path}')
                events = [name for name in archive.namelist() if name.endswith('.trace')]
                require(events, f'Trace has no event stream: {path}')
                for name in events:
                    for line in archive.read(name).decode('utf-8').splitlines():
                        if line.strip():
                            json.loads(line)
        raw_screenshots = sorted(directory.glob('artifacts/**/*.png'))
        for path in raw_screenshots:
            with path.open('rb') as stream:
                require(stream.read(8) == b'\x89PNG\r\n\x1a\n', f'Invalid screenshot PNG: {path}')
        attempts.append({'attempt': number, 'report': html.relative_to(output).as_posix(),
                         'junit': counts, 'pytest_exit_code': outcomes['exit_code'],
                         'embedded_screenshots': screenshots,
                         'raw_screenshots': [path.relative_to(output).as_posix() for path in raw_screenshots],
                         'reruns': outcomes.get('reruns', []),
                         'traces': sorted(path.relative_to(output).as_posix() for path in traces)})
    return {'environment': environment, 'browser': browser,
            'source_sha': os.environ.get('GITHUB_SHA'), 'run_id': os.environ.get('GITHUB_RUN_ID'),
            'suite_exit_code': summary['final_exit_code'], 'attempts': attempts}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True, help='Regression directory containing summary.json')
    parser.add_argument('--environment', choices=('prod', 'buggy'), required=True)
    parser.add_argument('--browser', choices=('chromium', 'firefox', 'webkit'), required=True)
    args = parser.parse_args()
    try:
        index = verify(args.output, args.environment, args.browser)
        (args.output / 'artifact-index.json').write_text(json.dumps(index, indent=2), encoding='utf-8')
    except (OSError, ValueError, KeyError, TypeError, ET.ParseError, zipfile.BadZipFile) as error:
        parser.exit(1, f'Artifact validation failed: {error}\n')
    print(json.dumps(index, indent=2))


if __name__ == '__main__':
    main()
