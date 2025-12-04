#!/usr/bin/env bash
set -e

cd /app

# Apply database migrations
python manage.py migrate --noinput || true

# Start server
exec python manage.py runserver 0.0.0.0:8000
