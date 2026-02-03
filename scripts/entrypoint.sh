#!/usr/bin/env sh
set -e

echo "[entrypoint] starting..."

if [ -n "${POSTGRES_HOST:-}" ]; then
  echo "[entrypoint] waiting for postgres at ${POSTGRES_HOST}:${POSTGRES_PORT:-5432} ..."
  python - <<'PY'
import os, socket, time, sys
host = os.environ.get("POSTGRES_HOST", "db")
port = int(os.environ.get("POSTGRES_PORT", "5432"))
timeout_s = int(os.environ.get("DB_WAIT_TIMEOUT", "60"))
start = time.time()
while True:
  try:
    with socket.create_connection((host, port), timeout=2):
      print("[entrypoint] postgres is reachable")
      break
  except OSError as e:
    if time.time() - start > timeout_s:
      print(f"[entrypoint] postgres not reachable after {timeout_s}s: {e}", file=sys.stderr)
      sys.exit(1)
    time.sleep(1)
PY
fi

if [ "${RUN_MIGRATIONS:-1}" = "1" ]; then
  echo "[entrypoint] running migrations..."
  python manage.py migrate --noinput
fi

# ---- SUPERUSER AUTOCREATE (idempotent) ----
if [ "${CREATE_SUPERUSER:-1}" = "1" ]; then
  echo "[entrypoint] ensuring superuser exists..."
  python - <<'PY'
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", os.environ.get("DJANGO_SETTINGS_MODULE", "config.settings"))

import django
django.setup()

from django.contrib.auth import get_user_model

username = os.environ.get("DJANGO_SUPERUSER_USERNAME", "admin")
email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "admin@example.com")
password = os.environ.get("DJANGO_SUPERUSER_PASSWORD", "admin123")

User = get_user_model()

lookup = {"username": username} if hasattr(User, "USERNAME_FIELD") and User.USERNAME_FIELD == "username" else {User.USERNAME_FIELD: username}

if not User.objects.filter(**lookup).exists():
    User.objects.create_superuser(username=username, email=email, password=password)
    print(f"[entrypoint] superuser created: {username}")
else:
    print(f"[entrypoint] superuser already exists: {username}")
PY
fi
# ------------------------------------------

echo "[entrypoint] launching: $*"
exec "$@"
