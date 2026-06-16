from django.contrib import admin
from .models import WeatherData, CityCoordinate


@admin.register(WeatherData)
class WeatherDataAdmin(admin.ModelAdmin):
    list_display = ['city', 'country', 'temperature', 'weather_main', 'humidity', 'wind_speed', 'timestamp']
    list_filter = ['weather_main', 'country', 'timestamp']
    search_fields = ['city', 'country']
    readonly_fields = ['timestamp', 'updated_at']
    ordering = ['-timestamp']
    
    fieldsets = (
        ('Location', {
            'fields': ('city', 'country', 'latitude', 'longitude')
        }),
        ('Temperature', {
            'fields': ('temperature', 'feels_like')
        }),
        ('Weather Conditions', {
            'fields': ('weather_main', 'weather_description', 'weather_icon')
        }),
        ('Atmospheric', {
            'fields': ('humidity', 'pressure', 'visibility')
        }),
        ('Wind', {
            'fields': ('wind_speed', 'wind_direction')
        }),
        ('Precipitation', {
            'fields': ('rainfall_1h',)
        }),
        ('Metadata', {
            'fields': ('timestamp', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CityCoordinate)
class CityCoordinateAdmin(admin.ModelAdmin):
    list_display = ['name', 'country', 'latitude', 'longitude', 'population', 'is_active']
    list_filter = ['country', 'is_active']
    search_fields = ['name', 'country']
    list_editable = ['is_active']
    ordering = ['name']
