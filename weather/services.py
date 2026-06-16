import requests
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from django.conf import settings
from .models import WeatherData, CityCoordinate

logger = logging.getLogger(__name__)


class OpenWeatherMapService:
    """Service class for OpenWeatherMap API integration"""

    def __init__(self):
        self.api_key = settings.OPENWEATHERMAP_API_KEY
        self.base_url = settings.OPENWEATHERMAP_BASE_URL

    def get_current_weather(self, lat: float, lon: float) -> Optional[Dict]:
        """
        Fetch current weather data for a specific location
        
        Args:
            lat: Latitude
            lon: Longitude
            
        Returns:
            Dictionary containing weather data or None if request fails
        """
        try:
            url = f"{self.base_url}/weather"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric'  # Use Celsius
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            return self._parse_weather_data(data)
            
        except requests.RequestException as e:
            logger.error(f"Error fetching weather data for ({lat}, {lon}): {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return None

    def get_weather_for_cities(self, cities: List[CityCoordinate]) -> List[WeatherData]:
        """
        Fetch weather data for multiple cities
        
        Args:
            cities: List of CityCoordinate objects
            
        Returns:
            List of WeatherData objects
        """
        weather_data_list = []
        
        for city in cities:
            data = self.get_current_weather(city.latitude, city.longitude)
            if data:
                weather_data = self._save_weather_data(data)
                if weather_data:
                    weather_data_list.append(weather_data)
                    
        return weather_data_list

    def get_weather_by_city_name(self, city_name: str, country_code: str = None) -> Optional[Dict]:
        """
        Fetch weather data by city name
        
        Args:
            city_name: Name of the city
            country_code: Optional country code (e.g., 'US', 'UK')
            
        Returns:
            Dictionary containing weather data or None if request fails
        """
        try:
            url = f"{self.base_url}/weather"
            q = city_name
            if country_code:
                q = f"{city_name},{country_code}"
                
            params = {
                'q': q,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            return self._parse_weather_data(data)
            
        except requests.RequestException as e:
            logger.error(f"Error fetching weather for {city_name}: {e}")
            return None

    def _parse_weather_data(self, data: Dict) -> Dict:
        """Parse raw API response into structured data"""
        return {
            'city': data.get('name', 'Unknown'),
            'country': data.get('sys', {}).get('country', ''),
            'latitude': data.get('coord', {}).get('lat', 0),
            'longitude': data.get('coord', {}).get('lon', 0),
            'temperature': data.get('main', {}).get('temp', 0),
            'feels_like': data.get('main', {}).get('feels_like', 0),
            'humidity': data.get('main', {}).get('humidity', 0),
            'pressure': data.get('main', {}).get('pressure', 0),
            'wind_speed': data.get('wind', {}).get('speed', 0),
            'wind_direction': data.get('wind', {}).get('deg', 0),
            'weather_main': data.get('weather', [{}])[0].get('main', ''),
            'weather_description': data.get('weather', [{}])[0].get('description', ''),
            'weather_icon': data.get('weather', [{}])[0].get('icon', ''),
            'rainfall_1h': data.get('rain', {}).get('1h', 0) if 'rain' in data else None,
            'visibility': data.get('visibility'),
        }

    def _save_weather_data(self, data: Dict) -> Optional[WeatherData]:
        """Save weather data to database"""
        try:
            # Check if we have recent data for this location (within 10 minutes)
            recent_data = WeatherData.objects.filter(
                latitude=data['latitude'],
                longitude=data['longitude'],
                timestamp__gte=datetime.now() - timedelta(minutes=10)
            ).first()
            
            if recent_data:
                # Update existing record
                for key, value in data.items():
                    setattr(recent_data, key, value)
                recent_data.save()
                return recent_data
            
            # Create new record
            return WeatherData.objects.create(**data)
            
        except Exception as e:
            logger.error(f"Error saving weather data: {e}")
            return None

    def get_cached_weather_data(self, max_age_minutes: int = 15) -> List[Dict]:
        """
        Get cached weather data from database
        
        Args:
            max_age_minutes: Maximum age of data in minutes
            
        Returns:
            List of weather data dictionaries
        """
        cutoff_time = datetime.now() - timedelta(minutes=max_age_minutes)
        weather_data = WeatherData.objects.filter(timestamp__gte=cutoff_time)
        return [data.to_dict() for data in weather_data]


class WeatherDataInitializer:
    """Initialize default city coordinates"""

    DEFAULT_CITIES = [
        # Major US cities
        {'name': 'New York', 'country': 'US', 'latitude': 40.7128, 'longitude': -74.0060, 'population': 8336817},
        {'name': 'Los Angeles', 'country': 'US', 'latitude': 34.0522, 'longitude': -118.2437, 'population': 3980400},
        {'name': 'Chicago', 'country': 'US', 'latitude': 41.8781, 'longitude': -87.6298, 'population': 2716000},
        {'name': 'Houston', 'country': 'US', 'latitude': 29.7604, 'longitude': -95.3698, 'population': 2328000},
        {'name': 'Phoenix', 'country': 'US', 'latitude': 33.4484, 'longitude': -112.0740, 'population': 1690000},
        {'name': 'Philadelphia', 'country': 'US', 'latitude': 39.9526, 'longitude': -75.1652, 'population': 1584000},
        {'name': 'San Antonio', 'country': 'US', 'latitude': 29.4241, 'longitude': -98.4936, 'population': 1547000},
        {'name': 'San Diego', 'country': 'US', 'latitude': 32.7157, 'longitude': -117.1611, 'population': 1423000},
        {'name': 'Dallas', 'country': 'US', 'latitude': 32.7767, 'longitude': -96.7970, 'population': 1344000},
        {'name': 'San Jose', 'country': 'US', 'latitude': 37.3382, 'longitude': -121.8863, 'population': 1021000},
        {'name': 'Austin', 'country': 'US', 'latitude': 30.2672, 'longitude': -97.7431, 'population': 978908},
        {'name': 'Jacksonville', 'country': 'US', 'latitude': 30.3322, 'longitude': -81.6557, 'population': 911507},
        {'name': 'Fort Worth', 'country': 'US', 'latitude': 32.7555, 'longitude': -97.3308, 'population': 909585},
        {'name': 'Columbus', 'country': 'US', 'latitude': 39.9612, 'longitude': -82.9988, 'population': 898553},
        {'name': 'Charlotte', 'country': 'US', 'latitude': 35.2271, 'longitude': -80.8431, 'population': 885708},
        {'name': 'San Francisco', 'country': 'US', 'latitude': 37.7749, 'longitude': -122.4194, 'population': 881549},
        {'name': 'Indianapolis', 'country': 'US', 'latitude': 39.7684, 'longitude': -86.1581, 'population': 876384},
        {'name': 'Seattle', 'country': 'US', 'latitude': 47.6062, 'longitude': -122.3321, 'population': 753675},
        {'name': 'Denver', 'country': 'US', 'latitude': 39.7392, 'longitude': -104.9903, 'population': 715522},
        {'name': 'Washington', 'country': 'US', 'latitude': 38.9072, 'longitude': -77.0369, 'population': 705749},
        {'name': 'Boston', 'country': 'US', 'latitude': 42.3601, 'longitude': -71.0589, 'population': 692600},
        {'name': 'El Paso', 'country': 'US', 'latitude': 31.7619, 'longitude': -106.4850, 'population': 681728},
        {'name': 'Nashville', 'country': 'US', 'latitude': 36.1627, 'longitude': -86.7816, 'population': 670820},
        {'name': 'Detroit', 'country': 'US', 'latitude': 42.3314, 'longitude': -83.0458, 'population': 670052},
        {'name': 'Oklahoma City', 'country': 'US', 'latitude': 35.4676, 'longitude': -97.5164, 'population': 655057},
        {'name': 'Portland', 'country': 'US', 'latitude': 45.5152, 'longitude': -122.6784, 'population': 654741},
        {'name': 'Las Vegas', 'country': 'US', 'latitude': 36.1699, 'longitude': -115.1398, 'population': 651319},
        {'name': 'Louisville', 'country': 'US', 'latitude': 38.2527, 'longitude': -85.7585, 'population': 617638},
        {'name': 'Baltimore', 'country': 'US', 'latitude': 39.2904, 'longitude': -76.6122, 'population': 593490},
        {'name': 'Milwaukee', 'country': 'US', 'latitude': 43.0389, 'longitude': -87.9065, 'population': 592025},
        {'name': 'Albuquerque', 'country': 'US', 'latitude': 35.0844, 'longitude': -106.6504, 'population': 560218},
        {'name': 'Tucson', 'country': 'US', 'latitude': 32.2226, 'longitude': -110.9747, 'population': 548073},
        {'name': 'Fresno', 'country': 'US', 'latitude': 36.7378, 'longitude': -119.7871, 'population': 542107},
        {'name': 'Sacramento', 'country': 'US', 'latitude': 38.5816, 'longitude': -121.4944, 'population': 513624},
        {'name': 'Mesa', 'country': 'US', 'latitude': 33.4223, 'longitude': -111.8226, 'population': 508958},
        {'name': 'Kansas City', 'country': 'US', 'latitude': 39.0997, 'longitude': -94.5786, 'population': 508090},
        {'name': 'Atlanta', 'country': 'US', 'latitude': 33.7490, 'longitude': -84.3880, 'population': 506811},
        {'name': 'Long Beach', 'country': 'US', 'latitude': 33.7701, 'longitude': -118.1937, 'population': 466742},
        {'name': 'Colorado Springs', 'country': 'US', 'latitude': 38.8339, 'longitude': -104.8214, 'population': 478961},
        {'name': 'Raleigh', 'country': 'US', 'latitude': 35.7796, 'longitude': -78.6382, 'population': 474069},
        {'name': 'Miami', 'country': 'US', 'latitude': 25.7617, 'longitude': -80.1918, 'population': 467963},
        {'name': 'Virginia Beach', 'country': 'US', 'latitude': 36.8529, 'longitude': -75.9780, 'population': 450189},
        {'name': 'Omaha', 'country': 'US', 'latitude': 41.2565, 'longitude': -95.9345, 'population': 486051},
        {'name': 'Oakland', 'country': 'US', 'latitude': 37.8044, 'longitude': -122.2712, 'population': 433031},
        {'name': 'Minneapolis', 'country': 'US', 'latitude': 44.9778, 'longitude': -93.2650, 'population': 429954},
        {'name': 'Tulsa', 'country': 'US', 'latitude': 36.1540, 'longitude': -95.9928, 'population': 413066},
        {'name': 'Arlington', 'country': 'US', 'latitude': 32.7357, 'longitude': -97.1081, 'population': 398854},
        {'name': 'Wichita', 'country': 'US', 'latitude': 37.6872, 'longitude': -97.3301, 'population': 397532},
        {'name': 'Bakersfield', 'country': 'US', 'latitude': 35.3733, 'longitude': -119.0187, 'population': 384145},
        {'name': 'New Orleans', 'country': 'US', 'latitude': 29.9511, 'longitude': -90.0715, 'population': 390845},
    ]

    @classmethod
    def initialize_cities(cls):
        """Initialize default city coordinates in database"""
        for city_data in cls.DEFAULT_CITIES:
            CityCoordinate.objects.get_or_create(
                name=city_data['name'],
                country=city_data['country'],
                defaults={
                    'latitude': city_data['latitude'],
                    'longitude': city_data['longitude'],
                    'population': city_data.get('population'),
                    'is_active': True
                }
            )
        print(f"Initialized {cls.DEFAULT_CITIES.__len__()} cities")
