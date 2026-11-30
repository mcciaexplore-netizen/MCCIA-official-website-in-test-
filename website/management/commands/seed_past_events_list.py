from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from website.models import PastEventCategory

DATA = Path(__file__).parent / 'seed_data'
# (title, image file or None, link). Foreign Delegations has no picture in the design export
# (it is a transparent-checkerboard placeholder), so it is left blank.
ROWS = [
    ('PIBS', 'pe-pibs.jpg', '/media/past-events/pibs/'),
    ('HR Conclave', 'pe-hr-conclave.jpg', ''),
    ('IR Conclave', 'pe-ir-conclave.jpg', ''),
    ('Pune Expo', 'pe-pune-expo.jpg', ''),
    ('Foreign Delegations', None, ''),
    ('Edu Fest', 'pe-edu-fest.jpg', ''),
    ('Capacity Building Program', 'pe-capacity.jpg', ''),
    ('Alternate Fuel Conclave', 'pe-fuel-conclave.jpg', ''),
    ('Vendor Development', 'pe-vendor.jpg', ''),
]


class Command(BaseCommand):
    help = 'Create the nine Past Events cards from the Figma design (only if none exist).'

    def handle(self, *args, **opts):
        if PastEventCategory.objects.exists():
            self.stdout.write('Already exist - nothing done.')
            return
        for i, (title, img, link) in enumerate(ROWS, 1):
            c = PastEventCategory(title=title, link=link, order=i)
            if img:
                with (DATA / img).open('rb') as f:
                    c.image.save(img, File(f), save=False)
            c.save()
