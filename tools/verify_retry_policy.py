"""Exercise actual pytest-rerunfailures and retained evidence without a live site."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from verify_artifacts import verify

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.output.resolve()
    cases = [
        ('prod-transport', 'prod', 'test_transport_recovers_on_second_execution', 7, 1),
        ('buggy-transport', 'buggy', 'test_transport_recovers_on_second_execution', 1, 0),
        ('prod-assertion', 'prod', 'test_business_assertion_is_not_retried', 1, 0),
    ]
    for label, environment, test, expected_exit, expected_reruns in cases:
        output = root / label
        # The probe only calls set_content; no Toolshop account or network access.
        env = dict(os.environ, ROUTE_PREFIX='/#' if environment == 'buggy' else '')
        command = [sys.executable, 'tools/run_regression.py', '--environment', environment,
                   '--workers', '2', '--browser', 'chromium', '--output', str(output),
                   'tools/retry_probe.py::' + test]
        actual = subprocess.run(command, env=env, cwd=ROOT).returncode
        summary = json.loads((output / 'summary.json').read_text(encoding='utf-8'))
        if (actual, summary['rerun_count']) != (expected_exit, expected_reruns):
            raise RuntimeError(f'{label}: expected exit/reruns {(expected_exit, expected_reruns)}, '
                               f'got {(actual, summary["rerun_count"])}')
        index = verify(output, environment, 'chromium')
        attempt = index['attempts'][0]
        if not attempt['traces'] or not attempt['raw_screenshots']:
            raise RuntimeError(f'{label}: original failure trace or screenshot was not retained')
        (output / 'artifact-index.json').write_text(json.dumps(index, indent=2), encoding='utf-8')
        print(f'{label}: verified exit={actual}, reruns={expected_reruns}, retained trace/PNG', flush=True)


if __name__ == '__main__':
    main()
