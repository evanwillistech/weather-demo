"""
Demo data generator for Weather Heatmap Dashboard
Generates realistic sample weather data for demonstration purposes
"""
import random
from datetime import datetime
from typing import List, Dict
from .models import WeatherData, CityCoordinate


def generate_demo_weather_data() -> List[WeatherData]:
    """Generate realistic demo weather data for all cities"""
    cities = CityCoordinate.objects.filter(is_active=True)
    weather_data_list = []
    
    for city in cities:
        # Generate realistic weather based on latitude and season
        base_temp = get_base_temperature(city.latitude)
        
        weather_data = WeatherData.objects.create(
            city=city.name,
            country=city.country,
            latitude=city.latitude,
            longitude=city.longitude,
            temperature=round(base_temp + random.uniform(-5, 5), 1),
            feels_like=round(base_temp + random.uniform(-7, 3), 1),
            humidity=random.randint(30, 90),
            pressure=random.randint(1000, 1030),
            wind_speed=round(random.uniform(0, 20), 1),
            wind_direction=random.randint(0, 360),
            weather_main=random.choice(['Clear', 'Clouds', 'Rain', 'Snow', 'Thunderstorm']),
            weather_description=random.choice([
                'clear sky', 'few clouds', 'scattered clouds', 'broken clouds',
                'light rain', 'moderate rain', 'heavy rain', 'light snow',
                'thunderstorm with light rain'
            ]),
            weather_icon=random.choice(['01d', '02d', '03d', '04d', '09d', '10d', '11d', '13d']),
            rainfall_1h=round(random.uniform(0, 15), 1) if random.random() > 0.7 else None,
            visibility=random.randint(5000, 10000),
        )
        weather_data_list.append(weather_data)
    
    return weather_data_list


def get_base_temperature(latitude: float) -> float:
    """
    Calculate base temperature based on latitude
    Simplified model: hotter near equator, colder near poles
    """
    # Normalize latitude to 0-90 range
    abs_lat = abs(latitude)
    
    # Base temperature calculation (simplified)
    # Equator (~0°) = ~30°C, Poles (~90°) = ~-20°C
    base_temp = 30 - (abs_lat * 0.55)
    
    # Add some variation for continental vs coastal
    # This is a simplified model
    return base_temp


def generate_single_city_weather(city: CityCoordinate) -> Dict:
    """Generate demo weather data for a single city"""
    base_temp = get_base_temperature(city.latitude)
    
    return {
        'city': city.name,
        'country': city.country,
        'latitude': city.latitude,
        'longitude': city.longitude,
        'temperature': round(base_temp + random.uniform(-5, 5), 1),
        'feels_like': round(base_temp + random.uniform(-7, 3), 1),
        'humidity': random.randint(30, 90),
        'pressure': random.randint(1000, 1030),
        'wind_speed': round(random.uniform(0, 20), 1),
        'wind_direction': random.randint(0, 360),
        'weather_main': random.choice(['Clear', 'Clouds', 'Rain', 'Snow', 'Thunderstorm']),
        'weather_description': random.choice([
            'clear sky', 'few clouds', 'scattered clouds', 'broken clouds',
            'light rain', 'moderate rain', 'heavy rain', 'light snow',
            'thunderstorm with light rain'
        ]),
        'weather_icon': random.choice(['01d', '02d', '03d', '04d', '09d', '10d', '11d', '13d']),
        'rainfall_1h': round(random.uniform(0, 15), 1) if random.random() > 0.7 else 0,
        'visibility': random.randint(5000, 10000),
    }


def clear_demo_data():
    """Clear all weather data from database"""
    WeatherData.objects.all().delete()
