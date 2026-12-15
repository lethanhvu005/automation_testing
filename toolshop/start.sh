#!/usr/bin/env bash
# Manage only a disposable, private PROD Compose project.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
action="${1:-start}"
project="${TOOLSHOP_PROJECT:-toolshop-prod-local}"
if [[ ! "$project" =~ ^toolshop-prod-[a-z0-9-]+$ ]]; then
    echo 'TOOLSHOP_PROJECT must match toolshop-prod-[a-z0-9-]+' >&2
    exit 2
fi
if [[ "${SPRINT:-sprint5}" != sprint5 ]]; then
    echo 'This pinned PROD stack requires SPRINT=sprint5.' >&2
    exit 2
fi
case "$action" in start|logs|stop) ;; *) echo 'Usage: bash toolshop/start.sh [start|logs|stop]' >&2; exit 2 ;; esac
runtime="$root/.auth/$project.env"
dc() { docker compose --project-name "$project" --env-file "$runtime" -f "$root/toolshop/docker-compose.yml" "$@"; }
docker compose version >/dev/null
docker info >/dev/null

if [[ "$action" == start ]]; then
    # Require configured loopback URLs before creating a stack or calling curl.
    export BASE_URL API_URL ROUTE_PREFIX
    python3 - "$root/toolshop" <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
from verify import local_url
import os
local_url('BASE_URL')
local_url('API_URL')
if os.environ.get('ROUTE_PREFIX', ''):
    raise ValueError('PROD requires an empty ROUTE_PREFIX')
PY
    if [[ -e "$runtime" ]] || [[ -n "$(docker ps -aq --filter "label=com.docker.compose.project=$project")" ]] || [[ -n "$(docker volume ls -q --filter "label=com.docker.compose.project=$project")" ]]; then
        echo 'Project already initialized. Inspect logs or stop this disposable project before starting fresh.' >&2
        exit 2
    fi
    umask 077
    mkdir -p "$root/.auth"
    python3 - "$runtime" <<'PY'
import secrets
import sys
from pathlib import Path
Path(sys.argv[1]).write_text(
    'DB_PASSWORD=' + secrets.token_hex(24) + '\n'
    + 'DB_ROOT_PASSWORD=' + secrets.token_hex(24) + '\n',
    encoding='utf-8',
)
PY
elif [[ ! -f "$runtime" ]]; then
    if [[ "$action" == stop ]]; then exit 0; fi
    echo 'No runtime environment found for this project.' >&2
    exit 2
fi

if [[ "$action" == stop ]]; then
    dc down --volumes --remove-orphans
    rm -- "$runtime"
    exit 0
fi
if [[ "$action" == logs ]]; then
    dc ps --all
    dc logs --no-color --tail 150
    exit 0
fi

echo "Starting private PROD project: $project"
dc pull
dc up -d --wait --wait-timeout 180 mariadb
dc up -d laravel-api web angular-ui
# Keys stay inside the disposable API volume. Never print the runtime env/config.
dc exec -T laravel-api sh -ec 'cp .env.example .env && php artisan config:clear && php artisan key:generate --force && php artisan jwt:secret --force' >/dev/null
dc exec -T laravel-api php artisan migrate --seed --force
for url in "${API_URL%/}/status" "${API_URL%/}/products" "${BASE_URL%/}"; do
    curl --fail --silent --show-error --retry 90 --retry-connrefused --retry-all-errors \
        --retry-delay 2 --max-time 5 --retry-max-time 300 --output /dev/null "$url"
done
dc up -d --wait --wait-timeout 180
python3 "$root/toolshop/verify.py"
printf 'PROD ready: BASE_URL=%s API_URL=%s ROUTE_PREFIX=%s\n' "$BASE_URL" "$API_URL" "${ROUTE_PREFIX:-}"
