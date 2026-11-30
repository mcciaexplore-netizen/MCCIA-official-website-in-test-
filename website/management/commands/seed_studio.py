from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from website.models import Studio

FACILITIES = """Cameras: Main Camera: Sony A7 IV (Body only)
Lenses: Sony 20mm F1.8 Full Frame lens; Sony 50mm F1.8 Full Frame Lens X2
Tripod: Heavy Duty Video Tripod X3
Memory Card: Lexar 128GB UHS-II 250 MB/s Memory Card X3
Teleprompter: Neewer X12 Teleprompter
Audio Equipment: Rode Wireless Pro 2 Transmitter 1 Reciever; Audio Technica Podcast mic X2; XLR Cable 10m X2; Mic Stands X2; Tascam Audio Recorder
Lighting: GODOX SL100BI Bowens Mount LED Video Light; Godox SL60 LED video Light; GODOX Lantern & Rectangular Softbox; 1 Light Stand"""


class Command(BaseCommand):
    help = 'Create the MCCIA Studio Room from the live site (only if none exists).'

    def handle(self, *args, **opts):
        if Studio.objects.exists():
            self.stdout.write('Studio already exists - nothing done.')
            return
        s = Studio(name='MCCIA Studio Room', address='Studio - MCCIA Trade Tower, SB Road', contact_name='Sonal Phadnis',
                   phone='02025709114', email='sonalp@mcciapune.com', facilities=FACILITIES, order=1)
        with open(Path(__file__).parent / 'seed_data' / 'studio.jpg', 'rb') as f:
            s.photo.save('studio.jpg', File(f), save=False)
        s.save()
        self.stdout.write(self.style.SUCCESS('Created studio.'))
