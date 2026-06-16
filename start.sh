#!/bin/bash

# Weather Heatmap Dashboard Startup Script
# This script sets up and starts the Django application with Gunicorn

set -e

echo "========================================"
echo "Weather Heatmap Dashboard - Startup"
echo "========================================"

# Check if .env file exists
if [ ! -f .env ]; then
    echo "Warning: .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "Please edit .env file and add your OpenWeatherMap API key"
fi

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Run migrations
echo "Running database migrations..."
python manage.py migrate

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Initialize cities if database is empty
echo "Initializing city data..."
python manage.py init_cities

echo ""
echo "========================================"
echo "Starting Gunicorn server..."
echo "========================================"
echo ""
echo "Application will be available at:"
echo "  - Direct: http://127.0.0.1:8000"
echo "  - Via Nginx: http://localhost (if configured)"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start Gunicorn
exec gunicorn weather_dashboard.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 4 \
    --worker-class sync \
    --worker-connections 1000 \
    --max-requests 1000 \
    --max-requests-jitter 50 \
    --timeout 30 \
    --keep-alive 2 \
    --log-level info \
    --access-logfile - \
    --error-logfile -
