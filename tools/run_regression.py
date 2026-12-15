"""Run a bounded, evidence-preserving regression with the pytest rerun plugin."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
# Match only concrete connection interruptions, not ordinary timeouts or
# business assertions. The plugin matches exception class and message.
TRANSPORT_PATTERN = r'(?s)^(?:Error:.*(?:net::ERR_CONNECTION_RESET|net::ERR_CONNECTION_CLOSED|ECONNRESET)|ConnectionResetError:.*)$'
ASSERTION_PATTERN = r'^AssertionError:'


def pytest_command(environment: str, browser: str, workers: int, output: Path,
                   selections: list[str]) -> list[str]:
    command = [sys.executable, '-m', 'pytest', *selections, '-q', '-n', str(workers),
               '--dist=load', '--max-worker-restart=0', '--browser', browser]
    if environment == 'prod':
        command += ['--reruns=1', '--force-reruns=1', '--reruns-delay=1',
                    '--only-rerun', TRANSPORT_PATTERN, '--rerun-except', ASSERTION_PATTERN,
                    '--fail-on-flaky', '--rerun-show-tracebacks']
    else:
        # Even a future flaky marker must not hide a BUGGY regression.
        command += ['--reruns=0', '--force-reruns=0']
    return command + ['--tracing=retain-on-failure', '--screenshot=only-on-failure',
                      '--self-contained-html', '--html=' + str(output / 'report.html'),
                      '--junitxml=' + str(output / 'junit.xml'),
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
    if output.exists():
        parser.error('Output already exists; choose a fresh directory for this run')
    if not output.is_relative_to(ROOT / 'test-results'):
        parser.error('Output must be a new directory beneath repository test-results')
    expected_prefix = '/#' if args.environment == 'buggy' else ''
    if os.environ.get('ROUTE_PREFIX', '') != expected_prefix:
        parser.error('ROUTE_PREFIX does not match the selected environment')
    if not os.environ.get('BASE_URL') or not os.environ.get('API_URL'):
        parser.error('Set BASE_URL and API_URL explicitly before running')

    # One pytest process. pytest-playwright 0.10.0 stores subsequent executions
    # in distinct -retryN folders, so failed traces survive a successful rerun.
    directory = output / 'attempt-1'
    directory.mkdir(parents=True)
    report_file = directory / 'outcomes.json'
    environment = dict(os.environ, CI_ATTEMPT_REPORT=str(report_file),
                       PYTHONUTF8='1', PYTEST_ADDOPTS='')
    result = subprocess.run(pytest_command(args.environment, args.browser, args.workers,
                                           directory, args.tests), cwd=ROOT, env=environment)
    report = json.loads(report_file.read_text(encoding='utf-8')) if report_file.exists() else None
    reruns = report.get('reruns', []) if report else []
    final_code = result.returncode
    # Missing/inconsistent report data must not produce a green CI run.
    if final_code == 0 and (not report or report.get('exit_code') != 0):
        final_code = 1
    if final_code == 0 and reruns:
        final_code = 7
    if args.environment == 'buggy' and reruns:
        final_code = 1
    summary = {'environment': args.environment, 'workers': args.workers, 'browser': args.browser,
               'retry_policy': 'pytest-rerunfailures',
               'first_exit_code': result.returncode, 'retry_exit_code': None,
               'retry_nodes': sorted({item['nodeid'] for item in reruns}),
               'rerun_count': len(reruns), 'reruns': reruns,
               'final_exit_code': final_code, 'attempts': 1}
    (output / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2), flush=True)
    return final_code


if __name__ == '__main__':
    raise SystemExit(main())
