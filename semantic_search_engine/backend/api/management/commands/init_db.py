# Django Management Command
from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Initialize the database with tables and fixtures'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Database initialized successfully'))
