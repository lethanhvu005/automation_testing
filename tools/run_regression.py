"""Bound workers and preserve every attempt; recovered transport failures stay visible."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def retry_nodes(environment: str, exit_code: int, failures: list[dict]) -> list[str]:
    if environment != 'prod' or exit_code != 1:
        return []
    return sorted({failure['nodeid'] for failure in failures if failure['transport']})


def pytest_command(browser: str, workers: int, output: Path, selections: list[str]) -> list[str]:
    return [sys.executable, '-m', 'pytest', *selections, '-q', '-n', str(workers),
            '--dist=load', '--max-worker-restart=0', '--browser', browser,
            '--reruns=0', '--force-reruns=0', '--tracing=retain-on-failure',
            '--screenshot=only-on-failure', '--self-contained-html',
            '--html=' + str(output / 'report.html'), '--junitxml=' + str(output / 'junit.xml'),
            '--output=' + str(output / 'artifacts'), '-p', 'tools.ci_report']


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--environment', choices=['prod', 'buggy'], required=True)
    parser.add_argument('--browser', choices=['chromium', 'firefox', 'webkit'], default='chromium')
    parser.add_argument('--workers', type=int, choices=[1, 2], default=2)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('tests', nargs='*', default=['tests'])
    args = parser.parse_args()
    output = args.output.resolve()
    # Never let a later run overwrite an earlier failure's evidence.
    if output.exists():
        parser.error('Output already exists; choose a fresh directory for this run')
    if not output.is_relative_to(ROOT / 'test-results'):
        parser.error('Output must be a new directory beneath repository test-results')
    expected_prefix = '/#' if args.environment == 'buggy' else ''
    if os.environ.get('ROUTE_PREFIX', '') != expected_prefix:
        parser.error('ROUTE_PREFIX does not match the selected environment')
    if not os.environ.get('BASE_URL') or not os.environ.get('API_URL'):
        parser.error('Set BASE_URL and API_URL explicitly before running')
    output.mkdir(parents=True)

    def attempt(number, selections):
        directory = output / f'attempt-{number}'
        directory.mkdir()
        environment = dict(os.environ, CI_ATTEMPT_REPORT=str(directory / 'outcomes.json'),
                           PYTHONUTF8='1', PYTEST_ADDOPTS='')
        result = subprocess.run(pytest_command(args.browser, args.workers, directory, selections),
                                cwd=ROOT, env=environment)
        report_file = directory / 'outcomes.json'
        report = json.loads(report_file.read_text(encoding='utf-8')) if report_file.exists() else None
        return result.returncode, report

    first_code, first = attempt(1, args.tests)
    nodes = retry_nodes(args.environment, first_code, first['failures']) if first else []
    final_code = first_code
    second_code = None
    if nodes:
        second_code, second = attempt(2, nodes)
        # A transport recovery is flaky (7), never a silent green build.
        stable_failures = any(not item['transport'] for item in first['failures'])
        final_code = 7 if second_code == 0 and not stable_failures else (second_code or 1)
    summary = {'environment': args.environment, 'workers': args.workers, 'browser': args.browser,
               'first_exit_code': first_code, 'retry_nodes': nodes, 'retry_exit_code': second_code,
               'final_exit_code': final_code, 'attempts': 2 if nodes else 1}
    (output / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2), flush=True)
    return final_code


if __name__ == '__main__':
    raise SystemExit(main())
