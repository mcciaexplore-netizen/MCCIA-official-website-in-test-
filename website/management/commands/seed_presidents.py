from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from website.models import PastPresident

DATA = Path(__file__).parent / 'seed_data'
ROWS = [
    ('Dr. Sudhir Mehta', '2020-2022'), ('Shri Pradeep Bhargava', '2018 - 2020'), ('Shri Pramod Chaudhari', '2016 - 2018'),
    ('Shri Satish Magar', '2014-2016'), ('Shri Surendrakumar Jain', '2012-2014'), ('Dr. Abhay Firodia', '2010-2012'),
    ('Shri Mukesh Malhotra', '2008-2010'), ('Shri Madhur Bajaj', '2006-2008'), ('Shri S.B. Ravi Pandit', '2004-2006'),
]


class Command(BaseCommand):
    help = 'Create the nine past president cards from the Figma design (only if none exist). Photos exist for the first three only.'

    def handle(self, *args, **opts):
        if PastPresident.objects.exists():
            self.stdout.write('Already exist - nothing done.')
            return
        for i, (name, term) in enumerate(ROWS, 1):
            p = PastPresident(name=name, term=term, order=i)
            img = DATA / f'president-{i}.jpg'
            if img.exists():
                with img.open('rb') as f:
                    p.photo.save(img.name, File(f), save=False)
            p.save()
