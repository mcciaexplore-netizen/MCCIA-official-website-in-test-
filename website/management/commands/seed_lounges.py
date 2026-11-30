from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from website.models import Lounge

SEED = Path(__file__).parent / 'seed_data'

# The four lounge cards of the live MCCIA "Members Lounge Booking" page.
ROWS = [
    ("MCCIA Members' Lounge - SB Road", 'Lounge Room', 'S.B Road', "Members' Lounge - MCCIA Trade Tower, SB Road",
     'Sonal Phadnis', '02025709114', 'sonalp@mcciapune.com', 'lounge-sb.jpg'),
    ("MCCIA Members' Lounge - Hadapsar", 'Lounge Room', 'Hadapsar', "Members' Lounge - Hadapsar",
     'Parikshit Das', '9823079534', 'parikshitd@mcciapune.com', 'lounge-hadapsar.jpg'),
    ("MCCIA Members' Lounge - Tilak Road (Only for Women's)", 'Class Room', 'Tilak Road', "Members' Lounge - Tilak Road",
     'Mr. Sasidharan P V', '9527733062', 'sasidharan@mcciapune.com', 'lounge-tilak.jpg'),
    ("MCCIA Members' Lounge - Bhosari", 'Class Room', 'Bhosari', "Members' Lounge - Bhosari",
     'Mr. Akshay Shinde', '8087561781', 'hallbkg_bhosari@mcciapune.com', 'lounge-bhosari.jpg'),
]


class Command(BaseCommand):
    help = 'Create the four lounge cards from the live site (only if none exist).'

    def handle(self, *args, **opts):
        if Lounge.objects.exists():
            self.stdout.write('Lounges already exist - nothing done.')
            return
        for i, (name, tag, loc, addr, who, phone, email, img) in enumerate(ROWS, 1):
            l = Lounge(name=name, tag=tag, location=loc, address=addr, contact_name=who, phone=phone,
                       email=email, rental='Member', order=i)
            with open(SEED / img, 'rb') as f:
                l.photo.save(img, File(f), save=False)
            l.save()
        self.stdout.write(self.style.SUCCESS('Created 4 lounges.'))
