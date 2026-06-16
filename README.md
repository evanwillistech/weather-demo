# Weather Heatmap Dashboard

A Django-based web application that fetches live weather data from OpenWeatherMap API and visualizes it as an interactive heatmap using ArcGIS. Perfect for demonstrating GIS API integration skills.

## Features

- **Live Weather Data**: Fetches real-time weather data from OpenWeatherMap API
- **Interactive Heatmap**: Visualizes temperature, wind speed, rainfall, and humidity using ArcGIS
- **Multiple Data Types**: Switch between temperature, wind, rainfall, and humidity views
- **City Statistics**: View aggregated weather statistics across all monitored cities
- **REST API**: Full-featured API for accessing weather data
- **Responsive Design**: Modern, dark-themed UI that works on all devices
- **Nginx Integration**: Production-ready configuration with Nginx as reverse proxy

## Tech Stack

- **Backend**: Python 3.8+, Django 4.2+
- **Frontend**: HTML5, CSS3, JavaScript, ArcGIS API for JavaScript 4.28
- **Database**: SQLite (default), PostgreSQL (production-ready)
- **Web Server**: Gunicorn + Nginx
- **API**: OpenWeatherMap API

## Quick Start

### 1. Clone and Setup

```bash
cd weather-heatmap
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your OpenWeatherMap API key
```

Get your free API key at: https://openweathermap.org/api

### 3. Run with Startup Script

```bash
chmod +x start.sh
./start.sh
```

### 4. Or Run Manually

```bash
# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic --noinput

# Initialize cities
python manage.py init_cities

# Start development server
python manage.py runserver

# Or start with Gunicorn
gunicorn weather_dashboard.wsgi:application --bind 0.0.0.0:8000
```

### 5. Configure Nginx (Production)

```bash
# Copy Nginx configuration
sudo cp nginx.conf /etc/nginx/sites-available/weather-heatmap
sudo ln -s /etc/nginx/sites-available/weather-heatmap /etc/nginx/sites-enabled/

# Test and reload Nginx
sudo nginx -t
sudo systemctl reload nginx
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main dashboard with heatmap |
| `/api/weather/` | GET | Get weather data for all cities |
| `/api/weather/{city}/` | GET | Get weather for specific city |
| `/api/cities/` | GET | List all monitored cities |
| `/api/refresh/` | POST | Refresh weather data from API |
| `/api/statistics/` | GET | Get weather statistics |
| `/api/docs/` | GET | API documentation |

### Query Parameters

**`/api/weather/`**
- `type` - Data type: `temperature`, `wind`, `rainfall`, `humidity`, `pressure`
- `refresh` - Force refresh: `true` or `false`

## Project Structure

```
weather-heatmap/
├── weather/                    # Main Django app
│   ├── models.py              # WeatherData, CityCoordinate models
│   ├── views.py               # API endpoints and dashboard
│   ├── services.py            # OpenWeatherMap API integration
│   ├── templates/             # HTML templates
│   ├── static/                # CSS, JS assets
│   └── management/            # Custom management commands
├── weather_dashboard/         # Django project settings
├── staticfiles/               # Collected static files
├── nginx.conf                 # Nginx configuration
├── requirements.txt           # Python dependencies
├── start.sh                   # Startup script
└── README.md                  # This file
```

## Monitored Cities

The application monitors 50 major US cities including:
- New York, Los Angeles, Chicago, Houston
- Phoenix, Philadelphia, San Antonio, San Diego
- Dallas, San Jose, Austin, Jacksonville
- And 38 more...

## Heatmap Visualization

The dashboard uses ArcGIS API for JavaScript to render interactive heatmaps:

- **Temperature**: Blue (cold) to Red (hot) gradient
- **Wind Speed**: Blue (calm) to Orange (storm) gradient
- **Rainfall**: White (no rain) to Dark Blue (heavy rain) gradient
- **Humidity**: Light (dry) to Dark (humid) gradient

## Customization

### Adding More Cities

Edit `weather/services.py` and add cities to `DEFAULT_CITIES` list:

```python
DEFAULT_CITIES = [
    {'name': 'Your City', 'country': 'US', 'latitude': 00.0000, 'longitude': -00.0000, 'population': 000000},
    # ... existing cities
]
```

Then run:
```bash
python manage.py init_cities
```

### Changing Update Frequency

Edit the auto-refresh interval in `dashboard.html`:

```javascript
// Auto-refresh every 5 minutes (300000 ms)
setInterval(() => {
    loadWeatherData(true);
}, 300000);
```

## Production Deployment

1. **Set DEBUG=False** in `.env`
2. **Generate new SECRET_KEY**
3. **Configure ALLOWED_HOSTS**
4. **Set up PostgreSQL** (recommended for production)
5. **Configure SSL/TLS** in Nginx
6. **Set up systemd** service for Gunicorn

### Systemd Service Example

Create `/etc/systemd/system/weather-heatmap.service`:

```ini
[Unit]
Description=Weather Heatmap Dashboard
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/weather-heatmap
Environment="PATH=/var/www/weather-heatmap/venv/bin"
ExecStart=/var/www/weather-heatmap/venv/bin/gunicorn weather_dashboard.wsgi:application --bind 127.0.0.1:8000

[Install]
WantedBy=multi-user.target
```

## Troubleshooting

### API Key Issues
- Ensure your OpenWeatherMap API key is valid
- Check that `.env` file is properly loaded
- Verify `OPENWEATHERMAP_API_KEY` is set correctly

### Static Files Not Loading
- Run `python manage.py collectstatic --noinput`
- Check Nginx configuration for static files path
- Verify file permissions

### Database Issues
- Run `python manage.py migrate`
- Check database file permissions (SQLite)
- For PostgreSQL, verify connection settings

## License

MIT License - Feel free to use this project for your portfolio or job applications.

## Credits

- Weather data provided by [OpenWeatherMap](https://openweathermap.org/)
- Maps powered by [ArcGIS](https://www.arcgis.com/)
- Built with [Django](https://www.djangoproject.com/)
