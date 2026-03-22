#!/bin/bash
set -e

cd "$(dirname "$0")"

echo "Running Django migrations..."
python manage.py migrate --no-input

echo "Seeding demo data..."
python manage.py seed_data

echo "Collecting static files..."
python manage.py collectstatic --no-input --clear 2>/dev/null || python manage.py collectstatic --no-input

echo "Starting Django server on port $PORT..."
python manage.py runserver 0.0.0.0:$PORT
