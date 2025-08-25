#!/bin/bash

# Azure App Service startup script
cd /home/site/wwwroot

# Ensure pip is available and install dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Run Django commands
python manage.py collectstatic --noinput || echo "collectstatic failed, continuing..."
python manage.py migrate --noinput || echo "migrate failed, continuing..."

# Start gunicorn
python -m gunicorn --bind=0.0.0.0:8000 --timeout 600 atticus_writer.wsgi