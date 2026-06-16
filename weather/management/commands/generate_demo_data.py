from django.core.management.base import BaseCommand
from weather.demo_data import generate_demo_weather_data, clear_demo_data


class Command(BaseCommand):
    help = 'Generate demo weather data for testing'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing weather data before generating new data',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing weather data...')
            clear_demo_data()
        
        self.stdout.write('Generating demo weather data...')
        weather_data = generate_demo_weather_data()
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully generated weather data for {len(weather_data)} cities')
        )
