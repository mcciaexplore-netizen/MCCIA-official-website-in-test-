"""Import the Virtual Tour offices and 360 photos from the existing MCCIA site.

Usage:  python manage.py import_virtual_tour [--reset]

Reads virtual_tour_data.json (office cards, hall names, booking links) and downloads
the images from https://www.mcciapune.com into MEDIA_ROOT. Run once; use --reset to
delete existing offices first.
"""
import json
import urllib.parse
import urllib.request
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from website.models import Office, Panorama

BASE = 'https://www.mcciapune.com'
DATA = Path(__file__).with_name('virtual_tour_data.json')


def fetch(path):
    url = BASE + urllib.parse.quote(path)
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    return urllib.request.urlopen(req, timeout=60).read()


class Command(BaseCommand):
    help = 'Import virtual tour offices and panoramas.'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true', help='Delete existing offices first.')

    def handle(self, *args, **opts):
        if opts['reset']:
            Office.objects.all().delete()
        for o in json.loads(DATA.read_text(encoding='utf-8')):
            if Office.objects.filter(slug=o['slug']).exists():
                self.stdout.write(f"skip {o['slug']} (exists)")
                continue
            office = Office(slug=o['slug'], name=o['name'], address=o['address'],
                            has_tour=o['has_tour'], order=o['order'])
            office.card_image.save(Path(o['card_image']).name, ContentFile(fetch(o['card_image'])), save=False)
            office.save()
            for i, p in enumerate(o['panoramas']):
                pano = Panorama(office=office, hall_name=p['hall_name'], book_url=p['book_url'], order=i)
                pano.image.save(Path(p['image']).name, ContentFile(fetch(p['image'])), save=False)
                pano.save()
            self.stdout.write(self.style.SUCCESS(f"{o['slug']}: {len(o['panoramas'])} panoramas"))
