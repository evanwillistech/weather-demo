from django.core.management.base import BaseCommand
from weather.services import WeatherDataInitializer


class Command(BaseCommand):
    help = 'Initialize default city coordinates in the database'

    def handle(self, *args, **options):
        self.stdout.write('Initializing city coordinates...')
        WeatherDataInitializer.initialize_cities()
        self.stdout.write(self.style.SUCCESS('Successfully initialized cities'))
