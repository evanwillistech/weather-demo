import json
import logging
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.core.serializers.json import DjangoJSONEncoder
from django.conf import settings
from .models import WeatherData, CityCoordinate
from .services import OpenWeatherMapService, WeatherDataInitializer
from .demo_data import generate_demo_weather_data, generate_single_city_weather

logger = logging.getLogger(__name__)


def is_demo_mode():
    """Check if we should use demo data (no valid API key)"""
    api_key = settings.OPENWEATHERMAP_API_KEY
    return not api_key or api_key == 'your-api-key-here' or api_key == 'demo-key-replace-with-real-key'


def dashboard(request):
    """Render the main weather heatmap dashboard"""
    context = {
        'arcgis_api_key': '',  # Will be loaded from environment on frontend
        'page_title': 'Weather Heatmap Dashboard',
    }
    return render(request, 'weather/dashboard.html', context)


def api_documentation(request):
    """Render API documentation page"""
    return render(request, 'weather/api_docs.html')


@require_http_methods(["GET"])
def get_weather_data(request):
    """
    API endpoint to get weather data for heatmap
    
    Query Parameters:
        - type: 'temperature' | 'wind' | 'rainfall' | 'humidity'
        - refresh: 'true' to force refresh from API
    """
    try:
        data_type = request.GET.get('type', 'temperature')
        force_refresh = request.GET.get('refresh', 'false').lower() == 'true'
        
        # Validate data type
        valid_types = ['temperature', 'wind', 'rainfall', 'humidity', 'pressure']
        if data_type not in valid_types:
            return JsonResponse({
                'success': False,
                'error': f'Invalid type. Must be one of: {", ".join(valid_types)}'
            }, status=400)
        
        # Initialize cities if needed
        if CityCoordinate.objects.count() == 0:
            WeatherDataInitializer.initialize_cities()
        
        # Use demo data if no valid API key
        if is_demo_mode():
            if force_refresh or WeatherData.objects.count() == 0:
                generate_demo_weather_data()
            weather_data = [data.to_dict() for data in WeatherData.objects.all()]
        else:
            weather_service = OpenWeatherMapService()
            
            # Get fresh data if requested or no cached data exists
            if force_refresh or WeatherData.objects.count() == 0:
                active_cities = CityCoordinate.objects.filter(is_active=True)
                weather_service.get_weather_for_cities(active_cities)
            
            # Get cached data
            weather_data = weather_service.get_cached_weather_data(max_age_minutes=15)
        
        # Format data for heatmap based on type
        heatmap_data = format_data_for_heatmap(weather_data, data_type)
        
        return JsonResponse({
            'success': True,
            'data': heatmap_data,
            'count': len(heatmap_data),
            'type': data_type,
        }, encoder=DjangoJSONEncoder)
        
    except Exception as e:
        logger.error(f"Error in get_weather_data: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["GET"])
def get_city_weather(request, city_name):
    """
    API endpoint to get weather data for a specific city
    
    Args:
        city_name: Name of the city
    """
    try:
        country_code = request.GET.get('country', None)
        
        # Use demo data if no valid API key
        if is_demo_mode():
            try:
                city = CityCoordinate.objects.get(name__iexact=city_name)
                data = generate_single_city_weather(city)
                return JsonResponse({
                    'success': True,
                    'data': data,
                    'note': 'Demo mode - using generated data'
                })
            except CityCoordinate.DoesNotExist:
                return JsonResponse({
                    'success': False,
                    'error': f'City "{city_name}" not found in database'
                }, status=404)
        
        weather_service = OpenWeatherMapService()
        data = weather_service.get_weather_by_city_name(city_name, country_code)
        
        if data:
            # Save to database
            weather_service._save_weather_data(data)
            return JsonResponse({
                'success': True,
                'data': data
            })
        else:
            return JsonResponse({
                'success': False,
                'error': f'Could not fetch weather data for {city_name}'
            }, status=404)
            
    except Exception as e:
        logger.error(f"Error in get_city_weather: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["GET"])
def get_cities(request):
    """API endpoint to get list of all cities"""
    try:
        cities = CityCoordinate.objects.filter(is_active=True)
        cities_data = [{
            'name': city.name,
            'country': city.country,
            'latitude': city.latitude,
            'longitude': city.longitude,
            'population': city.population,
        } for city in cities]
        
        return JsonResponse({
            'success': True,
            'cities': cities_data,
            'count': len(cities_data)
        })
        
    except Exception as e:
        logger.error(f"Error in get_cities: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def refresh_weather_data(request):
    """API endpoint to manually refresh weather data"""
    try:
        # Initialize cities if needed
        if CityCoordinate.objects.count() == 0:
            WeatherDataInitializer.initialize_cities()
        
        # Use demo data if no valid API key
        if is_demo_mode():
            # Clear existing data and generate new demo data
            WeatherData.objects.all().delete()
            weather_data_list = generate_demo_weather_data()
            message = f'Generated demo weather data for {len(weather_data_list)} cities (Demo Mode)'
        else:
            weather_service = OpenWeatherMapService()
            active_cities = CityCoordinate.objects.filter(is_active=True)
            
            # Fetch weather for all cities
            weather_data_list = weather_service.get_weather_for_cities(active_cities)
            message = f'Successfully refreshed weather data for {len(weather_data_list)} cities'
        
        return JsonResponse({
            'success': True,
            'message': message,
            'count': len(weather_data_list)
        })
        
    except Exception as e:
        logger.error(f"Error in refresh_weather_data: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


def format_data_for_heatmap(weather_data: list, data_type: str) -> list:
    """
    Format weather data for ArcGIS heatmap visualization
    
    Args:
        weather_data: List of weather data dictionaries
        data_type: Type of data to extract ('temperature', 'wind', 'rainfall', 'humidity')
        
    Returns:
        List of formatted data points for heatmap
    """
    formatted_data = []
    
    for data in weather_data:
        point = {
            'latitude': data['latitude'],
            'longitude': data['longitude'],
            'city': data['city'],
            'country': data['country'],
            'value': 0,
            'unit': '',
            'details': {
                'temperature': data['temperature'],
                'feels_like': data['feels_like'],
                'humidity': data['humidity'],
                'wind_speed': data['wind_speed'],
                'pressure': data['pressure'],
                'weather_main': data['weather_main'],
                'weather_description': data['weather_description'],
                'weather_icon': data['weather_icon'],
            }
        }
        
        # Set value and unit based on data type
        if data_type == 'temperature':
            point['value'] = data['temperature']
            point['unit'] = '°C'
        elif data_type == 'wind':
            point['value'] = data['wind_speed']
            point['unit'] = 'm/s'
        elif data_type == 'rainfall':
            point['value'] = data.get('rainfall_1h') or 0
            point['unit'] = 'mm'
        elif data_type == 'humidity':
            point['value'] = data['humidity']
            point['unit'] = '%'
        elif data_type == 'pressure':
            point['value'] = data['pressure']
            point['unit'] = 'hPa'
        
        formatted_data.append(point)
    
    return formatted_data


@require_http_methods(["GET"])
def get_statistics(request):
    """API endpoint to get weather statistics"""
    try:
        weather_data = WeatherData.objects.all()
        
        if not weather_data.exists():
            return JsonResponse({
                'success': True,
                'statistics': {}
            })
        
        temperatures = list(weather_data.values_list('temperature', flat=True))
        wind_speeds = list(weather_data.values_list('wind_speed', flat=True))
        humidities = list(weather_data.values_list('humidity', flat=True))
        
        stats = {
            'temperature': {
                'avg': round(sum(temperatures) / len(temperatures), 2),
                'min': round(min(temperatures), 2),
                'max': round(max(temperatures), 2),
            },
            'wind_speed': {
                'avg': round(sum(wind_speeds) / len(wind_speeds), 2),
                'min': round(min(wind_speeds), 2),
                'max': round(max(wind_speeds), 2),
            },
            'humidity': {
                'avg': round(sum(humidities) / len(humidities), 2),
                'min': min(humidities),
                'max': max(humidities),
            },
            'total_cities': weather_data.count(),
            'last_updated': weather_data.first().timestamp.isoformat() if weather_data.exists() else None
        }
        
        return JsonResponse({
            'success': True,
            'statistics': stats
        })
        
    except Exception as e:
        logger.error(f"Error in get_statistics: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
