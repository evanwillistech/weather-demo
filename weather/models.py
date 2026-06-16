from django.db import models


class WeatherData(models.Model):
    """Model to store cached weather data"""
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=10, blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    temperature = models.FloatField()
    feels_like = models.FloatField()
    humidity = models.IntegerField()
    pressure = models.IntegerField()
    wind_speed = models.FloatField()
    wind_direction = models.IntegerField()
    weather_main = models.CharField(max_length=50)
    weather_description = models.CharField(max_length=200)
    weather_icon = models.CharField(max_length=10)
    rainfall_1h = models.FloatField(null=True, blank=True)
    visibility = models.IntegerField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['latitude', 'longitude']),
            models.Index(fields=['timestamp']),
            models.Index(fields=['city']),
        ]

    def __str__(self):
        return f"{self.city}: {self.temperature}°C - {self.weather_main}"

    def to_dict(self):
        """Convert model instance to dictionary for API response"""
        return {
            'id': self.id,
            'city': self.city,
            'country': self.country,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'temperature': self.temperature,
            'feels_like': self.feels_like,
            'humidity': self.humidity,
            'pressure': self.pressure,
            'wind_speed': self.wind_speed,
            'wind_direction': self.wind_direction,
            'weather_main': self.weather_main,
            'weather_description': self.weather_description,
            'weather_icon': self.weather_icon,
            'rainfall_1h': self.rainfall_1h,
            'visibility': self.visibility,
            'timestamp': self.timestamp.isoformat(),
        }


class CityCoordinate(models.Model):
    """Pre-defined city coordinates for weather data collection"""
    name = models.CharField(max_length=100)
    country = models.CharField(max_length=10)
    latitude = models.FloatField()
    longitude = models.FloatField()
    population = models.IntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        unique_together = ['name', 'country']

    def __str__(self):
        return f"{self.name}, {self.country}"
