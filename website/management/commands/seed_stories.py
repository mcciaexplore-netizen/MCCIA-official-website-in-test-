"""Demo data for the stories row. Usage: python manage.py seed_stories

Replaces all story groups with the six circles from the design, using images
from static/img. Replace them from /admin with real stories.
"""
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand

from website.models import Story, StoryGroup

IMG = Path(settings.BASE_DIR) / 'static' / 'img'

# (title, cover, [(story image, caption)])
DATA = [
    ('PIBS', 'hl-1.jpg', [('summit.jpg', 'Pune International Business Summit 2024')]),
    ('Auto Cluster', 'hl-2.jpg', [('hl-2.jpg', 'Auto Cluster')]),
    ('Head Office', 'hl-3.jpg', [('hero-right.jpg', 'MCCIA Head Office')]),
    ('Fuel Conclave', 'hl-4.jpg', [('hl-4.jpg', 'Fuel Conclave')]),
    ('Head Office', 'hl-5.jpg', [('hero-mid.jpg', 'MCCIA Head Office')]),
    ('Fellowship', 'hl-6.jpg', [('handshake.jpg', 'MCCIA Fellowship')]),
]


def _file(name):
    return File(open(IMG / name, 'rb'), name=name)


class Command(BaseCommand):
    help = 'Create demo story groups and stories.'

    def handle(self, *args, **opts):
        StoryGroup.objects.all().delete()
        for i, (title, cover, items) in enumerate(DATA):
            g = StoryGroup(title=title, order=i)
            g.cover.save(cover, _file(cover), save=True)
            for img, cap in items:
                s = Story(group=g, caption=cap)
                s.image.save(img, _file(img), save=True)
        self.stdout.write(self.style.SUCCESS(f'Created {len(DATA)} story groups.'))
