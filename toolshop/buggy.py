"""Manage only the disposable BUGGY Compose project; no host/public database writes."""
import argparse
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['start', 'logs', 'stop'])
    parser.add_argument('--project', required=True)
    args = parser.parse_args()
    if not re.fullmatch(r'toolshop-buggy-[a-z0-9-]+', args.project):
        parser.error('Project must start with toolshop-buggy- and contain only lowercase letters/digits/hyphens')
    if os.environ.get('SPRINT', 'sprint5-with-bugs') != 'sprint5-with-bugs':
        parser.error('This stack is pinned exclusively to sprint5-with-bugs')
    env_file = ROOT / '.auth' / (args.project + '.env')
    if args.action == 'start':
        if env_file.exists():
            parser.error('Project already initialized; use stop before starting a fresh disposable database')
        env_file.parent.mkdir(exist_ok=True)
        env_file.write_text('SPRINT=sprint5-with-bugs\nDB_PASSWORD=' + secrets.token_hex(24)
                            + '\nDB_ROOT_PASSWORD=' + secrets.token_hex(24) + '\n', encoding='utf-8')
    if not env_file.exists():
        if args.action == 'stop':
            return
        parser.error('No runtime environment for this project')
    compose = ['docker', 'compose', '--project-name', args.project, '--env-file', str(env_file),
               '-f', str(ROOT / 'toolshop/docker-compose.buggy.yml')]

    def run(*arguments, **kwargs):
        return subprocess.run([*compose, *arguments], cwd=ROOT, check=True, **kwargs)

    if args.action == 'stop':
        run('down', '--volumes', '--remove-orphans')
        env_file.unlink()
    elif args.action == 'logs':
        run('ps')
        run('logs', '--no-color', '--tail', '150')
    else:
        run('pull')
        run('up', '-d', 'mariadb', '--wait', '--wait-timeout', '150')
        run('up', '-d', 'laravel-api', 'web', 'angular-ui')
        # Secrets are generated inside the disposable API volume; never logged.
        run('exec', '-T', 'laravel-api', 'sh', '-ec',
            'cp .env.example .env && php artisan config:clear && '
            'php artisan key:generate --force && php artisan jwt:secret --force',
            stdout=subprocess.DEVNULL)
        run('exec', '-T', 'laravel-api', 'php', 'artisan', 'migrate', '--seed', '--force')
        for url in ['http://localhost:8091/products', 'http://localhost:4200']:
            subprocess.run(['curl', '--fail', '--silent', '--show-error', '--retry', '60',
                            '--retry-connrefused', '--retry-all-errors', '--retry-delay', '2',
                            '--max-time', '5', '--retry-max-time', '180', '--output', os.devnull, url], check=True)
        with urlopen('http://localhost:8091/products', timeout=10) as response:
            catalog = json.load(response)
        if not isinstance(catalog.get('data'), list) or not catalog['data']:
            raise RuntimeError('Seed readiness failed: product catalog is empty')
        print('BUGGY ready: seeded API :8091, UI :4200, route prefix /#')


if __name__ == '__main__':
    main()
