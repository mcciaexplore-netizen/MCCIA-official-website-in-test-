from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from website.models import PastEventReport

COVER = Path(__file__).parent / 'seed_data' / 'pe-pibs.jpg'


class Command(BaseCommand):
    help = 'Create the five PIBS report cards (2020-2024) from the Figma design (only if none exist).'

    def handle(self, *args, **opts):
        if PastEventReport.objects.exists():
            self.stdout.write('Already exist - nothing done.')
            return
        for i, year in enumerate(range(2020, 2025), 1):
            r = PastEventReport(title=f'PIBS {year} Report', order=i)
            with COVER.open('rb') as f:
                r.cover.save(f'pibs-{year}.jpg', File(f), save=False)
            r.save()
