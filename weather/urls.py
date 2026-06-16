from django.urls import path
from . import views

app_name = 'weather'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('api/docs/', views.api_documentation, name='api_docs'),
    path('api/weather/', views.get_weather_data, name='get_weather_data'),
    path('api/weather/<str:city_name>/', views.get_city_weather, name='get_city_weather'),
    path('api/cities/', views.get_cities, name='get_cities'),
    path('api/refresh/', views.refresh_weather_data, name='refresh_weather_data'),
    path('api/statistics/', views.get_statistics, name='get_statistics'),
]
