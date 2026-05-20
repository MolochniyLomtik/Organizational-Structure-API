#!/bin/sh
set -e

echo "Waiting for PostgreSQL at ${POSTGRES_HOST:-db}:${POSTGRES_PORT:-5432}..."
until python -c "
import os, sys, psycopg2
try:
    psycopg2.connect(
        dbname=os.environ.get('POSTGRES_DB', 'orgstruct'),
        user=os.environ.get('POSTGRES_USER', 'orgstruct'),
        password=os.environ.get('POSTGRES_PASSWORD', 'orgstruct'),
        host=os.environ.get('POSTGRES_HOST', 'db'),
        port=os.environ.get('POSTGRES_PORT', '5432'),
    ).close()
except Exception as exc:
    sys.exit(str(exc))
"; do
    sleep 1
done

echo "Applying migrations..."
python manage.py migrate --noinput

exec "$@"
