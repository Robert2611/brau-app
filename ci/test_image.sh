#!/usr/bin/env bash
# Start an image the way app-host does (its compose file, a foreign uid, an
# empty data folder) and check what app-host needs from it.
#
#   ci/test_image.sh <image> [<expected version>]
set -euo pipefail

image=$1
version=${2:-dev}
work=$(mktemp -d)
export APP_IMAGE=$image APP_PORT=${APP_PORT:-18081} APP_DATA_DIR=$work/data APP_STATUS_DIR=$work/status
export BASIC_AUTH_USER=brauer BASIC_AUTH_PASSWORD='geheim $1'
# never root, also when this script runs as root
uid=$(id -u); [ "$uid" != 0 ] || uid=12345
export APP_USER=$uid:$uid
mkdir "$APP_DATA_DIR" "$APP_STATUS_DIR"
[ "$(id -u)" != 0 ] || { chmod 755 "$work"; chown "$uid" "$APP_DATA_DIR"; }

compose() { docker compose --project-name brau-app-test --file "$work/app-host/compose.yml" "$@"; }
cleanup() {
  status=$?
  if [ -f "$work/app-host/compose.yml" ]; then
    [ "$status" = 0 ] || compose logs || true
    compose down --timeout 5 || true
  fi
  rm -rf "$work"
}
trap cleanup EXIT

# the files app-host takes from the image
container=$(docker create "$image")
docker cp "$container:/app-host" "$work/app-host"
docker rm "$container" >/dev/null
diff -r app-host "$work/app-host"

label=$(docker image inspect --format '{{index .Config.Labels "org.opencontainers.image.version"}}' "$image")
[ "$label" = "$version" ] || { echo "version label is '$label', expected '$version'"; exit 1; }

compose up --detach --wait --wait-timeout 60
url=http://localhost:$APP_PORT
curl --fail --silent --show-error "$url/healthz"; echo
[ "$(curl --silent --output /dev/null --write-out '%{http_code}' "$url/")" = 401 ]
curl --fail --silent --show-error --user "$BASIC_AUTH_USER:$BASIC_AUTH_PASSWORD" "$url/" | grep -q Brau-App
compose exec -T app python -m app.export | python3 -m json.tool >/dev/null
# certificates for reading recipes over https
compose exec -T app python -c "import ssl; assert ssl.create_default_context().cert_store_stats()['x509_ca']"
[ "$(stat -c %u "$APP_DATA_DIR/brau.sqlite3")" = "$uid" ]
echo "$image is fine"
