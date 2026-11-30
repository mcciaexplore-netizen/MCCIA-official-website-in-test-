from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from website.models import Milestone

DATA = Path(__file__).parent / 'seed_data'
ROWS = [(1934, 'Inception of MCCIA', 'milestone-1934.jpg'), (1935, '', 'milestone-1935.jpg'),
        (1961, '', 'milestone-1961.jpg'), (1968, '', None), (1985, '', None),
        (1996, '', None), (2002, '', None), (2006, '', None)]


class Command(BaseCommand):
    help = 'Create the 8 milestone years shown in the Figma timeline (only if none exist).'

    def handle(self, *args, **opts):
        if Milestone.objects.exists():
            self.stdout.write('Milestones already exist - nothing done.')
            return
        for i, (year, title, photo) in enumerate(ROWS):
            m = Milestone(year=year, title=title, order=i)
            if photo:
                with open(DATA / photo, 'rb') as f:
                    m.photo.save(photo, File(f), save=False)
            m.save()
        self.stdout.write(self.style.SUCCESS('Created %d milestones.' % len(ROWS)))
