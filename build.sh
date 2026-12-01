#!/usr/bin/env bash
# Script build ba Render (Build Command: ./build.sh)
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input
